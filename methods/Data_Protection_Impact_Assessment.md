# Data Protection Impact Assessment (DPIA)

A data protection impact assessment is a structured look at a planned use of
personal information, carried out *before* that use starts. It asks what the
new app, service or procedure will do with information about people, whether
all of that is needed, what could happen to those people as a result, and what
the organisation will do to keep that harm small. The answer is written down
and signed off, so that it can be shown later to the data protection officer, a
supervisory authority, a board or the people affected.

In German it is called *Datenschutz-Folgenabschätzung* (DSFA). Older and
non-European literature mostly uses the term *privacy impact assessment* (PIA),
for the same basic idea.

The method is about the risk **to the individuals** whose information it is:
being exposed, discriminated against, profiled, embarrassed, defrauded,
excluded or simply losing control over what is known about them. Risks to the
organisation itself (fines, bad press) follow from those, but they are not the
starting point.

This entry describes the assessment as a working method. It is not legal
advice. Whether an assessment is mandatory in a given case, which legal basis
applies and whether a supervisory authority has to be consulted depends on the
law that applies to you; ask your data protection officer or legal service.

## Background

Privacy impact assessments grew out of technology and environmental impact
assessment and were used by governments in New Zealand, Canada, Australia and
the United States from the 1990s on; Clarke (2009) and Wright (2012) review
its origins and the state of practice. Two current legal frameworks build on
the idea:

- **EU General Data Protection Regulation, Art. 35.** An assessment is required
  before processing that is likely to result in a high risk to the rights and
  freedoms of people, in particular when new technologies are used. Art. 35(7)
  sets the minimum content: a systematic description of the processing and its
  purposes, an assessment of necessity and proportionality, an assessment of the
  risks to the people concerned, and the measures to address them. The data
  protection officer's advice must be sought where one is designated (Art.
  35(2)), and the views of the people affected or their representatives where
  appropriate (Art. 35(9)).
- **Revised Swiss Federal Act on Data Protection (FADP), Arts. 22 and 23.**
  Private controllers and federal bodies must carry out an assessment when
  processing may pose a high risk to the personality or fundamental rights of
  the people concerned. According to the Federal Data Protection and
  Information Commissioner (FDPIC), if a high risk remains despite the planned
  measures, the Commissioner's opinion must be obtained; private controllers
  can instead consult their own data protection adviser.

The Article 29 Working Party's guidelines (WP248 rev.01, 2017) list nine
criteria that point to high risk, among them evaluation or scoring,
systematic monitoring, sensitive data, large scale, combining data sets, data
about vulnerable people such as children or employees, and innovative
technology. As a rule of thumb, processing that
meets two of them usually needs a full assessment. National authorities
publish their own lists and templates: the UK Information Commissioner's Office
(ICO), the French CNIL (with a free PIA software tool and a methodology), and
the German Datenschutzkonferenz (Kurzpapier Nr. 5).

## When to use

- A school, office or association is about to introduce a tool that stores or
  analyses information about pupils, clients, residents, members or staff,
  especially sensitive information (health, social situation, biometrics) or
  information about children
- A supplier's cloud service, an AI assistant or a monitoring system (cameras,
  location tracking, access control) is being considered, and the decision has
  not yet been made
- An existing procedure changes substantially: new purpose, new supplier, data
  from several sources combined, many more people affected
- The data protection officer, a board or a funder asks for written evidence
  that the risks to the people concerned have been considered

## When *not* to use

- For routine, low-risk uses (an internal phone list, a newsletter with
  addresses only): a short screening, recorded with its reasons, is enough
- When the question is which of many organisational threats deserve attention
  and money, use a [Risk Matrix](Risk_Matrix.md)
- When you need to know how a process or product could fail step by step, use
  [FMEA](FMEA.md)
- When one specific incident (a data leak, say) is already the concern and you
  want to see which barriers prevent it and which limit the damage, use a
  [Bowtie Analysis](Bowtie_Analysis.md)
- After the tool has already been bought and rolled out with no room to change
  anything: the assessment still has value, but call it what it is, a review of
  an existing procedure, and fix what it finds

## Facilitation outline (one to three working sessions, plus write-up)

