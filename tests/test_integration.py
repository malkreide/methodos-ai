"""Integration tests for the query path — real providers, no fakes.

The unit suite pins ranking behaviour with `FakeEmbedding`, whose vectors are
sha256 bytes. That proves the plumbing (ingest → Chroma → retrieve → explain)
but says nothing about whether the shipped catalog is actually *retrievable*:
a method whose `use_case` is badly written would still rank fine under a hash.
These tests use the real embedding model against the real `methods/` directory,
so they fail if a method's text stops matching the problems it should match.

Deselected from the default suite via `-m "not integration"` in pyproject's
addopts. Run them explicitly:

    pytest -m integration

Requires the `local` extra (`pip install -e ".[dev,local]"`). The first run
downloads ~930MB of model weights (multilingual embedding + cross-encoder) into
the HuggingFace cache; after that it is offline. The LLM test needs a reachable backend on top of that and is opted
into separately with METHODOS_INTEGRATION_LLM=1.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from methodos.config import Settings
from methodos.mcp_tools import WEAK_MATCH_SIMILARITY
from methodos.providers import make_llm
from methodos.search import search

pytestmark = pytest.mark.integration


def _openai_models() -> list[str]:
    """Model names to probe, read from the table under test.

    Imported inside the function, not at module scope: `pytest --collect-only
    -m integration` runs in CI with only the `dev` extra, and the provider
    module must stay importable there (it lazy-imports `openai` itself).
    """
    from methodos.providers.embedding_openai import _KNOWN_DIMS

    return sorted(_KNOWN_DIMS)


REPO_ROOT = Path(__file__).parent.parent
REPO_METHODS = REPO_ROOT / "methods"


@pytest.fixture(scope="module")
def real_embedding():
    """The default local model. Skips if the `local` extra isn't installed."""
    pytest.importorskip(
        "sentence_transformers",
        reason="needs the `local` extra: pip install -e '.[dev,local]'",
    )
    from methodos.providers.embedding_local import LocalEmbedding

    return LocalEmbedding(model_name=Settings().embedding_model)


@pytest.fixture(scope="module")
def real_index(tmp_path_factory, real_embedding) -> Path:
    """Ingest the real catalog once — model load plus ingest is slow."""
    from methodos.ingest import ingest

    chroma_path = tmp_path_factory.mktemp("chroma_integration")
    summary = ingest(
        methods_dir=REPO_METHODS,
        chroma_path=chroma_path,
        embedding=real_embedding,
    )
    assert summary.count >= 3, "expected the shipped catalog to ingest"
    assert summary.dimensions == 384, f"the default model is 384d, got {summary.dimensions}"
    return chroma_path


