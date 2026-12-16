# Module specifications

One document per clinical capability. Each module has the same name in every app (ADR-0004):

```
packages/shared-schema/schemas/<module>/
apps/web/src/modules/<module>/
apps/api/app/Modules/<Module>/
apps/ai/app/engines/<engine>/        (only modules with an engine)
```

A module registers itself (`registry.ts`, `modules.php`), sits behind a feature flag, and
**never imports from another module** — cross-module behaviour goes through events.

| Module | Stage | Offline | Engine | Document |
|---|---|---|---|---|
| annotation | 1 | yes | — | `annotation.md` |
| cmr | 2 | yes | regimen structuring | `cmr.md` |
| dtp | 2 | yes | Engine 1 | `dtp.md` |
| interactions | 3 | yes | Engine 2 | `interactions.md` |
| pharmacovigilance | 4 | yes | Engine 3 | `pharmacovigilance.md` |
| messaging | 5 | yes | follow-up prioritisation | `messaging.md` |
| analytics | 5 | **no** | drift monitoring | `analytics.md` |
| assistant | 6 | **no** | Engine 4 | `assistant.md` |

## Event bus

Published and consumed across modules. Names match the API and the web client.

| Event | Published by | Consumed by | Effect |
|---|---|---|---|
| `ReviewStarted` | cmr | dtp, interactions | Prepare findings for this regimen |
| `MedicationAdded` / `MedicationChanged` | cmr | interactions, dtp | Re-run checks |
| `ReviewCompleted` | cmr | messaging, analytics | Schedule follow-up; update counters |
| `DtpRecorded` | dtp | pharmacovigilance (category 5), messaging, analytics | Offer a pre-filled Yellow Form; propose an intervention message |
| `InteractionAlertActed` | interactions | dtp, analytics | May create a DTP; update alert-burden metrics |
| `AdrReportSubmitted` | pharmacovigilance | analytics | Update reporting counters |
| `AdrReportAcknowledged` | pharmacovigilance | analytics | KPI evidence recorded |
| `AiSuggestionDecided` | any | analytics | Acceptance / override metrics, feedback dataset |
| `PrescriberResponded` | messaging | dtp, analytics | Update `prescriber_response` |
| `FollowUpDue` | messaging | — | Surface in the prioritised list |

Subscribers must tolerate the publisher being switched off, and the publisher must not care whether
anyone subscribes. That is what makes per-site module flags safe.