Preparation: one person owns the assessment (usually the project or business
owner, not the data protection officer, whose role is to advise). Gather the
supplier's documentation, the draft contract and any existing record of the
processing.

1. **Screen (30 min).** Is an assessment needed? Go through the high-risk
   criteria of your jurisdiction and your authority's list. Record the decision
   and the reasons either way.
2. **Describe the processing (60–90 min).** What data, about whom, from where,
   for what purpose, stored where and for how long, who can see it, which
   outside companies are involved, what decisions are made with it. Draw the
   data flow on one page. Vague answers here ("the supplier says it is secure")
   are the first findings.
3. **Necessity and proportionality (45 min).** For each data item and feature:
   do we need it for the stated purpose? Is there a less intrusive way to reach
   the same goal? How are the people informed, and how can they exercise their
   rights? Strike out what is not needed before rating any risk.
4. **Identify and rate risks to the people affected (60–90 min).** Work through
   typical harms: unauthorised access, unwanted change or loss of data, use for
   other purposes, wrong or unfair conclusions about a person, excessive
   retention. For each, note the source, the consequence for the person, and a
   likelihood and severity rating on a simple scale agreed beforehand. If
   possible, ask people affected or their representatives (a parents' council,
   a staff council, a client advisory group) what worries them.
5. **Choose measures (45–60 min).** Technical and organisational safeguards
   for each significant risk: collect less, pseudonymise, restrict access,
   shorten retention, encrypt, contract clauses, training, a way for people to
   object. Name an owner and a deadline for each.
6. **Judge the remaining risk and decide (30 min).** Re-rate each risk with the
   measures in place. Record the data protection officer's advice and whether
   it was followed. If a high risk remains, the law may require consulting the
   supervisory authority before starting; otherwise, the accountable manager
   signs off, or the plan is changed or dropped.
7. **Review.** Set a date or a trigger (new supplier, new feature, incident) at
   which the assessment is reopened.

## Common pitfalls

- Starting after the contract is signed, so the assessment can only describe
  what is already fixed
- Rating risks to the organisation (reputation, fines) instead of harm to the
  people whose data it is
- Copying the supplier's marketing text into the description instead of
  finding out where data actually goes
- Treating the data protection officer as the author; the owner of the
  processing is responsible, the officer advises
- Skipping the necessity step, which is where the cheapest risk reductions are
- Filing the document and never reopening it when the tool or its use changes

## See also

- [Risk Matrix](Risk_Matrix.md) — generic likelihood-and-severity grid for an organisation's threats
- [FMEA](FMEA.md) — how a process or product can fail, step by step
- [Bowtie Analysis](Bowtie_Analysis.md) — barriers before and after one feared event
- [Pre-Mortem](Pre_Mortem.md) — imagining a project has failed to surface hidden risks
- [Red Team Review](Red_Team_Review.md) — an independent group attacks a plan
- [GDPR Art. 35 (text on gdpr-info.eu)](https://gdpr-info.eu/art-35-gdpr/)
- [Article 29 Working Party: Guidelines on DPIA, WP248 rev.01](https://ec.europa.eu/newsroom/article29/items/611236)
- [ICO: Data protection impact assessments](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/data-protection-impact-assessments-dpias/)
- [CNIL: Privacy Impact Assessment (PIA)](https://www.cnil.fr/en/privacy-impact-assessment-pia)
- [Datenschutzkonferenz: Kurzpapier Nr. 5, Datenschutz-Folgenabschätzung nach Art. 35 DS-GVO](https://www.datenschutzkonferenz-online.de/media/kp/dsk_kpnr_5.pdf)
- [FDPIC: Data protection impact assessment](https://www.edoeb.admin.ch/en/data-protection-impact-assessment)
- [Wright, D. (2012). The state of the art in privacy impact assessment. *Computer Law & Security Review* 28(1), 54–61](https://doi.org/10.1016/j.clsr.2011.11.007)
- [Clarke, R. (2009). Privacy impact assessment: Its origins and development. *Computer Law & Security Review* 25(2), 123–135](https://doi.org/10.1016/j.clsr.2009.02.002)
- [Wikipedia: Privacy impact assessment](https://en.wikipedia.org/wiki/Privacy_impact_assessment)
