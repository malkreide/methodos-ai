# Process Behavior Chart (XmR Chart)

Most monthly reports compare this period with the last one, or with a target,
and colour the result red or green. Any figure that is measured repeatedly
moves a little every time, so this comparison turns ordinary fluctuation into
a stream of "explanations" and occasionally hides a real change among the
noise. A process behavior chart puts the whole series on one line chart and
adds limits that are calculated from how much the figure normally moves from
one value to the next. Values inside the limits, without a telling pattern,
are routine variation: reacting to them individually is wasted effort and can
make things worse. A value outside the limits, or a pattern such as a long run
on one side of the average, is a signal that something in the situation has
changed and is worth looking into.

The control chart goes back to Walter Shewhart at Bell Telephone Laboratories,
who introduced it in an internal memo in 1924; W. Edwards Deming carried it
into management practice. The chart for single values with a moving range
(XmR or I-MR chart) suits figures that arrive one at a time, such as monthly
counts. The name *process behavior chart* is associated with Donald J.
Wheeler, whose *Understanding Variation: The Key to Managing Chaos* (SPC Press,
2nd ed. 2000) presents the chart as a tool for managers reading ordinary
business figures, not only for engineers on a production line. NHS England's *Making
data count* guides (2018, 2019) promote the same chart across hospital trusts
as a replacement for two-point comparisons and traffic-light reports.

## How the limits are calculated

1. Take the last 15 to 25 values of the figure in time order (fewer than
   about 12 gives only provisional limits).
2. Average them: this is the centre line.
3. Work out the *moving ranges*: the difference between each value and the
   one before it, ignoring the sign. Average those differences.
4. Upper and lower natural process limits = centre line ± 2.66 × average
   moving range. A lower limit below zero is simply set at zero for counts.
5. Optionally plot the moving ranges too, with an upper limit of 3.267 ×
   average moving range; a moving range above it marks an unusually sudden
   jump.

The limits use the variation between neighbouring values on purpose: a
standard deviation of all values ignores the order and is inflated by any real
shift in the series, so it hides the very signals the chart is meant to show.

## Reading the chart

Agree the rules before you look at the data. A common minimal set:

- **A single value outside the limits** — a signal; ask what was different then.
- **A long run on one side of the centre line** (seven or eight in a row,
  depending on the rule set you adopt) — the level has probably shifted.
- **No signals** — the figure is behaving predictably. Month-to-month changes
  need no individual explanation. If the level itself is unsatisfactory,
  the whole system that produces it has to change; chasing single months
  will not help.

## When to use

- A board, committee or manager asks for explanations every time a monthly
  figure moves
- Before deciding whether a rise or dip in absences, complaints, waiting times,
  errors or income calls for action
- After a change in a routine, to see whether the figure has really shifted
- To replace a traffic-light report with something that separates signals
  from noise

## When *not* to use

- When you have only two or three values — there is nothing to calculate
  routine variation from yet
- To find out *why* something changed: use [Five Whys](Five_Whys.md) or an
  [Ishikawa diagram](Ishikawa_Diagram.md) once the chart shows a signal
- To decide which of many complaint types to tackle first — that is
  [Pareto Analysis](Pareto_Analysis.md)
- To check a project's progress and spending against its plan — that is
  [Earned Value Management](Earned_Value_Management.md)
- For figures with strong seasonal swings, unless you chart the same month
  across years or adjust for the season first

## Facilitation outline (60 min)

1. (10 min) Name the figure, its exact definition and who collects it. Agree
   that the definition did not change during the period, or mark when it did.
2. (15 min) Enter 15 to 25 past values in a spreadsheet in time order, compute
   the centre line, moving ranges and limits, and draw the chart. Agree the
   signal rules now, before discussing any single value.
3. (15 min) Read the chart together: mark every signal and note what is known
   about that period. Values without a signal are not discussed one by one.
4. (10 min) Decide: for signals, who investigates and with which method; for a
   predictable but unsatisfactory figure, what would have to change in the
   way the work is done.
5. (10 min) Agree how the chart will appear in future reports, and when the
   limits will be recalculated (only after a confirmed, lasting shift).

## Common pitfalls

- Recalculating the limits every month, or after a few unusual points, which
  makes the chart follow the noise and hide the change
- Mixing up the natural process limits with a target or specification; the
  limits describe what the process does, not what anyone wants
- Charting a count while the base it comes from grows or shrinks — use a rate
  per pupil, per customer or per 100 cases instead
- Reading the chart as a verdict on individuals; a signal says something
  changed in the situation, not who is to blame
- Taking a run of good months straight into a celebration without checking it
  against the agreed rules

## See also

- [PDCA Cycle](PDCA_Cycle.md) — the chart shows whether a tested change moved the figure
- [Five Whys](Five_Whys.md) and [Ishikawa Diagram](Ishikawa_Diagram.md) — finding the cause once a signal appears
- [Pareto Analysis](Pareto_Analysis.md) — which problem category to tackle first
- [Wikipedia: Shewhart individuals control chart](https://en.wikipedia.org/wiki/Shewhart_individuals_control_chart)
- [Wikipedia: Control chart](https://en.wikipedia.org/wiki/Control_chart)
- [NIST/SEMATECH e-Handbook of Statistical Methods, 6.3.2.2: Individuals control charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc322.htm)
- [NHS England and NHS Improvement (2019). *Making data count: Strengthening your decisions*](https://www.england.nhs.uk/wp-content/uploads/2019/12/making-data-count-strengthening-your-decisions.pdf)
- Wheeler, D. J. (2000). *Understanding Variation: The Key to Managing Chaos* (2nd ed.). Knoxville: SPC Press.
