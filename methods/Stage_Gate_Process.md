# Stage-Gate Process

Many organisations are good at starting new things and bad at stopping them.
A promising idea gets its whole budget, a team is assembled, and from then on
the project carries on by default: nobody is asked to decide again whether it
still deserves the money and the people it is using. The Stage-Gate process
replaces that single, early decision with a series of smaller ones.

The way from idea to launch is cut into **stages** — periods of work in which
the team gathers the evidence and builds what the next decision needs. Between
the stages sit **gates**: meetings at which a fixed group of decision-makers,
the *gatekeepers*, looks at the project against criteria that were known
before the meeting and reaches one of four decisions:

| Decision | Meaning |
|---|---|
| **Go** | The project continues; the money, people and date for the next gate are committed now |
| **Kill** | The project stops; its remaining resources return to the pool |
| **Hold** | The project is sound but loses out to better ones for the moment; it waits |
| **Recycle** | The evidence is not good enough to decide; the team redoes part of the stage |

The essential point is that a *Go* only releases what the next stage needs.
Money and staff are committed in instalments, so the stake is smallest when
the uncertainty is largest, and stopping a project is a planned outcome of a
meeting that was going to happen anyway.

The process was described by Robert G. Cooper in *Business Horizons* (1990) and in his
book *Winning at New Products* (first edition 1986); both are cited here
bibliographically. Cooper's own overview on the Stage-Gate International
website (read for this entry) names five stages after an idea-finding phase —
concept, business case, development, testing and validation, launch — each
preceded by a gate with three parts: the deliverables from the previous stage,
the criteria, and the outputs (decision, resources, deliverables and date of
the next gate). Earlier phased approval schemes, for example NASA's phased
project planning in the 1960s, separated phases with reviews too, but paid
little attention to the market; Cooper's version puts market evidence and the
go/kill decision on resources at every gate. Public administrations use related checkpoints: the UK
government's gate reviews (Gate 0 to Gate 5) give independent assurance
before a major project passes a decision point, but the decision itself stays
with the body that holds the budget.

## When to use

- New products, services or programmes are started regularly and almost none
  is ever cancelled, so weak projects tie up money and staff that stronger
  ones need
- A funding body — a board, an innovation fund, a public office
  — wants to release money in tranches tied to evidence instead of granting
  the full amount at the start
- Several initiatives compete for the same people and budget, and the same
  decision-makers should judge all of them with the same questions
- The work is expensive enough that committing all of it on the strength of
  an early idea would be reckless

## When *not* to use

- The question is whether anyone wants the idea at all, and the cheapest way
  to find out is a quick real-world trial with a few people — use
  [Build-Measure-Learn](Build_Measure_Learn.md). Stage-Gate decides *whether
  to keep funding* a project; such trials can be the work done inside one of
  its stages
- A running project needs to know whether it is late or over its budget
  against the plan — use [Earned Value Management](Earned_Value_Management.md)
- You have a list of candidate projects and only need to put them in order —
  use [Cost of Delay / WSJF](Cost_of_Delay_WSJF.md),
  [RICE Scoring](RICE_Scoring.md) or a
  [Weighted Decision Matrix](Weighted_Decision_Matrix.md). Their scores can
  feed a gate, but they release nothing in stages
- One concrete question has to be answered in a few days with a prototype —
  use a [Design Sprint](Design_Sprint.md)
- The project is decided and the task is to schedule its activities — use a
  [Gantt Chart](Gantt_Chart.md)
- The problem is an internal rule or approval that no longer serves anyone —
  that is [Kill a Stupid Rule](Kill_a_Stupid_Rule.md); Stage-Gate adds
  decision points, it does not remove them
- The work is small, cheap and quick to reverse: a gate meeting would cost
  more than the decision is worth

## Facilitation outline

**Designing the process (one or two workshops of 2–3 hours, with the future
gatekeepers)**

1. (30 min) Decide which projects go through the process — for example
   everything above a set budget or staff effort — and how many gates each
   size of project needs. Small projects can run with two or three gates.
