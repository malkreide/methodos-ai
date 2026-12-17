# Tabletop Exercise

A tabletop exercise tests an emergency procedure by talking it through before
it is ever needed. The people who would carry the procedure meet around a
table. A facilitator describes an invented but believable incident and lets it
unfold in steps: "It is 10:15. A parent calls the office: her son has not come
home from the excursion." Every few minutes a new development arrives, and the
participants say, in turn, what they would do, whom they would call and what
they would decide at that moment. Nothing is switched off and nobody is
evacuated. What the exercise produces is a list of places where the plan was
silent, contradictory or unknown to the people who are supposed to follow it,
and a debrief that turns that list into changes.

In German the format is often called a *Planspiel-Übung* or a *Stabsübung am
Tisch*.

## Background

Exercises built around a scenario come from military and civil-protection
planning, and the tabletop format is the lightest of them. Three freely
available guides describe it:

- **NIST Special Publication 800-84** (*Guide to Test, Training, and Exercise
  Programs for IT Plans and Capabilities*, Grance et al., 2006) distinguishes
  tabletop exercises, which are discussion only, from functional exercises, in
  which staff carry out their tasks in a simulated environment. It describes
  the tabletop format in four phases (design, development, conduct,
  evaluation), names two staff roles, a facilitator and a data collector, and
  ends each exercise with an immediate debrief ("hotwash") and an after-action
  report that the plan owner uses to update the plan.
- **The Homeland Security Exercise and Evaluation Program (HSEEP)** doctrine of
  the US Federal Emergency Management Agency (revised 2020) lists the tabletop
  exercise among the discussion-based exercises, next to seminars, workshops
  and games. It describes a scenario presented at a simulated time, a list of
  problems the facilitator puts to the group, a no-fault atmosphere, and an
  improvement plan as the result. It recommends a progressive programme in
  which discussion comes before exercises with real deployments.
- **CISA Tabletop Exercise Packages** from the US Cybersecurity and
  Infrastructure Security Agency are ready-made kits with scenarios, discussion
  questions, facilitator and participant material, and a feedback form, for
  threats from ransomware to severe weather.

The World Health Organization's *Simulation Exercise Manual* (2017) covers the
same family of exercises for public-health emergencies.

## Tabletop Exercise and its neighbours

- **[Business Continuity Planning](Business_Continuity_Planning.md)** writes
  the plan: which services must keep running, for how long they may stop, and
  what staff do instead. A tabletop exercise does not write a plan; it takes
  one that exists and finds out whether people could follow it. It is the
  usual first rehearsal of a continuity plan.
- **[After Action Review](After_Action_Review.md)** looks back on something
  that happened, including a real incident or a live drill. The debrief at the
  end of a tabletop exercise uses the same questions, but the event being
  reviewed was invented.
- **[Pre-Mortem](Pre_Mortem.md)** imagines that a *project* has already failed
  and asks why, before the project starts. A tabletop exercise is about an
  emergency response, and it plays the incident forward in time instead of
  explaining a failure backwards.
- **[Scenario Planning](Scenario_Planning.md)** develops several long-term
  futures to test a strategy over years. A tabletop scenario covers hours or
  days of one incident.
- **[Red Team Review](Red_Team_Review.md)** has a group attack a plan or a
  proposal on paper to find its weak points. In a tabletop exercise the people
  who would carry out the plan play their own roles, and the gaps show up in
  what they say they would do.
- **[Bowtie Analysis](Bowtie_Analysis.md)** maps which precautions prevent an
  incident and which limit its harm. A tabletop exercise checks whether the
  people behind those precautions would act on them in time.

## When to use

- An emergency or incident procedure exists on paper but has never been
  rehearsed by the people named in it
- The plan has changed, new people have taken on roles in it, or the
  organisation has merged or moved
- A similar organisation has just been hit by an incident and leaders want to
  know whether they would fare better
- Several services or agencies would have to work together in an emergency
  and have never done so
- As a step before a live drill or a full-scale exercise, so that the live
  exercise does not fail on questions a conversation could have settled

## When *not* to use

