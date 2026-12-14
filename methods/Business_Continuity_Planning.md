# Business Continuity Planning (with Business Impact Analysis)

Business continuity planning prepares an organisation for the day something it
depends on is suddenly gone: the case-management system, the building, the
outside provider that runs payroll, or the handful of people who know how a
procedure works. It does not ask how likely that is. It assumes the loss has
happened and asks how the services that matter keep working, at a reduced but
acceptable level, until normal operation returns.

The core of the method is the **business impact analysis (BIA)**. For each
service you ask what happens if it stops for one hour, one day, three days, two
weeks, and where the damage becomes unacceptable: to the people served, to
safety, to legal duties, to money, to trust. Two figures come out of it:

| Figure | Question it answers |
|---|---|
| Maximum tolerable downtime (also called maximum tolerable period of disruption, MTPD) | How long can this service be interrupted before the consequences are no longer acceptable? |
| Recovery time objective (RTO) | By when must the service, or an emergency version of it, be running again? It has to be shorter than the maximum tolerable downtime, leaving room for noticing the problem and deciding to act. |

Many guides add a third figure for data, the recovery point objective (how
much recent data may be lost), and a minimum service level for the emergency
mode (for example: only enrolments and urgent certificates, nothing else).

The rest of the method follows from those figures: what each critical service
depends on, what staff do while a dependency is missing, how it is brought back,
and whether any of that works when it is tried.

## Background

Business continuity planning is closely related to IT disaster recovery but
wider: restoring the computer systems is not the same as continuing to serve
people while they are down. Today the requirements for a business
continuity management system are set out in the international standard ISO
22301:2019 (*Security and resilience: Business continuity management systems,
Requirements*); the standard itself is sold by ISO and is not freely readable.

Two practical guides describe how to do the work:

- The German Federal Office for Information Security (BSI) publishes
  **BSI-Standard 200-4 Business Continuity Management** (2023) free of charge.
  It is written for public administrations and companies alike and offers
  three stages, from a "reactive" minimum that an organisation can set up
  quickly to a full system aligned with ISO 22301. It tells analysts to assume
  the complete failure of a process, whatever its cause, and to collect at
  least four kinds of resources per process: IT, personnel, infrastructure such
  as buildings, and services and supplies from outside. It also describes a
  ladder of exercises from a desk check of a plan to full staff exercises and
  technical tests.
- The **Business Continuity Institute's Good Practice Guidelines** (edition
  7.0) organise the field into six professional practices, among them
  analysis, solutions design and validation. They are available to BCI members
  and for purchase.

The US NIST Special Publication 800-34 Rev. 1 covers similar ground for
information systems: how to work out which systems are needed first and how
to plan for running without them.

## Business Continuity Planning and its neighbours

- **[Risk Matrix](Risk_Matrix.md)**, **[Bowtie Analysis](Bowtie_Analysis.md)**
  and **[FMEA](FMEA.md)** rate threats and look for ways to prevent them or
  limit their harm. Continuity planning starts where they stop: the outage has
  happened despite every precaution, and the service still has to work. Many
  organisations do both; a risk register says what to protect, a continuity
  plan says how to carry on.
- **[Pre-Mortem](Pre_Mortem.md)** imagines that a *project* has failed, to
  find weaknesses in a plan before committing to it. Continuity planning is
  about running services, not delivering a project.
- **[Scenario Planning](Scenario_Planning.md)** explores several long-term
  futures to test a strategy over years. Continuity planning deals with abrupt
  interruptions measured in hours, days and weeks.
- **[Skills Matrix](Skills_Matrix.md)** and **[Job Shadowing](Job_Shadowing.md)**
  build up a second person who can do a task. In continuity planning the one
  indispensable colleague is only one dependency among several; when the
  analysis finds one, a skills matrix or job shadowing is often the remedy.
- **[Kraljic Matrix](Kraljic_Matrix.md)** sorts what an organisation buys by
  supply risk and cost. Continuity planning asks what to do on the day a
  particular provider stops delivering.
- **[After Action Review](After_Action_Review.md)** looks back after an
  incident or an exercise. It is the natural way to evaluate a continuity
  exercise, and its findings feed the next version of the plan.

## When to use

- A service must not stop for long, by law or because people depend on it:
  benefits, care, schools, utilities, payroll
- An organisation depends on one system, one site or one provider and has
  never thought through what happens if it disappears
- A recent outage, a cyber attack on a similar organisation or an epidemic has
  shown that the organisation would be improvising
- A regulator, insurer, funder or board asks for evidence of preparedness, and
  you want the evidence to reflect a real capability
- Before a major change in IT or premises, to know which services need a
  fallback during the move

## When *not* to use

- **To decide which threats deserve money.** That is a risk assessment; use a
  [Risk Matrix](Risk_Matrix.md) or [Bowtie Analysis](Bowtie_Analysis.md).
- **When the emergency is already under way.** Then crisis management comes
  first; plan for continuity afterwards, using what you learned.
- **To fix one fragile procedure.** If the problem is a single step that keeps
  failing, mistake-proofing or a root-cause analysis is quicker.
