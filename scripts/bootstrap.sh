#!/usr/bin/env bash
# Stage 0: create the three applications inside apps/. Safe to re-run; skips apps that exist.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -f apps/api/artisan ]; then
  composer create-project laravel/laravel apps/api-tmp
  cp -rn apps/api-tmp/. apps/api/ && rm -rf apps/api-tmp
fi

if [ ! -f apps/web/package.json ]; then
  npm create vite@latest apps/web-tmp -- --template react-ts
  cp -rn apps/web-tmp/. apps/web/ && rm -rf apps/web-tmp
  (cd apps/web && npm install && npm install dexie vite-plugin-pwa onnxruntime-web @tanstack/react-query react-router-dom zod)
fi

if [ ! -f apps/ai/requirements.txt ]; then
  cat > apps/ai/requirements.txt <<'REQ'
fastapi
uvicorn[standard]
pydantic>=2
scikit-learn
xgboost
shap
onnx
onnxmltools
skl2onnx
pandas
ruff
pytest
REQ
fi

[ -f .env ] || cp .env.example .env
echo "Bootstrap complete. Next: make up"
