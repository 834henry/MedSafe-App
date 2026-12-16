.PHONY: up down codegen test lint

up:
	docker compose -f infra/docker/docker-compose.yml up -d

down:
	docker compose -f infra/docker/docker-compose.yml down

codegen:
	./scripts/codegen.sh

test:
	cd apps/api && php artisan test
	cd apps/web && npm test
	cd apps/ai && pytest

lint:
	cd apps/web && npm run lint
	cd apps/ai && ruff check .
