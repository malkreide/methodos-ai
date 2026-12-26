"""Translated method texts, laid over the English catalog entry.

`methods/translations/<lang>/<Id>.json` holds what the Methodos page shows of a
method, and nothing else. The English pair in `methods/` stays the source: it
alone is indexed, ranked and handed to the LLM, so a translation can never move
a search result. The full Markdown document is not translated.

Two ways a translation can fall behind its source, treated differently:

  * its *shape* differs (a step was added in English) -> `translation_problems`.
    `scripts/validate_methods.py` fails, and at run time the English text is
    served instead, because checked-off steps are remembered by position.
  * the English *wording* changed -> `source_hash` no longer matches, which
    `scripts/audit_catalog.py` reports as `stale-translation`. It is still
    served: an older translation helps a reader more than none.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from methodos.guide import GuideStep, MethodGuide
from methodos.models import Method, NonEmptyStr


class TranslatedStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: NonEmptyStr
    time_box: NonEmptyStr | None = None


class Translation(BaseModel):
    """One method in one language. Lists run parallel to the English ones."""

    model_config = ConfigDict(extra="forbid")

    id: str
    source_hash: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{16}$")]
    """`source_hash()` of the English text this was translated from."""
    name: NonEmptyStr
    """Keep the English name in parentheses where the two differ: the LLM
    explanation and the literature use it."""
    use_case: NonEmptyStr
    strengths: list[NonEmptyStr]
    weaknesses: list[NonEmptyStr]
    outline_duration: NonEmptyStr | None = None
    steps: list[TranslatedStep]
    not_a_fit_when: list[NonEmptyStr]
    pitfalls: list[NonEmptyStr]
    see_also: dict[str, NonEmptyStr] = Field(default_factory=dict)
    """Method id -> note. Links that leave the catalog stay as they are."""


def translation_path(methods_dir: Path, lang: str, method_id: str) -> Path:
    return methods_dir / "translations" / lang / f"{method_id}.json"


def source_hash(method: Method, guide: MethodGuide) -> str:
    """Fingerprint of the English text a translation covers."""
    text = {
        "name": method.name,
        "use_case": method.use_case,
        "strengths": method.strengths,
        "weaknesses": method.weaknesses,
        "guide": guide.model_dump(),
    }
    raw = json.dumps(text, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _numbers(text: str | None) -> list[str]:
    return re.findall(r"\d+", text or "")


def translation_problems(tr: Translation, method: Method, guide: MethodGuide) -> list[str]:
    """Where the translation no longer lines up with its source. Empty is good."""
    out: list[str] = []
    if tr.id != method.id:
        out.append(f"id is {tr.id!r}, expected {method.id!r}")
    for field, source in (
        ("strengths", method.strengths),
        ("weaknesses", method.weaknesses),
        ("steps", guide.steps),
        ("not_a_fit_when", guide.not_a_fit_when),
        ("pitfalls", guide.pitfalls),
    ):
        n = len(getattr(tr, field))
        if n != len(source):
            out.append(f"{field}: {n} entries, the English text has {len(source)}")
    for i, (ours, theirs) in enumerate(zip(tr.steps, guide.steps, strict=False), 1):
        if _numbers(ours.time_box) != _numbers(theirs.time_box):
            out.append(f"step {i}: time box {ours.time_box!r} vs. {theirs.time_box!r}")
    if _numbers(tr.outline_duration) != _numbers(guide.outline_duration):
        out.append(f"outline_duration {tr.outline_duration!r} vs. {guide.outline_duration!r}")
    # A bare link needs no note; a note needs its link.
    linked = {link.method_id for link in guide.see_also if link.method_id}
    noted = {link.method_id for link in guide.see_also if link.method_id and link.note}
    if not noted <= set(tr.see_also) <= linked:
        out.append(f"see_also covers {sorted(tr.see_also)}, the English text {sorted(linked)}")
    return out


def load_translation(
    methods_dir: Path, lang: str, method: Method, guide: MethodGuide
) -> Translation | None:
    """The translation, or None when there is none that can be shown safely."""
    path = translation_path(methods_dir, lang, method.id)
    if not path.is_file():
        return None
    try:
        tr = Translation.model_validate_json(path.read_text(encoding="utf-8"))
    except ValidationError:
        return None
    return None if translation_problems(tr, method, guide) else tr


def translated_guide(tr: Translation, guide: MethodGuide) -> MethodGuide:
    """`guide` in the translation's words. Link labels keep the English names."""
    return MethodGuide(
        outline_duration=tr.outline_duration,
        steps=[GuideStep(text=s.text, time_box=s.time_box) for s in tr.steps],
        not_a_fit_when=list(tr.not_a_fit_when),
        pitfalls=list(tr.pitfalls),
        see_also=[
            link.model_copy(update={"note": tr.see_also.get(link.method_id)})
            if link.method_id
            else link
            for link in guide.see_also
        ],
    )
