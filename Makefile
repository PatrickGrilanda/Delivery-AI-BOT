.PHONY: help install venv activate migrate run test clean docker-up docker-down docker-build shell superuser up down seed

PYTHON := python3
VENV := .venv
PIP := $(VENV)/bin/pip
PYTHON_VENV := $(VENV)/bin/python
MANAGE := $(PYTHON_VENV) manage.py

help:
	@echo "Comandos disponíveis:"
	@echo "  make install      - Cria venv e instala dependências"
	@echo "  make venv         - Cria apenas o ambiente virtual"
	@echo "  make deps         - Instala dependências no venv existente"
	@echo "  make migrate      - Executa migrações do Django"
	@echo "  make migrations   - Cria novas migrações"
	@echo "  make run          - Inicia o servidor Django"
	@echo "  make test         - Executa os testes"
	@echo "  make shell        - Abre o shell do Django"
	@echo "  make superuser    - Cria um superusuário"
	@echo "  make clean        - Remove arquivos temporários e cache"
	@echo "  make docker-up    - Inicia containers Docker"
	@echo "  make docker-down  - Para containers Docker"
	@echo "  make docker-build - Rebuild dos containers Docker"
	@echo "  make docker-logs  - Mostra logs dos containers"
	@echo "  make up           - Inicia tudo no Docker (migrate + seed)"
	@echo "  make down         - Para e remove containers Docker"
	@echo "  make seed         - Popula o banco com produtos de exemplo"

venv:
	$(PYTHON) -m venv $(VENV)
	@echo "Ambiente virtual criado em $(VENV)"
	@echo "Ative com: source $(VENV)/bin/activate"

deps:
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

install: venv deps
	@echo "Instalação completa!"

migrate:
	$(MANAGE) migrate

migrations:
	$(MANAGE) makemigrations

run:
	$(MANAGE) runserver

test:
	$(MANAGE) test

shell:
	$(MANAGE) shell

superuser:
	$(MANAGE) createsuperuser

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	rm -rf .coverage htmlcov/

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-build:
	docker-compose up -d --build

docker-logs:
	docker-compose logs -f

up:
	docker-compose up -d
	docker-compose exec web python manage.py migrate
	docker-compose exec web python manage.py seed_products
	@echo "Projeto rodando em http://localhost:9700"

seed:
	docker-compose exec web python manage.py seed_products

down:
	docker-compose down
