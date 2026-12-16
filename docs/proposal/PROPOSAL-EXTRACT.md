# Proposal extract — binding constraints

Distilled from `MEDSAFE-NG NRF2026 Full Proposal.docx` (TETFund NRF 2026, Category B / Thematic Area 3).
**This file is the machine-readable source of truth. Do not parse the .docx.**

Anything in this file is a commitment made to the funder. A developer may choose *how* to meet it,
never *whether* to meet it. If a target looks unreachable, raise it as a risk and use the documented
fallback (usually `rules_only` mode) — do not quietly lower the bar.

---

## 1. Identity

| Field | Value |
|---|---|
| Title | Development and Evaluation of MEDSAFE-NG: An AI-Powered Medication Therapy Management and Pharmacovigilance Platform for Nigerian Hospital and Community Pharmacies |
| PI | Prof. Ismail A. Suleiman (FUOYE, Clinical Pharmacy and Pharmacy Administration) |
| Co-PI | Prof. Peter A. Owonaro (Bayelsa Medical University) |
| Co-I, Health Informatics / AI Platform Lead | Pharm. Henry Messiah TMT (BMU) — author of PharmRef |
| Coordinating institution | Federal University Oye-Ekiti (FUOYE), Ekiti State |
| Collaborating institution | Bayelsa Medical University (BMU), Yenagoa, Bayelsa State |
| Duration | 24 months — Phase 1: M1–7, Phase 2: M6–16, Phase 3: M16–24 |
| Budget | ₦60,000,000 |
| Reporting standards | TRIPOD+AI, DECIDE-AI, CONSORT extension for stepped-wedge trials |
| Governing law | National Health Act 2014; Nigeria Data Protection Act (NDPA) 2023 |

## 2. Setting (drives site configuration and test data)

- **Primary:** Bayelsa State — Yenagoa (urban) and one riverine LGA (Southern Ijaw or Ekeremor, confirmed at inception).
- Facilities: Federal Medical Centre Yenagoa; Niger Delta University Teaching Hospital, Okolobiri; state general hospitals; registered community pharmacies.
- **External validation:** 2 sites in Ekiti State (one tertiary hospital pharmacy, one community pharmacy near FUOYE).
- **Trial:** 8 Bayelsa sites (4 hospital, 4 community) + 2 Ekiti sites = **10 sites**, about **40 pharmacists**.
- Conditions to engineer for: erratic mains power, poor or absent connectivity, shared tablets, riverine access.
- Excluded from scope: patent and proprietary medicine vendors.

## 3. Specific objectives and their measures

| ID | Objective | Measure of achievement | Months |
|---|---|---|---|
| SO1 | Assess MTM practice, DTP burden, ADR reporting, digital/AI readiness | Survey ≥217 respondents; audit ≥3,000 de-identified medication profiles; 15–20 interviews; 3–4 focus groups | 1–7 |
| SO2 | Create an expert-annotated Nigerian DTP dataset; co-design requirements | ≥3,000 profiles double-annotated, Cohen's κ ≥ 0.70; 2 co-design workshops; signed-off requirements spec | 3–7 |
| SO3 | Build the offline platform and 4 AI engines | All core modules released; DTP model AUROC ≥ 0.80 and sensitivity ≥ 0.80; assistant ≥ 90% accurate, zero critical errors on 200 questions | 6–16 |
| SO4 | Evaluate usability, acceptability, safety | Mean SUS ≥ 70 after round 2; ≥ 85% task completion; AI silent-mode safety review completed | 13–16 |
| SO5 | Measure effect on DTPs, interactions, ADR reports, communication | Stepped-wedge in 8 sites; ≥ 50% relative increase in documented DTPs per pharmacist-month; ≥ 3-fold increase in ADR reports to NAFDAC NPC | 16–22 |
| SO6 | External AI validation, adoption determinants, scale-up model | External validation at 2 Ekiti sites; 15–20 CFIR process interviews; scale-up model endorsed at a national workshop | 19–24 |

## 4. Hard acceptance thresholds (mirrored in `ml/evaluation/thresholds.yaml`)

