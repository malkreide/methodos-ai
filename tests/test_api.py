"""Contract tests for the HTTP API.

Skipped without the `api` extra. CI installs it, so these do run there.

Everything here goes through deterministic fakes and a tmp Chroma built by the
real `ingest`, so no test needs a network, a key, or a model download. The
provider trio is injected by overriding the `get_providers` dependency — the
same seam the container uses, just handed different objects.

What is worth asserting here is only what this layer adds: that the MCP
contract's fields survive into the HTTP payload, that a failing LLM does not
take the ranking down with it, and that the feedback round-trip works. Ranking
itself is `test_search.py`'s and `test_mcp_tools.py`'s job.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("fastapi", reason="needs the `api` extra: pip install -e '.[dev,api]'")

from fastapi.testclient import TestClient

from methodos import api as api_mod
from methodos.api import Providers, app, get_providers, methods_dir
from methodos.config import Settings
from methodos.ingest import ingest
from methodos.providers.base import LLMError
from tests.conftest import (
    FakeEmbedding,
    FakeLLM,
    FakeReranker,
    FakeTranscriber,
    make_docx,
    make_pdf,
)


def _write(dir: Path, id: str, use_case: str, category: str = "strategy") -> None:
    payload = {
        "id": id,
        "name": id,
        "category": category,
        "use_case": use_case,
        "strengths": ["s1", "s2"],
        "weaknesses": ["w1"],
        "complexity_score": 2,
        "estimated_duration": {"min_minutes": 30, "max_minutes": 60},
    }
    (dir / f"{id}.json").write_text(json.dumps(payload), encoding="utf-8")
    (dir / f"{id}.md").write_text(f"# {id}\n\nFull documentation for {id}.\n", encoding="utf-8")


class _FakeProviders(Providers):
    """Providers without calling the real factories."""

    def __init__(self, settings: Settings, llm: FakeLLM) -> None:
        self.settings = settings
        self.embedding = FakeEmbedding(dimensions=8)
        self.reranker = FakeReranker()
        self.llm = llm
        self.transcriber = None


@pytest.fixture
def env(tmp_path, monkeypatch):
    """A working deployment in a tmp dir: catalog on disk, index built, fakes wired."""
    methods = tmp_path / "methods"
    methods.mkdir()
    _write(methods, "Alpha", "alpha alpha alpha alpha alpha alpha alpha alpha alpha")
    _write(methods, "Beta", "beta beta beta beta beta beta beta beta beta beta beta")
    _write(methods, "Gamma", "gamma gamma gamma gamma gamma gamma gamma", "analysis")

    embedding = FakeEmbedding(dimensions=8)
    chroma_path = tmp_path / "chroma"
    ingest(methods_dir=methods, chroma_path=chroma_path, embedding=embedding)

    monkeypatch.setenv("METHODOS_METHODS_DIR", str(methods))
    settings = Settings(
        chroma_path=chroma_path,
        feedback_path=tmp_path / "feedback.jsonl",
        proposals_path=tmp_path / "proposals.jsonl",
    )
    llm = FakeLLM("Alpha fits because it fits.")
    providers = _FakeProviders(settings, llm)
    app.dependency_overrides[get_providers] = lambda: providers
    yield {
        "client": TestClient(app),
        "settings": settings,
        "llm": llm,
        "methods": methods,
        "providers": providers,
    }
    app.dependency_overrides.clear()


def test_health_reports_the_index_and_the_active_providers(env):
    body = env["client"].get("/health").json()
    assert body["status"] == "ok"
    assert body["indexed_methods"] == 3
    assert body["index_error"] is None
    assert body["embedding"] == "fake-embedding-8d"
    assert body["reranker"] == "fake-reranker"


def test_health_is_degraded_rather_than_500_when_the_index_is_missing(tmp_path, env):
    """A container with no index must still answer /health — that is how you learn why."""
    env["providers"].settings = Settings(chroma_path=tmp_path / "nope")
    body = env["client"].get("/health").json()
    assert body["status"] == "degraded"
    assert body["indexed_methods"] is None
    assert "ingest" in body["index_error"]


def test_health_reports_an_unexpected_index_failure_instead_of_500(env, monkeypatch):
    """Whatever breaks in the index layer, /health must still answer — that is its job."""

    def broken(*a, **kw):
        raise AttributeError("'RustBindingsAPI' object has no attribute 'bindings'")

    monkeypatch.setattr(api_mod, "collection_size", broken)
    res = env["client"].get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "degraded"
    assert body["index_error"].startswith("AttributeError: ")


def test_query_returns_the_mcp_narrowing_fields_alongside_the_explanation(env):
    body = env["client"].post("/query", json={"problem": "alpha alpha alpha"}).json()
    assert body["returned"] == 3
    assert body["total_in_scope"] == 3
    assert body["total_indexed"] == 3
    assert body["ranking_basis"] == "cross-encoder"
    assert body["explanation"] == "Alpha fits because it fits."
    assert body["explanation_error"] is None
    assert body["query_id"]


def test_query_explanation_uses_swiss_spelling(env):
    """The console is the surface people read; it gets "ss" like the CLI."""
    env["llm"].response = "Alpha passt, weil es die Gruppe ernst nimmt. Außerdem …"
    body = env["client"].post("/query", json={"problem": "alpha alpha alpha"}).json()
    assert "ß" not in body["explanation"]
    assert "Ausserdem" in body["explanation"]


def test_query_with_explain_false_never_touches_the_llm(env):
    body = (
        env["client"].post("/query", json={"problem": "alpha alpha alpha", "explain": False}).json()
    )
    assert body["explanation"] is None
    assert body["explanation_model"] is None
    assert env["llm"].calls == []
    assert body["matches"], "retrieval must still work with the LLM out of the picture"


def test_rerank_false_falls_back_to_embedding_order(env):
    body = (
        env["client"].post("/query", json={"problem": "alpha alpha alpha", "rerank": False}).json()
    )
    assert body["ranking_basis"] == "embedding-similarity"
    assert all(m["rerank_score"] is None for m in body["matches"])


def test_rerank_true_fails_loudly_when_the_reranker_is_unavailable(env):
    """Mirrors the CLI's `--rerank`: silently ignoring a direct request is worse."""
    env["providers"].reranker = None
    res = env["client"].post("/query", json={"problem": "alpha", "rerank": True})
    assert res.status_code == 503
    assert "local" in res.json()["detail"]


