.PHONY: help dev db-up db-down db-reset db-migrate db-seed install

help:
	@echo "SafePay Copilot MVP - Available Commands"
	@echo "=========================================="
	@echo "make install     - Install all dependencies"
	@echo "make dev         - Run all services in development mode"
	@echo "make db-up       - Start database services"
	@echo "make db-down     - Stop database services"
	@echo "make db-reset    - Reset database (destroys all data)"
	@echo "make db-migrate  - Run database migrations"
	@echo "make db-seed     - Seed database with demo data"

install:
	npm install
	cd web && npm install
	cd bff && pip install -r requirements.txt
	cd rag-service && pip install -r requirements.txt

dev:
	npm run dev

db-up:
	docker compose up -d
	@echo "Waiting for database to be ready..."
	@sleep 3
	@docker compose exec postgres pg_isready -U safepay

db-down:
	docker compose down

db-reset:
	docker compose down -v
	docker compose up -d
	@echo "Waiting for database to be ready..."
	@sleep 3
	@docker compose exec postgres pg_isready -U safepay

db-migrate:
	cd bff && alembic upgrade head

db-seed:
	cd db/seeds && python seed.py
