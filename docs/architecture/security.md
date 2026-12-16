# Security and privacy (NDPA 2023)

## Roles (least privilege)
| Role | Can |
|---|---|
| `pharmacist` | Create/edit reviews, DTPs, ADR reports at own site; act on AI suggestions |
| `prescriber` | View shared action plans for own patients; reply to messages; accept/decline interventions |
| `site_admin` | Manage users and site settings (not clinical content) |
| `annotator` | Stage 1 only: annotate assigned de-identified profiles |
| `adjudicator` | Resolve annotation disagreements |
| `researcher` | De-identified exports and dashboards only — never direct identifiers |
| `npc_liaison` | View and export submitted ADR reports |
| `system_admin` | Infrastructure; no clinical read access by default |

## Controls
- TLS everywhere; AES-256 encryption at rest (database and device storage for sensitive fields).
- Pseudonymous patient IDs; direct identifiers held in a separate, access-restricted table.
- Append-only audit log of every read of identifiable data and every write.
- Session timeout and device PIN for shared tablets; remote wipe of the offline store.
- Independent penetration test before rollout (KPI: 0 critical vulnerabilities).
- Data-processing agreements with each site; DPIA kept in `docs/governance/`.
