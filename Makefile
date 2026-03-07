# ShopStream - Comandos del curso
# Uso: make up, make down, make logs, etc.

.PHONY: up down logs build restart ps test help

up:
	docker compose up

down:
	docker compose down

logs:
	docker compose logs -f

build:
	docker compose build

restart: down up

ps:
	docker compose ps

# Tests (requieren venv con dependencias)
test-users:
	cd users && PYTHONPATH=.. pytest tests -v

test-orders:
	cd orders && PYTHONPATH=.. pytest tests -v

test-inventory:
	cd inventory && PYTHONPATH=.. pytest tests -v

test: test-users test-orders test-inventory

help:
	@echo "Comandos disponibles:"
	@echo "  make up          - Levanta todos los servicios (Docker Compose)"
	@echo "  make down        - Detiene y elimina contenedores"
	@echo "  make logs        - Muestra logs en vivo"
	@echo "  make build       - Construye las imágenes"
	@echo "  make restart     - down + up"
	@echo "  make ps          - Estado de los contenedores"
	@echo "  make test        - Ejecuta tests de los 3 microservicios"
	@echo "  make test-users  - Tests solo del servicio users"
	@echo "  make test-orders - Tests solo del servicio orders"
	@echo "  make test-inventory - Tests solo del servicio inventory"