def test_a_failing_llm_leaves_the_ranking_intact(env):
    """The whole reason explanation errors are a field and not a 502."""

    def boom(*a, **kw):
        raise LLMError("AuthenticationError: invalid x-api-key")

    env["llm"].complete = boom
    res = env["client"].post("/query", json={"problem": "alpha alpha alpha"})
    assert res.status_code == 200
    body = res.json()
    assert body["returned"] == 3
    assert body["explanation"] is None
    assert "invalid x-api-key" in body["explanation_error"]


def test_llm_check_reports_the_provider_error_as_502(env):
    def boom(*a, **kw):
        raise LLMError("NotFoundError: model not found")

    env["llm"].complete = boom
    res = env["client"].post("/llm/check")
    assert res.status_code == 502
    assert "model not found" in res.json()["detail"]


def test_llm_check_confirms_a_working_model(env):
    body = env["client"].post("/llm/check").json()
    assert body["ok"] is True
    assert body["reply"] == "Alpha fits because it fits."
    assert body["latency_ms"] >= 0


def test_category_filter_applies_inside_the_search(env):
    body = env["client"].post("/query", json={"problem": "gamma", "category": "analysis"}).json()
    assert body["total_in_scope"] == 1
    assert body["total_indexed"] == 3
    assert [m["id"] for m in body["matches"]] == ["Gamma"]


def test_unknown_category_is_rejected_with_the_valid_ones(env):
    res = env["client"].post("/query", json={"problem": "alpha", "category": "nonsense"})
    assert res.status_code == 422
    assert "strategy" in res.json()["detail"]


def test_methods_endpoints_serve_the_catalog_and_the_markdown(env):
    catalog = env["client"].get("/methods").json()
    assert catalog["total"] == 3
    assert sorted(catalog["categories"]) == ["analysis", "strategy"]

    detail = env["client"].get("/methods/Alpha").json()
    assert detail["id"] == "Alpha"
    assert "Full documentation for Alpha" in detail["documentation"]
    assert detail["guide"]["steps"] == []  # the fixture docs have no sections


