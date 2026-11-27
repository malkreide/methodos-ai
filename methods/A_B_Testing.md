# A/B Testing (Split Test)

Two versions of the same thing — a letter, a web page, a form, an e-mail, a
text-message reminder — are sent at the same time to two groups of real
recipients chosen at random, and one outcome agreed beforehand is counted for
each group. Because chance alone decided who got which version, and both
versions went out under the same conditions, a clear difference in the outcome
can be put down to the version itself. The question "which wording works
better?" stops being a matter of opinion and becomes something the recipients
answer by what they do.

## Origin

The idea of judging an advertisement by counting what readers actually do is
old: in *Scientific Advertising* (1923) Claude Hopkins described testing
campaigns by the coupons that came back. What turned it into a dependable
method was the randomised controlled trial long used in medicine, together
with the statistics for judging whether a difference is larger than chance.
Large web companies made it routine from around 2000. Ron Kohavi, Diane Tang
and Ya Xu, drawing on their work at Microsoft, Google and LinkedIn, describe
the practice and its traps in *Trustworthy Online Controlled Experiments*
(Cambridge University Press, 2020).

Public bodies use the same design under the name of a simple randomised trial.
The UK Cabinet Office paper *Test, Learn, Adapt* (Haynes, Service, Goldacre and
Torgerson, 2012) sets out nine steps for it; one of its examples randomly
allocated people with unpaid court fines to receive no text, a standard text
or a personalised one, and found that the personalised text raised payments.
The UK Office for Health Improvement and Disparities publishes a short guide
to A/B testing for digital health services.

## When to use

- Two (or a few) versions already exist, people disagree about which is
  better, and the disagreement cannot be settled by argument
- The item goes to many recipients — hundreds rather than dozens — so that a
  realistic difference can show up in the figures
- You control who receives which version and can assign them by chance
- The outcome you care about is recorded anyway or easy to count: replies,
  payments, completed forms, attendance, clicks, donations
- Both versions are acceptable to send, so nobody is harmed by getting the one
  that turns out weaker

## When *not* to use

- **To find out why people go wrong with a form or page.** A split test tells
  you which version did better, not what confused anyone. Seeing a handful of
  people try it is [Usability Testing](Usability_Testing.md).
- **To work out which barrier keeps people from acting at all.** When the
  question is what in the whole request stands in the way, start with
  [Choice Architecture](Choice_Architecture.md); a split test can then check a
  redesigned version against the old one.
- **To find out whether anyone wants a new service.** Before there are two
  versions of anything, test the underlying assumption with
  [Build–Measure–Learn](Build_Measure_Learn.md).
- **To check how a counter or hotline really treats enquirers.** That is
  [Mystery Shopping](Mystery_Shopping.md).
- **To learn which features delight and which are merely expected**, use the
  [Kano Model](Kano_Model.md); to rank many options by preference, use
  [Pairwise Comparison](Pairwise_Comparison.md). Both ask people; a split test
  watches what they do.
- **With very few recipients**, when a single version is legally required, or
  when one version would plainly disadvantage the people who get it.

## Facilitation outline (planning meeting, 90 min; then the test runs for weeks)

1. (15 min) **Name the decision.** Write down which two versions are in
   dispute and what you will do with the result. If the answer would not
   change anything, stop here.
2. (15 min) **Fix one main outcome.** Choose a single figure that decides the
   test (for example the share who paid within 30 days) and one or two guard
   figures to watch for side effects (complaints, calls to the help line).
   Write them down now; they may not change once results come in.
3. (15 min) **Make the two versions differ in what is disputed.** Keep
   everything else identical — sending day, envelope, sender, the rest of the
   text — so that a difference can be traced back to the change.
4. (20 min) **Plan the size and the allocation.** Estimate how many recipients
   are needed to see a difference worth having (a free sample-size calculator
   or an analyst helps), and how long that takes to collect. Decide how chance
   assigns each recipient: a random number per case, alternate case numbers in
   a list that is not ordered by anything meaningful, or the tool that sends
   the messages.
5. (10 min) **Check fairness and data protection.** Both versions must be
   acceptable to send. Clarify whether recipients need to be informed and who
   signs off.
6. (15 min) **Agree when you will look.** Set the end date or the number of
   recipients now, and who reads the result. Agree not to stop early because
   one version is ahead after a few days.
7. (Afterwards) **Run, count, decide.** Send both versions in the same period,
   count the main outcome per group, check whether the difference is larger
   than chance, adopt the better version — and write down what you tested, so
   the next test builds on it.

## Common pitfalls

- **Comparing before and after instead of side by side.** Last month's letter
  against this month's mixes the effect of the wording with the season, the
  news and a different set of recipients.
- **Letting staff choose who gets which version.** Even well-meant choices
  ("send the friendly one to the regulars") make the groups unequal.
- **Peeking and stopping early.** Daily checks will show one version "winning"
  by chance at some point; decide the end before you start.
- **Changing several things at once** and then not knowing which change
  mattered. Test the disputed difference; save the rest for the next round.
- **Too small a test.** A difference of a few cases out of fifty is noise; say
  so rather than announce a winner.
- **Measuring only what is easy.** More clicks are no gain if more people then
  phone in confused or complain.
- **Treating one result as a law.** A wording that won for one group of
  recipients in one season is a good bet, not a certainty, elsewhere.

## See also

- [Usability Testing](Usability_Testing.md) — seeing why a few people struggle with a design, before or after a split test
- [Choice Architecture](Choice_Architecture.md) — redesigning a request so that people act; often checked with a split test
- [Build–Measure–Learn](Build_Measure_Learn.md) — testing whether a new offer is wanted at all
- [Mystery Shopping](Mystery_Shopping.md) — checking real service delivery with test enquirers
- [Kano Model](Kano_Model.md) — classifying features by how they affect satisfaction
- [Pairwise Comparison](Pairwise_Comparison.md) — ranking options by many head-to-head judgements
- [OHID (2020): A/B testing — comparative studies](https://www.gov.uk/guidance/ab-testing-comparative-studies)
- [Haynes, L., Service, O., Goldacre, B. & Torgerson, D. (2012). *Test, Learn, Adapt: Developing Public Policy with Randomised Controlled Trials*. Cabinet Office Behavioural Insights Team](https://www.gov.uk/government/publications/test-learn-adapt-developing-public-policy-with-randomised-controlled-trials) ([PDF](https://assets.publishing.service.gov.uk/media/5a7488c8e5274a7f9c586c23/TLA-1906126.pdf))
- [Kohavi, R., Tang, D. & Xu, Y. (2020). *Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing*. Cambridge University Press](https://www.cambridge.org/core/books/trustworthy-online-controlled-experiments/D97B26382EB0EB2DC2019A7A7B518F59) — [companion site](https://experimentguide.com/)
- [Wikipedia: A/B testing](https://en.wikipedia.org/wiki/A/B_testing)
