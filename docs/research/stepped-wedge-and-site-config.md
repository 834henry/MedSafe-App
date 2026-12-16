# Stepped-wedge trial mechanics in software

Requirements FR-RES-008, FR-RES-009, FR-CMR-005. The trial design is in the proposal; this document is
what the software has to do about it.

## The design

Eight Bayelsa sites (4 hospital, 4 community) randomised to **4 sequences**. After a one-month baseline,
sites cross over from conventional practice to MEDSAFE-NG in 4 steps at monthly intervals, then a final
period with all sites on the platform. Six months of outcome data in total. Every site eventually
receives the intervention.

Two Ekiti sites deploy in parallel for **external validation** of the AI and to test transferability.

```
Month:        1     2     3     4     5     6
Sequence 1:  ctrl  INT   INT   INT   INT   INT
Sequence 2:  ctrl  ctrl  INT   INT   INT   INT
Sequence 3:  ctrl  ctrl  ctrl  INT   INT   INT
Sequence 4:  ctrl  ctrl  ctrl  ctrl  INT   INT
```

## What the software must get right

### 1. Phase attribution

Every outcome record must be attributable to the site's **control** or **intervention** period, from
`sites.intervention_start_date` and the record's `recorded_at`.

- A record whose `recorded_at` precedes the site's `intervention_start_date` is a control-period record,
  **even if it was synced later**. Sync time is not clinical time.
- Phase is derived at query time from the dates, never stored as a flag on the record — a stored flag
  would be wrong for any record created before a switch-over date was corrected.
- Expose phase as a column in every research export and every dashboard breakdown.

Get this wrong and the entire stepped-wedge analysis is void. Write a test with records either side of a
switch-over date, including one created before the date but synced after it.

### 2. Site configuration

`sites.trial_arm_sequence` (1–4), `sites.intervention_start_date`, `sites.is_external_validation_site`.

- Set by `system_admin` only, and **audited** — changing a switch-over date changes the trial result, so
  the change must be attributable.
- Randomisation of sites to sequences happens **once**, outside the platform, by the statistician, and
  is recorded in `docs/governance/`. The platform stores the allocation; it does not generate it.
- A site's switch-over date must not be silently editable after it has passed. Allow a correction, but
  require a reason and keep the history.

### 3. Control-period data collection

During a control period, sites are not using the platform for care — so platform logs cannot be the
outcome source. The proposal specifies a **standardised documentation audit** for control periods.

That means a separate, deliberate path:

- A researcher-facing form that records, per pharmacist per month: DTPs documented in the facility's own
  records, reviews completed, interactions acted on, ADR reports submitted, communication events.
- Recorded as `outcome_audit` rows distinguishable from platform-derived counts, with a
  `collection_method` field (`platform_log` / `documentation_audit`).
- Both methods present in exports, so the analysis can account for measurement differences between
  phases — a known limitation of stepped-wedge designs with a digital intervention, and one that is
  better handled explicitly than discovered at analysis.

### 4. Training mode

Before a site crosses over it receives structured training with **dummy patients**. `is_training_mode`
on the review marks those rows.

Exclude them from every KPI query, dashboard and export. One forgotten exclusion contaminates the
primary outcome, and because training happens immediately before switch-over, the contamination would
land exactly where the effect is being measured. Implement the exclusion once in a shared query scope
and assert it in a test that inserts a training row and checks it is absent.

### 5. Feature flags and the wedge

A site's modules and engines are switched on at its switch-over date — not before, however ready the
code is, and not later. Early exposure at one site breaks the design.

Keep the flag change and the `intervention_start_date` consistent: a site whose date has arrived but
whose modules are off is a control site in practice and an intervention site in the data. Add a
consistency check to the admin screen that warns when the two disagree.

### 6. External validation sites

The two Ekiti sites are flagged and treated differently throughout:

- Excluded from the dataset splits entirely (`docs/ai/dataset-spec.md`).
- Never used for training, tuning or threshold selection.
- Their data is the evidence for "external AUROC drop ≤ 0.05", so touching it early would void the claim.
- They are included in effectiveness reporting only as described in the analysis plan, separately from
  the eight randomised sites.

## Monitoring during rollout

Live, per site, for the research team: weekly active users against trained pharmacists (the ≥ 70% KPI),
reviews and DTPs per pharmacist-month, AI acceptance and override rates, alert burden, sync health, and
days since last sync for each device.

A site that stops syncing is losing outcome data in real time. Surface it as an alert, not as a number
on a dashboard nobody opens.

## Analysis support

Exports must support what the statistician plans to run (proposal §2.2):

- **Generalised linear mixed models** (Poisson / negative binomial) with random site effects and fixed
  time effects → one row per pharmacist-month per site, with phase, site type, locality, counts and
  exposure (pharmacist-months).
- **Interrupted time-series** → the same counts by calendar month per site, with the switch-over point.
- **Intention-to-treat** → every randomised site included from its allocated switch-over date,
  regardless of actual uptake. The export must not quietly drop a site that used the platform little;
  low uptake is a result, not missing data.
- Record-level extracts for the AI performance analysis, with `source`, suggestion and decision records.

Build these exports to the analysis plan, with the statistician, before Stage 8. Reshaping a dataset
after the trial has run is where projects lose months.