# One probe per method, phrased as a user would state the problem — never by
# naming the method or echoing its vocabulary, which would test the query
# rather than the catalog.
#
# What each probe must achieve changed with the move to multilingual models
# (paraphrase-multilingual-MiniLM-L12-v2 + mMARCO cross-encoder). Measured
# against the 23-method catalog:
#
#                         English probes   German probes
#   old embedding only        23/23            7/23      (all-MiniLM-L6-v2)
#   new embedding only        20/23           19/23
#   new embedding + rerank    23/23           23/23
#
# The multilingual embedding is the weaker *ranker* and a far better
# *retriever*: it puts the right method at position <= 4 for every probe in
# both languages, and the cross-encoder does the ordering. So the embedding is
# now held to "on the shortlist the reranker sees", the pipeline to "first".
# The old per-probe cosine margins (0.10 over the runner-up) do not survive
# that change and were dropped rather than lowered until they passed.
#
# Rejected phrasings below were measured against the old English-only model
# and are kept so they don't get re-added without re-measuring:
#   "internal strengths and weaknesses vs external opportunities and threats"
#       -> SWOT by 0.041 over Porter's. The four-quadrant vocabulary is shared.
#   "the same defect keeps coming back after every fix"
#       -> Five_Whys by 0.110 over Ishikawa. Both are root-cause methods; the
#          probe has to name the symptom-vs-cause framing to separate them.
#   "which external forces beyond our competitors should we monitor"
#       -> PESTEL by 0.057 over Porter's. Naming the actual forces separates them.
#   "we keep spending engineering effort on infrastructure that is now a
#    standard utility" -> Wardley only reached #2. Its problem-shaped phrasings
#    lose to Porter's and PESTEL on shared market vocabulary; the build-buy-
#    outsource question is what separates it.
#   "this decision bounces between teams, nobody has authority to approve it"
#       -> was a second DACI probe, fell to 0.022 over Cynefin once Cynefin's
#          use_case was made problem-shaped ("teams that cannot agree how to
#          tackle a problem"). Dropped rather than reworded: phrasings that did
#          clear the bar all leaned on DACI's own role names. One probe per
#          method is the design; DACI's approver probe already covers it.
PROBES = [
    (
        "should we enter this industry? how defensible is the position "
        "against competitors and new entrants",
        "Porters_Five_Forces",
    ),
    (
        "strategic planning kickoff: assess our own position and the "
        "external landscape in four quadrants",
        "SWOT",
    ),
    (
        "scan the wider environment: legislation, demographics, climate "
        "exposure and macroeconomic conditions",
        "PESTEL_Analysis",
    ),
    (
        "map out how this new venture creates and captures value on one page",
        "Business_Model_Canvas",
    ),
    (
        "should we build this component ourselves, buy it off the shelf, or outsource it",
        "Wardley_Mapping",
    ),
    (
        "we cannot forecast a single number for this decade, which choices "
        "hold up across several plausible futures",
        "Scenario_Planning",
    ),
    (
        "who is the approver for this cross-functional decision",
        "DACI_Matrix",
    ),
    (
        "one group wants a detailed plan up front and another wants to start "
        "experimenting, we disagree on what kind of problem this is",
        "Cynefin_Framework",
    ),
    (
        "express the costs and the benefits in money, discount them, and "
        "compare the net present value of each option",
        "Cost_Benefit_Analysis",
    ),
    (
        "the discussion has split into advocates and critics and the same "
        "person is always the sceptic",
        "Six_Thinking_Hats",
    ),
    (
        "we keep fixing the symptom of this recurring failure instead of what actually causes it",
        "Five_Whys",
    ),
    (
        "many possible causes across people process equipment and materials, we need to map them",
        "Ishikawa_Diagram",
    ),
    (
        "before we commit to this launch, imagine it failed and surface "
        "the risks nobody is voicing",
        "Pre_Mortem",
    ),
    (
        "tickets take six weeks end to end but the actual work is only a few hours",
        "Value_Stream_Mapping",
    ),
    (
        "interview customers about what they were struggling with when they "
        "switched and what they stopped using",
        "Jobs_To_Be_Done",
    ),
    (
        "what is resisting this change, and how do we weaken the restraints "
        "instead of pushing harder",
        "Force_Field_Analysis",
    ),
    # Prioritization is the most crowded corner of the catalog: RICE, MoSCoW,
    # Eisenhower and Value Stream Mapping all speak about too much work and not
    # enough capacity. RICE's distinguishing feature is quantified scoring, and
    # a probe only surfaces that by naming reach/impact/effort — which would be
    # testing the query. The embedding alone ranks it second (EN) or fourth
    # (DE); the reranker is what puts it first.
    (
        "we have more backlog items than capacity and need a defensible ranked order",
        "RICE_Scoring",
    ),
    (
        "fixed release date, we must agree now which requirements get dropped",
        "MoSCoW_Method",
    ),
    (
        "which features are table stakes that earn no credit and which would "
        "actually delight customers",
        "Kano_Model",
    ),
    (
        "my week is eaten by interruptions and the important work never gets started",
        "Eisenhower_Matrix",
    ),
    (
        "end of sprint team retrospective, what should we start and stop doing",
        "Start_Stop_Continue",
    ),
    # Two retrospective formats sit close together by construction; this probe
    # leans on the "one picture" framing to separate them. The embedding alone
    # ranks it fourth in English. Expect it to need re-measuring if more
    # retrospective formats are added.
    (
        "the team has gone quiet in our usual list-based retrospectives, we "
        "need goal drag and upcoming risks in one picture",
        "Sailboat_Retrospective",
    ),
    (
        "debrief the launch we just finished: what did we expect versus what happened",
        "After_Action_Review",
    ),
    (
        "whenever we discuss something as a group the same two or three people talk "
        "and everyone else just nods along, how do I get input from all of them",
        "One_Two_Four_All",
    ),
    (
        "before we announce the reform, who could stop it or carry it, and which "
        "groups do we bring in early versus just keep updated",
        "Stakeholder_Map",
    ),
    (
        "every company-wide initiative we launch fizzles out within a year and staff "
        "drift back to the old ways",
        "Kotter_Eight_Steps",
    ),
    (
        "every time we vote the losing side reopens it at the next meeting, and "
        "waiting for unanimity just drags things out",
        "Consent_Decision_Making",
    ),
    (
        "the foundation wants to know how all the things our project does are supposed "
        "to bring about the effect we are aiming for, and nobody here can explain it",
        "Theory_of_Change",
    ),
    (
        "everyone here is flat out, yet at year end nobody can say what all that work "
        "actually changed, and our plans are just long lists of tasks",
        "OKR",
    ),
    (
        "in our weekly team meeting the boss always decides what we talk about, the "
        "things we really want to discuss never come up, and one point eats the whole hour",
        "Lean_Coffee",
    ),
    (
        "we keep rolling out new ideas to every department at once and never find out "
        "whether they actually helped, how can we try them out on a small scale first",
        "PDCA_Cycle",
    ),
    (
        "how do I get a reliable estimate from a group of specialists in different "
        "organisations when the famous names dominate every meeting",
        "Delphi_Method",
    ),
    (
        "we are hosting an evening for about 150 residents and do not want another night "
        "of speeches, people should discuss a few big questions in depth with each other "
        "and mix with people they do not know",
        "World_Cafe",
    ),
    (
        "management already decided we need a new app, but nobody has asked the users "
        "what problem they actually have",
        "Double_Diamond",
    ),
    (
        "we have to pick one of four suppliers and every meeting ends with people "
        "defending their favourite on instinct, we want to agree what matters most "
        "before comparing the offers",
        "Weighted_Decision_Matrix",
    ),
    (
        "every improvement plan at our school starts from what we're failing at and the "
        "teachers have lost all motivation; I want to build on what we already do well",
        "Appreciative_Inquiry",
    ),
    (
        "every office says its own part of the permit process works fine, yet "
        "applicants keep getting lost between them and giving up; nobody has "
        "ever gone through it the way they do",
        "Customer_Journey_Map",
    ),
    (
        "every measure we take against this problem seems to make it worse a few "
        "months later, and nobody can explain why",
        "Causal_Loop_Diagram",
    ),
    (
        "we have dozens of things that might go wrong on this programme, no idea "
        "which ones deserve money and attention, and nobody knows who handles which",
        "Risk_Matrix",
    ),
    (
        "we have to talk about the disputed reform in front of three hundred parents; "
        "a podium panel only gives monologues and an open microphone ends in chaos, "
        "I want a few people to really argue it out while anyone in the hall can still "
        "join in",
        "Fishbowl",
    ),
    (
        "my staff bring me every problem and I just tell them what to do; I'd like our "
        "one-on-one talks to help them work it out themselves and leave knowing what "
        "they will do next",
        "GROW_Model",
    ),
    (
        "every department says its request is top priority, but nobody can tell us "
        "what we actually lose if one of them waits three more months",
        "Cost_of_Delay_WSJF",
    ),
    (
        "the reorganisation is decided and announced, but my people are mourning what "
        "they've lost, nobody knows where they stand any more, and upper management "
        "only talks about how bright the future will be",
        "Bridges_Transition_Model",
    ),
    (
        "management steers us purely by the budget figures; whether our service is any "
        "good, how our processes run and whether staff are developing is invisible in "
        "every report",
        "Balanced_Scorecard",
    ),
    (
        "a room in our building frees up next year and we want a long list of possible "
        "uses for it; when we throw ideas around out loud we run dry after five and each "
        "one gets picked apart straight away",
        "Brainwriting_635",
    ),
    (
        "lots of tasks before opening day can only begin once others are finished; which "
        "of these hold-ups actually move our opening day, and which have room to slip?",
        "Critical_Path_Method",
    ),
    (
        "our operating costs have gone up by a fifth and the board wants to know why; where "
        "do we even start, how do we split that into pieces we can each check without "
        "missing anything",
        "Issue_Tree",
    ),
    (
        "my team waits for my permission on everything, yet when they do act on their own "
        "I end up reversing it; how do we pin down what they may settle alone",
        "Delegation_Poker",
    ),
    (
        "how do I tell a coworker that something he did yesterday really annoyed the team "
        "without it sounding like I'm attacking him as a person",
        "SBI_Feedback",
    ),
    (
        "three offices share the work of getting new pupils started each year; some letters "
        "go out twice, some accounts never get set up, and when we ask why, each office "
        "thought one of the others was doing it",
        "RACI_Matrix",
    ),
    (
        "our committee has to agree today which three proposals get funded, and the final "
        "list always ends up being whatever the chair and the two most talkative members "
        "wanted; I want everyone to bring their own suggestions and everyone's preferences "
        "to count the same",
        "Nominal_Group_Technique",
    ),
    (
        "our customer service team gets hundreds of complaints a month about all sorts of "
        "things and tries to chase down every one separately; I suspect most of them are "
        "really about just a couple of issues, but nobody has ever counted",
        "Pareto_Analysis",
    ),
    (
        "we have to grow next year and the leadership is split: some want to sell more of "
        "what we already offer to the people we already serve, others want to reach "
        "completely different groups or launch something brand new, and nobody has "
        "compared how risky each path is",
        "Ansoff_Matrix",
    ),
    (
        "one of my pupils has completely shut down and things with his parents keep getting "
        "worse; our school has no supervisor or coach, and when I mention it in the staff "
        "room everyone just throws in their own stories and quick tips. I'd like a few "
        "colleagues to properly help me think it through in under an hour",
        "Collegial_Case_Consultation",
    ),
    (
        "we've shared an office for years but hardly know each other; people misread one "
        "another's intentions, nobody really knows how they come across to the others, and "
        "the trust between us never gets past small talk",
        "Johari_Window",
    ),
    (
        "we have to decide this year whether to refurbish the building, but a vote that "
        "might close it could come later and we keep arguing as if that vote were ours to make",
        "Decision_Tree",
    ),
    (
        "we're planning a new after-school care offer and every meeting ends up comparing "
        "the same two models; there are several things to settle, like opening hours, "
        "staffing and location, and I'm sure there are workable mixes nobody has thought "
        "through",
        "Morphological_Box",
    ),
    (
        "are we really more expensive than similar companies at handling customer orders? "
        "every figure we find is calculated in a different way, and I'd like to see how the "
        "efficient ones actually do it",
        "Benchmarking",
    ),
    (
        "we've been arguing for months about whether to launch a big new online service, the "
        "budget decision is next month and all we have are opinions; I want the key people "
        "locked in a room for a week and to see real people react to something concrete "
        "before we pay for it",
        "Design_Sprint",
    ),
    (
        "the new curriculum guidelines run to three hundred pages and our teachers get one "
        "afternoon to learn what is in them; last time a colleague summarised them on slides "
        "and the room switched off. Could each of us work properly through one section and "
        "still come away knowing all of it?",
        "Jigsaw_Method",
    ),
    (
        "management has just decided every employee gets an AI assistant for their emails, "
        "and nobody has thought past the obvious; what will that set off further down the "
        "line, and who will feel it indirectly",
        "Futures_Wheel",
    ),
    (
        "the parents' council and our school have dug in on opposite demands about the "
        "timetable; whenever one of us gives a little it feels like losing, and we get on "
        "worse after every meeting",
        "Principled_Negotiation",
    ),
    (
        "our new project group pulls in people from four departments and after three weeks "
        "we're already getting on each other's nerves; nobody ever said what we are actually "
        "here for, how we settle things when we disagree or how quickly people should reply, "
        "and I'd like us to sort that out together before it gets worse",
        "Team_Charter",
    ),
    (
        "our open day for prospective families has run the same way for ten years; nothing is "
        "really wrong with it, but it feels worn out, and rather than dream up a whole new event "
        "I'd like a systematic way to come up with changes to the programme we already have",
        "SCAMPER",
    ),
    (
        "I run a department of two hundred people and only ever see their work through monthly "
        "figures and meeting slides; I suspect the rules we set upstairs make little sense down "
        "at the counters, but honestly I no longer know what their working day looks like",
        "Gemba_Walk",
    ),
    (
        "a big upheaval affects all three hundred of us and everyone sees it differently; "
        "no planning committee could guess what people need to talk about, so we want to "
        "bring everybody together for a day or two and let them raise and work on the "
        "issues themselves",
        "Open_Space_Technology",
    ),
    (
        "In January our salaries will be paid through a new provider. Before the first payday "
        "I'd like to check each step of the process for where something could go wrong, how "
        "badly staff would be hit, and what we need to safeguard first",
        "FMEA",
    ),
    (
        "our integration project for refugee families keeps reporting how many people came to "
        "the courses, but I have a feeling the real effects, good and bad, are things we never "
        "planned to count; I'd like to hear from the families themselves what is different for "
        "them now and then talk as a team about which of those changes we really care about",
        "Most_Significant_Change",
    ),
    (
        "the menus on our intranet follow our department structure and nobody can find a form; "
        "before we reorganise it I want to learn which items employees expect to sit together "
        "and what they would call those sections",
        "Card_Sorting",
    ),
    (
        "a boy in my class was picked on for months by a few classmates; they've been "
        "punished, but he still dreads coming in and the class has split into camps. I want "
        "the ones who did it to hear from him what it did to him and to agree together how "
        "they will make it up to him",
        "Restorative_Circle",
    ),
    (
        "over the years we have piled up so many programmes, offers and initiatives that "
        "everyone is worn out; some only carry on out of habit while promising new ideas "
        "never get off the ground, and I want the whole staff to look at all of it together "
        "and agree what to stop",
        "Ecocycle_Planning",
    ),
    (
        "about a month ago the parcel scanners at two of our six depots started dropping "
        "scans; the other depots are fine, and every fix so far was somebody's hunch",
        "Kepner_Tregoe_Problem_Analysis",
    ),
    (
        "whenever the council asks for public input on the new housing development, the "
        "same pressure groups and a few loud neighbours dominate; we want to know what an "
        "ordinary mix of local people would advise once they have properly studied the "
        "arguments on all sides",
        "Citizens_Assembly",
    ),
    (
        "the board is about to approve the director's pet project and everyone just nods "
        "along; before we sign I want a few people who had nothing to do with it to pick it "
        "apart and make the best case against it",
        "Red_Team_Review",
    ),
    (
        "head office announces its three priorities every January, but out in the branches "
        "everyone carries on exactly as before; nobody ever sat down with us to work out what "
        "our part would be or whether we have the staff for it",
        "Hoshin_Kanri",
    ),
    (
        "new staff on my team feel abandoned, while the experienced ones feel I control them "
        "too much; I lead all of them in exactly the same way",
        "Situational_Leadership",
    ),
    (
        "every teacher here prepares lessons on their own and we never get to see what the "
        "children in a colleague's class actually do with a new topic, so whatever works in "
        "one room never reaches the next",
        "Lesson_Study",
    ),
    (
        "our half-day workshops are all talk: arguments get repeated, nothing is captured, "
        "and two weeks later everyone remembers a different outcome and no one has picked up "
        "any of the tasks",
        "Metaplan",
    ),
    (
        "if a pupil ever went missing on one of our outings, I honestly couldn't say which "
        "of our precautions would actually prevent it, what would kick in once it had "
        "happened, or who is supposed to make sure each of those things still works",
        "Bowtie_Analysis",
    ),
    (
        "we want to launch a paid tutoring service and everyone we talk to thinks it's a "
        "great idea, but nobody has signed up yet; before we hire tutors and build the "
        "website, how can we see whether people will really book it",
        "Build_Measure_Learn",
    ),
    (
        "every time I sit down to write, a message or a colleague pulls me away, and after "
        "a whole day I have two paragraphs",
        "Timeboxing",
    ),
    (
        "most of the students who qualify for the free study grant never apply, even "
        "though the form takes ten minutes and we have advertised it everywhere; more "
        "posters won't help",
        "Choice_Architecture",
    ),
    (
        "we rolled out new scheduling software and ran workshops for everyone, yet months "
        "later most staff still keep their own spreadsheets, and I can't tell whether they "
        "see no point in it, don't want it, or just don't manage it in their daily work",
        "ADKAR_Model",
    ),
    (
        "my presentation to the board went badly yesterday and I keep going back over it by "
        "myself, feeling awful, without learning anything from it",
        "Gibbs_Reflective_Cycle",
    ),
    (
        "our council signed up to net zero by 2045, but each year's plan just tweaks what "
        "we did last year, and that will never add up to the target",
        "Backcasting",
    ),
    (
        "in my yearly review my boss and I agreed I would improve communication with "
        "clients, and now we disagree about whether I did, because it was never written "
        "down what that would actually mean",
        "SMART_Goals",
    ),
    (
        "we lose good people every year and all we ever hear when they go is 'personal "
        "reasons'; I want to find out what really drives them away and what makes the "
        "others hold on",
        "Exit_and_Stay_Interviews",
    ),
    (
        "every few months someone spends a Saturday clearing out the storeroom we all use, "
        "and three weeks later it looks the same again: nobody can find the extension "
        "cables and we've just bought a fourth laminator",
        "Five_S",
    ),
    (
        "people on my team get stuck for days without telling anyone, and we only hear "
        "about it in the long weekly meeting once the deadline is already gone",
        "Daily_Standup",
    ),
    (
        "a colleague who joined last month asked why we use this booking system rather than "
        "the cheaper one, and nobody could tell her; the people who chose it have gone and we "
        "are about to have the whole debate all over again",
        "Decision_Log",
    ),
    (
        "I'm supposed to write up a proposal for our new after-school club, and my thoughts "
        "on it are all over the place; I can't tell where to begin or what goes with what",
        "Mind_Mapping",
    ),
    (
        "the papers I send up to the executive team are thorough, but they always come back "
        "with 'so what do you actually want from us?' because the decision I need ends up "
        "buried somewhere on page three",
        "Pyramid_Principle",
    ),
    (
        "our team has taken on far too much at the same time; everything is half "
        "finished, almost nothing gets done, and nobody can tell where each piece of "
        "work is held up",
        "Kanban_Board",
    ),
    (
        "our working group is meant to speed up how invoices get paid, but after two "
        "meetings we still disagree on where the whole thing begins, where it finishes "
        "and who actually depends on what comes out at the end",
        "SIPOC_Diagram",
    ),
    (
        "our director explained the reorganisation one way at the staff meeting, the press "
        "release put it another way and the counter staff tell residents a third story; "
        "people are confused and some think we're hiding something",
        "Message_House",
    ),
    (
        "our project lasted almost two years with people joining and leaving along the way; "
        "now it's over and we want to look back, but everyone remembers a different part "
        "and we can't even agree on the order things happened in",
        "Timeline_Retrospective",
    ),
    (
        "I'd like to switch into our analytics department one day, but I don't know a single "
        "person over there, and every time I mean to start reaching out I put it off again",
        "Working_Out_Loud",
    ),
    (
        "in every product meeting someone says users want this, but each of us is "
        "picturing a different person, and nobody checks it against the interviews we did",
        "Personas",
    ),
    (
        "there are ten priorities on our whiteboard and whenever we try to put them in order "
        "the argument goes round in circles",
        "Pairwise_Comparison",
    ),
    (
        "Every brainstorm about how our team could improve ends with the same clichés, "
        "and I think we are sabotaging ourselves without admitting it",
        "Reverse_Brainstorming",
    ),
    (
        "every year we get stacks of test scores and assessment reports, yet the teachers "
        "never sit down together to work out what the kids aren't learning and what we "
        "should teach differently",
        "Data_Wise_Improvement_Process",
    ),
    (
        "the explanation of why we changed our opening hours is just a list of figures, and "
        "staff can't pass it on to customers in their own words",
        "Story_Spine",
    ),
    (
        "how can a few colleagues give me genuinely useful feedback on something I'm still "
        "working on, without the meeting turning into me defending my choices?",
        "Tuning_Protocol",
    ),
    (
        "our strategy paper lists a dozen strengths, but I suspect most of them any rival "
        "could get just as easily; which of them actually give us an edge that lasts?",
        "VRIO_Analysis",
    ),
    (
        "every stakeholder wants their favourite feature in the next release, and I have "
        "no way to show which of these requests would actually move the number we were "
        "asked to improve",
        "Impact_Mapping",
    ),
    (
        "in our meetings we argue for an hour about whether the other department is "
        "sabotaging us, and when I ask what actually happened, everyone is going on one "
        "or two incidents",
        "Ladder_of_Inference",
    ),
    (
        "my two senior nurses have been feuding for months and the ward is now split behind "
        "them; one has asked for a transfer and the other talks of a formal complaint. Is "
        "this still something a mediator can fix, or do I need to make a ruling?",
        "Glasl_Conflict_Escalation",
    ),
    (
        "our team only came together this year; at the start people were cautious and "
        "looked to me for every instruction, now meetings turn into arguments about who is "
        "in charge of what and whether my calls are right. Is this a normal part of a new "
        "team settling in, and what should I as lead do differently at this point?",
        "Tuckman_Team_Development",
    ),
    (
        "we've got about thirty possible fixes for our help desk and not much time; I'd like "
        "to see quickly which ones are cheap and would still make a real difference, and "
        "which would cost a lot for almost nothing",
        "Impact_Effort_Matrix",
    ),
    (
        "our team is starting a kind of project we have never done, but a team in another "
        "branch did the same thing last year; before we commit to a plan I'd like to hear "
        "from them what to watch out for",
        "Peer_Assist",
    ),
    (
        "since the parking permit application moved online, half of what comes in is "
        "filled out wrong and our phone line is swamped; before we change anything I want "
        "to see with my own eyes where ordinary residents go wrong when they try it",
        "Usability_Testing",
    ),
    (
        "in meetings people seem to agree and nobody says anything against it, but afterwards "
        "it turns out several of them were never really behind it and things stall. How can I "
        "see right there how much backing it actually has?",
        "Fist_to_Five",
    ),
    (
        "we talked to a handful of people who look after a sick relative at home, but everyone on "
        "the team remembers different bits; before we come up with ideas I want us to understand "
        "together what goes on in their heads and how they really feel day to day",
        "Empathy_Map",
    ),
    (
        "We have an exciting vision for a new service, but it stays vague, and whenever we talk "
        "it through someone pokes holes in it before it is even fleshed out. How do we get from "
        "the wild idea to something concrete we could actually carry out?",
        "Walt_Disney_Method",
    ),
    (
        "at our monthly get-together each of us is wrestling with a problem of our own, but "
        "there is only ever time to talk about one; how can every person get useful ideas from "
        "a couple of colleagues within half an hour?",
        "Troika_Consulting",
    ),
    (
        "every year we tell our sponsors how many workshops we held and how many people "
        "turned up, but we have never pinned down what should be different for those people "
        "afterwards or what numbers would show it",
        "Logic_Model",
    ),
    (
        "Our counters and hotline say they are friendly and quick, but I suspect what a normal "
        "caller actually gets is quite different. How can we find out without the staff "
        "knowing it is a test?",
        "Mystery_Shopping",
    ),
    (
        "I want to understand what really keeps each of my team members going at work, and "
        "whether the upcoming switch to the new team structure makes that better or worse "
        "for them.",
        "Moving_Motivators",
    ),
    (
        "We have just been given a big project and nobody can say what all has to be "
        "produced; how do we split it into chunks small enough that each one can be priced "
        "and handed to someone?",
        "Work_Breakdown_Structure",
    ),
    (
        "My manager told me I come across as impatient with people. I don't want another talk "
        "about what I did wrong last month; I just want a few colleagues to give me concrete "
        "ideas on how to handle it better from now on.",
        "Feedforward",
    ),
    (
        "Our project has around forty tasks spread over the next eight months and nobody has "
        "one overview of what happens in which week and who is doing it. The steering group "
        "keeps asking whether we are behind.",
        "Gantt_Chart",
    ),
    (
        "Every provider in our market offers the same features at roughly the same price, and "
        "customers can't tell us apart from the rest. How do we find a way to stand out instead "
        "of just competing harder on the same things?",
        "Strategy_Canvas",
    ),
    (
        "We announced a new direction last year, but our org chart, our bonus rules and the way "
        "managers actually behave still pull the other way. How do we see where things don't "
        "match?",
        "McKinsey_7S",
    ),
    (
        "Our customers want far more from the next release than we can afford to build, and "
        "when I ask each of them they say everything is essential. How do I get them to give "
        "things up and show me what they would actually spend on together?",
        "Buy_a_Feature",
    ),
    (
        "Everyone works overtime and each department has made its own part faster, yet total "
        "output hasn't gone up at all because work piles up in front of one single spot.",
        "Theory_of_Constraints",
    ),
    (
        "Half our staff think the friendlier payment reminder gets more people to pay on time, "
        "the other half swear by the strict one; we'd rather find out than keep debating.",
        "A_B_Testing",
    ),
    (
        "When Marta is on holiday nobody else can run the monthly payroll, and two other jobs "
        "only work because one colleague knows them. I want an overview of who can do what so "
        "we can plan who should pick up which job.",
        "Skills_Matrix",
    ),
    (
        "Every small decision here has to go up to the director and waits weeks for an "
        "answer. We want staff to be allowed to decide things themselves, without people "
        "going off on their own and ignoring the colleagues it lands on.",
        "Advice_Process",
    ),
    (
        "Our whole sector senses the current way of working will not survive another decade, "
        "a few pilot projects show what might come next, and we need to talk about what to "
        "hold on to, what to phase out and how to get from one to the other.",
        "Three_Horizons",
    ),
    (
        "Before we commit to a plan for the new library building, I want to sit down separately "
        "with the head librarian, the facilities people, the funders and the neighbours to hear "
        "what each of them expects and worries about.",
        "Stakeholder_Interviews",
    ),
    (
        "We want a single quick number every quarter that tells us whether the people using "
        "our service would tell their friends about it, and why they would or would not.",
        "Net_Promoter_Score",
    ),
    (
        "A customer complaint passes from reception to accounting to the workshop and back "
        "again, and each of us only knows our own piece, so nobody can see the whole route "
        "it takes.",
        "Swimlane_Diagram",
    ),
    (
        "The woman who has run our payroll for twenty years retires in two months, and her "
        "successor has only her written notes; he needs to see how she actually gets through "
        "a month-end, not just read about it.",
        "Job_Shadowing",
    ),
    (
        "Our directors have little feel for how the apprentices and younger staff actually use "
        "apps and online platforms, and the young ones feel nobody at the top hears them. We are "
        "thinking of letting each director be taught one-to-one by a young employee, meeting "
        "regularly for a few months.",
        "Reverse_Mentoring",
    ),
    (
        "Staff keep making the same small slips when they fill in our forms and we keep "
        "telling them to be more careful, but it doesn't help. How do we set things up so "
        "the mistake simply can't happen?",
        "Poka_Yoke",
    ),
    (
        "Half the people in our steering meetings haven't looked at the documents beforehand, "
        "and the person presenting clicks through bullet points that hide whether the idea "
        "has actually been thought through.",
        "Narrative_Memo",
    ),
    (
        "The council wants to know roughly how many residents would actually use a new "
        "bike-sharing scheme, and we have no figures at all - I need a credible ballpark by "
        "Friday, not a survey in six months.",
        "Fermi_Estimation",
    ),
    (
        "Patients leave our ward saying they've got it all, and a few days later they're "
        "taking their tablets at the wrong times or not at all. How can the nurse be sure, "
        "before they go home, that what she told them actually stuck?",
        "Teach_Back",
    ),
    (
        "Whenever we size up how long each ticket will take, the most senior developer says "
        "a number first and the rest just nod, and then the work takes three times as long "
        "as we said.",
        "Planning_Poker",
    ),
    (
        "We buy everything the same way, from paper clips to the one machine part only a "
        "single firm makes. How do we decide which purchases need careful attention and "
        "which we can simply order in bulk?",
        "Kraljic_Matrix",
    ),
    (
        "Our nurses seem to cover kilometres every shift fetching supplies and going back and "
        "forth between rooms; I want to see exactly where they walk so we can move things "
        "closer.",
        "Spaghetti_Diagram",
    ),
    (
        "The dispute over our housing estate has residents, the landlord, the council and a "
        "tenants' group all telling completely different stories about what is going on, and "
        "we cannot even agree what the problem is before trying to fix anything.",
        "Rich_Picture",
    ),
    (
        "In all our care homes the staff shortage and the budget are the same, yet residents in "
        "two of them hardly ever fall. How do those two manage it, and how can the others pick "
        "it up?",
        "Positive_Deviance",
    ),
    (
        "After every in-house course we only hand out a feedback form asking whether people "
        "enjoyed it - how do we find out if the course actually changed how they do their job?",
        "Kirkpatrick_Model",
    ),
    (
        "The same three colleagues get asked about everything and are drowning, while other "
        "units seem completely out of the loop. How do we find out who actually turns to whom?",
        "Organizational_Network_Analysis",
    ),
    (
        "For every small purchase we need three signatures and a form that nobody reads, and "
        "everyone moans about it, but no one dares to ask whether we still need all this "
        "paperwork.",
        "Kill_a_Stupid_Rule",
    ),
    (
        "We are rewriting the job description for our emergency call takers, but when we ask "
        'what makes a good one we only hear vague words like "calm" and "experienced". I\'d '
        "like to gather real calls where someone handled it brilliantly or badly and see what "
        "exactly they did.",
        "Critical_Incident_Technique",
    ),
    (
        "in our group everyone loves throwing out new ideas and arguing about direction, but "
        "nobody double-checks the details or sees a job through to the end; how do I find out "
        "which kinds of contribution we are short of?",
        "Belbin_Team_Roles",
    ),
    (
        "Every time we try to put into words what our department actually stands for, we end up "
        "with buzzwords like trust and quality that mean something different to each of us, and "
        "nobody can picture what they would look like in practice.",
        "Lego_Serious_Play",
    ),
    (
        "At our quarterly review eight units each report on their work; every speaker "
        "overruns, reads out slides crammed with small print, and by the sixth one nobody in "
        "the room is listening anymore.",
        "Pecha_Kucha",
    ),
    (
        "Every year our department's spending plan is simply last year's figures with a few "
        "percent added on top, and when the finance committee asks what a particular line "
        "actually pays for, nobody can tell them.",
        "Zero_Based_Budgeting",
    ),
    (
        "If the server room floods or our only payroll clerk is off sick for a month, how do we "
        "keep paying people and serving the public until things are back?",
        "Business_Continuity_Planning",
    ),
    (
        "In a single interview people tell us how they use the new learning platform, but I want "
        "to know what really happens on ordinary days across a whole term.",
        "Diary_Study",
    ),
    (
        "Half of the renovation money is already gone, but I honestly cannot tell whether half "
        "of the renovation is actually finished.",
        "Earned_Value_Management",
    ),
    (
        "Parents keep phoning us because they cannot make sense of the letters and decisions "
        "we send them, and many hand in the forms wrong or too late.",
        "Plain_Language_Review",
    ),
    (
        "We picked the candidate everyone liked best in the job interviews, and six months later "
        "it is clear she cannot do the job. Every interviewer just asked whatever came to mind.",
        "Structured_Interview",
    ),
    (
        "The number of complaints we got this month is much higher than last month. Is "
        "something actually wrong, or does that figure just bounce around like this anyway?",
        "Process_Behavior_Chart",
    ),
    (
        "We bought the cheapest printers for every classroom and now the ink cartridges cost us "
        "more each year than the printers did. How do we avoid that next time we buy equipment?",
        "Total_Cost_of_Ownership",
    ),
    (
        "Whenever I hand out a job, my staff either phone me about every little surprise or "
        "carry out exactly what I wrote even after it stopped making sense. How do I brief "
        "people so they can use their own judgement?",
        "Commanders_Intent",
    ),
    (
        "Our committee has discussed the new parking rules for months and the meetings go round "
        "in circles: people repeat the same arguments because they don't feel heard, and "
        "afterwards no one can say which points were actually raised.",
        "Dialogue_Mapping",
    ),
    (
        "Every few years our organisation flips between running everything from headquarters "
        "and letting each site decide for itself, and each camp only talks about what went "
        "wrong under the other one. How do we stop going round in circles?",
        "Polarity_Management",
    ),
    (
        "Our new hires spend their first week without a working computer or access badge, "
        "nobody shows them how things are done here, and several have resigned before their "
        "trial period was even over.",
        "Onboarding_Plan",
    ),
    (
        "We need someone to chair our working group for the next two years, and I don't want "
        "it to become a popularity contest where only the loudest people put themselves forward.",
        "Sociocratic_Election",
    ),
    (
        "We rent the hall and pay the coach the same amount however many people sign up, "
        "and every participant also costs us a little for materials. How many people do we "
        "need before the course stops losing money?",
        "Break_Even_Analysis",
    ),
    (
        "Our nurses say they spend half the shift on paperwork instead of patients, but we "
        "have no real numbers on where their hours actually go.",
        "Work_Sampling",
    ),
    (
        "Two reviewers on our funding panel can give the very same application wildly "
        "different scores, and applicants keep asking what we actually expect from them.",
        "Scoring_Rubric",
    ),
    (
        "Our school wants to introduce a learning app that records how each pupil is doing, "
        "and before we sign up we need to work out what could go wrong for the children with "
        "their information and what protections we put in place, written up for our privacy "
        "officer.",
        "Data_Protection_Impact_Assessment",
    ),
    (
        "Our two schools are merging next summer and last time the teachers read about the "
        "change in the local paper before we had told them ourselves. How do we make sure "
        "every group hears it from us, in the right order?",
        "Communication_Plan",
    ),
    (
        "A blind father told us his screen reader gets stuck halfway through our online school "
        "registration, and our videos have no subtitles for deaf parents. How do we track down "
        "every place where our website shuts out people with disabilities?",
        "Accessibility_Audit",
    ),
    (
        "Our school has a written procedure for when a pupil goes missing on an outing, but it "
        "sits in a folder and nobody has ever walked through it. Would the staff actually know "
        "who calls whom and what to do in the first ten minutes?",
        "Tabletop_Exercise",
    ),
    (
        "Two people in our accounts team stopped speaking to each other after a row last "
        "spring. They only write emails now, the rest of us carry messages between them and "
        "the mood in the whole group has gone sour. Both say they would sit down to sort it "
        "out, just not alone with each other.",
        "Mediation",
    ),
    (
        "Teachers keep complaining that IT support takes ages to fix anything, while the support "
        "staff say they are swamped and nobody ever settled what counts as quick enough.",
        "Service_Level_Agreement",
    ),
    (
        "The survey says many parents are unhappy with the lunchtime care, but the figures don't "
        "tell us what actually bothers them. Before we add more days, I'd like to hear a few "
        "parents talk it over together in their own words.",
        "Focus_Group",
    ),
    (
        "Our new school building opened a year ago; in summer the classrooms get unbearably hot "
        "and the hallways echo so much that nobody can hear. How do we find out systematically "
        "what works and what doesn't in the building, so the architect fixes it and the next "
        "one is better?",
        "Post_Occupancy_Evaluation",
    ),
    (
        "Over the years my job has filled up with tasks I'm not good at and the parts I loved "
        "have shrunk; I don't want to quit, I'd like to reshape what I do day to day.",
        "Job_Crafting",
    ),
    (
        "The children can't put into words what bothers them on their way to school, and our "
        "questionnaires never reach the families we most need to hear from.",
        "Photovoice",
    ),
    (
        "Our city has been putting bus, parking and air-quality data on an open portal for two "
        "years, yet almost nobody does anything with it. How do we get programmers and students "
        "from outside to turn it into something useful?",
        "Hackathon",
    ),
    (
        "As a department head I only ever hear what my own boss thinks of me; I'd like the "
        "people who work for me, my colleagues and I myself to rate how I lead, anonymously, "
        "and compare the results.",
        "Three_Sixty_Degree_Feedback",
    ),
    (
        "Our school secretary of thirty years retires in spring and she is the only one who "
        "really knows how half of our processes work. How do we get that out of her head "
        "before she goes?",
        "Expert_Debriefing",
    ),
    (
        "Our new initiatives get their whole budget signed off on day one, and nobody ever checks "
        "partway through whether we should keep paying for them.",
        "Stage_Gate_Process",
    ),
    (
        "We are about to cut the evening bus route to save money, and I want to know "
        "beforehand whether older residents, night-shift workers or people without a car "
        "will be hit much harder than everyone else.",
        "Equality_Impact_Assessment",
    ),
    (
        "Every study of our neighbourhood only counts what is wrong here. I want to find out "
        "which skills, clubs, shops and places the people around us actually have that we "
        "could build on.",
        "Asset_Mapping",
    ),
    (
        "We want to know how loud it gets at night in every street of our district, but we "
        "can't pay staff to go out and measure everywhere.",
        "Citizen_Science",
    ),
    (
        "The construction estimate for our new fire station came in 15 percent above the approved "
        "credit, and we don't want to simply delete rooms the crews actually need.",
        "Value_Engineering",
    ),
    (
        "Every time a new regulation or technology hits us we only find out when it is already "
        "too late to prepare; we want a regular way of spotting such things early.",
        "Horizon_Scanning",
    ),
    (
        "Our website has grown to thousands of pages over the years and nobody can say which ones "
        "are still current; before the relaunch we need to go through every page and decide what "
        "stays, what gets rewritten and what goes.",
        "Content_Audit",
    ),
    (
        "Our caretakers say they earn less than the school secretaries although their work is "
        "just as demanding, and we have no consistent way to decide which pay band each kind of "
        "position belongs in.",
        "Job_Evaluation",
    ),
]

