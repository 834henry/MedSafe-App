# Module: `messaging` — action plan, communication and follow-up

**Stage 5 · offline.** Requirements: FR-COM-001…005.

## Purpose

Close the loop. The proposal names a "documentation and communication vacuum" as one of the five
deficits: pharmacist interventions are not recorded in any shareable form and prescriber–pharmacist
communication is ad hoc. **Communication events** are a measured secondary outcome, and prescriber
acceptance of interventions is how pharmaceutical care demonstrates its value.

## Screens

1. **Threads** — conversations scoped to a patient, review or DTP. Participants validated against site
   scope; a prescriber sees only their own patients.
2. **Compose** — message types: query · intervention proposal · referral · response · notification.
   An intervention proposal carries the DTP, the suggested change and the reasoning.
3. **Prescriber view** — a focused inbox: what is being proposed, for which patient, and why, with
   **Accept** or **Decline** (with a reason). Accepting updates the DTP's `prescriber_response`.
4. **Referral** — to a named user or a facility, with reason and urgency, tracked to closure.
5. **Follow-up list** — sorted by `priority_score`, overdue items first. Each follow-up names the
   patient, the reason and the DTP it came from.

## Prioritised follow-up

The proposal lists "prioritised follow-up list" as this module's AI contribution. It is a scoring
function, not a learned model, and it should stay explainable:

inputs — DTP severity, time overdue, whether a prescriber response is pending, number of unresolved
DTPs for the patient, polypharmacy, and locality (a riverine patient seen rarely needs earlier action).

Show the reason beside each item ("major DTP, 9 days overdue, prescriber response pending"). A ranking
a pharmacist cannot interpret will be ignored, and the measured outcome is whether follow-ups actually
happen.

## Offline

Messages compose offline and queue like any other write. Append-only: a sent message is never edited.
Read receipts and responses sync both ways. A prescriber on a hospital workstation and a pharmacist on
a tablet in a riverine clinic will frequently be online at different times — the module must be useful
anyway, so the UI shows send state honestly and never implies delivery.

## Events

Publishes `PrescriberResponded`, `FollowUpDue`.
Consumes `DtpRecorded` (offer to propose an intervention), `ReviewCompleted` (schedule follow-up).

## Privacy

Messages concern pseudonymous patients. A thread shows the study code, never a name; if a prescriber
needs the identity they use their own site's restricted identifier path, which is audited. Message
bodies are clinical free text — remind users in the UI not to type identifiers, and never index message
bodies into any AI retrieval set.

## Done when

- A pharmacist proposes an intervention to a prescriber and the response updates the DTP.
- Referrals can be raised and closed.
- Follow-ups appear in priority order with a readable reason.
- Communication events are countable per site and period.
- Everything composes offline and syncs without duplication.
