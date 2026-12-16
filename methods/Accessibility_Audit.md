# Accessibility Audit (WCAG)

Check a website, online form, app, PDF or video systematically for the
obstacles that stop people with disabilities from using it. Choose a
representative set of pages and the tasks people really come to complete,
test them against the success criteria of the Web Content Accessibility
Guidelines (WCAG 2.x) with automated tools and with hands-on checks — keyboard
only, screen reader, zoom, colour contrast, captions — and, where possible,
watch disabled people try the same tasks. Then rate each finding by how badly
it blocks people, fix the worst first and check the fixes again.

WCAG is published by the World Wide Web Consortium (W3C). Version 2.2 became a
W3C Recommendation in October 2023 and was republished in December 2024;
content that meets it also meets 2.1 and 2.0. Its success criteria sit under
four principles — content must be perceivable, operable, understandable and
robust — at three levels, A, AA and AAA; level AA is the usual target. The
W3C's *Website Accessibility Conformance Evaluation Methodology* (WCAG-EM)
describes the audit procedure itself in five steps: define the scope, explore the
product, select a representative sample, evaluate it, report the findings. The
UK Government Digital Service advises combining automated tools, manual
checks, testing with assistive technology and research with disabled and
older users, because automated tools alone miss many issues. In the EU,
Directive 2016/2102 requires public-sector websites and apps to be accessible,
to publish an accessibility statement and to be monitored regularly, referring
to the harmonised standard EN 301 549; Germany implements it through the
BITV 2.0. In Switzerland the Disability Discrimination Act (BehiG) requires
federal online services to be accessible, the federal guideline builds on WCAG
level AA, and the eCH-0059 standard offers guidance for cantons and
municipalities.

This entry describes an audit a small internal team can lead, buying in
specialist help for the screen-reader and expert checks if needed.

## When to use

- Complaints arrive that a screen reader user, a deaf viewer or someone who
  cannot use a mouse could not complete something online
- A public body must publish an accessibility statement or is due to be
  monitored against the law
- Before a new website, portal or app goes live, or before accepting it from a
  supplier
- Documents such as PDFs, scanned leaflets and videos have been published for
  years without anyone checking them
- After a redesign or a change of content-management system, to see what broke

## When *not* to use

- When people without disabilities struggle to find their way through a form
  or site — watch typical users try it ([Usability Testing](Usability_Testing.md))
- When readers cannot understand what a letter or notice asks of them — rework
  the wording ([Plain Language Review](Plain_Language_Review.md))
- When the aim is to make a single step impossible to get wrong — design it
  that way ([Poka-Yoke](Poka_Yoke.md))
- When you want to know how a counter or hotline treats an ordinary customer —
  send test customers ([Mystery Shopping](Mystery_Shopping.md))
- As a one-off substitute for building accessibility into how pages and
  documents are made; without that, the next audit finds the same problems

## Outline (one to five working days, depending on size)

1. (1–2 h) **Scope.** Agree which website, app or document collection is
   covered, the target (usually WCAG 2.2 level AA), and which browsers and
   assistive technologies count. Note any legal deadline.
2. (1–2 h) **Pick the sample.** List the page types (home page, article,
   search results, contact page), the essential tasks (register, book an
   appointment, pay, download a form) and the documents and videos people
   use most. Add a few pages chosen at random so the sample is not only the
   showpieces.
3. (30–60 min per page type) **Automated scan.** Run a free checker such as
   WAVE or axe over every page in the sample. Record what it flags, but treat
   it as a starting point: tools catch missing alternative texts or labels,
   not whether a description is meaningful.
4. (1–2 h per task) **Manual checks.** For each task, unplug the mouse and use
   only the keyboard: can you reach every control, and can you see where the
   focus is? Zoom to 200 and 400 percent: does text reflow without overlapping
   or hiding buttons? Measure contrast of text and controls. Check headings,
   link texts, form labels and error messages, captions and transcripts,
   whether PDFs are tagged, and anything that moves or flashes. Then complete
   the task with a screen reader (NVDA, VoiceOver or TalkBack).
5. (half a day) **Sessions with disabled users.** If you can, ask three to
   five people who use assistive technology in daily life — for example
   through a local disability organisation, and paid for their time — to
   complete the same tasks while you watch. Include different disabilities;
   one person does not stand for everyone.
6. (2–3 h) **Rate and prioritise.** For each finding note the page, the WCAG
   criterion, what happens to the user and a severity: blocks the task, makes
   it much harder, or is an irritation. Put blockers on the most-used tasks
   first; group findings that share a cause, such as a template or a
   component.
7. (ongoing) **Fix and re-check.** Give each finding an owner and a date.
   Re-test fixed items with the same checks, update the accessibility
   statement, and add the key checks to how new pages and documents are
   published.

## Common pitfalls

- Running an automated scan, getting a high score and calling the site
  accessible
- Checking single pages but never a whole task, so the barrier on step four of
  the booking goes unnoticed
- Testing with a screen reader for the first time during the audit and
  mistaking one's own inexperience for a site problem
- Forgetting PDFs, videos, embedded maps and third-party booking or payment
  tools, which often hold the worst barriers
- Writing a long report with no priorities and no owner, so nothing gets fixed
- Treating the audit as a one-off; new content brings back the old problems

## See also

- [Usability Testing](Usability_Testing.md) — watching typical users try to
  complete everyday tasks
- [Plain Language Review](Plain_Language_Review.md) — when the words, not the
  technology, are the obstacle
- [Poka-Yoke](Poka_Yoke.md) — designing a step so a mistake cannot happen
- [Mystery Shopping](Mystery_Shopping.md) — testing a service as an ordinary
  customer
- [W3C: Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)
- [W3C: Website Accessibility Conformance Evaluation Methodology (WCAG-EM)](https://www.w3.org/TR/WCAG-EM/)
- [W3C WAI: Easy Checks – A First Review of Web Accessibility](https://www.w3.org/WAI/test-evaluate/preliminary/)
- [W3C WAI: Involving Users in Evaluating Web Accessibility](https://www.w3.org/WAI/test-evaluate/involving-users/)
- [GOV.UK Service Manual: Testing for accessibility](https://www.gov.uk/service-manual/helping-people-to-use-your-service/testing-for-accessibility)
- [Wikipedia: Web Accessibility Directive](https://en.wikipedia.org/wiki/Web_Accessibility_Directive)
- [Wikipedia: Web accessibility](https://en.wikipedia.org/wiki/Web_accessibility)
- [Wikipedia (de): Barrierefreies Internet](https://de.wikipedia.org/wiki/Barrierefreies_Internet)