# The same problems as a German-speaking user would put them. Not literal
# translations where Swiss usage differs ("Pendenzen", "Lancierung", Franken):
# the point is to probe the language users will actually type.
PROBES_DE = [
    (
        "Sollen wir in diese Branche einsteigen? Wie gut lässt sich die Position "
        "gegen Konkurrenten und Neueinsteiger verteidigen",
        "Porters_Five_Forces",
    ),
    (
        "Auftakt der Strategieplanung: unsere eigene Position und das externe "
        "Umfeld in vier Quadranten beurteilen",
        "SWOT",
    ),
    (
        "das weitere Umfeld absuchen: Gesetzgebung, Demografie, Klimarisiken und "
        "gesamtwirtschaftliche Lage",
        "PESTEL_Analysis",
    ),
    (
        "auf einer Seite darstellen, wie dieses neue Vorhaben Wert schafft und abschöpft",
        "Business_Model_Canvas",
    ),
    (
        "sollen wir diese Komponente selbst bauen, fertig einkaufen oder auslagern",
        "Wardley_Mapping",
    ),
    (
        "wir können für dieses Jahrzehnt keine einzelne Zahl prognostizieren, welche "
        "Entscheidungen halten über mehrere plausible Zukünfte",
        "Scenario_Planning",
    ),
    ("wer genehmigt diesen bereichsübergreifenden Entscheid", "DACI_Matrix"),
    (
        "eine Gruppe will vorab einen detaillierten Plan, eine andere will "
        "experimentieren, wir sind uns uneinig, was für ein Problem das ist",
        "Cynefin_Framework",
    ),
    (
        "Kosten und Nutzen in Franken ausdrücken, abzinsen und den Kapitalwert "
        "jeder Option vergleichen",
        "Cost_Benefit_Analysis",
    ),
    (
        "die Diskussion hat sich in Befürworter und Kritiker gespalten und immer "
        "dieselbe Person ist die Skeptikerin",
        "Six_Thinking_Hats",
    ),
    (
        "wir beheben bei diesem wiederkehrenden Fehler immer das Symptom statt der "
        "eigentlichen Ursache",
        "Five_Whys",
    ),
    (
        "viele mögliche Ursachen bei Menschen, Prozessen, Geräten und Material, wir "
        "müssen sie abbilden",
        "Ishikawa_Diagram",
    ),
    (
        "bevor wir uns auf diese Lancierung festlegen, stellen wir uns vor, sie sei "
        "gescheitert, und holen die Risiken hervor, die niemand anspricht",
        "Pre_Mortem",
    ),
    (
        "Tickets brauchen von Anfang bis Ende sechs Wochen, aber die eigentliche "
        "Arbeit dauert nur ein paar Stunden",
        "Value_Stream_Mapping",
    ),
    (
        "Kundinnen und Kunden befragen, womit sie kämpften, als sie wechselten, und "
        "was sie nicht mehr nutzen",
        "Jobs_To_Be_Done",
    ),
    (
        "was steht dieser Veränderung entgegen, und wie schwächen wir die "
        "Widerstände, statt stärker zu drücken",
        "Force_Field_Analysis",
    ),
    (
        "wir haben mehr Pendenzen als Kapazität und brauchen eine begründbare Rangfolge",
        "RICE_Scoring",
    ),
    (
        "fixer Releasetermin, wir müssen jetzt festlegen, welche Anforderungen wegfallen",
        "MoSCoW_Method",
    ),
    (
        "welche Funktionen sind selbstverständlich und bringen keine Anerkennung, und "
        "welche würden Kunden begeistern",
        "Kano_Model",
    ),
    (
        "meine Woche wird von Unterbrechungen aufgefressen und die wichtige Arbeit beginnt nie",
        "Eisenhower_Matrix",
    ),
    (
        "Retrospektive am Ende des Sprints, was sollen wir anfangen und was aufhören",
        "Start_Stop_Continue",
    ),
    (
        "das Team ist in unseren üblichen listenbasierten Retrospektiven verstummt, "
        "wir brauchen Bremsklötze, Ziel und kommende Risiken in einem Bild",
        "Sailboat_Retrospective",
    ),
    (
        "Nachbesprechung der eben abgeschlossenen Lancierung: was haben wir "
        "erwartet und was ist passiert",
        "After_Action_Review",
    ),
    (
        "bei unseren Besprechungen reden immer die gleichen zwei, drei Leute und der "
        "Rest hört nur zu, wie bekomme ich von allen Ideen",
        "One_Two_Four_All",
    ),
    (
        "bevor wir die Reform ankündigen: wer könnte sie zu Fall bringen oder mittragen, "
        "und welche Gruppen binden wir früh ein, welche halten wir nur auf dem Laufenden",
        "Stakeholder_Map",
    ),
    (
        "unsere organisationsweiten Initiativen verlaufen nach dem Kickoff jedes Mal "
        "im Sand und alle kehren zu den alten Gewohnheiten zurück",
        "Kotter_Eight_Steps",
    ),
    (
        "Im Vorstand wird jeder Mehrheitsentscheid an der nächsten Sitzung wieder "
        "aufgerollt, und Einstimmigkeit erreichen wir nie",
        "Consent_Decision_Making",
    ),
    (
        "unser Projekt hat Budget und viele Aktivitäten, aber niemand kann erklären, "
        "wie daraus die angestrebte Wirkung entstehen soll, und die Stiftung will das wissen",
        "Theory_of_Change",
    ),
    (
        "Alle sind dauernd ausgelastet, aber Ende Jahr kann niemand sagen, was die ganze "
        "Arbeit eigentlich bewirkt hat, und unsere Planung ist bloss eine lange Pendenzenliste",
        "OKR",
    ),
    (
        "in unserer wöchentlichen Teamsitzung bestimmt immer die Chefin, worüber wir "
        "reden, was uns unter den Nägeln brennt, kommt nie dran, und ein Punkt frisst "
        "die ganze Stunde",
        "Lean_Coffee",
    ),
    (
        "Neue Ideen führen wir immer gleich im ganzen Schulhaus ein und merken nie, ob "
        "sie überhaupt etwas gebracht haben. Wie probieren wir sie zuerst im Kleinen aus?",
        "PDCA_Cycle",
    ),
    (
        "Welche Kompetenzen Lernende in zwanzig Jahren brauchen, lässt sich mit keinen "
        "Zahlen belegen; wir wollen das Urteil von Fachleuten aus mehreren Hochschulen, "
        "ohne dass die bekannteste Professorin allen die Meinung vorgibt",
        "Delphi_Method",
    ),
    (
        "am Elternabend mit gut hundert Leuten wollen wir keine Referate, sondern dass "
        "sich alle in wechselnden kleinen Runden über ein paar grosse Fragen zur Schule "
        "austauschen",
        "World_Cafe",
    ),
    (
        "Die Stadt hat eine neue App für die Anmeldung lanciert, aber kaum jemand nutzt "
        "sie. Bevor wir das nächste Angebot bauen, wollen wir verstehen, was die "
        "Bevölkerung wirklich braucht",
        "Double_Diamond",
    ),
    (
        "wir müssen uns für eine von drei Schulsoftwares entscheiden und jede Sitzung "
        "endet beim Bauchgefühl, wir wollen vorher festlegen, was uns wie wichtig ist, "
        "und dann alle Angebote gleich beurteilen",
        "Weighted_Decision_Matrix",
    ),
    (
        "bei uns im Team wird nur noch über Mängel geredet und alle sind demotiviert; "
        "wir möchten die Entwicklung auf dem aufbauen, was schon gut läuft",
        "Appreciative_Inquiry",
    ),
    (
        "Jedes Amt sagt, sein Teil des Bewilligungsverfahrens funktioniere, trotzdem "
        "verlieren sich Gesuchsteller zwischen den Stellen und geben auf; niemand "
        "hat es je so durchlaufen wie sie",
        "Customer_Journey_Map",
    ),
    (
        "Was immer wir gegen das Problem tun, es kommt ein paar Monate später grösser "
        "zurück, und niemand kann erklären, warum",
        "Causal_Loop_Diagram",
    ),
    (
        "bei diesem Vorhaben könnten Dutzende Dinge schiefgehen, wir wissen nicht, "
        "welche Geld und Aufmerksamkeit verdienen, und niemand weiss, wer sich um was kümmert",
        "Risk_Matrix",
    ),
    (
        "an der Personalversammlung müssen wir die umstrittene Reorganisation vor allen "
        "besprechen; ein Podium endet in Monologen und eine offene Fragerunde im Durcheinander, "
        "ein paar Leute sollen vertieft miteinander diskutieren und wer aus dem Saal etwas "
        "beizutragen hat, soll mitreden können",
        "Fishbowl",
    ),
    (
        "In den Mitarbeitergesprächen gebe ich immer gleich die Lösung vor, und am Ende "
        "weiss niemand, was eigentlich vereinbart wurde; ich möchte, dass meine "
        "Lehrpersonen selbst draufkommen, wie sie weitermachen",
        "GROW_Model",
    ),
    (
        "alle Aufträge sind als dringend markiert; welche werden wirklich teurer, "
        "je länger sie liegen bleiben",
        "Cost_of_Delay_WSJF",
    ),
    (
        "Die Zusammenlegung unserer zwei Schulen ist beschlossen, doch das Kollegium "
        "trauert dem Alten nach und hängt in der Luft, und die Schulleitung redet nur "
        "noch davon, wie toll alles wird",
        "Bridges_Transition_Model",
    ),
    (
        "Unser Amt wird nur über Budget und Fallzahlen gesteuert; ob die Leistung für die "
        "Bevölkerung gut ist, wie rund unsere Abläufe laufen und ob sich das Personal "
        "weiterentwickelt, taucht in keinem Bericht an die Geschäftsleitung auf",
        "Balanced_Scorecard",
    ),
    (
        "wir brauchen möglichst viele Vorschläge, wie mehr Eltern an die Elternabende "
        "kommen; wenn wir in der Runde Ideen zurufen, ist nach ein paar Minuten Schluss "
        "und jeder Vorschlag wird sofort zerredet",
        "Brainwriting_635",
    ),
    (
        "Der Umzug ins neue Schulhaus muss bis zum Schuljahresbeginn klappen; vieles kann "
        "erst losgehen, wenn anderes erledigt ist, und niemand weiss, welche Verzögerung "
        "uns den Termin kostet und wo wir noch Luft haben",
        "Critical_Path_Method",
    ),
    (
        "Die Geschäftsleitung will wissen, warum unsere Betriebskosten dieses Jahr um einen "
        "Fünftel höher sind als budgetiert; jede Abteilung zeigt auf eine andere, und ich weiss "
        "nicht, wie ich die Frage so aufteile, dass wir alles prüfen und nichts doppelt machen",
        "Issue_Tree",
    ),
    (
        "Meine Leute fragen mich bei jeder Kleinigkeit um Erlaubnis, und wenn sie einmal selbst "
        "etwas entscheiden, kippe ich es; wir wollen festhalten, worüber das Team künftig "
        "allein bestimmt",
        "Delegation_Poker",
    ),
    (
        "Wie sage ich einem Kollegen, dass mich etwas, das er gestern getan hat, gestört "
        "hat, ohne dass er es als Angriff auf seine Person versteht?",
        "SBI_Feedback",
    ),
    (
        "In unserem Team weiss bei den wiederkehrenden Aufgaben niemand genau, wer was macht; "
        "manches erledigen zwei Leute doppelt, anderes vergessen alle, weil jeder dachte, "
        "jemand anders sei dran",
        "RACI_Matrix",
    ),
    (
        "In der Schulkonferenz müssen wir heute festlegen, welche drei Vorhaben aus dem "
        "Budget Geld bekommen; am Schluss steht immer das zuoberst, was die Schulleitung und "
        "die Lautesten wollten. Alle sollen eigene Vorschläge einbringen, und die Meinung "
        "jeder Person soll gleich viel zählen",
        "Nominal_Group_Technique",
    ),
    (
        "Bei uns gehen jede Woche unzählige Reklamationen und Anfragen zu allen möglichen "
        "Themen ein, und wir versuchen, jede einzeln zu erledigen. Ich vermute, dass die "
        "meisten eigentlich nur ein paar wenige Themen betreffen, aber gezählt hat das noch "
        "nie jemand",
        "Pareto_Analysis",
    ),
    (
        "Wir sollen wachsen, aber die Geschäftsleitung ist uneins: die einen wollen den "
        "bisherigen Kunden mehr vom Gleichen verkaufen, andere ganz andere Zielgruppen "
        "gewinnen oder etwas völlig Neues anfangen, und niemand hat verglichen, wie riskant "
        "welcher Weg ist",
        "Ansoff_Matrix",
    ),
    (
        "Ich komme mit einem Schüler in meiner Klasse nicht mehr weiter, und mit seinen "
        "Eltern ist es völlig verfahren. Supervision gibt es bei uns im Schulhaus keine, "
        "und im Lehrerzimmer hat jede und jeder sofort einen gut gemeinten Tipp. Wie können "
        "mir ein paar Leute aus dem Team in einer Dreiviertelstunde geordnet weiterhelfen?",
        "Collegial_Case_Consultation",
    ),
    (
        "Wir arbeiten seit Jahren Tür an Tür und wissen trotzdem kaum, wie die anderen uns "
        "sehen oder was sie von uns erwarten; ständig gibt es Missverständnisse, und das "
        "Vertrauen untereinander bleibt an der Oberfläche",
        "Johari_Window",
    ),
    (
        "Sollen wir das Schulhaus jetzt sanieren oder warten? Vielleicht entscheidet die "
        "Gemeinde in zwei Jahren über eine Fusion mit dem Nachbarschulhaus, dann wäre das "
        "Geld zum Teil verloren",
        "Decision_Tree",
    ),
    (
        "Wir planen ein neues Beratungsangebot, aber in jeder Sitzung vergleichen wir nur "
        "dieselben zwei Varianten. Es gibt mehrere Stellschrauben wie Kanal, Zeiten und "
        "Personal, und ich vermute, dass wir viele mögliche Kombinationen nie durchgedacht "
        "haben",
        "Morphological_Box",
    ),
    (
        "Der Gemeinderat behauptet, die Nachbargemeinden führten ihre Werkhöfe viel günstiger "
        "als wir. Belegen kann das niemand, weil jede Gemeinde ihre Kosten anders verbucht, und "
        "was die Günstigeren anders machen, weiss auch keiner",
        "Benchmarking",
    ),
    (
        "Seit Monaten streiten wir in der Geschäftsleitung, ob wir ein neues "
        "Informationsangebot für Eltern aufbauen sollen; bald wird das Budget gesprochen, und "
        "bisher haben wir nur Meinungen. Wir möchten die Frage in einer Woche klären und "
        "vorher sehen, wie echte Eltern auf etwas Greifbares reagieren",
        "Design_Sprint",
    ),
    (
        "Vor der Strategieklausur haben wir fünf dicke Berichte bekommen, die niemand alle "
        "lesen kann; fassen zwei Leute sie zusammen, hören die anderen bloss zu. Wie schaffen "
        "wir es, dass sich jede Person gründlich in ein Stück einarbeitet und am Ende trotzdem "
        "alle den ganzen Inhalt kennen?",
        "Jigsaw_Method",
    ),
    (
        "Die Geschäftsleitung hat entschieden, dass alle einen KI-Assistenten für E-Mails "
        "bekommen, und niemand denkt über das Offensichtliche hinaus; welche Folgewirkungen "
        "könnte das weiter hinten haben",
        "Futures_Wheel",
    ),
    (
        "Die Personalkommission und wir als Amtsleitung haben uns bei der neuen "
        "Arbeitszeitregelung festgefahren; wer nachgibt, verliert das Gesicht, und das "
        "Vertrauen zwischen uns schwindet",
        "Principled_Negotiation",
    ),
    (
        "Unsere neue Schulleitung besteht aus vier Personen, die noch nie zusammengearbeitet "
        "haben. Schon nach ein paar Wochen gibt es Missverständnisse, weil nie besprochen "
        "wurde, wozu wir eigentlich da sind, wie wir entscheiden und wie wir einander auf dem "
        "Laufenden halten. Das möchte ich mit allen gemeinsam klären, bevor es knallt",
        "Team_Charter",
    ),
    (
        "Unser Einführungskurs für neue Mitarbeitende läuft seit Jahren gleich ab; er erfüllt "
        "seinen Zweck, wirkt aber abgestanden. Wir wollen nicht bei null anfangen, sondern das "
        "Bestehende Teil für Teil durchgehen und möglichst viele konkrete Abwandlungen finden",
        "SCAMPER",
    ),
    (
        "In der Geschäftsleitung entscheiden wir über die Abläufe in der Küche und am Schalter "
        "nur aufgrund von Berichten und Sitzungsunterlagen; ich habe das Gefühl, wir wissen gar "
        "nicht mehr, womit die Leute vor Ort im Alltag tatsächlich kämpfen",
        "Gemba_Walk",
    ),
    (
        "Vierzig Vereine, Ämter und Fachstellen in unserer Region arbeiten am gleichen "
        "drängenden Problem, aber jede sieht es anders; statt eines Programms, das ein "
        "Ausschuss festlegt, sollen alle zwei Tage lang selbst einbringen, woran sie "
        "arbeiten wollen, und sich dafür zusammentun",
        "Open_Space_Technology",
    ),
    (
        "Ab Januar laufen unsere Löhne über einen neuen Anbieter. Vor dem ersten Zahltag "
        "möchte ich jeden Schritt prüfen: wo kann etwas schiefgehen, wie schlimm träfe es "
        "die Mitarbeitenden, und was müssen wir zuerst absichern",
        "FMEA",
    ),
    (
        "Unser Schulentwicklungsprogramm läuft seit drei Jahren, und in den Berichten stehen nur "
        "durchgeführte Kurse und Teilnehmerzahlen. Wir möchten von Lehrpersonen, Eltern und "
        "Kindern selbst hören, was sich für sie tatsächlich verändert hat, auch Unerwartetes, "
        "und im Leitungsteam darüber reden, welche dieser Veränderungen uns wirklich etwas "
        "bedeuten",
        "Most_Significant_Change",
    ),
    (
        "Auf unserer Gemeinde-Website sind die Angebote nach unserer internen Abteilungsstruktur "
        "abgelegt, und die Einwohnerinnen finden darin kaum etwas. Bevor wir die Navigation neu "
        "aufbauen, möchten wir herausfinden, welche Themen die Leute selbst als zusammengehörig "
        "sehen und wie sie sie benennen würden",
        "Card_Sorting",
    ),
    (
        "Ein paar Jugendliche haben in unserem Jugendtreff den Gemeinschaftsraum verwüstet. "
        "Den Schaden haben sie bezahlt, aber die anderen Jugendlichen und die Betreuenden "
        "fühlen sich hintergangen. Die Verursacher sollen von ihnen direkt hören, was sie "
        "angerichtet haben, und mit allen zusammen abmachen, wie sie es wiedergutmachen",
        "Restorative_Circle",
    ),
    (
        "Über die Jahre sind bei uns so viele Angebote, Projekte und Initiativen dazugekommen, "
        "dass alle am Anschlag sind; manches läuft nur aus Gewohnheit weiter, gute neue Ideen "
        "kommen nie vom Fleck. Ich möchte mit dem ganzen Kollegium alles gemeinsam anschauen "
        "und entscheiden, womit wir aufhören",
        "Ecocycle_Planning",
    ),
    (
        "Seit ein paar Wochen stürzen in zwei unserer Filialen die Kassen immer wieder ab, "
        "in den anderen nie, und jeder hat eine andere Vermutung, woran es liegt",
        "Kepner_Tregoe_Problem_Analysis",
    ),
    (
        "Bei jeder Mitwirkung zur Umgestaltung des Dorfplatzes melden sich nur die üblichen "
        "Verbände und ein paar Lautstarke. Der Gemeinderat möchte wissen, was ganz gewöhnliche "
        "Einwohnerinnen und Einwohner empfehlen würden, wenn sie sich gründlich mit allen "
        "Argumenten auseinandergesetzt hätten",
        "Citizens_Assembly",
    ),
    (
        "Die Geschäftsleitung ist von ihrem Lieblingsprojekt begeistert und alle nicken nur. "
        "Bevor wir den Kredit sprechen, sollen ein paar Leute, die nicht daran beteiligt waren, "
        "es auseinandernehmen und die Gegenposition so stark wie möglich vertreten",
        "Red_Team_Review",
    ),
    (
        "Die Geschäftsleitung verkündet jedes Jahr ihre strategischen Schwerpunkte, aber in "
        "den Abteilungen ändert sich nichts; niemand hat mit uns geklärt, was wir konkret "
        "beitragen sollen und ob wir das mit unseren Leuten überhaupt schaffen",
        "Hoshin_Kanri",
    ),
    (
        "Die Neuen im Team fühlen sich von mir im Stich gelassen, und die Erfahrenen ärgern "
        "sich, weil ich ihnen dauernd über die Schulter schaue. Ich behandle offenbar alle "
        "gleich, egal wie lange sie schon dabei sind",
        "Situational_Leadership",
    ),
    (
        "Bei uns bereitet jede Lehrerin ihren Unterricht allein vor. Wir sehen nie, wie die "
        "Kinder in den Klassen der anderen mit einem neuen Thema tatsächlich zurechtkommen, "
        "und was in einem Schulzimmer gut funktioniert, kommt nie im nächsten an",
        "Lesson_Study",
    ),
    (
        "Nach jedem Workshop hat jeder etwas anderes verstanden, festgehalten wird nichts, "
        "und beim nächsten Treffen fängt die Diskussion wieder von vorne an",
        "Metaplan",
    ),
    (
        "Wenn bei uns Personendaten von Bürgerinnen und Bürgern bei den Falschen landen, "
        "wäre das gravierend. Aber niemand kann sagen, was das heute konkret verhindert, "
        "was wir tun würden, wenn es trotzdem passiert, und wer dafür sorgt, dass diese "
        "Vorkehrungen auch wirklich funktionieren",
        "Bowtie_Analysis",
    ),
    (
        "Wir planen einen bezahlten Nachhilfedienst und alle finden die Idee toll, aber bisher "
        "hat sich niemand angemeldet. Bevor wir Leute einstellen und eine Website bauen, "
        "möchten wir wissen, ob überhaupt jemand das tatsächlich buchen würde",
        "Build_Measure_Learn",
    ),
    (
        "Ständig reissen mich Mails und kurze Fragen aus der Arbeit, nach einem ganzen Tag "
        "habe ich am Bericht zwei Absätze geschrieben",
        "Timeboxing",
    ),
    (
        "Viele Steuerpflichtige reichen ihre Steuererklärung erst nach der zweiten Mahnung "
        "ein, obwohl ihnen das nur Ärger bringt; noch mehr Mahnungen wollen wir nicht "
        "verschicken, sondern herausfinden, was sie abhält, und im Kleinen ausprobieren, "
        "was hilft",
        "Choice_Architecture",
    ),
    (
        "Seit einem Jahr haben wir das neue Ticketsystem und alle waren in der Schulung, "
        "aber viele Mitarbeitende erledigen ihre Anfragen weiterhin per Mail. Ich weiss "
        "nicht, ob sie den Nutzen nicht sehen, keine Lust darauf haben oder im Alltag "
        "damit einfach nicht zurechtkommen",
        "ADKAR_Model",
    ),
    (
        "Nach einem missglückten Hausbesuch geht mir die Situation nicht aus dem Kopf; ich "
        "möchte für mich allein sauber durchdenken, was passiert ist und was ich beim "
        "nächsten Mal anders mache",
        "Gibbs_Reflective_Cycle",
    ),
    (
        "Wir haben beschlossen, dass unsere Schulhäuser ab 2040 ohne Öl und Gas auskommen. "
        "Unsere Planung verbessert aber jedes Jahr nur ein bisschen das Bestehende, und "
        "damit erreichen wir das Ziel nie",
        "Backcasting",
    ),
    (
        "Im Mitarbeitergespräch haben meine Chefin und ich abgemacht, dass ich die "
        "Kommunikation mit den Kunden verbessere; jetzt sind wir uns uneinig, ob mir das "
        "gelungen ist, weil nie festgehalten wurde, was das konkret heissen soll",
        "SMART_Goals",
    ),
    (
        "In unserer Pflegeabteilung kündigen jedes Jahr erfahrene Leute, und beim Abschied "
        "heisst es nur «persönliche Gründe». Wir wollen endlich wissen, was sie wirklich "
        "vertreibt und was die anderen noch hält",
        "Exit_and_Stay_Interviews",
    ),
    (
        "In unserem Werkraum liegt alles kreuz und quer, man sucht ewig nach dem richtigen "
        "Werkzeug, Material wird doppelt bestellt, und nach jeder grossen Aufräumaktion "
        "herrscht nach ein paar Wochen wieder das gleiche Durcheinander",
        "Five_S",
    ),
    (
        "Bei uns merkt man erst in der Wochensitzung, dass jemand seit Tagen auf etwas "
        "wartet und nicht weiterkommt, und die Sitzung selbst besteht zur Hälfte aus "
        "Berichten, wer was gemacht hat",
        "Daily_Standup",
    ),
    (
        "Bei uns werden alte Fragen immer wieder neu aufgerollt: Niemand weiss mehr, was vor "
        "einem Jahr eigentlich abgemacht wurde und weshalb, und wer neu dazukommt, versteht "
        "nicht, warum wir es so machen",
        "Decision_Log",
    ),
    (
        "Ich soll für die Gemeinde einen Bericht über das neue Freizeitangebot für "
        "Jugendliche schreiben. Ich habe tausend Gedanken dazu, aber keine Ordnung darin, "
        "und weiss nicht, womit ich anfangen soll",
        "Mind_Mapping",
    ),
    (
        "Meine Berichte an die Geschäftsleitung sind ausführlich und sorgfältig, trotzdem "
        "fragen sie mich jedes Mal, was ich denn eigentlich von ihnen will. Der Entscheid, "
        "den ich brauche, geht irgendwo auf Seite drei unter",
        "Pyramid_Principle",
    ),
    (
        "Wir haben viel zu vieles gleichzeitig angefangen: Alles ist halb fertig, nichts "
        "wird abgeschlossen, und niemand sieht, wo welche Aufgabe gerade hängt",
        "Kanban_Board",
    ),
    (
        "Wir sollen die Anmeldung für die Tagesschule verbessern, aber in der Arbeitsgruppe "
        "sind wir uns nicht einmal einig, wo der Ablauf anfängt, wo er aufhört und für wen "
        "er eigentlich da ist",
        "SIPOC_Diagram",
    ),
    (
        "Die Schulleiterin erklärt die neue Tagesschule am Elternabend anders, als es auf "
        "unserer Homepage steht, und die Zeitung hat nochmals eine dritte Version gebracht; "
        "die Eltern sind verunsichert und manche glauben, wir verschweigen etwas",
        "Message_House",
    ),
    (
        "Das Schuljahr ist vorbei und wir möchten im Kollegium gemeinsam zurückschauen, "
        "aber jede und jeder erinnert sich nur an die eigenen Wochen, und was im Herbst "
        "war, weiss kaum noch jemand",
        "Timeline_Retrospective",
    ),
    (
        "Bei uns kennt kaum jemand Leute ausserhalb der eigenen Abteilung, und wer etwas "
        "erreichen will, wartet, bis der Chef Türen öffnet; wir suchen etwas Freiwilliges, "
        "bei dem sich kleine gemischte Gruppen über ein paar Monate gegenseitig "
        "weiterbringen, ganz ohne Trainer",
        "Working_Out_Loud",
    ),
    (
        "Wir entwickeln unser Angebot für einen Durchschnittskunden, den es nicht gibt; "
        "dabei haben wir ganz unterschiedliche Kundengruppen",
        "Personas",
    ),
    (
        "Wir haben zwölf Themen gesammelt und schaffen es nicht, sie in eine Reihenfolge "
        "zu bringen; jede Diskussion darüber, was am wichtigsten ist, dreht sich im Kreis",
        "Pairwise_Comparison",
    ),
    (
        "Wenn wir im Kollegium überlegen, wie wir besser werden, kommen immer dieselben "
        "Floskeln. Ich glaube, wir stehen uns mit unseren eigenen Gewohnheiten selbst im Weg.",
        "Reverse_Brainstorming",
    ),
    (
        "Jedes Jahr kommen bei uns Stapel von Testresultaten und Auswertungen an, aber im "
        "Kollegium schaut sie kaum jemand richtig an. Wir fragen uns nie gemeinsam, was die "
        "Kinder offenbar nicht verstehen, und am Unterricht ändert sich nichts",
        "Data_Wise_Improvement_Process",
    ),
    (
        "Wir haben den Umbau der Abteilung schon mehrmals mit Folien und Zahlen erklärt, "
        "aber die Mitarbeitenden können hinterher nicht wiedergeben, wie es dazu kam. Ich "
        "möchte es so erzählen, dass jede und jeder es in eigenen Worten weitergeben kann",
        "Story_Spine",
    ),
    (
        "Ich hätte gern von ein paar Kolleginnen eine ehrliche Rückmeldung zu meinem Entwurf, "
        "bevor er fertig ist, aber bei uns endet jede Kritik damit, dass ich mich rechtfertige",
        "Tuning_Protocol",
    ),
    (
        "In unserer Strategie stehen viele Stärken, aber ehrlich gesagt könnte die Konkurrenz "
        "das meiste davon schnell auch haben. Was davon verschafft uns wirklich einen "
        "Vorsprung, der auch in ein paar Jahren noch hält?",
        "VRIO_Analysis",
    ),
    (
        "Jede Abteilung will ihre Wunschfunktionen in unserem Produkt haben, und niemand "
        "kann begründen, welche davon uns dem vereinbarten Ziel wirklich näherbringen",
        "Impact_Mapping",
    ),
    (
        "Ich merke, dass ich mir über Leute sehr schnell ein Urteil bilde, oft nach einer "
        "einzigen Begegnung, und danach sehe ich nur noch, was dazu passt.",
        "Ladder_of_Inference",
    ),
    (
        "Zwischen zwei Abteilungsleitern schwelt es seit Monaten. Inzwischen haben beide ihre "
        "Leute um sich geschart, reden nur noch schriftlich miteinander und drohen mit "
        "Konsequenzen. Ich muss einschätzen, wie ernst die Lage ist: reicht noch ein klärendes "
        "Gespräch, braucht es eine Mediatorin, oder muss ich selbst entscheiden?",
        "Glasl_Conflict_Escalation",
    ),
    (
        "Unser Team besteht erst seit einem halben Jahr. Anfangs waren alle zurückhaltend "
        "und haben auf meine Vorgaben gewartet, jetzt wird fast jede meiner Entscheidungen "
        "hinterfragt und darum gerangelt, wer wofür zuständig ist. Ist das eine normale "
        "Phase, und was braucht die Gruppe jetzt von mir als Leitung?",
        "Tuckman_Team_Development",
    ),
    (
        "Wir haben rund dreissig mögliche Massnahmen beisammen, aber wenig Zeit. Ich möchte "
        "rasch sehen, welche kaum etwas kosten und trotzdem spürbar etwas bringen, und welche "
        "viel Arbeit für wenig Nutzen wären",
        "Impact_Effort_Matrix",
    ),
    (
        "Wir starten bald ein Projekt, das wir noch nie gemacht haben. Eine andere Gemeinde "
        "hat das schon umgesetzt. Wie können wir vor dem Start von ihren Erfahrungen "
        "profitieren?",
        "Peer_Assist",
    ),
    (
        "Seit unser neues Anmeldeformular online ist, rufen täglich Leute an, weil sie nicht "
        "verstehen, was sie wo eintragen sollen. Bevor wir es überarbeiten, möchten wir ein "
        "paar Betroffenen zuschauen, wie sie es ausfüllen, und sehen, wo sie hängen bleiben",
        "Usability_Testing",
    ),
    (
        "Bei uns nicken in der Sitzung alle, aber hinterher zeigt sich, dass die Hälfte gar "
        "nicht dahintersteht. Wie sehe ich noch in der Sitzung rasch, wie gross die "
        "Unterstützung wirklich ist, bevor wir es festhalten?",
        "Fist_to_Five",
    ),
    (
        "Wir planen ein Angebot für Asylsuchende in unserer Gemeinde, aber niemand im Team "
        "weiss wirklich, was diese Menschen beschäftigt, wovor sie Angst haben und wie ihr "
        "Alltag aussieht; wir möchten unsere Gesprächsnotizen zuerst gemeinsam durchgehen, "
        "bevor wir Ideen sammeln",
        "Empathy_Map",
    ),
    (
        "Ich habe eine grosse Idee für ein eigenes Projekt, aber entweder schwärme ich nur davon "
        "oder ich rede sie mir sofort selbst aus. Wie wird daraus Schritt für Schritt etwas "
        "Durchdachtes, das ich wirklich umsetzen kann?",
        "Walt_Disney_Method",
    ),
    (
        "In unserem Kurs bringt jede Teilnehmerin eine eigene Knacknuss aus dem Arbeitsalltag "
        "mit, aber die Kursleitung kann unmöglich alle einzeln beraten. Wie können sich die "
        "Leute in kurzer Zeit gegenseitig weiterhelfen, sodass jede und jeder einmal drankommt?",
        "Troika_Consulting",
    ),
    (
        "Im Jahresbericht an die Gemeinde zählen wir nur Kurse und Teilnehmende auf; jetzt "
        "sollen wir darlegen, was wir einsetzen, was wir tun und was sich bei den Leuten "
        "dadurch verändern soll, und woran wir das messen.",
        "Logic_Model",
    ),
    (
        "Wir wollen wissen, wie Anfragen am Schalter und am Telefon in Wirklichkeit beantwortet "
        "werden, nicht wie es im Leitbild steht. Wie prüfen wir das, ohne dass die "
        "Mitarbeitenden merken, dass es ein Test ist?",
        "Mystery_Shopping",
    ),
    (
        "Ich möchte im Einzelgespräch herausfinden, was meine Mitarbeitenden wirklich antreibt "
        "und ob die geplante Umstellung ihnen davon etwas nimmt oder gibt.",
        "Moving_Motivators",
    ),
    (
        "Wir haben den Auftrag für ein grosses Bauprojekt der Gemeinde bekommen, aber niemand "
        "überblickt, was alles dazugehört. Wie zerlegen wir das Ganze in Teile, die man "
        "einzeln schätzen und jemandem übergeben kann?",
        "Work_Breakdown_Structure",
    ),
    (
        "Ich möchte lernen, in Sitzungen besser zuzuhören statt dauernd zu unterbrechen. Wie "
        "bitte ich Kolleginnen und Kollegen um konkrete Tipps für das nächste Mal, ohne dass "
        "wir über alte Fehler reden und ich mich rechtfertigen muss?",
        "Feedforward",
    ),
    (
        "Für unser Projekt laufen über zehn Monate viele Aufgaben nebeneinander, aber niemand "
        "sieht auf einen Blick, was gerade dran ist, was als Nächstes kommt und ob wir hinter "
        "dem Plan liegen.",
        "Gantt_Chart",
    ),
    (
        "Unsere Sprachschule sieht für Kundinnen genauso aus wie die drei anderen in der Stadt, "
        "und wir kämpfen nur noch über den Preis. Wie entwickeln wir ein Angebot, das sich klar "
        "von der Konkurrenz unterscheidet?",
        "Strategy_Canvas",
    ),
    (
        "Nach der Fusion passen Aufbau, Abläufe, Führungsstil und gelebte Werte der beiden "
        "Häuser nicht zusammen. Wie finden wir heraus, wo es überall hakt?",
        "McKinsey_7S",
    ),
    (
        "Der Verein hat für nächstes Jahr nur ein kleines Budget, die Mitglieder wünschen sich "
        "aber zehnmal so viel. Wie bringe ich sie dazu, gemeinsam abzuwägen, wofür das Geld "
        "wirklich reicht, statt dass jeder einfach alles fordert?",
        "Buy_a_Feature",
    ),
    (
        "Alle sind voll ausgelastet und jede Abteilung hat ihren Teil verbessert, trotzdem "
        "kommen am Ende nicht mehr Aufträge raus, es staut sich immer an derselben Stelle.",
        "Theory_of_Constraints",
    ),
    (
        "Wir streiten seit Wochen, ob die kürzere Version unseres Anmeldeschreibens mehr "
        "Rücksendungen bringt als die lange - wie finden wir das verlässlich heraus?",
        "A_B_Testing",
    ),
    (
        "In der Montage kennt nur eine Mitarbeiterin alle Arbeitsschritte an Linie 3; fällt "
        "sie aus, stockt die Produktion. Wir wollen sehen, wer welche Tätigkeiten beherrscht "
        "und wen wir als Nächstes anlernen.",
        "Skills_Matrix",
    ),
    (
        "Bei uns entscheidet am Ende immer die Geschäftsleitung, selbst wenn es nur die Arbeit "
        "eines einzelnen Teams betrifft. Wie können wir regeln, dass eine Fachperson eine "
        "Sache selbst entscheidet, ohne dass die Betroffenen übergangen werden?",
        "Advice_Process",
    ),
    (
        "Wir spüren, dass unser bisheriges Modell in zehn Jahren nicht mehr trägt, es gibt "
        "erste Ansätze für etwas Neues, und wir wollen gemeinsam klären, was wir behalten, "
        "was wir loslassen und was den Übergang schafft.",
        "Three_Horizons",
    ),
    (
        "Bevor wir das Projekt festzurren, möchte ich mit den wichtigsten Beteiligten einzeln "
        "sprechen, jeweils mit denselben Fragen, um zu erfahren, was sie erwarten und was ihnen "
        "Sorgen macht.",
        "Stakeholder_Interviews",
    ),
    (
        "Wir möchten regelmässig mit einer einzigen kurzen Frage messen, ob unsere Kundinnen "
        "und Kunden im Bekanntenkreis gut über uns reden würden, und danach mit den "
        "Unzufriedenen nachfassen.",
        "Net_Promoter_Score",
    ),
    (
        "Ein Gesuch geht zwischen Sekretariat, Bauamt und Feuerpolizei mehrmals hin und her, "
        "und niemand von uns hat je gesehen, welchen Weg es insgesamt durch die Ämter nimmt.",
        "Swimlane_Diagram",
    ),
    (
        "Die Leute in der Disposition und unsere Chauffeure werfen sich gegenseitig vor, keine "
        "Ahnung von der Arbeit der anderen zu haben, und tatsächlich hat noch keiner aus dem "
        "Büro je erlebt, wie eine Tour draussen abläuft.",
        "Job_Shadowing",
    ),
    (
        "Unsere Schulleitung versteht kaum, wie Jugendliche heute soziale Medien und Chats "
        "nutzen. Wir überlegen, dass jede Person aus der Leitung ein halbes Jahr lang regelmässig "
        "von einer Schülerin oder einem Schüler aus der Oberstufe unterrichtet wird, unter vier "
        "Augen.",
        "Reverse_Mentoring",
    ),
    (
        "Beim Erfassen der Anmeldungen vertippen sich die Leute immer wieder bei denselben "
        "Angaben, und Ermahnungen bringen nichts. Wie richten wir den Ablauf so ein, dass "
        "der Fehler gar nicht erst passieren kann?",
        "Poka_Yoke",
    ),
    (
        "In unseren Sitzungen hat die Hälfte die Unterlagen nicht gelesen, und wer etwas "
        "einbringt, zeigt Folien mit Stichworten, hinter denen man nicht erkennt, ob die "
        "Sache durchdacht ist.",
        "Narrative_Memo",
    ),
    (
        "Wie viele Tonnen Papier verbraucht unser Kanton eigentlich pro Jahr? Es gibt keine "
        "Zahlen dazu, aber ich brauche bis morgen eine grobe, nachvollziehbare Grössenordnung.",
        "Fermi_Estimation",
    ),
    (
        "Am Schalter erkläre ich genau, welche Unterlagen für den Antrag nötig sind, die Leute "
        "sagen «ja, klar», und beim nächsten Termin fehlt trotzdem die Hälfte. Wie merke ich "
        "schon während des Gesprächs, ob meine Erklärung wirklich angekommen ist?",
        "Teach_Back",
    ),
    (
        "Bei der Aufwandschätzung für unsere Aufgaben nennt immer der Erfahrenste zuerst eine "
        "Zahl, alle schliessen sich an, und hinterher dauert es doppelt so lange wie geschätzt.",
        "Planning_Poker",
    ),
    (
        "Wir kaufen alles gleich ein, vom Büromaterial bis zum Spezialteil, das nur eine "
        "einzige Firma liefert. Wie unterscheiden wir, welche Einkäufe Sorgfalt brauchen und "
        "welche wir einfach sammeln und ausschreiben können?",
        "Kraljic_Matrix",
    ),
    (
        "In unserer Werkstatt laufen die Leute ständig quer durch die Halle, um Teile und "
        "Werkzeug zu holen. Ich möchte sichtbar machen, welche Wege sie wirklich gehen, damit "
        "wir die Arbeitsplätze anders anordnen können.",
        "Spaghetti_Diagram",
    ),
    (
        "Bei der Umgestaltung des Quartierzentrums erzählt jede beteiligte Gruppe eine völlig "
        "andere Geschichte darüber, was eigentlich los ist - wir sind uns nicht einmal einig, "
        "worin das Problem überhaupt besteht.",
        "Rich_Picture",
    ),
    (
        "Alle Familien im Quartier haben gleich wenig Geld, trotzdem sind die Kinder in einigen "
        "Familien deutlich gesünder. Was machen diese Eltern anders, und wie kann sich das "
        "herumsprechen?",
        "Positive_Deviance",
    ),
    (
        "Nach unseren Weiterbildungen füllen alle nur einen Zufriedenheitsbogen aus. Wie merken "
        "wir, ob die Leute danach am Arbeitsplatz wirklich etwas anders machen?",
        "Kirkpatrick_Model",
    ),
    (
        "Bei uns laufen alle Fragen über zwei, drei Leute, die völlig überlastet sind, und "
        "manche Abteilungen haben kaum Kontakt zu den anderen. Wie sehen wir, wer sich "
        "wirklich an wen wendet?",
        "Organizational_Network_Analysis",
    ),
    (
        "Für jede Kleinigkeit braucht es bei uns eine Unterschrift vom Chef und ein Formular in "
        "dreifacher Ausführung, alle ärgern sich, aber keiner traut sich zu fragen, ob das "
        "überhaupt noch nötig ist.",
        "Kill_a_Stupid_Rule",
    ),
    (
        "Wir wollen wissen, was eine gute Praxisanleiterin auf der Station wirklich ausmacht. "
        "Statt Meinungen möchte ich konkrete Situationen sammeln, in denen jemand etwas "
        "besonders gut oder richtig schlecht gemacht hat, und festhalten, was genau passiert "
        "ist.",
        "Critical_Incident_Technique",
    ),
    (
        "In meiner Gruppe wollen alle mitreden und Neues anstossen, aber niemand prüft kritisch "
        "nach oder bringt eine Sache sauber zu Ende. Wie finde ich heraus, welche Art von "
        "Beitrag bei uns fehlt?",
        "Belbin_Team_Roles",
    ),
    (
        "Unser Team soll formulieren, wofür wir eigentlich stehen, aber heraus kommen nur "
        "Schlagworte wie Vertrauen und Qualität, unter denen sich jede etwas anderes vorstellt "
        "und die keiner greifbar machen kann.",
        "Lego_Serious_Play",
    ),
    (
        "Bei unserem Quartalstreffen stellen zwölf Arbeitsgruppen nacheinander ihre Ergebnisse "
        "vor. Alle überziehen, die Folien sind voller Text, und die letzten Gruppen sprechen vor "
        "Leuten, die längst abgeschaltet haben.",
        "Pecha_Kucha",
    ),
    (
        "Unser Abteilungsbudget wird seit Jahren einfach vom Vorjahr übernommen und leicht "
        "erhöht. Niemand kann mehr sagen, was mit den einzelnen Posten eigentlich bezahlt wird, "
        "und jetzt sollen wir zehn Prozent einsparen, ohne überall gleich viel wegzuschneiden.",
        "Zero_Based_Budgeting",
    ),
    (
        "Wenn morgen unser Gebäude gesperrt wäre oder die Software für die Anmeldungen tagelang "
        "ausfällt, wie stellen wir sicher, dass wir trotzdem weiterarbeiten können?",
        "Business_Continuity_Planning",
    ),
    (
        "Wir wollen wissen, wie neue Mitarbeitende ihre ersten Wochen Tag für Tag erleben, und "
        "nicht nur, was sie uns Monate später im Rückblick darüber erzählen.",
        "Diary_Study",
    ),
    (
        "Wir haben schon 60 Prozent des Budgets für die neue Software ausgegeben, aber niemand "
        "kann sagen, ob auch 60 Prozent der Arbeit erledigt sind.",
        "Earned_Value_Management",
    ),
    (
        "Unsere Briefe an die Eltern sind so kompliziert formuliert, dass viele anrufen und "
        "fragen, was gemeint ist, oder die Frist verpassen.",
        "Plain_Language_Review",
    ),
    (
        "Bei Bewerbungsgesprächen fragt bei uns jeder, was ihm gerade einfällt, am Ende entscheidet "
        "das Bauchgefühl und die Bewerberinnen lassen sich gar nicht vergleichen.",
        "Structured_Interview",
    ),
    (
        "Diesen Monat gab es deutlich mehr Krankheitstage als im Vormonat und die "
        "Geschäftsleitung will eine Erklärung. Hat sich wirklich etwas verändert oder schwankt "
        "diese Zahl einfach immer so?",
        "Process_Behavior_Chart",
    ),
    (
        "Bei den neuen Laptops hat die günstigste Offerte gewonnen, aber nach zwei Jahren zahlen "
        "wir für Reparaturen, Lizenzen und Support viel mehr als gedacht. Wie vergleichen wir "
        "Angebote beim nächsten Mal richtig?",
        "Total_Cost_of_Ownership",
    ),
    (
        "Meine Mitarbeitenden rufen bei jeder kleinen Abweichung an oder ziehen den Auftrag "
        "stur durch, obwohl sich die Lage längst geändert hat. Wie erteile ich Aufträge so, "
        "dass sie unterwegs selbst vernünftig entscheiden können?",
        "Commanders_Intent",
    ),
    (
        "Die Sitzungen zur Verkehrsberuhigung im Quartier drehen sich im Kreis: dieselben "
        "Argumente kommen immer wieder, die Lautesten setzen sich durch, und hinterher kann "
        "niemand sagen, welche Einwände eigentlich vorgebracht wurden.",
        "Dialogue_Mapping",
    ),
    (
        "Alle paar Jahre wird bei uns umgestellt: mal schreibt die Zentrale den Schulen fast "
        "alles vor, dann dürfen sie wieder vieles selbst entscheiden. Jede Seite sieht nur die "
        "Nachteile der anderen, und wir streiten jedes Mal neu, wer recht hat.",
        "Polarity_Management",
    ),
    (
        "Neue Mitarbeitende sitzen am ersten Tag ohne Laptop und Schlüssel da, niemand zeigt "
        "ihnen, wie bei uns was läuft, sie müssen sich alles zusammenfragen und manche kündigen "
        "noch im ersten Jahr wieder.",
        "Onboarding_Plan",
    ),
    (
        "Wir müssen eine neue Vertretung für den Elternrat bestimmen, aber niemand will sich "
        "selbst aufstellen und eine Kampfwahl wollen wir auch nicht.",
        "Sociocratic_Election",
    ),
    (
        "Die Schulkantine zahlt Personal und Miete jeden Monat gleich, dazu kommen pro "
        "Mittagessen die Lebensmittel. Wie viele Essen müssen wir am Tag verkaufen, damit wir "
        "kein Defizit mehr machen?",
        "Break_Even_Analysis",
    ),
    (
        "Die Lehrpersonen klagen, dass sie vor lauter Verwaltung kaum noch zum Unterrichten "
        "kommen, aber wir haben keine belastbaren Zahlen, wie sich ihre Arbeitszeit wirklich "
        "verteilt.",
        "Work_Sampling",
    ),
    (
        "Bei den Vorträgen geben meine Kollegin und ich für dieselbe Leistung völlig "
        "unterschiedliche Punkte, und die Klasse weiss nicht, was eine gute Präsentation "
        "ausmacht.",
        "Scoring_Rubric",
    ),
    (
        "Unser Amt will ein neues Programm einführen, in dem Angaben über Bürgerinnen und "
        "Bürger gespeichert werden. Bevor es losgeht, müssen wir klären, was für die "
        "Betroffenen schiefgehen könnte, wie schlimm das wäre und wie wir sie schützen, und "
        "das schriftlich für die Datenschutzbeauftragte festhalten.",
        "Data_Protection_Impact_Assessment",
    ),
    (
        "Ab Januar ändern sich die Öffnungszeiten unserer Verwaltung, und beim letzten Mal "
        "haben die Mitarbeitenden es von den Kundinnen erfahren statt von uns. Wie stellen "
        "wir sicher, dass jede betroffene Gruppe rechtzeitig und auf dem passenden Weg "
        "informiert wird?",
        "Communication_Plan",
    ),
    (
        "Eine sehbehinderte Mutter kommt mit ihrem Vorleseprogramm nicht durch unser "
        "Online-Formular für die Kita-Anmeldung, und der hellgraue Text auf weissem Hintergrund "
        "ist für viele kaum lesbar. Wie finden wir heraus, wo unsere Website Menschen mit "
        "Behinderung überall aussperrt?",
        "Accessibility_Audit",
    ),
    (
        "Wir haben einen Ablauf für den Fall, dass ein Hackerangriff alle Computer lahmlegt, "
        "aber er wurde nie geübt. Ich möchte mit den Verantwortlichen einmal durchspielen, ob "
        "jeder weiss, was er in der ersten Stunde tun muss.",
        "Tabletop_Exercise",
    ),
    (
        "Eine Familie und unsere Schule streiten seit Monaten darüber, an welcher Schule ihr "
        "Sohn künftig unterrichtet wird. Die Briefe werden immer schärfer, und der Vater droht "
        "jetzt mit einem Anwalt. Gibt es noch einen Weg, dass wir uns gemeinsam einigen, bevor "
        "es vor Gericht geht?",
        "Mediation",
    ),
    (
        "Die Schulen beschweren sich, dass der Informatik-Support ewig braucht, und der Support "
        "sagt, er sei überlastet - niemand hat je festgelegt, was eigentlich als schnell gilt.",
        "Service_Level_Agreement",
    ),
    (
        "Wie erleben Jugendliche eigentlich unser Jugendhaus? Es kommen immer weniger, und wir "
        "möchten von ein paar von ihnen gemeinsam hören, was sie dort gut finden, was sie stört "
        "und was ihnen fehlt.",
        "Focus_Group",
    ),
    (
        "Wir sind vor einem Jahr in den neuen Kindergarten eingezogen. Die Räume sind im Sommer "
        "viel zu warm, es hallt, und die Heizkosten sind höher als versprochen. Wie prüfen wir "
        "jetzt geordnet, ob der Bau hält, was geplant war, und was die nächsten Bauten besser "
        "machen sollen?",
        "Post_Occupancy_Evaluation",
    ),
    (
        "Meine Stelle passt nicht mehr zu mir, ich mache fast nur noch Dinge, die mich "
        "auslaugen. Kündigen will ich nicht, aber ich möchte meine Arbeit so umbauen, dass "
        "mehr von dem drin ist, was ich gut kann.",
        "Job_Crafting",
    ),
    (
        "Die Jugendlichen im Quartier sagen bei Umfragen nichts, wir wollen ihren Alltag mit "
        "ihren eigenen Augen sehen und den Gemeinderat davon überzeugen.",
        "Photovoice",
    ),
    (
        "Wir stellen seit zwei Jahren Verkehrs- und Umweltdaten frei ins Netz, aber kaum jemand "
        "macht etwas daraus. Wie bringen wir Programmiererinnen, Studierende und Bürger dazu, "
        "damit rasch brauchbare Anwendungen zu bauen?",
        "Hackathon",
    ),
    (
        "Als Schulleiterin bekomme ich nur Rückmeldungen von der Schulpflege; wie mein "
        "Kollegium meine Führung erlebt, weiss ich nicht. Ich möchte eine anonyme Einschätzung "
        "von Lehrpersonen, Vorgesetzten und mir selbst nebeneinanderlegen.",
        "Three_Sixty_Degree_Feedback",
    ),
    (
        "Unser Hauswart geht nach 25 Jahren in Pension und nur er weiss, wo welche Leitung "
        "durchgeht, welche Firma man wofür anruft und warum vieles so eingerichtet ist. Wie "
        "sichern wir dieses Wissen, bevor er weg ist?",
        "Expert_Debriefing",
    ),
    (
        "Bei uns laufen Pilotprojekte ewig weiter, auch wenn längst klar ist, dass nichts daraus "
        "wird; abgebrochen wurde noch nie eines.",
        "Stage_Gate_Process",
    ),
    (
        "Wir wollen die Aufnahmeregeln für die Kita ändern, und ich fürchte, dass "
        "Alleinerziehende oder Familien, die kaum Deutsch sprechen, dabei ins Hintertreffen "
        "geraten, ohne dass es jemand merkt.",
        "Equality_Impact_Assessment",
    ),
    (
        "Wir möchten am Nachmittag ein Angebot für die Kinder unserer Schule aufziehen, haben "
        "aber kein Geld. Welche Leute, Vereine, Betriebe und Räume rund um die Schule könnten "
        "wir dafür gewinnen?",
        "Asset_Mapping",
    ),
    (
        "Unsere Schülerinnen und Schüler sollen erleben, wie echte Forschung funktioniert, und "
        "selbst Daten für ein laufendes Projekt der Uni sammeln.",
        "Citizen_Science",
    ),
    (
        "Der Kostenvoranschlag für den neuen Werkhof liegt deutlich über dem bewilligten Kredit, und "
        "wir wollen sparen, ohne dass das Gebäude für die Leute, die darin arbeiten, schlechter wird.",
        "Value_Engineering",
    ),
    (
        "Neue Gesetze oder Entwicklungen erwischen unser Amt jedes Mal kalt, obwohl man sie hätte "
        "kommen sehen können. Wie bemerken wir so etwas künftig früh genug?",
        "Horizon_Scanning",
    ),
    (
        "Unser Intranet ist über die Jahre auf Tausende Seiten angewachsen, vieles ist veraltet oder "
        "doppelt, und niemand weiss, wem welche Seite gehört. Vor dem Umzug auf das neue System "
        "wollen wir jede Seite erfassen und entscheiden, was bleibt und was weg kann.",
        "Content_Audit",
    ),
    (
        "In unserer Gemeindeverwaltung fühlen sich die Hauswarte gegenüber dem Sekretariatspersonal "
        "lohnmässig benachteiligt, und wir können nicht begründen, warum eine Stelle in welcher "
        "Lohnklasse eingereiht ist.",
        "Job_Evaluation",
    ),
]

