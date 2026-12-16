#!/usr/bin/env bash
# Regenerate types from packages/shared-schema (ADR-0002).
set -euo pipefail
cd "$(dirname "$0")/.."
SCHEMAS=packages/shared-schema/schemas
npx --yes json-schema-to-typescript -i "$SCHEMAS" -o apps/web/src/core/api/generated --cwd "$SCHEMAS"
datamodel-codegen --input "$SCHEMAS" --input-file-type jsonschema --output apps/ai/app/core/generated
echo "Types regenerated."
