# Traceability: proposal → build

| Proposal item | Requirement | Stage | Verified by |
|---|---|---|---|
| SO2: ≥3,000 profiles, κ ≥ 0.70 | Dual annotation tool with κ report | 1 | κ report export |
| SO3: offline-capable platform | Offline sync, PWA | 2 | Sync test suite (≥ 99% pass) |
| SO3: DTP AUROC ≥ 0.80, sensitivity ≥ 0.80 | Engine 1 + evaluation pipeline | 6 | Internal validation report |
| SO3: assistant ≥ 90%, 0 critical errors | Engine 4 + 200-question test harness | 6 | Graded test set |
| SO4: SUS ≥ 70, task completion ≥ 85% | Usability rounds | 7 | Usability report |
| SO4: AI silent-mode safety review | `silent` engine mode + comparison report | 6–7 | Silent-mode report |
| SO5: DTPs per pharmacist-month | Outcome logging + research export | 5, 8 | Platform logs |
| SO5: ≥3× ADR reports to NPC | e-Yellow Form + submission receipts | 4 | NPC acknowledgements |
| SO6: external validation (Ekiti) | Site config + drift/performance pipeline | 8 | External validation report |
| Risk: model below threshold | `rules_only` mode per DTP category | 3, 6 | Feature flag test |
| M&E: AI incident review in 72 h | AI incident log | 6 | Incident register |