ALL_PROBES = PROBES + PROBES_DE

# Questions the catalog does not cover. The weak-match floor in mcp_tools must
# sit above all of these and below every probe, in both languages.
OFF_TOPIC = [
    "how do I fix my bicycle chain",
    "what is the capital of France",
    "wie flicke ich meine Velokette",
    "was ist die Hauptstadt von Frankreich",
    "Rezept für Zürcher Geschnetzeltes",
]


@pytest.mark.parametrize(("problem", "expected"), ALL_PROBES)
def test_embedding_puts_the_right_method_on_the_shortlist(
    real_index, real_embedding, problem, expected
):
    """The retrieval half: the reranker can only promote what it is shown."""
    settings = Settings()
    shortlist = settings.top_k * settings.overfetch_factor
    result = search(
        query=problem,
        embedding=real_embedding,
        llm=None,
        chroma_path=real_index,
        top_k=shortlist,
    )

    assert result.explanation is None, "llm=None must skip the explanation call"
    ids = [c.id for c in result.candidates]
    assert expected in ids, (
        f"{expected} not in the {shortlist}-method shortlist for {problem!r}: "
        f"{[(c.id, round(c.similarity, 3)) for c in result.candidates]}"
    )
    assert result.candidates[0].similarity >= WEAK_MATCH_SIMILARITY, (
        f"a probe the catalog covers scored {result.candidates[0].similarity:.3f}, "
        f"below the weak-match floor {WEAK_MATCH_SIMILARITY}"
    )