def test_methods_answer_in_german_where_a_translation_exists(monkeypatch):
    monkeypatch.setenv("METHODOS_METHODS_DIR", str(Path(__file__).parent.parent / "methods"))
    client = TestClient(app)
    detail = client.get("/methods/SWOT?lang=de").json()
    assert (detail["language"], detail["name"]) == ("de", "SWOT-Analyse (SWOT Analysis)")
    assert client.get("/methods/SWOT").json()["language"] == "en"
    listed = {m["id"]: m for m in client.get("/methods?lang=de").json()["methods"]}
    assert listed["SWOT"]["name"] == detail["name"]
    assert listed["RACI_Matrix"]["language"] == "en"
    for bad in ("../en", "deu", ""):
        assert client.get("/methods/SWOT", params={"lang": bad}).status_code == 422


def test_unknown_method_404s_with_the_valid_ids(env):
    res = env["client"].get("/methods/Nope")
    assert res.status_code == 404
    assert "Alpha" in res.json()["detail"]


def test_feedback_round_trip_reaches_stats(env):
    client = env["client"]
    query_id = client.post("/query", json={"problem": "alpha alpha alpha"}).json()["query_id"]

    assert client.post(
        "/feedback", json={"method_id": "Alpha", "rating": 5, "query_id": query_id}
    ).json() == {"recorded": True, "method_id": "Alpha", "rating": 5}

    entries = {e["method_id"]: e for e in client.get("/stats").json()["entries"]}
    assert entries["Alpha"]["rating_count"] == 1
    assert entries["Alpha"]["avg_rating"] == 5.0
    assert entries["Beta"]["recommendation_count"] == 1
    assert entries["Beta"]["avg_rating"] is None


def test_recommendation_feedback_is_reported_separately(env):
    client = env["client"]
    qid = client.post("/query", json={"problem": "alpha"}).json()["query_id"]
    res = client.post(
        "/feedback",
        json={"method_id": "Alpha", "rating": 4, "query_id": qid, "aspect": "recommendation"},
    )
    assert res.status_code == 200
    entry = {x["method_id"]: x for x in client.get("/stats").json()["entries"]}["Alpha"]
    assert entry["recommendation_rating_count"] == 1
    assert entry["avg_recommendation_rating"] == 4.0
    assert entry["rating_count"] == 0 and entry["avg_rating"] is None


def test_unknown_aspect_is_rejected(env):
    res = env["client"].post(
        "/feedback", json={"method_id": "Alpha", "rating": 3, "aspect": "vibes"}
    )
    assert res.status_code == 422


def test_feedback_rejects_an_id_that_is_not_in_the_catalog(env):
    """Over HTTP nobody watches the shell, so a typo must not accumulate silently."""
    res = env["client"].post("/feedback", json={"method_id": "Typo", "rating": 4})
    assert res.status_code == 404
    assert "Alpha" in res.json()["detail"]
    assert not env["settings"].feedback_path.exists()


def test_feedback_rating_is_bounded(env):
    assert (
        env["client"].post("/feedback", json={"method_id": "Alpha", "rating": 9}).status_code == 422
    )


def test_console_is_served_at_console_and_self_contained(env):
    """The container may have no egress, so the page must not reference one."""
    html = env["client"].get("/console").text
    assert "<title>Methodos AI</title>" in html
    assert "http://" not in html
    assert "https://" not in html
    assert "src=" not in html, "no external script or stylesheet may be pulled in"
    assert html.index("</style>") < html.index("</head>") < html.index("<body>")


def test_app_is_served_at_root_and_self_contained(env):
    html = env["client"].get("/").text
    assert "<title>Methodos</title>" in html
    assert "http://" not in html and "https://" not in html
    assert "src=" not in html


