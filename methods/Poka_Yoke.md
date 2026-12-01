# Poka-Yoke (Mistake-Proofing)

When the same slip keeps happening at the same step, asking people to pay more
attention rarely helps for long: the slip is not a lack of goodwill but a
predictable effect of how the step is built. Poka-yoke changes the step
instead. A good device either makes the wrong action impossible (a plug that
only fits one way, a form that cannot be saved without a required entry, a
machine that will not start with the cover open) or makes the error obvious at
the moment it happens (a light, a counter, an empty slot in a tray), so it is
corrected before it travels further.

The idea comes from Japanese manufacturing. Shigeo Shingo, who worked with
Toyota, applied it in the 1960s; an early example was an assembly step where
workers sometimes forgot to insert a spring, redesigned so that a forgotten
spring was visible immediately. The first name, *baka-yoke*, contained the
word for "fool" and was replaced by the milder *poka-yoke*, borrowed from a
shogi expression for avoiding an unthinkably bad move. Shingo's book *Zero
Quality Control: Source Inspection and the Poka-Yoke System* (1986) set out
the approach. John Grout's article (2006) and his report for the US Agency
for Healthcare Research and Quality (2007) carried it into health care, where
it meets the idea of *forcing functions* from design research.

Two kinds of device are usually distinguished:

- **Control (prevention, shutdown):** the process cannot continue while the
  error is present. Strongest, but also the most likely to be bypassed if it
  gets in the way of legitimate work.
- **Warning (detection):** the error is signalled at once by a sound, a light, a
  colour or a gap, and a person corrects it. Cheaper and more flexible, but it
  depends on someone responding.

Grout adds a third aim, **fail-safing**: when an error cannot be prevented,
limit the harm it can do.

## When to use

- One step of routine work produces the same slip or omission over and over,
  and training or reminders have not changed it
- The error is caught too late, by the next department, the customer, the
  pupil's parents or the patient, and fixing it then is expensive
- A forms, data-entry, packing, assembly or dispensing step where the right
  outcome can be checked at the moment it is done
- After an incident review or a risk analysis has named the step that fails,
  to design the actual safeguard

## When *not* to use

- To find out *why* an incident happened: do that first with
  [Five Whys](Five_Whys.md) or an [Ishikawa diagram](Ishikawa_Diagram.md)
- To go through a whole new process before launch and rank where it could
  fail: that is [FMEA](FMEA.md); mistake-proofing then secures the steps
  FMEA flags
- When the problem is that people do not know how to do the task, or disagree
  about how it should be done; a device cannot replace training or a decision
- When users of a public form or website get stuck or give up: watch them with
  [Usability Testing](Usability_Testing.md)
- When the real issue is a shared space where nothing has a place: start with
  [5S](Five_S.md)

## Facilitation outline (90 min, plus building and trial time)

1. (10 min) Pick one recurring slip. Write it as a plain observation, with the
   step where it occurs and how often it is noticed. No names.
2. (15 min) Go to the place where the step is done, or open the screen, and
   watch it being done once or twice. Note the exact moment the slip can
   occur and where it is currently discovered.
3. (10 min) Ask what makes the slip easy: two things that look alike, a field
   that accepts anything, a step that can be skipped, a part that fits both
   ways, an interruption at the wrong moment.
4. (25 min) Collect device ideas in order of strength: remove the
   possibility altogether; block the next step until the condition is met;
   signal the error immediately; limit the harm. Favour the simplest and
   cheapest option that works without anyone having to remember it.
5. (15 min) For the two or three best ideas, ask how people could bypass
   them, what happens when the device itself fails, and whether a legitimate
   exception would be blocked too.
6. (15 min) Agree one device to try, who builds it, how long the trial runs
   and how you will know whether the slip has stopped.
7. (Later) Review after the trial with the people who do the step; keep,
   adjust or drop the device, and add a simple check that it still works.

## Common pitfalls

- Calling a new instruction, a poster or an extra signature a mistake-proofing
  device; if nothing about the step itself changed, the slip will return
- Piling on pop-up warnings until people click through all of them
- Blocking legitimate exceptions, so staff invent workarounds that are worse
  than the original slip
- Designing the device without the people who do the work, who know where it
  will get in their way
- Forgetting to check the device itself; a sensor that has drifted or a rule
  that was switched off gives false confidence

## See also

- [FMEA](FMEA.md): finds and ranks the steps that most need a safeguard
- [Five Whys](Five_Whys.md) and [Ishikawa Diagram](Ishikawa_Diagram.md): cause
  analysis after an incident
- [5S Workplace Organisation](Five_S.md): marked places that make a missing item visible
- [PDCA Cycle](PDCA_Cycle.md): for trialling a device and checking its effect
- [Wikipedia: Poka-yoke](https://en.wikipedia.org/wiki/Poka-yoke)
- [Lean Enterprise Institute lexicon: Poka-yoke](https://www.lean.org/lexicon-terms/poka-yoke/)
- Shingo, S. (1986). *Zero Quality Control: Source Inspection and the
  Poka-Yoke System*. Productivity Press; now
  [Routledge](https://www.routledge.com/product/isbn/9780915299072)
- [Grout, J. R. (2006). Mistake proofing: changing designs to reduce error.
  *Quality & Safety in Health Care* 15 (Suppl 1), i44–i49](https://pmc.ncbi.nlm.nih.gov/articles/PMC2464876/)
- [Grout, J. R. (2007). *Mistake-Proofing the Design of Health Care Processes*.
  AHRQ Publication No. 07-0020](https://psnet.ahrq.gov/issue/mistake-proofing-design-health-care-processes)
