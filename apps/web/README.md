# Web — React PWA

Created by `scripts/bootstrap.sh` (Vite + React + TypeScript).

## Planned structure
```
src/
├── app/               shell, routing, providers, layout
├── core/
│   ├── api/           HTTP client (generated types from shared-schema)
│   ├── auth/          session, roles, device PIN
│   ├── offline/       Dexie database, outbox, sync engine
│   ├── flags/         feature flags per site / module / engine
│   ├── ai/            ONNX Runtime Web loader, suggestion + decision UI primitives
│   └── kb/            knowledge-base snapshot and delta updates
├── modules/           one folder per clinical module (see registry.ts)
│   ├── cmr/
│   ├── dtp/
│   ├── interactions/
│   ├── pharmacovigilance/
│   ├── messaging/
│   ├── analytics/
│   └── annotation/    Stage 1 research tool
├── shared/            UI components, design tokens, utilities
└── service-worker.ts
```

## Key libraries (proposed)
Vite PWA plugin (Workbox) · Dexie · TanStack Query · React Router · onnxruntime-web · Zod · Vitest + Playwright.
