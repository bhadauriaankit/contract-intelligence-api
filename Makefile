.PHONY: up down build logs shell test clean

up:
	docker-compose up -d
	@echo "Waiting for services to start..."
	@sleep 5
	@echo "Initializing database..."
	docker-compose exec app python -m app.init_db
	@echo "Services are ready!"
	@echo "API docs: http://localhost:8000/docs"

down:
	docker-compose down

build:
	docker-compose build

logs:
	docker-compose logs -f

shell:
	docker-compose exec app /bin/bash

test:
	docker-compose exec app pytest tests/ -v

clean:
	docker-compose down -v
	rm -rf uploads/*
	rm -f contract_db.db

restart:
	docker-compose restart app

init-db:
	docker-compose exec app python -m app.init_db