- **When nobody will own the plan afterwards.** A plan without an owner, an
  update cycle and a rehearsal date is not worth writing.

## Facilitation outline

The full method is a programme of several sessions over weeks or months. A
small organisation, a school office or a single department can do a useful
first round in three sessions.

**Session 1: critical services and impact analysis (3 hours)**

1. (20 min) List the services the unit provides to the outside world and to
   other units. Use the names people outside would recognise, not the names
   of systems.
2. (30 min) Agree the impact categories and the time steps you will use, for
   example 4 hours, 1 day, 3 days, 1 week, 1 month, and what "serious" and
   "unacceptable" mean in each category (harm to people, legal duties, money,
   reputation).
3. (80 min) For each service, walk along the time steps: if it stopped
   completely at the worst moment of the year, what would happen? Ask the
   people who do the work, not only their managers. Mark where the impact
   becomes unacceptable: that is the maximum tolerable downtime.
4. (30 min) Set a recovery time objective for each service, shorter than the
   maximum tolerable downtime, and a minimum service level for emergency mode.
   Sort the services by recovery time: these are your critical services.
5. (20 min) Check the result against the calendar. A service that can wait a
   week in July may have a tolerance of hours in the week certificates or
   salaries are due.

**Session 2: dependencies (2 hours)**

1. (90 min) For each critical service, list what it needs to run, under four
   headings: people (who, with which knowledge and access rights), IT and
   data, premises and equipment, and outside providers and supplies. Note
   for each whether there is an alternative and how quickly it could be used.
2. (30 min) Mark single points of failure: a dependency with no alternative
   and a recovery time longer than the service's target.

**Session 3: workarounds and recovery (2 to 3 hours, then writing time)**

1. (60 min) For each single point of failure, agree a workaround that keeps
   the service at its minimum level: paper forms, a partner site, a second
   provider, a deputy with prepared access, a reduced opening schedule.
2. (45 min) Sketch the recovery steps: who declares the emergency, who
   decides, who informs staff and the public, in which order things are
   restored, and how data entered on paper is brought back into the system.
3. (15 min) Name an owner for each plan and set a date for the first exercise.

**Afterwards: exercise and maintain**

- Start small: walk through one plan at a table with the people who would use
  it (60 to 90 minutes), asking at each step "could we really do this, with
  what we have today?" Progress to timed exercises, an unannounced call-out
  test, or a real restore from backup.
- Review every exercise with an [After Action Review](After_Action_Review.md)
  and fix the plan within weeks, not at the next audit.
- Repeat the impact analysis when services, systems, premises or providers
  change, and at least once a year.

## Common pitfalls

- **The plan in the drawer.** A binder that was written for one occasion,
  never rehearsed and never updated is worse than no plan, because it gives
  leaders the feeling that the matter is handled. Contact lists go stale within
  months, and the plan itself may be stored on the server that is down.
- **Paperwork for the auditor.** When the goal is a certificate or a clean
  audit finding, effort goes into templates and policy wording rather than
  into whether staff could actually run the service without its system. Judge
  the work by exercises, not by page count.
- **Scenarios that are too narrow.** Plans written for the last crisis (a fire,
  then a pandemic, then ransomware) miss the next one. Plan for the loss of a
  dependency, whatever its cause: no building, no IT, no staff, no provider.
  Then check combinations: an epidemic takes people *and* the provider's
  people at the same time.
- **Everything is critical.** Each department rates its own services as
  indispensable. Ask what would actually happen after a day, and have the
  leadership confirm the final order.
- **Asking only managers.** The workarounds that function are known by the
  people who do the work, including the informal ones nobody has written down.
- **Forgetting the way back.** Restoring a system is not the end; the backlog,
  the data recorded on paper and the people exhausted by emergency mode all
  need a plan too.
- **Assuming providers will be fine.** A contract that promises availability
  does not mean the provider has a continuity plan of its own. Ask, and
  include key providers in exercises.

## See also

- [After Action Review](After_Action_Review.md): evaluating an exercise or a
  real disruption
- [Skills Matrix](Skills_Matrix.md): when the analysis shows that a task rests
  on one person
- [Risk Matrix](Risk_Matrix.md) and [Bowtie Analysis](Bowtie_Analysis.md):
  rating and preventing the threats themselves
- [BSI-Standard 200-4 Business Continuity Management](https://www.bsi.bund.de/SharedDocs/Downloads/DE/BSI/Grundschutz/BSI_Standards/standard_200_4.html)
  (German Federal Office for Information Security, 2023; free PDF, in German)
- [Business Continuity Institute: Good Practice Guidelines, edition 7.0](https://www.thebci.org/certification-training/good-practice-guidelines.html)
  (for members and for purchase)
- [NIST SP 800-34 Rev. 1: Contingency Planning Guide for Federal Information Systems](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final)
- ISO 22301:2019, *Security and resilience: Business continuity management
  systems, Requirements* (International Organization for Standardization)
- [Wikipedia: Business continuity planning](https://en.wikipedia.org/wiki/Business_continuity_planning)