def test_methods_dir_follows_the_env_var(tmp_path, monkeypatch):
    """A client launches the process from an arbitrary cwd; the default resolves to nothing."""
    monkeypatch.setenv("METHODOS_METHODS_DIR", str(tmp_path / "elsewhere"))
    assert methods_dir() == tmp_path / "elsewhere"
    monkeypatch.delenv("METHODOS_METHODS_DIR")
    assert methods_dir() == Path("methods")


def test_providers_are_built_once_per_process():
    """A fresh provider per request would re-load ~470MB of weights every call."""
    api_mod._build_providers.cache_clear()
    try:
        first = api_mod._build_providers()
        assert api_mod._build_providers() is first
    finally:
        api_mod._build_providers.cache_clear()


def test_already_done_reaches_the_llm_but_not_the_ranking_or_the_log(env):
    client, llm = env["client"], env["llm"]
    plain = client.post("/query", json={"problem": "alpha beta"}).json()
    ctx = client.post(
        "/query", json={"problem": "alpha beta", "already_done": "Ran SECRET_MARKER last week"}
    ).json()
    assert [m["id"] for m in ctx["matches"]] == [m["id"] for m in plain["matches"]]
    assert "SECRET_MARKER" in llm.calls[-1][1]
    assert "SECRET_MARKER" not in env["settings"].feedback_path.read_text(encoding="utf-8")


def test_already_done_is_bounded(env):
    res = env["client"].post("/query", json={"problem": "alpha", "already_done": "x" * 2001})
    assert res.status_code == 422


def test_app_talks_to_the_api_contract(env):
    html = env["client"].get("/").text
    for needle in [
        "/query",
        "/methods/",
        "/feedback",
        "aspect: 'recommendation'",
        "already_done",
        'id="problem"',
        'id="already-done"',
        'id="apply"',
        'id="history"',
    ]:
        assert needle in html, needle


def test_app_has_no_developer_controls(env):
    html = env["client"].get("/").text
    for needle in ['id="top_k"', 'id="rerank"', "/llm/check", "Raw JSON"]:
        assert needle not in html, needle


def test_app_escapes_server_text(env):
    html = env["client"].get("/").text
    assert "function esc(" in html or "const esc" in html


def test_app_reaches_storage_only_through_the_guarded_helper(env):
    """Private windows and blocked site data throw on access; the page must survive."""
    html = env["client"].get("/").text
    assert html.count("localStorage") == 2  # getItem in readStored, setItem in writeStored
    assert "function readStored(" in html and "function writeStored(" in html
    assert "methodos.history.v1" in html
    assert "function loadHistory(" in html and "function saveHistory(" in html


def test_app_sends_outcome_feedback(env):
    assert "aspect: 'application'" in env["client"].get("/").text


def test_app_speaks_to_people_not_models_about_weak_matches(env):
    """`guidance` is written for a calling model; the page has its own words for it."""
    html = env["client"].get("/").text
    assert "None of these is a close match" in html
    assert "No method in the catalog matched" in html
    assert "closest match" in html


def test_app_reports_validation_errors_readably(env):
    """FastAPI's 422 detail is a list; String(list) would read "[object Object]"."""
    html = env["client"].get("/").text
    assert "Array.isArray(body.detail)" in html
    assert "problem.length < 3" in html


def test_app_locks_feedback_while_it_is_sent(env):
    """A double click must not write two ratings."""
    html = env["client"].get("/").text
    assert html.count("lockButtons(") >= 3  # definition + fit + outcome


def test_app_bars_do_not_invent_gaps(env):
    """Bars scale against the top score, never min-max across the answer."""
    html = env["client"].get("/").text
    assert "Math.min(...vals)" not in html
    assert "1 / (1 + Math.exp(" in html  # rerank logits squashed before scaling


def test_app_bars_keep_differences_when_every_similarity_is_negative(env):
    """Cosine reaches -1; with no positive top score every bar would read 100%."""
    html = env["client"].get("/").text
    assert "(v + 1) / 2" in html


_PROPOSAL = {
    "name": "Lean Coffee",
    "problem": "our meetings follow an agenda nobody asked for and the loudest voices win",
    "sources": "Jim Benson and Jeremy Lightsmith, 2009",
    "links": ["https://leancoffee.org/"],
    "contexts": ["education", "public-sector"],
}


