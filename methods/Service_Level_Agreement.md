# Service Level Agreement (SLA)

A service level agreement is a written arrangement between a service provider
and the people who use the service. It states which services are offered,
what level of service users can expect in measurable terms (how quickly a
request is acknowledged and resolved, at which hours the service can be
reached, how much of the time a system is available), what each side has to
contribute, how results are reported, and when the arrangement is reviewed.
The provider can be an outside company or a unit of the same organisation: an
IT support team, a caretaking service, central purchasing, a payroll centre.

The document is the visible result. The method is the work that leads to it:
finding out what users actually need, checking what the provider can deliver
with its resources, agreeing a small number of targets both sides accept, and
then measuring and discussing them at regular intervals. An agreement that the
provider writes alone and hands down is a service catalogue, not an agreement,
and users rarely feel bound by it.

## Background

Service level agreements became common in the late 1980s in telecommunications
and in corporate data centres, where business units wanted to know what they
were paying their IT departments for. *Service level management*, the
practice of negotiating, monitoring and reviewing such agreements, was later
described in the IT Infrastructure Library (ITIL) and in the service
management standard ISO/IEC 20000. ITIL distinguishes the SLA with the
customer from *operational level agreements* (OLAs) between internal teams
that support it and from *underpinning contracts* with outside suppliers.
Sturm, Morris and Jander's *Foundations of Service Level Management* (2000)
is an early book-length treatment.

Outside IT, the same structure is used whenever one organisation buys an
ongoing service from another. In England, many local authorities offer schools
their HR, finance, ICT and maintenance services through yearly SLAs that state
what each service covers, what it costs and which standards of performance
schools can expect; the Department for Education's buying guidance for schools
advises including an SLA and measurable performance indicators in contracts
for ongoing support and reviewing them with the supplier at regular meetings.

## Typical contents

| Part | What it says |
|---|---|
| Services | What is offered, and just as important, what is not |
| Hours | When the service can be reached, and what happens outside those hours |
| Categories | Types or degrees of request (for example: "teaching cannot go on", "one person affected", "request for something new"), each with its own targets |
| Targets | For each category a few measurable promises: time to first response, time to resolution, availability, delivery date |
| Users' part | How requests are made, which information they need, access to rooms and devices, who may order what |
| Reporting | Which figures are collected, by whom, how often and in what form |
| Review | Who meets when to compare results with targets, and how the agreement is changed |
| Escalation | Whom to turn to when a target is missed or a case does not fit |

Contracts with outside suppliers usually add consequences for missed targets,
such as service credits or a right to terminate. Internal agreements seldom
do; their force comes from the reports and the review meeting.

## Service Level Agreement and its neighbours

- **[RACI Matrix](RACI_Matrix.md)** and **[DACI Matrix](DACI_Matrix.md)**
  settle who is responsible for which task or decision inside a piece of work.
  An SLA settles what one party delivers to another and to what standard.
- **[Kano Model](Kano_Model.md)** sorts features by how they affect
  satisfaction. It can help decide which targets matter to users, but it does
  not produce an agreement.
- **[Cost of Delay / WSJF](Cost_of_Delay_WSJF.md)** and the
  **[Eisenhower Matrix](Eisenhower_Matrix.md)** order a pile of work by value
  or urgency. An SLA fixes in advance, for recurring requests, which category
  gets which response time.
- **[Kanban Board](Kanban_Board.md)** makes the flow of requests visible and
  limits work in progress. It is often how a support team keeps track of the
  times an SLA promises.
- **[Process Behavior Chart](Process_Behavior_Chart.md)** shows whether a
  change in the monthly figures is real or noise, which is useful when
  reading SLA reports.
- **[Total Cost of Ownership](Total_Cost_of_Ownership.md)** compares what
  options cost over their lifetime before a purchase. An SLA defines what an
  ongoing service must deliver.

## When to use

- Users and provider of a recurring service disagree about whether it is good
  enough, and nobody can point to what was promised
- A support or maintenance team cannot keep up and needs an agreed basis for
  deciding which requests to handle first and which can wait
- A service is to be outsourced, re-tendered or brought back in-house, and its
  expected performance has to be described before offers are compared
- A central service is set up for several units (schools, departments,
  branches), each with different expectations
