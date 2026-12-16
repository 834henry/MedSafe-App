# Environment setup

The developer machine for this project is **Windows 11** (`tmt`). Herd, VS Code and SPSS are already
present. This document gets a clean machine to a running stack.

## Prerequisites

| Tool | Version | Notes |
|---|---|---|
| Git + Git Bash | current | The `*.sh` scripts and `Makefile` need a POSIX shell. Git Bash or WSL2. |
| PHP | 8.2+ | Herd provides this on Windows. Confirm `php -v` resolves in Git Bash. |
| Composer | 2.x | — |
| Node.js | 20 LTS or 22 | With npm. |
| Python | 3.11+ | For `apps/ai` and the ML pipelines. |
| MySQL | 8.x | Via Docker Compose; no local install needed. |
| Docker Desktop | current | WSL2 backend. |
| ONNX Runtime | via npm / pip | `onnxruntime-web` in the browser, `onnxruntime` in Python. |
| R | 4.x | Only for `research/analysis`. Not needed to build the platform. |

## First run

```bash
# in Git Bash, from the repository root
cp .env.example .env            # then fill it in; never commit .env
./scripts/bootstrap.sh          # creates the Laravel, React and FastAPI apps in apps/
make codegen                    # generates types from packages/shared-schema
make up                         # docker compose: API, web, MySQL, AI service
```

Then `make test` and `make lint`. If `bootstrap.sh` cannot find a tool, it should say which — fix the
prerequisite rather than working around the script.

## Windows specifics worth knowing before they cost an afternoon

- **Line endings.** `.gitattributes` should force LF for `*.sh`. A shell script with CRLF fails with a
  confusing `bad interpreter` error.
- **Path length.** Enable long paths (`git config --system core.longpaths true`), or `node_modules`
  under a deep path will fail to install.
- **Case sensitivity.** Windows is case-insensitive; CI on Linux is not. An import of `./Modules/Dtp`
  that works locally will fail in CI. The cross-module import check catches some of this; careful
  casing catches the rest.
- **Docker file sharing.** Keep the repository on the same drive Docker Desktop has access to, and
  expect slow bind mounts on Windows — run the test suite inside the container where it matters.
- **Herd and Docker both want port 80.** Use Compose's mapped ports for the project and leave Herd for
  other work, or stop Herd while running the stack.

## Environment variables

Documented in `.env.example`. Grouped as:

- **API:** `APP_KEY`, database host, name, user, password, `APP_URL`, session lifetime.
- **Encryption:** the application key, and the **separate** key for the patient identifier table. These
  are deliberately different keys; using one for both defeats the point of separating the table.
- **AI service:** internal base URL, service token, model artefact storage path.
- **Web:** API base URL, feature-flag defaults (all `off`), knowledge-base bundle URL.
- **Sync:** batch size, max payload, backoff parameters.

Never commit a filled `.env`. Never put a real key in `.env.example`. Never log an environment variable.

## What runs where

| Component | Local | Deployed |
|---|---|---|
| `apps/web` | Vite dev server | Static build served over TLS; installable PWA |
| `apps/api` | Docker (PHP-FPM + nginx) | Laravel on institutional hosting, MySQL with AES-256 at rest |
| `apps/ai` | Docker (uvicorn) | FastAPI on a private network; reachable only from the API |
| MySQL | Docker | Encrypted at rest, daily encrypted backups, restore-tested |
| Model training | **The budgeted GPU workstation** | Never in the cloud — no identifiable data leaves institutional control |

The GPU workstation (≥ 24 GB VRAM, 64 GB RAM, 2 TB SSD) is where all training happens. That is a data
governance decision, not a performance one.

## The reference test device

A mid-range Android tablet of the budgeted class (₦300,000). Every NFR-PRF target is measured on it, not
on a developer laptop. Keep one configured with Chrome remote debugging available, and measure before
claiming a performance number.

## Getting PharmRef

The source is one HTML file. It is already on this machine at `~/pharmref/index.html`, under git with a
remote. Nothing needs recovering; see `docs/PHARMREF-RECOVERY.md`.

## Repository hygiene

Git-ignored and never committed: `.env`, `node_modules`, `vendor`, `__pycache__`, `ml/data/`,
trained model binaries, MedDRA data, `apps/*/generated/` if generation is reproducible in CI, any export
containing patient data.

## When something will not install

The proxy on this project's cloud sessions reaches package registries and GitHub but not arbitrary hosts.
If a dependency needs a host that is refused, say so rather than finding a route around it — and prefer a
dependency already in the stack. Adding one is a decision with a maintenance cost over 24 months, so it
gets raised, not assumed.