- **When there is no plan yet.** Write it first, for example with
  [Business Continuity Planning](Business_Continuity_Planning.md); an exercise
  without a plan can only show that nothing is agreed.
- **To prove that something technical works.** Whether the backup can be
  restored or the alarm reaches every room has to be tested for real.
- **To train a skill that has to be done by hand,** such as first aid or using
  a fire extinguisher. That needs practice, not discussion.
- **As an assessment of individuals.** If people expect to be graded, they
  give the textbook answer and hide what they do not know.

## Facilitation outline (2 to 3 hours, plus preparation)

**Preparation (two to four weeks before)**

1. Choose one procedure and two or three questions the exercise should answer,
   for example: "Does everyone know who leads in the first hour?" and "Would
   we reach the parents and the police within fifteen minutes?"
2. Invite the people who would actually act, at the level that would actually
   decide. Ask a colleague to take notes throughout; this role is separate from
   the facilitator.
3. Write a short, plausible scenario that fits the organisation, and break it
   into six to ten developments with a clock time each. Include one or two
   complications that the plan does not cover well, such as the head being
   away, the phones being down or a journalist calling.

**Session**

1. (15 min) Opening. Explain the purpose, the scenario's time frame and the
   ground rules: this tests the plan, not the people; answer as you would
   really act today, with the resources you really have; anything said stays
   in the room except the findings.
2. (90 to 120 min) Play the scenario. Read out each development and ask the
   people concerned what they would do now, whom they would inform and what
   they need from others. Ask follow-up questions: "Where is that number?",
   "Who replaces you if you are away?", "How long would that take?" Let the
   group discover gaps rather than pointing them out. The note-taker records
   each gap, each contradiction and each open question, with the time in the
   scenario at which it surfaced.
3. (30 min) Debrief straight away. What went well, what was unclear, what
   surprised people? Read back the note-taker's list and sort the items into
   changes to the plan, missing information, missing equipment and training
   needs.
4. (15 min) Agree an owner and a date for each change, and a date for
   rerunning the exercise or moving on to a live drill.

**Afterwards**

- Send a short report within two weeks: scenario, participants, findings and
  agreed changes.
- Update the plan, the contact lists and the induction material, and tell
  everyone named in the plan what changed.

## Common pitfalls

- **A Hollywood scenario.** A scenario that is spectacular or implausible makes
  people argue about whether it could happen instead of answering what they
  would do. Ordinary incidents test plans better.
- **The textbook answer.** When superiors are present, people describe what
  the plan says rather than what they would really do. Ask for the concrete
  step, the concrete phone number, the concrete person.
- **The facilitator fixes the plan on the spot.** The exercise is for finding
  gaps; long design discussions belong in the follow-up work.
- **Too many developments.** If the group never finishes discussing one
  development before the next arrives, the exercise becomes a race and the
  notes stay thin.
- **No follow-through.** A report that nobody acts on teaches participants that
  the exercise was a formality. The changes, and the rerun, are the point.
- **Testing only the leaders.** In many incidents the first minutes are
  handled by whoever answers the phone. Include them.

## See also

- [Business Continuity Planning](Business_Continuity_Planning.md): writing the
  plan that the exercise tests
- [After Action Review](After_Action_Review.md): the structure of the debrief
- [Bowtie Analysis](Bowtie_Analysis.md): mapping prevention and response
  measures for one incident
- [NIST SP 800-84: Guide to Test, Training, and Exercise Programs for IT Plans and Capabilities](https://csrc.nist.gov/pubs/sp/800/84/final)
  (Grance, Nolan, Burke, Dudley, White and Good, 2006)
- [FEMA: Homeland Security Exercise and Evaluation Program (HSEEP)](https://www.fema.gov/emergency-managers/national-preparedness/exercises/hseep)
  (doctrine revised 2020)
- [CISA Tabletop Exercise Packages](https://www.cisa.gov/resources-tools/services/cisa-tabletop-exercise-packages)
- [World Health Organization: Simulation Exercise Manual (2017)](https://www.who.int/publications/i/item/WHO-WHE-CPI-2017.10)