def test_proposal_is_stored_with_the_duplicate_check_and_an_issue_link(env):
    res = env["client"].post("/proposals", json=_PROPOSAL)
    assert res.status_code == 200
    body = res.json()
    assert body["recorded"] is True
    assert len(body["similar"]) == 3
    assert body["similar_error"] is None
    assert body["issue_url"].startswith(
        "https://github.com/malkreide/methodos-ai/issues/new?template=method-proposal.yml"
    )

    stored = [
        json.loads(line) for line in Path(env["settings"].proposals_path).read_text().splitlines()
    ]
    assert len(stored) == 1
    assert stored[0]["proposal_id"] == body["proposal_id"]
    assert stored[0]["links"] == ["https://leancoffee.org/"]
    assert stored[0]["similar_method_ids"] == [m["id"] for m in body["similar"]]
    assert env["llm"].calls == [], "a proposal never reaches the LLM provider"


def test_proposal_without_any_source_is_rejected(env):
    res = env["client"].post("/proposals", json={**_PROPOSAL, "sources": " ", "links": []})
    assert res.status_code == 422
    assert "source" in json.dumps(res.json()["detail"])
    assert not env["settings"].proposals_path.exists()


def test_proposal_for_an_unknown_existing_method_is_rejected(env):
    res = env["client"].post("/proposals", json={**_PROPOSAL, "existing_method_id": "Typo"})
    assert res.status_code == 422
    assert "Alpha" in res.json()["detail"]


def test_proposal_survives_an_unusable_index(tmp_path, env):
    """The duplicate check is a courtesy; losing the proposal over it is not."""
    env["providers"].settings = env["settings"].model_copy(
        update={"chroma_path": tmp_path / "nope"}
    )
    body = env["client"].post("/proposals", json=_PROPOSAL).json()
    assert body["recorded"] is True
    assert body["similar"] == []
    assert "ingest" in body["similar_error"]
    assert env["settings"].proposals_path.exists()


def test_proposal_issue_link_can_be_switched_off(env):
    env["providers"].settings = env["settings"].model_copy(update={"issue_repo": ""})
    body = env["client"].post("/proposals", json=_PROPOSAL).json()
    assert body["recorded"] is True
    assert body["issue_url"] is None


def test_console_reads_the_contexts_off_the_openapi_schema(env):
    """The propose form has no copy of the list; it must exist where the page looks."""
    spec = env["client"].get("/openapi.json").json()
    assert "education" in spec["components"]["schemas"]["Context"]["enum"]


def _dictionaries(html: str) -> tuple[dict[str, str], dict[str, str]]:
    """The German and English entries of a page's I18N, key -> source line."""
    import re

    de, en = html.split("const I18N = {", 1)[1].split("\n};", 1)[0].split("\n  en: {", 1)
    entry = re.compile(r"^ {4}'?([\w-]+)'?: (.*)$", re.M)
    return dict(entry.findall(de)), dict(entry.findall(en))


@pytest.mark.parametrize(
    "path, sample",
    [
        ("/console", {"tab_propose", "p_checking", "explain_failed"}),
        ("/", {"tagline", "searching", "fit_q"}),
    ],
)
def test_page_has_every_string_in_both_languages(env, path, sample):
    """A key missing from one dictionary would show the raw key to that reader."""
    import re

    html = env["client"].get(path).text
    de, en = _dictionaries(html)
    assert set(de) == set(en)

    used = set(re.findall(r'data-i18n(?:-html|-placeholder)?="([\w-]+)"', html))
    used |= set(re.findall(r"\bt\('([\w-]+)'", html))
    assert sample <= used
    assert used <= set(de)


def _goals(html: str) -> list[str]:
    import re

    return re.findall(r"'(\w+)'", html.split("const GOALS = [", 1)[1].split("];", 1)[0])


def test_console_offers_every_goal_in_both_languages(env):
    """The goal buttons are built from GOALS with keys the test above cannot see."""
    html = env["client"].get("/console").text
    goals = _goals(html)
    assert len(goals) >= 5
    for d in _dictionaries(html):
        for g in goals:
            assert f"goal_{g}" in d and f"goal_{g}_q" in d, g


