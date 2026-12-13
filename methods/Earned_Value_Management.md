# Earned Value Management (EVM)

A spending report tells you how much money has left the project. It does not
tell you what that money has bought. Earned Value Management puts three
figures side by side at every reporting date, all in the same currency:

- **Planned value (PV)** — the budget of the work that, according to the
  plan, should be finished by now
- **Earned value (EV)** — the budget of the work that actually *is* finished,
  credited by rules agreed in advance
- **Actual cost (AC)** — what has really been spent on that work

From these follow two gaps and two ratios:

| | Formula | Reads as |
|---|---|---|
| Cost variance | CV = EV − AC | negative: the finished work cost more than its budget |
| Schedule variance | SV = EV − PV | negative: less work finished than planned by now (in money, not days) |
| Cost performance index | CPI = EV / AC | 0.8: every franc or dollar spent buys 80 cents of planned work |
| Schedule performance index | SPI = EV / PV | 0.9: 90 % of the work planned for this date is done |

The simplest forecast of the final cost is the total budget divided by the
CPI (EAC = BAC / CPI), which assumes the cost efficiency so far will continue.
It is a starting point for a discussion, not a prediction to be signed.

The method was formalised by the US Department of Defense in 1967 as the
Cost/Schedule Control Systems Criteria (C/SCSC). Industry took over the
criteria in the 1990s; they now live in the standard ANSI/EIA-748 (*Earned
Value Management Systems*), and the Project Management Institute describes the
practice in its *Practice Standard for Earned Value Management* (2nd ed. 2011)
— both cited here bibliographically; neither is freely readable. The freely
available NASA implementation handbook and the chapters on EVM in the US
Government Accountability Office's *Cost Estimating and Assessment Guide*
(GAO-20-195G) show how large public programmes apply it.

## When to use

- A project with a fixed budget runs for months, money is paid out steadily,
  and you need to know whether the work done keeps pace with the spending
- A committee, council or funder wants progress reported in figures rather
  than "everything is on track"
- You want an early warning of a cost overrun while there is still room to
  react: the GAO guide reports that on large programmes the cumulative CPI
  changes little once about a fifth of the work is done
- Several contractors or teams report progress in different ways and you need
  one comparable measure

## When *not* to use

- There is no breakdown of the work and no costed, dated plan. Build those
  first — see [Work Breakdown Structure](Work_Breakdown_Structure.md); EVM
  measures against a plan, it does not create one
- The project is small or lasts a few weeks: the full, standard-compliant form
  is built for programmes worth millions (NASA's 2018 handbook, for example,
  requires it for in-house projects only from USD 250 million life-cycle
  cost). A checklist
  and a cost tracker will do
- The scope is expected to change every few weeks, as in exploratory or
  research work: the baseline would be out of date before the first report
- The real question is whether the investment is worth making at all — use
  [Cost-Benefit Analysis](Cost_Benefit_Analysis.md)
- The question is only *which* tasks decide the end date — use the
  [Critical Path Method](Critical_Path_Method.md)

## Facilitation outline

**Setting up the baseline (half a day to a day, project lead and controller)**

1. (60 min) Take the work breakdown down to work packages that are small
   enough to be finished within one or two reporting periods.
2. (60 min) Give each package its budget and its planned start and end dates.
   Adding these up over time gives the planned value curve.
3. (45 min) Agree, per package, how it will earn its value, *before* work
   starts:
   - **0/100** — nothing until the package is finished. Honest and simple;
     suits packages that fit inside one reporting period
   - **50/50** (or 25/75, 20/80) — part of the value when the package starts,
     the rest when it is finished. Suits packages spanning two periods
   - **Weighted milestones** — longer packages earn their value at visible
     intermediate results
   - **Physical quantities** — metres of cable laid, rooms finished, records
     migrated
   Avoid a free "percent complete" estimate wherever a countable result
   exists.
4. (30 min) Agree how actual costs will be booked per package, including work
   done but not yet invoiced.

**Monthly review (60–90 min, project lead, controller, package owners)**

1. (15 min) Update which packages are finished or started; compute EV, PV and
   AC per package and in total.
2. (15 min) Calculate CV, SV, CPI and SPI. Plot the three curves; the trend
   matters more than a single month.
3. (30 min) For every package beyond an agreed threshold, the owner explains
   the cause and the action. Look at the schedule as well: a negative SV on a
   task that sets the end date matters far more than one on a task with slack.
4. (15 min) Update the forecast of the final cost, compare it with the budget
   and record the decision taken.

### The light variant

For a mid-sized project, a spreadsheet with one row per work package, its
budget, planned finish month, 0/100 or 50/50 crediting and the costs booked to
it gives most of the insight. Skip control accounts, formal variance reports
and certified systems; keep the rule that value is earned only by visible
results.

## Common pitfalls

- **Guessed percentages.** "About 80 % done" reported for months makes EV a
  measure of optimism. Fixed crediting rules or countable results protect
  against this
- **Done but not good.** EV counts work as finished; it does not say the work
  is fit for use. Tie crediting to an acceptance step, and keep quality
  checks separate
- **A baseline that moves.** Re-planning every time the figures look bad
  removes the variances and the information with them. Change the baseline
  only for approved scope changes, and keep the history
- **Schedule figures read as time.** SV is in money, and SPI drifts back
  towards 1.0 at the end of a project however late it finishes. For time
  forecasts, read the schedule itself; the *earned schedule* extension
  addresses this
- **Invoices as actual cost.** Bills arrive weeks after the work. Without
  accruals CPI looks better than it is
- **Too many effort-only packages.** Management or coordination tasks that
  earn value simply as time passes dilute the figures; keep them a small
  share
- **One index as the verdict.** NASA's handbook advises against judging
  performance on a single indicator such as CPI; read the indices together
  with the causes

## See also

- [Work Breakdown Structure](Work_Breakdown_Structure.md) — the breakdown EVM needs before it can start
- [Gantt Chart](Gantt_Chart.md) — the dates of the tasks on a calendar view
- [Critical Path Method](Critical_Path_Method.md) — which tasks decide the end date
- [Cost-Benefit Analysis](Cost_Benefit_Analysis.md) — whether the project is worth doing at all
- [US GAO (2020). *Cost Estimating and Assessment Guide*, GAO-20-195G](https://www.gao.gov/products/gao-20-195g) — chapters 17–20 on EVM, including the table of crediting methods
- [NASA (2018). *Earned Value Management (EVM) Implementation Handbook*, NASA/SP-2018-599](https://ntrs.nasa.gov/citations/20180001499)
- [Wikipedia: Earned value management](https://en.wikipedia.org/wiki/Earned_value_management)
- [Vandevoorde, S. & Vanhoucke, M. (2006). A comparison of different project duration forecasting methods using earned value metrics. *International Journal of Project Management* 24(4), 289–302](https://doi.org/10.1016/j.ijproman.2005.10.004)
- ANSI/EIA-748, *Earned Value Management Systems* (bibliographic)
- Project Management Institute (2011). *Practice Standard for Earned Value Management*, 2nd ed. (bibliographic)
