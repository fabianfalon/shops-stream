# ShopStream - Comandos del curso
# Uso: make up, make down, make logs, etc.

.PHONY: up down down-force down-nuclear logs build restart ps test help loki-plugin

# Instala el plugin de Loki para Docker (idempotente). Necesario para que los logs lleguen a Loki.
loki-plugin:
	@docker plugin inspect loki >/dev/null 2>&1 || \
		docker plugin install grafana/loki-docker-driver:latest --alias loki --grant-all-permissions

up: loki-plugin
	docker compose up

# -t 5: espera máximo 5s por contenedor antes de forzar; evita colgar en Loki/Kafka.
down:
	docker compose down -t 5

# Si make down se queda colgado o ves "Error while Killing" (p. ej. tras Ctrl+C), usa:
# -s SIGKILL para forzar; el driver Loki a veces hace que kill tarde (flush de logs).
down-force:
	docker compose kill -s SIGKILL
	docker compose down -t 2

# Si down-force se cuelga: abre OTRA terminal, cd al proyecto y ejecuta:
#   make down-nuclear
# o directamente:  bash scripts/kill-all-containers.sh
down-nuclear:
	@bash scripts/kill-all-containers.sh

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
	@echo "  make up          - Levanta todos los servicios (instala plugin Loki si falta)"
	@echo "  make loki-plugin - Instala el plugin Docker de Loki (solo si no está instalado)"
	@echo "  make down        - Detiene y elimina contenedores (timeout 5s)"
	@echo "  make down-force  - Kill SIGKILL + down (si se cuelga, en otra terminal: make down-nuclear)"
	@echo "  make down-nuclear - Mata todos los contenedores por ID y down (cuando down-force cuelga)"
	@echo "  make logs        - Muestra logs en vivo"
	@echo "  make build       - Construye las imágenes"
	@echo "  make restart     - down + up"
	@echo "  make ps          - Estado de los contenedores"
	@echo "  make test        - Ejecuta tests de los 3 microservicios"
	@echo "  make test-users  - Tests solo del servicio users"
	@echo "  make test-orders - Tests solo del servicio orders"
	@echo "  make test-inventory - Tests solo del servicio inventory"
