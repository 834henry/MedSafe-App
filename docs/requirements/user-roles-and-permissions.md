# Roles and permissions

Eight roles, fixed. A user may hold several, **scoped per site** (`role_user(user_id, role_id, site_id)`).
Enforcement is server-side; the client's role knowledge is for rendering only and is never the authority.

## Roles

| Role | Purpose |
|---|---|
| `pharmacist` | Delivers care: reviews, DTPs, interactions, ADR reports, messaging, at their own site |
| `prescriber` | Receives and responds: shared action plans for their own patients, messages, intervention decisions |
| `site_admin` | Runs a site: users, site settings, devices. Not clinical content |
| `annotator` | Stage 1 only: annotates assigned de-identified profiles |
| `adjudicator` | Resolves annotation disagreements |
| `researcher` | De-identified exports and dashboards only. **Never direct identifiers** |
| `npc_liaison` | Views and exports submitted ADR reports; records NPC acknowledgements |
| `system_admin` | Infrastructure, feature flags, model promotion. **No clinical read access by default** |

## Permission matrix

`✓` allowed · `—` denied · `own` own site only · `self` own records only · `deid` de-identified only

| Capability | pharmacist | prescriber | site_admin | annotator | adjudicator | researcher | npc_liaison | system_admin |
|---|---|---|---|---|---|---|---|---|
| Read patient (pseudonymous) | own | own patients | own | — | — | deid | — | — |
| Read patient identifiers | own | — | own | — | — | — | — | — |
| Create / edit patient | own | — | — | — | — | — | — | — |
| Read / write medications | own | read, own patients | — | — | — | deid | — | — |
| Create / complete review | own | — | — | — | — | — | — | — |
| Record DTP | own | — | — | — | — | — | — | — |
| Respond to an intervention | — | own patients | — | — | — | — | — | — |
| Record DTP outcome | own | — | — | — | — | — | — | — |
| Run interaction check | own | own patients | — | — | — | — | — | — |
| Record alert action | own | own patients | — | — | — | — | — | — |
| Create / submit ADR report | own | — | — | — | — | — | — | — |
| Read submitted ADR reports | own | — | own | — | — | deid | ✓ | — |
| Record NPC acknowledgement | — | — | — | — | — | — | ✓ | — |
| View signal dashboard (PRR/ROR) | — | — | — | — | — | ✓ | ✓ | — |
| Messaging | own | own patients | — | — | — | — | — | — |
| Follow-ups | own | — | — | — | — | — | — | — |
| Site dashboard | own | — | own | — | — | deid | — | — |
| State dashboard | — | — | — | — | — | ✓ | — | — |
| KPI scorecard | — | — | own | — | — | ✓ | — | ✓ |
| Act on an AI suggestion | own | own patients | — | — | — | — | — | — |
| Raise an AI incident | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Review / close an AI incident | — | — | — | — | — | — | — | ✓ |
| Read eCRF audit profiles | — | — | — | assigned | ✓ | ✓ | — | — |
| Create / edit eCRF profile | — | — | — | — | — | ✓ | — | — |
| Create annotation | — | — | — | assigned, self | — | — | — | — |
| Read another's annotation | — | — | — | **—** | ✓ | ✓ | — | — |
| Adjudicate | — | — | — | — | ✓ | — | — | — |
| View κ / agreement report | — | — | — | — | ✓ | ✓ | — | — |
| Run research export | — | — | — | — | — | ✓ | — | — |
| Manage users / roles | — | — | own | — | — | — | — | ✓ |
| Manage devices / remote wipe | — | — | own | — | — | — | — | ✓ |
| Manage feature flags | — | — | — | — | — | — | — | ✓ |
| Set site trial phase | — | — | — | — | — | — | — | ✓ |
| Promote / suspend a model | — | — | — | — | — | — | — | ✓ |
| Read audit log | — | — | own | — | — | — | — | ✓ |
| Edit knowledge-base content | — | — | — | — | — | — | — | — |

## Rules the matrix implies

1. **Annotator blinding is a permission, not a UI state.** The query layer must make it impossible for
   one annotator to read the other's annotation for the same profile. Test it by calling the endpoint
   directly with a crafted ID.
2. **`researcher` never sees an identifier.** Not through an export, not through a dashboard, not
   through a detail endpoint. A joined query that leaks a name to a researcher is a reportable defect.
3. **`system_admin` has no clinical read access by default.** Infrastructure work does not require
   reading patient records. If an emergency needs it, grant a time-boxed site role, and the audit log
   shows it.
4. **Nobody edits knowledge-base content through the application.** Clinical content changes go through
   files, review and sign-off (`docs/architecture/knowledge-base-spec.md`).
5. **`prescriber` is scoped to their own patients**, not the whole site — defined as patients for whom a
   plan or message has been shared with them.
6. **Cross-site access is impossible by any route**, including guessing an ID. Return 404 rather than
   403 where existence itself would leak information.
7. **Every role can raise an AI incident.** Safety reporting must never be gated.

## Sensitive actions that are always audited

Reading patient identifiers · running a research export · changing a feature flag (with before and
after) · promoting, suspending or rolling back a model · remote-wiping a device · changing a user's
roles · setting a site's trial phase · every failed login.

## Implementation

- Laravel policies per entity, driven by `role_user` with the site in scope. One place, not sprinkled
  through controllers.
- The client reads the resolved matrix from `/me` and `/bootstrap` for rendering only.
- Tests: for every row above, one allowed case and one denied case, the denied case asserted at the
  API, not the UI.
