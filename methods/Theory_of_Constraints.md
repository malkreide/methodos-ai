# Theory of Constraints (Five Focusing Steps)

Any chain of work, whether a production line, a clinic, a benefits office or a
software delivery pipeline, has one step that limits how much the whole chain
can produce. Improving any other step does not raise the total: it only builds
a larger heap in front of the limiting step or leaves the steps behind it with
less to do. The Theory of Constraints turns that observation into a short,
repeating cycle that puts all improvement effort on the limit.

Eliyahu M. Goldratt introduced the idea in the business novel *The Goal*
(written with Jeff Cox, 1984), and later formulated the five focusing steps
that this entry describes. The wider theory also contains scheduling rules
(drum-buffer-rope), an accounting approach (throughput accounting) and a set of
logic diagrams for problems caused by policies (the thinking processes); these
are not covered here.

## The five focusing steps

1. **Identify** the constraint: the single step whose capacity sets the output
   of the whole chain.
2. **Exploit** it: get the most out of the constraint as it is, without buying
   anything. No idle time, no work on items that will be scrapped or sent back,
   no tasks that someone else could do.
3. **Subordinate** everything else to it: other steps work at the pace the
   constraint can absorb, keep a small protective stock of ready work in front
   of it, and stop measuring themselves by how busy they are.
4. **Elevate** it: only now add capacity at the constraint (another machine,
   another room, more trained staff, outsourcing part of its load).
5. **Repeat**: once the constraint is broken, another step becomes the limit.
   Go back to step 1, and do not let the rules made for the old constraint
   become the new one.

## When to use

- Everybody is busy and every area reports local improvements, but the total
  that leaves the chain per day, week or month stays flat
- Money is about to be spent on capacity and you want to know where it would
  actually raise output
- A heap of work sits in front of one step while later steps run out of work
- In public services and health care, where the output measure
  is clear: cases decided, patients treated, cards issued

## When *not* to use

- When the complaint is how long a single item takes from request to delivery
  and where it sits idle along the way: map the flow first with
  [Value Stream Mapping](Value_Stream_Mapping.md)
- When the problem is too much work started at once across a team's own
  board: limit work in progress with a [Kanban Board](Kanban_Board.md)
- For a one-off project with a fixed deadline and dependent tasks: use the
  [Critical Path Method](Critical_Path_Method.md)
- When output is limited by demand rather than capacity: the five steps then
  point to sales or policy, and the method itself will not fill the order book
- When the output cannot be counted at all; agree first what one unit of
  finished work is

## Facilitation outline (half day, 3–4 hours)

1. (20 min) Agree the output measure: what counts as one finished unit, and
   how many leave the chain per week now. Write the number up.
2. (40 min) Draw the chain as a line of steps. For each, note roughly how many
   units it can handle per week and how much work is waiting in front of it.
   Bring real counts if you have them; estimate only where you must.
3. (20 min) Identify the constraint: the step with the lowest capacity relative
   to the load, usually the one with the biggest heap in front and idle steps
   behind. Check it against what the people who work there see.
4. (45 min) Exploit: list every way the constraint loses time today (breaks
   with nobody covering, set-ups, rework, interruptions, tasks others could
   take over). Pick the three that are cheapest to stop.
5. (40 min) Subordinate: agree what the other steps change. Release work only
   at the constraint's pace, keep a small, fixed amount of ready work in front
   of it, and check quality before the constraint, not after.
6. (20 min) Elevate: note what added capacity would cost, but decide on it
   only after the effect of steps 4 and 5 has been measured.
7. (15 min) Name owners, a date to recount output, and a date to repeat the
   cycle.

## Common pitfalls

- Jumping straight to step 4 and buying capacity before the existing
  constraint is used fully
- Keeping every area at full speed because its local efficiency figure is a
  target; the extra work only grows the heap in front of the constraint
- Naming the constraint by opinion or by who complains loudest instead of by
  counts and visible heaps
- Treating it as a one-off: after an improvement the limit moves, and the old
  rules then hold back the new constraint
- Confusing the constraint with the step people dislike most; an unpleasant
  step can still have spare capacity

## See also

- [Value Stream Mapping](Value_Stream_Mapping.md) — when the issue is how long
  items take end to end, not how many come out
- [Kanban Board](Kanban_Board.md) — to make the heaps visible and cap work in
  progress once the constraint is known
- [Critical Path Method](Critical_Path_Method.md) — for one-off projects; it
  finds the chain of tasks that sets an end date, not the step that limits a
  recurring flow
- [Pareto Analysis](Pareto_Analysis.md) — to find which kinds of rework or lost
  time at the constraint matter most
- [SIPOC Diagram](SIPOC_Diagram.md) — to agree the boundaries of the chain before
  you look for its limit
- [Five S](Five_S.md) — one way to remove search and set-up time at the
  constraint itself
- [Gemba Walk](Gemba_Walk.md) — to confirm the constraint where the work
  actually happens rather than from reports
- [Wikipedia: Theory of constraints](https://en.wikipedia.org/wiki/Theory_of_constraints)
- [Theory of Constraints Institute: The five focusing steps](https://www.tocinstitute.org/five-focusing-steps.html)
- [Rahman, S. (1998). Theory of constraints: a review of the philosophy and its
  applications. *International Journal of Operations & Production Management*
  18(4), 336–355](https://doi.org/10.1108/01443579810199720)
- [Cox, J. F., Robinson, T. M., Maxwell, W. (2014). Applying the "Theory of
  Constraints" to solve your practice's most vexing problem. *Family Practice
  Management* 21(5), 18–22](https://www.aafp.org/pubs/fpm/issues/2014/0900/p18.html)
  — the five steps applied to a family medicine clinic
- [Mabin, V. et al. (2018). Using the Theory of Constraints to resolve
  long-standing resource and service issues in a large public hospital.
  *Health Systems* 7(3), 230–249](https://pmc.ncbi.nlm.nih.gov/articles/PMC6452828)
  — a public hospital pharmacy case using the theory's thinking processes
- Goldratt, E. M., Cox, J. (1984). *The Goal*. North River Press — the novel
  that introduced the ideas
