# Planning Poker

A short, repeatable way for the people who will do a piece of work to judge how
much effort each of its items takes. Everyone picks a number in private, all
numbers are shown at once, and the group talks only where they differ. The
point is less the final figure than what the disagreement uncovers: one person
has remembered the data migration, another assumed an existing component could
be reused, a third knows how long testing really takes.

James Grenning described the game in 2002 after watching release-planning
meetings in which two senior people argued over each item while everyone else
drifted off, and the number barely moved after twenty minutes of talk. Mike
Cohn popularised it in *Agile Estimating and Planning* (2005), and it is now
widely used by Scrum teams. Grenning's original deck ran 1, 2, 3, 5, 7 and 10
ideal days plus an infinity card for items too big to judge. It borrows the core idea of
the [Delphi method](Delphi_Method.md) — independent judgements first, reasons
second, then another round — and compresses it into a few minutes per item in a
single meeting of the people who will build the thing.

## When to use

- A team estimates its own upcoming work item by item (user stories, tickets,
  change requests, client jobs) and the figures keep turning out badly wrong
- One senior or outspoken person usually names the first number and the rest
  adjust towards it
- Different specialists (developers, testers, designers, operations) each see
  only part of the effort, and nobody combines their views
- Estimates for the same item differ wildly between people and the reason never
  comes to light
- A new or mixed team needs to build a shared sense of what "small" and "large"
  mean for its work

## When *not* to use

- To estimate a quantity in the outside world — market size, number of
  visitors, tonnes of waste — rather than effort the group will deliver itself
- When the scope has not yet been broken into items small enough to picture;
  split it first with a [Work Breakdown Structure](Work_Breakdown_Structure.md)
- For long-range forecasts that need scattered outside specialists who cannot
  meet; that is the [Delphi method](Delphi_Method.md)
- When the figures will be used to rank or appraise individuals or to compare
  teams: people will start playing the number instead of their judgement
- For a backlog of hundreds of items in one sitting; sort them roughly onto a
  scale first and keep this game for the items that matter or are disputed

## Facilitation outline (60 min, roughly 8–15 items)

Preparation: a deck per person (commonly 0, 1, 2, 3, 5, 8, 13, 20, 40, 100,
plus "?" for "I cannot judge this yet" and a card meaning "too big, split it"),
or any online tool that hides choices until everyone has picked. Agree what a
unit means — ideal days or a relative size against a familiar reference item.

1. (5 min) Agree one or two reference items everyone knows and give them a
   value, so that later estimates are relative to something concrete.
2. Per item, 3–6 min:
   - (1 min) The person who owns the requirement explains the item and answers
     clarifying questions. They do not estimate.
   - (30 sec) Everyone who will work on the item chooses a card face down,
     without comment.
   - Reveal all cards at the same moment.
   - If the cards are close, record the value and move on.
   - If they are far apart, the holders of the highest and lowest card say
     what they were thinking (2–3 min). Others add only new information.
   - Pick again. Usually the second or third round converges; if it does not,
     note the open question, park or split the item, and move on.
3. (5 min) At the end, list the assumptions and open questions that came up;
   they are often worth more than the numbers.

The facilitator keeps time, protects the silent pick, and stops discussion
that drifts into designing the solution.

## Common pitfalls

- Averaging the cards instead of discussing the spread, which throws away the
  very information the game was meant to surface
- Letting the manager, the product owner or the most senior expert speak before
  the reveal, or vote at all when they will not do the work
- Converting points to hours afterwards and treating them as commitments, or
  comparing point totals across teams
- Playing the game on items nobody understands: if most cards are "?", the item
  needs refining, not estimating
- Re-voting until the outlier gives in; the outlier may be the only one who has
  seen the risk

## See also

- [Delphi Method](Delphi_Method.md) — the slower, anonymous, multi-round
  ancestor for expert forecasts without a meeting
- [Work Breakdown Structure](Work_Breakdown_Structure.md) — splits the scope into
  the items that are then estimated
- [Critical Path Method](Critical_Path_Method.md) — uses the estimated durations
  to find which tasks drive the end date
- [Nominal Group Technique](Nominal_Group_Technique.md) — the same
  silent-first principle, applied to generating and ranking options
- [Grenning, J. (2002). Planning Poker, or How to avoid analysis paralysis while release planning](https://wingman-sw.com/papers/PlanningPoker-v1.1.pdf)
- [Mountain Goat Software: Planning Poker](https://www.mountaingoatsoftware.com/agile/planning-poker)
- [Cohn, M. (2005). *Agile Estimating and Planning*. Prentice Hall](https://www.mountaingoatsoftware.com/books/agile-estimating-and-planning)
- [Poženel, M., Fürst, L., Vavpotič, D. & Hovelja, T. (2023). Agile effort estimation: comparing the accuracy and efficiency of Planning Poker, Bucket System, and Affinity Estimation methods. *International Journal of Software Engineering and Knowledge Engineering* 33(11–12), 1923–1950](https://arxiv.org/abs/2401.16152)
