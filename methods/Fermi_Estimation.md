# Fermi Estimation

When a quantity has to be put into numbers and nobody has measured it, break
it into a chain of factors you can each reason about, multiply them, and
write down every assumption along the way. The result is not a measurement;
it is an order of magnitude whose reasoning anyone can follow and contest.

The approach carries the name of the physicist Enrico Fermi, who was known
for reaching surprisingly good rough answers from a few simple steps. A widely
told example asks how many piano tuners work in Chicago: number of
inhabitants, households per inhabitant, share of households with a piano, how
often a piano is tuned, how many tunings one tuner manages in a year. Physics
and engineering courses use such questions to train estimation, and
mathematics education uses them to introduce modelling in school, because
pupils have to decide what to assume rather than look up a formula
(Ärlebäck, 2009). Popular books such as Weinstein and Adam's *Guesstimation*
(2008) apply the same habit to energy, environment and everyday questions.

Why it often works better than a single guess: if each factor is as likely to
be too high as too low, the errors partly offset each other when they are
multiplied, so the product tends to land closer than any one factor's
uncertainty would suggest. That only holds when there is no systematic bias
running through all of them.

## When to use

- A figure is needed now, for a briefing, a first conversation or a go/no-go
  on whether to look further, and real data do not exist or would take months
- To check whether a number someone has quoted is even plausible
- Before building a detailed model or commissioning a study, to know roughly
  what result to expect and to spot an output that is wildly off
- To find out which factor dominates, and therefore where it would pay to
  collect real data first
- In teaching, as an open problem that requires pupils or students to make and
  justify assumptions

## When *not* to use

- When the number can be looked up or counted with modest effort; do that instead
- When the decision depends on precision, for example a binding budget or a
  safety margin; an estimate within a factor of two or three is not enough
- When the question is whether an option is worth its cost over time; that is
  [Cost-Benefit Analysis](Cost_Benefit_Analysis.md), which may use a rough
  estimate as one input
- When the question needs expert judgement about an uncertain future rather
  than arithmetic on known quantities; consider the [Delphi Method](Delphi_Method.md)
- When the task is to size a piece of work by listing what it consists of; a
  [Work Breakdown Structure](Work_Breakdown_Structure.md) does that

## Facilitation outline (30 min, alone or with a small group)

1. (3 min) Write the question as one precise sentence with a unit and a time
   frame: "How many ... per year in ...?" Vague questions produce vague chains.
2. (7 min) Build the chain. Start from something large and known (population,
   number of buildings, opening days) and narrow it step by step with shares,
   frequencies and amounts until the unit matches the question. Write the
   chain as a formula so the units can be checked.
3. (8 min) Give every factor a best value and a low and a high value, and note
   in a word where each comes from: general knowledge, a figure from a related
   case, personal experience. Round freely; one significant figure is enough.
4. (4 min) Multiply. Compute the best estimate and, separately, a pessimistic
   and an optimistic product to show the range.
5. (5 min) Check against any anchor you have: a known total, a comparable
   region, a figure from last year, common sense about what is physically
   possible. If an independent second chain (for example from the supply side
   instead of the demand side) lands far away, find out which factor explains
   the gap.
6. (3 min) Record the result as a range with its assumptions, and name the
   one or two factors that matter most. Those are the ones to verify if the
   decision goes further.

## Common pitfalls

- Reporting the best estimate without its range and assumptions, so it later
  circulates as if it were a measured fact
- Too many factors: each extra step adds uncertainty; five to eight is usually plenty
- Mixing units or time frames in the chain (per day and per year, households
  and persons)
- Letting the hoped-for answer steer every factor in the same direction
- Treating a disagreement about the final number as unresolvable instead of
  locating the single factor where people actually differ
- Skipping the plausibility check because the arithmetic looks tidy

## See also

- [Delphi Method](Delphi_Method.md) — when the estimate has to come from scattered experts' judgement
- [Issue Tree](Issue_Tree.md) — breaking a question, rather than a number, into parts
- [Cost-Benefit Analysis](Cost_Benefit_Analysis.md) — when the question is whether something pays off
- [Wikipedia: Fermi problem](https://en.wikipedia.org/wiki/Fermi_problem)
- [Wikipedia: Back-of-the-envelope calculation](https://en.wikipedia.org/wiki/Back-of-the-envelope_calculation)
- [Mahajan, S.: Street-Fighting Mathematics, MIT OpenCourseWare 18.098 (2008)](https://ocw.mit.edu/courses/18-098-street-fighting-mathematics-january-iap-2008/) — open course materials on estimation techniques
- [Weinstein, L. and Adam, J. A. (2008). *Guesstimation: Solving the World's Problems on the Back of a Cocktail Napkin*. Princeton University Press](https://press.princeton.edu/books/paperback/9780691129495/guesstimation)
- [Ärlebäck, J. B. (2009). On the use of realistic Fermi problems for introducing mathematical modelling in school. *The Mathematics Enthusiast* 6(3), 331–364](https://scholarworks.umt.edu/tme/vol6/iss3/4)