@pytest.mark.parametrize("problem", OFF_TOPIC)
def test_uncovered_questions_stay_below_the_weak_match_floor(real_index, real_embedding, problem):
    """The other side of the floor: these must trigger `guidance`."""
    top = search(
        query=problem, embedding=real_embedding, llm=None, chroma_path=real_index, top_k=1
    ).candidates[0]
    assert top.similarity < WEAK_MATCH_SIMILARITY, (
        f"{problem!r} reached {top.similarity:.3f} ({top.id}), at or above the floor "
        f"{WEAK_MATCH_SIMILARITY} — guidance would stay silent on an uncovered question"
    )


def test_query_path_produces_descending_similarities(real_index, real_embedding):
    result = search(
        query="we need to enter a new market without burning cash",
        embedding=real_embedding,
        llm=None,
        chroma_path=real_index,
        top_k=3,
    )
    sims = [c.similarity for c in result.candidates]
    assert sims == sorted(sims, reverse=True)
    # Cosine over normalized vectors; anything outside this means the metric
    # or the `1 - distance` conversion in search.py drifted.
    assert all(-1.0 <= s <= 1.0 for s in sims)


def test_query_path_hydrates_candidates_from_the_catalog(real_index, real_embedding):
    """Metadata survives the round-trip through Chroma, not just the ids."""
    result = search(
        query="who is the approver for this cross-functional decision",
        embedding=real_embedding,
        llm=None,
        chroma_path=real_index,
        top_k=1,
    )
    top = result.candidates[0]
    assert top.id == "DACI_Matrix"
    assert top.name == "DACI Decision-Making Framework"
    assert top.category == "decision-making"
    assert 1 <= top.complexity_score <= 5
    assert top.strengths and top.weaknesses
    assert top.duration_min <= top.duration_max
    assert (REPO_ROOT / top.doc_path).is_file(), f"{top.doc_path} should exist on disk"