def test_app_offers_the_goals_the_console_was_measured_with(env):
    """scripts/verify_goals.py reads the console's sentences; a different wording
    on the user page would search with sentences nobody measured."""
    app, console = env["client"].get("/").text, env["client"].get("/console").text
    assert _goals(app) == _goals(console)
    for a, c in zip(_dictionaries(app), _dictionaries(console), strict=True):
        goal_lines = {k: v for k, v in c.items() if k.startswith("goal_")}
        assert goal_lines == {k: v for k, v in a.items() if k.startswith("goal_")}


def test_app_tells_people_what_is_stored_and_sent(env):
    de, en = _dictionaries(env["client"].get("/").text)
    assert "im Klartext" in de["privacy"] and "KI-Anbieter" in de["privacy"]
    assert "plain text" in en["privacy"] and "AI provider" in en["privacy"]


def test_german_texts_are_swiss(env):
    for path in ("/", "/console"):
        assert "ß" not in env["client"].get(path).text


def test_query_carries_the_clarify_field_the_console_reads(env):
    spec = env["client"].get("/openapi.json").json()
    assert "clarify" in spec["components"]["schemas"]["QueryResponse"]["properties"]
    for path in ("/", "/console"):
        assert "data.clarify" in env["client"].get(path).text


def test_query_logs_the_goal_and_the_search_it_refines(env):
    client = env["client"]
    first = client.post("/query", json={"problem": "alpha", "explain": False}).json()
    client.post(
        "/query",
        json={
            "problem": "alpha We want to find out what is causing it.",
            "explain": False,
            "goal": "cause",
            "refines": first["query_id"],
        },
    )
    lines = env["settings"].feedback_path.read_text(encoding="utf-8").splitlines()
    a, b = (json.loads(x) for x in lines)
    assert isinstance(a["clarify"], bool), "the API always knows whether it asked"
    assert (a["goal"], a["refines"]) == (None, None)
    assert (b["goal"], b["refines"]) == ("cause", first["query_id"])


@pytest.mark.parametrize("extra", [{"goal": "Ursache verstehen"}, {"refines": "not-a-query-id"}])
def test_query_rejects_a_malformed_goal_or_reference(env, extra):
    """Free text here would be a second unannounced place for personal data."""
    body = {"problem": "alpha", "explain": False, **extra}
    assert env["client"].post("/query", json=body).status_code == 422


# --- /proposals/extract -------------------------------------------------------

_DRAFT_JSON = json.dumps(
    {
        "name": "Lean Coffee",
        "problem": "Sitzungen folgen einer Traktandenliste, die niemand gewünscht hat.",
        "description": "Alle notieren Themen, stimmen ab und besprechen sie in Zeitfenstern.",
        "sources": "Jim Benson (2009)",
        "contexts": ["education"],
        "is_method": True,
        "note": None,
    }
)


def _extract(env, name, content, **form):
    data = {"language": "de", **{k: str(v).lower() for k, v in form.items()}}
    return env["client"].post("/proposals/extract", files={"file": (name, content)}, data=data)


def test_health_reports_what_can_be_uploaded(env):
    body = env["client"].get("/health").json()
    assert body["transcriber"] is None
    assert body["upload_max_mb"] == 50
    assert body["media_max_minutes"] == 20
    assert ".pdf" in body["upload_suffixes"]
    assert ".mp3" not in body["upload_suffixes"], "no transcriber, no audio"


def test_extract_reads_a_text_file_and_drafts_from_it(env):
    env["llm"].response = _DRAFT_JSON
    res = _extract(env, "notes.md", b"# Lean Coffee\n\nAlle schreiben Themen auf.")
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["kind"] == "text"
    assert body["text"] == "# Lean Coffee\n\nAlle schreiben Themen auf."
    assert body["draft"]["name"] == "Lean Coffee"
    assert body["draft"]["contexts"] == ["education"]
    assert body["draft_error"] is None
    system, user = env["llm"].calls[0]
    assert "German" in system and "Alle schreiben Themen auf." in user
    assert not env["settings"].proposals_path.exists(), "extracting stores nothing"