| Thing measured | Threshold | Consequence of failure |
|---|---|---|
| Engine 1 (DTP) AUROC | ≥ 0.80 | Category drops to `rules_only` |
| Engine 1 sensitivity at PPV ≥ 0.50 | ≥ 0.80 | Category drops to `rules_only` |
| Engine 1 external AUROC drop (Ekiti vs internal) | ≤ 0.05 | Reported as a limitation; retrain/recalibrate |
| Engine 4 (assistant) accuracy on 200 graded questions | ≥ 90% | Engine not released |
| Engine 4 critical errors | 0 | Engine not released |
| Annotation inter-rater agreement (Cohen's κ) | ≥ 0.70 per category | Re-run calibration; revise annotation manual |
| Offline sync pass rate | ≥ 99% | Stage 2 does not exit |
| System Usability Scale (round 2) | ≥ 70 | Stage 7 does not exit |
| Task completion in usability testing | ≥ 85% | Stage 7 does not exit |
| Critical security vulnerabilities at pen test | 0 | No rollout |
| Weekly active users among trained pharmacists | ≥ 70% | Implementation finding |
| AI incident review turnaround | ≤ 72 hours | M&E breach |

## 5. Activities A1–A16 (KPI anchors; use these IDs in commits and reports)

| ID | Activity | Output | KPI / due |
|---|---|---|---|
| A1 | Inception; ethics approvals; NPC and facility agreements | Approval letters, MoUs, data-sharing agreements | 100% of sites by M3 |
| A2 | Instrument development and validation | Validated questionnaire, audit form, annotation manual | — |
| A3 | Cross-sectional survey | Clean dataset n ≥ 217; readiness report | ≥ 217 (≥ 80% response) by M5 |
| A4 | Baseline audit and expert DTP annotation | Annotated dataset ≥ 3,000 profiles; burden report | ≥ 3,000; κ ≥ 0.70 by M7 |
| A5 | Interviews and focus groups | Transcripts; CFIR barriers report | 15–20 and 3–4 by M6 |
| A6 | Co-design workshops | Signed-off functional and AI requirements; agreed e-Yellow Form fields | 1 spec, 2 workshops by M7 |
| A7 | Core platform development | Working offline PWA, all modules (beta) | 7 of 7 modules; sync ≥ 99% by M14 |
| A8 | AI model development and internal validation | 4 engines at threshold; validation report; model cards | thresholds in §4 by M14 |
| A9 | Usability (2 rounds) and AI silent-mode testing | SUS/usability report; AI safety report; v1.0 | SUS ≥ 70; ≥ 85% by M15 |
| A10 | Security audit and deployment readiness | Pen-test certificate; deployment and user manuals | 0 critical vulns by M16 |
| A11 | Site recruitment, onboarding, training | 10 sites onboarded; ≥ 40 pharmacists trained | by M17 |
| A12 | Stepped-wedge implementation and data collection | Complete 6-month outcome dataset | ≥50% DTP increase; ≥3× ADR; ≥70% WAU by M22 |
| A13 | Real-world and external AI validation | External validation report; drift and fairness report | AUROC drop ≤ 0.05 by M22 |
| A14 | Process-evaluation interviews | 15–20 transcripts; RE-AIM and CFIR report | — |
| A15 | Analysis, integration, scale-up model | Final effectiveness results; scale-up model | 1 model endorsed by M23 |
| A16 | Dissemination and reporting | ≥ 4 manuscripts, 4 policy briefs, workshop report, final TETFund report | by M24 |

## 6. The seven modules and their AI engines (committed functionality)

| Module | Function | AI |
|---|---|---|
| Comprehensive medication review (CMR) | Pharmacotherapy Workup; personal medication record; reconciliation across settings | Auto-structuring of entered regimens (ATC mapping, dose normalisation) |
| DTP detection and documentation | 7-category DTP recording with cause, intervention, outcome | **Engine 1** — rules + gradient-boosted multi-label classifier; SHAP explanations; confidence; on-device via ONNX Runtime Web |
| Drug–drug and drug–food interaction checker | Seeded from PharmRef (931 medications, S-CVI/Ave 0.979), extended with the ONC high-priority interaction list, clinically reviewed | **Engine 2** — context-aware ranking by severity and patient risk (age, renal function, number of medicines); learns from override patterns |
| Pharmacovigilance (e-Yellow Form) | Electronic NAFDAC Yellow Form; offline queue; export/transmission to NPC in the agreed format | **Engine 3** — auto-fill from the review; NLP coding of reaction text to MedDRA; Naranjo-guided causality prompts; completeness checks; PRR/ROR signal dashboard |
| Clinical assistant | Medicine-information queries | **Engine 4** — retrieval-augmented over curated national references only (EML, Standard Treatment Guidelines, NAFDAC alerts); citations; refuses out of scope; **online only** |
| Action plan and communication | Secure prescriber–pharmacist messaging and referral; follow-up scheduler | Prioritised follow-up list |
| Analytics dashboard | Site and state indicators: DTPs, reviews, interventions accepted, ADRs | Model-performance and data-drift monitoring |

Counting note: the roadmap and `registry.ts` also carry an **annotation** module (research-only, Stage 1).
The "7 of 7 modules" KPI refers to the seven clinical modules in the table above.

## 7. AI safety procedures that the software must implement

1. **Internal validation** on a held-out test set against the §4 thresholds.
2. **Per-category fallback** — a DTP category below threshold uses the rule layer only.
3. **Clinical assistant evaluation** — 200 standardised questions, graded independently by two pharmacists.
4. **Silent-mode testing** — 4 weeks with the AI running but its output hidden, compared against pharmacists' independent judgements.
5. **Fairness analysis** by setting (hospital/community), location (urban/riverine), sex, age group.
6. **Model cards** for every engine: intended use, performance, limitations.
7. **Human in the loop** — every suggestion needs an accept / edit / reject decision, stored and fed back.
8. **AI incident log** with review inside 72 hours and the ability to suspend an engine within minutes.

## 8. Fixed technology choices (named in the proposal; do not substitute)

- React front-end, progressive web application, service workers, on-device storage
- Laravel REST API, MySQL database
- Python FastAPI AI micro-service
- On-device inference so Engines 1–2 work offline (ONNX Runtime Web)
- Role-based access control, AES-256 at rest, TLS in transit, audit logging, independent penetration test

## 9. Terminologies (ADR-0006)

| Domain | Standard |
|---|---|
| Medicines | WHO ATC + Nigerian Essential Medicines List generic names |
| Diagnoses | ICD-10 |
| Reactions | MedDRA (**licence required** — academic licence budgeted) |
| DTPs | Cipolle 7 categories + PCNE v9.1 cause codes |
| Internal entity naming | FHIR R4 vocabulary where one exists (MedicationStatement, DetectedIssue, AdverseEvent, Communication) |
| Future export | E2B(R3) ICSR; FHIR R4 interface |

## 10. Study outcomes the platform must be able to produce

**Primary:** DTPs identified and documented per pharmacist per month.

**Secondary:** medication reviews completed; interactions detected and acted on; ADR reports submitted to
NPC and their completeness; interventions accepted by prescribers; communication events; time per review;
AI suggestion acceptance and override rates; real-world positive predictive value; alert burden per review.

**Implementation (RE-AIM):** reach, adoption, fidelity, 3-month maintenance.

**Analysis the exports must support:** generalised linear mixed models (Poisson / negative binomial) with
random site effects and fixed time effects; interrupted time series; intention-to-treat.

## 11. Data governance

- De-identify **at source**: names, addresses and hospital numbers replaced with study codes; dates shifted.
- The AI service never receives direct identifiers — pseudonymous IDs only.
- Encrypted institutional servers, daily backups, named-person access.
- Retention 5 years; de-identified dataset shared under a data-use agreement.
- Research data never committed to the repository.

## 12. Hardware the platform must run on (budgeted)

| Item | Quantity | Implication for engineering |
|---|---|---|
| AI development workstation, GPU ≥ 24 GB VRAM, 64 GB RAM, 2 TB SSD | 1 | All training happens locally; no patient data leaves institutional control |
| Android tablets | 20 (₦300,000 each) | Mid-range Android is the **reference device**; budget bundle size and memory accordingly |
| Solar power kits | 10 | Assume abrupt power loss; never lose unsaved clinical work |
| 4G / MiFi routers | 6 | Connectivity is intermittent and metered — sync must be delta-based and resumable |
| Digital voice recorders | 3 | Qualitative data; outside the platform |

## 13. Known corrections to the proposal text

Recorded here so nobody "fixes" the code to match an outdated sentence:

- The proposal describes PharmRef as having **eleven** structured clinical fields. The live application and
  the recovered source both carry **thirteen** per-drug fields (see `docs/PHARMREF-RECOVERY.md`). Use thirteen.
- The proposal's module table lists seven clinical modules; the build also needs the research-only
  **annotation** module (Stage 1) to produce the SO2 dataset. It is internal tooling, not a clinical module.