@pytest.mark.skipif(
    os.environ.get("METHODOS_INTEGRATION_LLM") != "1",
    reason="needs a reachable LLM backend; set METHODOS_INTEGRATION_LLM=1 to run",
)
def test_query_path_with_real_llm_returns_an_explanation(real_index, real_embedding):
    """Exercises the one path fakes can't: a real completion through litellm.

    Assertions stay loose on purpose — the wording is non-deterministic. What
    matters is that the prompt renders, the call succeeds, and the model wrote
    about the methods it was actually given.
    """
    settings = Settings()
    result = search(
        query="should we enter this industry? how defensible is the position",
        embedding=real_embedding,
        llm=make_llm(settings),
        chroma_path=real_index,
        top_k=2,
    )

    assert result.explanation is not None
    assert result.explanation.strip(), "explanation must not be blank"
    names = [c.name for c in result.candidates]
    assert any(name.split()[0] in result.explanation for name in names), (
        f"explanation mentions none of {names}: {result.explanation[:200]!r}"
    )


def test_every_method_in_the_catalog_has_a_probe():
    """A new method must arrive with a probe, or it goes untested.

    Needs no model, so it fails fast even without the `local` extra: a method
    added without a probe could otherwise sit in the catalog unretrievable and
    nothing here would notice.
    """
    catalog = {p.stem for p in REPO_METHODS.glob("*.json")}
    probed = {expected for _, expected in PROBES}
    probed_de = {expected for _, expected in PROBES_DE}
    assert probed_de == probed, f"German probes out of step: {sorted(probed ^ probed_de)}"
    assert catalog == probed, (
        f"methods with no probe: {sorted(catalog - probed)}; "
        f"probes naming an unknown method: {sorted(probed - catalog)}"
    )