def test_extract_reads_pdf_and_word(env):
    pytest.importorskip("pypdf")
    pdf = _extract(env, "Handout.pdf", make_pdf(["Lean Coffee", "Vote, then talk."]), draft=False)
    docx = _extract(
        env, "Notizen.docx", make_docx(["Lean Coffee", "Abstimmen, dann reden."]), draft=False
    )
    assert pdf.json()["kind"] == "pdf" and "Vote, then talk." in pdf.json()["text"]
    assert docx.json()["text"] == "Lean Coffee\nAbstimmen, dann reden."


def test_extract_with_draft_off_never_calls_the_llm(env):
    body = _extract(env, "a.txt", b"Lean Coffee in a few lines.", draft=False).json()
    assert body["draft"] is None and body["draft_model"] is None
    assert env["llm"].calls == []


def test_a_failing_draft_leaves_the_text(env):
    """The default fake answers with prose, not JSON."""
    body = _extract(env, "a.txt", b"Lean Coffee in a few lines.").json()
    assert body["text"] == "Lean Coffee in a few lines."
    assert body["draft"] is None
    assert "JSON" in body["draft_error"]


def test_extract_refuses_unknown_types_with_415(env):
    res = _extract(env, "photo.jpg", b"\xff\xd8\xff")
    assert res.status_code == 415
    assert ".pdf" in res.json()["detail"]


def test_extract_says_when_there_is_no_text(env):
    res = _extract(env, "empty.txt", b"   ")
    assert res.status_code == 422


def test_audio_without_a_transcriber_is_503_and_names_the_extra(env):
    res = _extract(env, "talk.m4a", b"\x00\x00\x00 ftypM4A ")
    assert res.status_code == 503
    assert "transcribe" in res.json()["detail"]


def test_audio_is_transcribed_and_the_file_is_gone_afterwards(env):
    fake = FakeTranscriber(text="Erstens   Themen sammeln. Zweitens abstimmen.", duration=90.0)
    env["providers"].transcriber = fake
    body = _extract(env, "Workshop Frau Muster.mp4", b"\x00\x00\x00 ftypisom", draft=False).json()
    assert body["kind"] == "video"
    assert body["text"] == "Erstens Themen sammeln. Zweitens abstimmen."
    assert body["duration_seconds"] == 90.0
    assert body["language"] == "de"
    assert body["transcriber"] == "fake-transcriber"
    (path,) = fake.calls
    assert path.name == "upload.mp4", "the uploaded file name is not kept"
    assert not path.exists(), "the upload is deleted with the request"


def test_a_draft_from_a_recording_carries_the_transcript_warning(env):
    env["llm"].response = _DRAFT_JSON
    env["providers"].transcriber = FakeTranscriber(text="Lean Coffee: alle schreiben Themen auf.")
    body = _extract(env, "talk.m4a", b"\x00\x00\x00 ftypM4A ").json()
    assert "from_transcript" in body["draft"]["warnings"]

    text = _extract(env, "notes.txt", b"Lean Coffee: alle schreiben Themen auf.").json()
    assert "from_transcript" not in text["draft"]["warnings"]


def test_a_recording_over_the_limit_is_422(env):
    env["providers"].transcriber = FakeTranscriber(duration=21 * 60)
    res = _extract(env, "long.mp3", b"ID3")
    assert res.status_code == 422


def test_an_oversized_upload_is_refused_before_it_is_read(env):
    env["providers"].settings = env["settings"].model_copy(update={"upload_max_mb": 1})
    res = _extract(env, "big.txt", b"x" * (1024 * 1024 + 128 * 1024))
    assert res.status_code == 413


def test_an_upload_without_content_length_is_refused(env):
    def body():
        yield b"--x\r\n"

    res = env["client"].post(
        "/proposals/extract",
        content=body(),
        headers={"content-type": "multipart/form-data; boundary=x"},
    )
    assert res.status_code == 411


def test_a_proposal_remembers_it_started_from_a_file(env):
    res = env["client"].post("/proposals", json={**_PROPOSAL, "extracted_from": "pdf"})
    assert res.status_code == 200
    stored = json.loads(env["settings"].proposals_path.read_text().splitlines()[0])
    assert stored["extracted_from"] == "pdf"