- An outside contractor's performance is disputed and there are no agreed
  measures to check it against

## When *not* to use

- **When the real problem is far too few staff.** An agreement makes the gap
  visible; it does not close it. Settle resources first or set targets the
  current team can really meet.
- **For a one-off job.** A project with a defined end needs a scope and a
  plan, not standing service levels.
- **When the relationship is small and good.** Two people who talk every week
  do not need a twelve-page document.
- **As a weapon.** If the agreement is drafted to win an argument, the other
  side will meet its letter and nothing more.

## Facilitation outline (two to three workshops over four to eight weeks)

**Preparation**

1. Collect what exists: request logs, complaint letters, current contracts,
   staff numbers and working hours of the provider. If there is no data on
   how long requests take today, start recording it now; even four weeks help.
2. Invite a small working group: two or three representatives of the users
   (for schools, for example, a head, a teacher and a secretary), the head of
   the service and someone who does the daily work.

**Workshop 1: needs and categories (3 hours)**

1. (30 min) Each side describes a recent case that went badly and one that
   went well. Note what users expected and what the provider could do.
2. (60 min) List the services actually provided, and mark which are missing
   or provided only informally.
3. (60 min) Agree three or four categories of request with plain examples for
   each. Ask users: "What happens to your work if this is not fixed for a day?
   For a week?"
4. (30 min) Collect draft targets per category from both sides, without
   settling them yet.

**Between workshops**

- The provider checks the draft targets against its records and capacity and
  states what each would require. A short written draft of the whole
  agreement goes to the working group.

**Workshop 2: targets, duties and reporting (3 hours)**

1. (60 min) Settle the targets category by category. Where users want more
   than the provider can give, put the cost of closing the gap on the table
   and decide: more resources, a lower target, or fewer services.
2. (45 min) Write down the users' part: one channel for requests, what
   information to give, access arrangements.
3. (45 min) Choose no more than five to eight measures to report, decide who
   collects them, and fix the review dates.
4. (30 min) Agree how the agreement is approved and how all users learn about
   it.

**Running it**

- Report results on the agreed dates, with a short note on any missed target.
- Hold the first review after three months, then once or twice a year. Change
  targets that turned out unrealistic or irrelevant instead of ignoring them.

## Common pitfalls

- **Measuring the clock, not the result.** If only the first response is
  timed, a quick automatic reply meets the target while the fault stays.
  Measure resolution, and ask users now and then whether they were helped.
- **Average figures that hide the worst cases.** "Average resolution 1.5
  days" can include a school that waited three weeks. Report the share of
  requests within target, and look at the longest ones.
- **Targets nobody can meet.** A promise made under pressure in the
  workshop and broken every month destroys trust faster than having none.
- **Forgetting the users' side.** Many delays come from incomplete requests
  or locked rooms. If the agreement does not say what users must do, the
  provider takes the blame for all of it.
- **Signed and filed.** Without reports and reviews the agreement is
  forgotten within a year and the old complaints return.
- **Too long.** A document that lists every possible request is never read.
  Keep it to a few pages and refer to detail in an appendix.

## See also

- [RACI Matrix](RACI_Matrix.md): who does what inside the provider's own work
- [Kanban Board](Kanban_Board.md): tracking requests against the agreed times
- [Process Behavior Chart](Process_Behavior_Chart.md): reading the monthly
  figures
- [Principled Negotiation](Principled_Negotiation.md): negotiating targets
  with an outside supplier
- [Wikipedia: Service-level agreement](https://en.wikipedia.org/wiki/Service-level_agreement)
- [IT Process Wiki: Service Level Management](https://wiki.en.it-processmaps.com/index.php/Service_Level_Management)
  (ITIL process description, Stefan Kempter)
- [GOV.UK: Buying for schools, writing contracts and managing a contract](https://www.gov.uk/guidance/buying-procedures-and-procurement-law-for-schools/writing-contracts-and-managing-a-contract)
  (Department for Education)
- [London Borough of Merton: Services for schools](https://merton.gov.uk/education-and-learning/schools/services-for-schools/overview)
  (an example of a council's yearly service level agreements for schools)
- Rick Sturm, Wayne Morris and Mary Jander, *Foundations of Service Level
  Management*, Sams, 2000