# --- cross-encoder rerank --------------------------------------------------


@pytest.fixture(scope="module")
def real_reranker():
    """The default cross-encoder. Skips if the `local` extra isn't installed."""
    pytest.importorskip(
        "sentence_transformers",
        reason="needs the `local` extra: pip install -e '.[dev,local]'",
    )
    from methodos.providers.rerank_cross_encoder import CrossEncoderRerank

    return CrossEncoderRerank(model_name=Settings().rerank_model)


@pytest.mark.parametrize(("problem", "expected"), ALL_PROBES)
def test_rerank_puts_every_pinned_probe_first(
    real_index, real_embedding, real_reranker, problem, expected
):
    """The pipeline as shipped — default top_k and overfetch — ranks it first."""
    from methodos.search import retrieve

    settings = Settings()
    out = retrieve(
        query=problem,
        embedding=real_embedding,
        chroma_path=real_index,
        top_k=settings.top_k,
        reranker=real_reranker,
        overfetch_factor=settings.overfetch_factor,
    )
    assert out[0].id == expected, (
        f"expected {expected} first for {problem!r}, got "
        f"{[(c.id, round(c.similarity, 3), round(c.rerank_score or 0, 2)) for c in out]}"
    )
    assert all(c.rerank_score is not None for c in out)
    scores = [c.rerank_score for c in out]
    assert scores == sorted(scores, reverse=True)


