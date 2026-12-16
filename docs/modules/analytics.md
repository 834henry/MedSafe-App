# Module: `analytics` — dashboards, KPIs and AI monitoring

**Stage 5 · online only.** Requirements: FR-ANA-001…005, FR-GOV-009.
Metric definitions: `docs/engineering/kpi-instrumentation.md`.

## Purpose

Three audiences, one module:

- **Pharmacists and site admins** — what is happening at my site.
- **The research team** — the stepped-wedge outcomes and the de-identified exports that feed the
  statistical analysis.
- **The project's M&E** — the A1–A16 KPI scorecard that the quarterly red/amber/green reports are
  built from.

This is the only clinical-adjacent module that may require a network. Aggregation belongs on the
server, not on a tablet.

## Screens

1. **Site dashboard** — reviews completed, DTPs documented (split by `source`), DTPs per
   pharmacist-month, interventions proposed and accepted, ADR reports submitted and acknowledged,
   interactions acted on, mean time per review, alert burden per review.
2. **State dashboard** — the same across sites, with site type and locality as dimensions, for
   `researcher`.
3. **AI monitoring** — per engine and site: acceptance rate, override rate with reason breakdown,
   real-world PPV, alert burden, feature PSI, prediction distribution, latency, inference location.
   Current model version and mode per site, and the incident register with hours-to-review.
4. **KPI scorecard** — every A1–A16 target against actual, red/amber/green, exportable.
5. **Exports** — de-identified research export jobs, `researcher` only, always audited.

## Metric rules that must not be got wrong

1. **Exclude `is_training_mode` everywhere.** Site training in Stage 8 uses dummy patients; a single
   dashboard that forgets this corrupts the primary outcome.
2. **Split DTPs by `source`.** `pharmacist` versus `ai_accepted`/`ai_edited` is the whole effectiveness
   story. A single total answers nothing.
3. **Attribute by trial phase.** Every outcome row belongs to the site's control or intervention period
   based on `intervention_start_date`. Get this wrong and the stepped-wedge analysis is void.
4. **Count ADR reports at acknowledgement** for the KPI, and show submitted separately. The commitment
   is reports *reaching* NPC.
5. **Undecided suggestions are their own bucket** — never counted as rejections.
6. **Denominators stated on every rate.** "70% acceptance" of eleven suggestions is not a finding.
7. **Alert burden is watched for increase.** It is the one metric where lower is better.

## Research exports

- De-identified: study codes, no names, no hospital numbers, dates shifted.
- Shaped for the planned analyses — generalised linear mixed models with random site effects and fixed
  time effects, and interrupted time series. That means one row per pharmacist-month per site with the
  phase indicator, plus record-level extracts for the AI performance analysis.
- `is_training_mode` excluded; `source` retained; site type and locality retained as the fairness strata.
- Every export writes an audit row with who, when and what.

## Offline

Not available offline, and the UI says so plainly rather than showing stale numbers as current. A cached
dashboard with yesterday's figures presented as today's is worse than an honest empty state.

## Done when

- Site and state dashboards match hand-computed figures on a seeded dataset — verify the numbers, do
  not assume the query is right.
- Training-mode rows are provably excluded (a test that inserts one and asserts it is absent).
- DTP counts split by `source` and by trial phase.
- The KPI scorecard reproduces every A1–A16 target.
- AI monitoring shows acceptance, override reasons, real-world PPV and drift per engine and site.
- A research export loads cleanly into R and supports the planned models.