2. (45 min) Name the gatekeepers for each gate. They must be the people who
   control the money and staff for the next stage; otherwise a *Kill* has no
   effect.
3. (60 min) Write the criteria. Use two kinds:
   - **Must-meet** questions answered yes or no (fits our mandate, legally
     possible, someone is responsible). One *no* stops the project
   - **Should-meet** questions scored, for example 0–10 (benefit for the
     target group, strength of the evidence, cost against expected return,
     risk). Agree a threshold before any project is scored
4. (30 min) For each gate, list the few pieces of evidence the team must
   bring — not a document template — and fix how long before the meeting they
   must be sent.

**A gate meeting (60–90 min per project)**

1. (5 min) The chair restates the decision to be taken and the four possible
   outcomes.
2. (15 min) The project team presents the evidence it was asked for, nothing
   more.
3. (20 min) Questions from the gatekeepers. The team then leaves the room or
   the call.
4. (15 min) Each gatekeeper scores the should-meet criteria on their own;
   the scores are compared and large differences discussed.
5. (15 min) Decision: *Go*, *Kill*, *Hold* or *Recycle*. With a *Go*, agree in
   the same meeting the money, the people, the evidence required and the date
   of the next gate.
6. (5 min) The decision and its reasons are written down and given to the
   team the same day.

**Portfolio review (once or twice a year, 2–3 hours)**

Look at all projects between gates together: are the resources going to the
right ones, and are there projects on *Hold* that should now be killed?

## Common pitfalls

- **Gates that never close.** If almost every project passes every gate, the
  process only adds paperwork. Track the share of *Kill* and *Hold*
  decisions, and ask why it is so low
- **Gatekeepers without resources.** A committee that can only recommend
  cannot stop anything. Put the budget holder in the room
- **Document factories.** Long business-case templates replace judgement with
  page counts. Ask for the few facts the decision depends on
- **Criteria changed in the meeting.** Moving the bar for a favoured project
  undermines every later decision. Change criteria between rounds, never
  during one
- **Kills without learning.** Record why a project stopped, and thank the
  team; otherwise people learn to hide bad news until the money is spent
- **A rigid sequence for fluid work.** For software or exploratory work, keep
  the gates as funding decisions but let the team work in short cycles
  within each stage; Cooper's later versions combine gates with such cycles
- **Waiting for the meeting.** If gates are only held quarterly, projects
  idle. Schedule gate dates when the previous *Go* is given

## See also

- [Build-Measure-Learn](Build_Measure_Learn.md) — a quick real-world trial to see whether anyone wants the idea
- [Earned Value Management](Earned_Value_Management.md) — whether a running project is late or over budget against its plan
- [Cost of Delay / WSJF](Cost_of_Delay_WSJF.md), [RICE Scoring](RICE_Scoring.md), [Weighted Decision Matrix](Weighted_Decision_Matrix.md) — putting a list of options in order
- [Design Sprint](Design_Sprint.md) — answering one question with a prototype in a few days
- [Gantt Chart](Gantt_Chart.md) — scheduling the activities of a decided project
- [Kill a Stupid Rule](Kill_a_Stupid_Rule.md) — removing internal rules that no longer help
- [Cooper, R. G. *The Stage-Gate Model: An Overview*. Stage-Gate International](https://www.stage-gate.com/blog/the-stage-gate-model-an-overview/)
- [Wikipedia: Phase-gate process](https://en.wikipedia.org/wiki/Phase-gate_process)
- [UK Government (NISTA): Gate Review 0 — Strategic Assessment](https://www.gov.uk/government/publications/gate-review-0-strategic-assessment)
- Cooper, R. G. (1990). Stage-gate systems: a new tool for managing new products. *Business Horizons* 33(3), 44–54 (bibliographic)
- Cooper, R. G. (2008). Perspective: The Stage-Gate idea-to-launch process — update, what's new, and NexGen systems. *Journal of Product Innovation Management* 25(3), 213–232 (bibliographic)
- Cooper, R. G. *Winning at New Products*, first edition 1986 (bibliographic)