# Problem-first wording, as people actually type it, for a situation the pinned
# probes miss because they use each method's own vocabulary ("debrief the
# launch"). Before After_Action_Review and Start_Stop_Continue got a use case
# for recurring events and recurring frictions, these led with Appreciative
# Inquiry, Risk Matrix or Lean Coffee. More than one method is a right answer
# here, so the assertion is a set, not a pinned id.
RECURRING_MISTAKES = [
    "Nach jedem Schulprojekt wiederholen wir dieselben Fehler",
    "Fehler aus dem letzten Schuljahr passieren uns wieder",
    "After every school project we repeat the same mistakes",
    "we never learn from our projects, the same problems come up every time",
]
LEARNING_FROM_EXPERIENCE = {
    "After_Action_Review",
    "Start_Stop_Continue",
    "Sailboat_Retrospective",
    "PDCA_Cycle",
}


@pytest.mark.parametrize("problem", RECURRING_MISTAKES)
def test_recurring_mistakes_lead_with_a_method_for_learning_from_them(
    real_index, real_embedding, real_reranker, problem
):
    from methodos.search import retrieve

    settings = Settings()
    out = retrieve(
        query=problem,
        embedding=real_embedding,
        chroma_path=real_index,
        top_k=settings.top_k,
        reranker=real_reranker,
        overfetch_factor=settings.overfetch_factor,
    )
    assert out[0].id in LEARNING_FROM_EXPERIENCE, (
        f"{problem!r} led with {out[0].id}: "
        f"{[(c.id, round(c.similarity, 3), round(c.rerank_score or 0, 2)) for c in out]}"
    )


# Probes that embedding-only retrieval cannot separate — each was rejected
# during PR #12/#13 for landing under the 0.10 bar or missing outright, which
# forced the pinned probe to be reworded. Measured against the 23-method
# catalog with overfetch_factor=4, under the English-only models:
#
#   SWOT probe    : embedding 0.004 behind Porter's (miss) -> rerank +15.3 ahead
#   Wardley probe : embedding 0.009 behind (miss)          -> rerank  +9.3 ahead
#
# Both still hold with the multilingual pair; the SWOT probe is now ranked
# third by the embedding (0.526, behind PESTEL 0.609 and Porter's 0.562).
#
# These assert only the reranked outcome. Asserting the embedding-only failure
# too would turn a future embedding improvement into a spurious test failure.
@pytest.mark.parametrize(
    ("problem", "expected_top"),
    [
        (
            "internal strengths and weaknesses vs external opportunities and threats",
            "SWOT",
        ),
        (
            "we keep spending engineering effort on infrastructure that is now a standard utility",
            "Wardley_Mapping",
        ),
    ],
)
def test_rerank_rescues_probes_the_embedding_cannot_separate(
    real_index, real_embedding, real_reranker, problem, expected_top
):
    from methodos.search import retrieve

    out = retrieve(
        query=problem,
        embedding=real_embedding,
        chroma_path=real_index,
        top_k=3,
        reranker=real_reranker,
        overfetch_factor=4,
    )
    assert out[0].id == expected_top, (
        f"expected {expected_top} first for {problem!r}, got "
        f"{[(c.id, round(c.rerank_score or 0, 2)) for c in out]}"
    )


def test_rerank_leaves_the_retrieval_similarity_intact(real_index, real_embedding, real_reranker):
    """Both scores survive to the renderer; neither overwrites the other."""
    from methodos.search import retrieve

    out = retrieve(
        query="who is the approver for this cross-functional decision",
        embedding=real_embedding,
        chroma_path=real_index,
        top_k=3,
        reranker=real_reranker,
        overfetch_factor=4,
    )
    for c in out:
        assert -1.0 <= c.similarity <= 1.0, "cosine similarity must stay in range"
        assert c.rerank_score is not None


def test_switching_provider_without_reingest_is_a_stale_index(real_index, real_embedding):
    """local → openai without a rebuild must be caught before any API call.

    OpenAIEmbedding reads its dimensionality from a static table, so it can be
    constructed and compared without credentials — which is exactly why this
    guard is reachable offline and worth pinning here: the failure it prevents
    is querying 384d vectors with a 1536d model and getting silent nonsense
    back rather than an error.
    """
    from methodos.providers.embedding_openai import OpenAIEmbedding
    from methodos.search import StaleIndexError, retrieve

    with pytest.raises(StaleIndexError) as excinfo:
        retrieve(
            query="anything",
            embedding=OpenAIEmbedding(model_name="text-embedding-3-small"),
            chroma_path=real_index,
            top_k=2,
        )
    message = str(excinfo.value)
    assert real_embedding.name in message, "must name the provider the index was built with"
    assert "openai:text-embedding-3-small" in message, "must name the provider now configured"
    assert "ingest" in message, "must say how to fix it"


@pytest.mark.skipif(
    not os.environ.get("OPENAI_API_KEY"),
    reason="needs a real OPENAI_API_KEY; OpenAIEmbedding is otherwise only seen by mocks",
)
@pytest.mark.parametrize("model_name", _openai_models())
def test_openai_embedding_dimensions_match_the_api(model_name):
    """_KNOWN_DIMS is hand-maintained, so verify it against what the API returns.

    A wrong entry here does not raise: ingest would write vectors of one width
    while `dimensions` reports another, and the mismatch only shows up later as
    bad retrieval. The unit suite mocks the client, so this is the only place
    the table is checked against reality.
    """
    from methodos.providers.embedding_openai import _KNOWN_DIMS, OpenAIEmbedding

    provider = OpenAIEmbedding(model_name=model_name)
    vectors = provider.embed(["a short probe sentence for dimensionality"])

    assert len(vectors) == 1
    assert len(vectors[0]) == _KNOWN_DIMS[model_name], (
        f"_KNOWN_DIMS says {model_name} is {_KNOWN_DIMS[model_name]}d, "
        f"API returned {len(vectors[0])}d"
    )
    assert provider.dimensions == len(vectors[0]), (
        "declared dimensions must match what embed returns"
    )


def _first_mention(text: str, method_name: str) -> int | None:
    """Index where `method_name` is first referred to, or None.

    Matches on the leading word only ("SWOT", "Porter", "PESTEL"): models write
    "Porter's Five Forces", "the Five Forces model" or just "Porter's", and an
    exact-name search would miss all but the first. Trailing possessives and
    punctuation are stripped so "Porter's" and "Porter" both hit.
    """
    token = method_name.split()[0].removesuffix("'s").strip(".,:;'\"").lower()
    idx = text.lower().find(token.lower())
    return None if idx < 0 else idx


@pytest.mark.skipif(
    os.environ.get("METHODOS_INTEGRATION_LLM") != "1",
    reason="needs a reachable LLM backend; set METHODOS_INTEGRATION_LLM=1 to run",
)
def test_real_llm_leads_with_the_reranked_top_not_the_most_similar(
    real_index, real_embedding, real_reranker
):
    """The behavioural half of the `{ranking_basis}` change.

    `render_explain_prompt` tells the model the list is ordered by cross-encoder
    relevance and that the printed similarity is *not* the sort key. That text
    exists to stop a model from "correcting" the order back to similarity. The
    unit suite pins that the sentence renders; only a real completion can show
    whether a model acts on it.

    The proxy is which method the explanation introduces first. It is a weak
    signal by construction — but a stable one, because models walk a numbered
    list in the order they are given it, and it fails in exactly the case worth
    catching: an explanation that opens with the highest-*similarity* candidate
    after the reranker deliberately demoted it.

    Non-deterministic wording, so nothing is asserted about content.

    First passed on 2026-10-09 against anthropic/claude-opus-5 (#22), after
    months of only failing at the litellm call. Re-run it when the model
    changes: whether a model honours the order is a property of the model.
    """
    # Same query as scripts/verify_explain.py, and for the same reason: at
    # top_k=3 the reranker puts SWOT (sim 0.526) above PESTEL (0.609) and the
    # Risk Matrix (0.527), with Porter's (0.562) reranked out, so the prompt
    # genuinely shows a top entry that is less similar than the ones under it.
    query = "internal strengths and weaknesses vs external opportunities and threats"
    settings = Settings()
    result = search(
        query=query,
        embedding=real_embedding,
        llm=make_llm(settings),
        chroma_path=real_index,
        top_k=3,
        reranker=real_reranker,
    )

    top, rest = result.candidates[0], result.candidates[1:]
    assert rest, "need at least two candidates for an ordering to exist"
    # Precondition, not the thing under test: without a similarity/rerank
    # conflict the model is never asked to trust the reranked order, and the
    # assertion below would pass for the wrong reason. `test_rerank_rescues_*`
    # pins that such conflicts exist at all; this one needs one specifically.
    assert any(c.similarity > top.similarity for c in rest), (
        f"query {query!r} no longer produces a rerank/similarity conflict — "
        f"{[(c.id, round(c.similarity, 3), round(c.rerank_score or 0, 2)) for c in result.candidates]}. "
        "Pick a query where the reranker promotes a lower-similarity method."
    )

    explanation = result.explanation
    assert explanation is not None and explanation.strip()

    top_at = _first_mention(explanation, top.name)
    assert top_at is not None, (
        f"explanation never mentions the top-ranked {top.name}: {explanation[:300]!r}"
    )
    for other in rest:
        other_at = _first_mention(explanation, other.name)
        if other_at is None:
            continue
        assert top_at < other_at, (
            f"explanation leads with {other.name} (sim {other.similarity:.2f}) "
            f"instead of the reranked top {top.name} (sim {top.similarity:.2f}, "
            f"rerank {top.rerank_score:+.2f}) — the model appears to be sorting "
            f"by similarity: {explanation[:300]!r}"
        )
