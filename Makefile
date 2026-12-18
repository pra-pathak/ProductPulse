.PHONY: setup migrate seed-demo dev test smoke
setup:
	uv sync --locked
	npm --prefix apps/web ci
	docker compose up -d --wait db
migrate:
	uv run --locked --env-file .env python infra/migrate.py
seed-demo:
	uv run --locked python ml/scripts/seed.py
dev:
	uv run --locked --env-file .env python infra/dev.py
test:
	uv run --locked ruff check ml services infra
	uv run --locked ruff format --check ml services infra
	uv run --locked --env-file .env python -m pytest -q
	npm --prefix apps/web run lint
	npm --prefix apps/web run typecheck
	npm --prefix apps/web test
smoke:
	npm --prefix apps/web run build
	uv run --locked --env-file .env python infra/dev.py --smoke

.PHONY: model-cache train-baseline evaluate evaluate-test
model-cache:
	uv run --locked --env-file .env python ml/scripts/cache_encoder.py
train-baseline:
	uv run --locked python ml/scripts/train.py
evaluate:
	uv run --locked python -m ml.scripts.evaluate --split dev
evaluate-test:
	uv run --locked python -m ml.scripts.evaluate --split test

.PHONY: evaluate-retrieval evaluate-signals
evaluate-retrieval:
	uv run --locked --env-file .env python evals/scripts/retrieval.py
evaluate-signals:
	uv run --locked python evals/scripts/signals.py
