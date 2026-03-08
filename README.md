# ShopStream

Arquitectura de referencia: tres microservicios (users, orders, inventory) con **DDD**, **FastAPI**, **Kafka**, **JWT** y observabilidad (Sentry, request ID, health/ready).

## Estructura del proyecto

```
shopstream/
├── shared/                 # Código compartido
│   ├── auth/               # JWT (crear/validar token)
│   ├── events/             # Schemas de eventos
│   ├── kafka/              # Cliente Kafka
│   └── middleware/         # RequestID para logs distribuidos
├── users/                  # Microservicio de usuarios
│   ├── src/
│   │   ├── domain/         # Entidades, repositorios (puertos)
│   │   ├── application/    # Casos de uso
│   │   ├── infrastructure/ # Implementaciones (repos, eventos)
│   │   ├── api/            # FastAPI routes, DTOs
│   │   ├── config.py
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── orders/                 # Microservicio de órdenes (misma estructura)
├── inventory/              # Microservicio de inventario (misma estructura)
├── docker-compose.yml
└── README.md
```

## Flujo de eventos (Kafka)

| Quién   | Topic          | Publica / Consume |
|---------|----------------|--------------------|
| **Users**   | `users.events`   | Publica `user.created`, `user.updated` |
| **Orders**  | `users.events`   | **Consume** (solo log para ver flujo) |
| **Orders**  | `orders.events`  | Publica `order.created`, `order.status_changed` |
| **Inventory** | `orders.events` | **Consume**: reserva stock en `order.created`, libera en cancelación |

Los logs muestran cuándo se consume un evento (buscar `[ORDERS] Consumiendo` o `[INVENTORY] Consumiendo`).

### Autenticación (JWT)

- **Registro:** `POST /users` con `{"email", "full_name", "password"}`.
- **Login:** `POST /auth/login` con `{"email", "password"}` → devuelve `{ "access_token", "token_type": "bearer", "user_id", "email" }`.
- **Órdenes protegidas:** Crear/confirmar/cancelar orden requieren header `Authorization: Bearer <access_token>`. El `user_id` de la orden se toma del token (no se envía en el body).

Variables de entorno: `JWT_SECRET` debe ser el mismo en **users** y **orders** (en Docker se puede pasar con `JWT_SECRET=mi-secreto docker compose up`).

### Flujo de prueba

1. **Levantar todo:** `make up`
2. **Crear usuario** (con password):
   - `POST http://localhost:8001/users` con `{"email": "test@test.com", "full_name": "Test", "password": "secret123"}`
   - Anotar el `id` del usuario.
3. **Login** para obtener el token:
   - `POST http://localhost:8001/auth/login` con `{"email": "test@test.com", "password": "secret123"}`
   - Copiar `access_token`.
4. **Crear producto en inventario:**
   - `POST http://localhost:8003/products` con `{"name": "Laptop", "sku": "LAP-1", "quantity_available": 10}`
   - Anotar el `id` del producto.
5. **Crear orden** (con token; el user_id viene del JWT):
   - `POST http://localhost:8002/orders` con header `Authorization: Bearer <access_token>` y body `{"items": [{"product_id": "<id producto>", "quantity": 2, "unit_price": 999.99}]}`
   - En logs de **inventory**: `[INVENTORY] Consumiendo evento order.created` y `Stock reservado...`
6. **Comprobar reserva:** `GET http://localhost:8003/products/<product_id>` → `quantity_reserved: 2`, `quantity_free: 8`.
7. **Cancelar orden:** `POST http://localhost:8002/orders/<order_id>/cancel` con `Authorization: Bearer <access_token>`.

## Cómo ejecutar

### Con Docker Compose (recomendado)

```bash
docker compose up -d
```

Servicios:

- **Users**: http://localhost:8001  
- **Orders**: http://localhost:8002  
- **Inventory**: http://localhost:8003  
- **Kafka**: localhost:9092  

Health y readiness:

```bash
curl http://localhost:8001/health   # /ready también disponible
curl http://localhost:8002/health
curl http://localhost:8003/health
```

### Sin Docker (desarrollo local)

1. Tener Kafka en ejecución (por ejemplo con `docker compose up -d zookeeper kafka`).
2. Instalar dependencias y ejecutar cada servicio con `PYTHONPATH` apuntando a la raíz del repo:

```bash
# Terminal 1 - Users
export PYTHONPATH=$PWD
pip install -r users/requirements.txt
uvicorn src.main:app --reload --port 8001 --app-dir users

# Terminal 2 - Orders
export PYTHONPATH=$PWD
pip install -r orders/requirements.txt
uvicorn src.main:app --reload --port 8002 --app-dir orders

# Terminal 3 - Inventory
export PYTHONPATH=$PWD
pip install -r inventory/requirements.txt
uvicorn src.main:app --reload --port 8003 --app-dir inventory
```

## Tests

Desde la **raíz del proyecto** (para que `shared` esté en el path):

```bash
# Dependencias compartidas (solo una vez)
pip install -r shared/requirements.txt

# Users
cd users && pip install -r requirements.txt && PYTHONPATH=.. pytest -v && cd ..

# Orders
cd orders && pip install -r requirements.txt && PYTHONPATH=.. pytest -v && cd ..

# Inventory
cd inventory && pip install -r requirements.txt && PYTHONPATH=.. pytest -v && cd ..
```

O desde cada carpeta con `PYTHONPATH` incluyendo la raíz:

```bash
PYTHONPATH=/path/to/shopstream pytest users/tests -v
PYTHONPATH=/path/to/shopstream pytest orders/tests -v
PYTHONPATH=/path/to/shopstream pytest inventory/tests -v
```

## Observabilidad

- **Request ID:** Cada request tiene `X-Request-ID` (generado o propagado). La respuesta incluye el mismo header para trazabilidad entre servicios.
- **Logs estructurados:** `shared/observability` configura structlog; cada log en contexto HTTP incluye `request_id` y `service`. Con `*_LOG_JSON=1` la salida es JSON; si no, formato legible en consola.
- **Métricas Prometheus:** `GET /metrics` en cada servicio. Se exponen latencia (`http_request_duration_seconds`), tráfico (`http_requests_total`) y errores 5xx (`http_server_errors_total`) con labels acotados (method, endpoint normalizado, status).
- **Grafana local:** Con `make up` se levantan Prometheus (9090), Loki (3100) y Grafana (3000). Login Grafana `admin`/`admin`; dashboard **ShopStream — Four Golden Signals**; en **Explore → Loki** se ven los logs de users, orders e inventory (requiere instalar el plugin `grafana/loki-docker-driver` una vez). Ver `docs/OBSERVABILITY.md`.
- **Sentry:** Si se define `USERS_SENTRY_DSN`, `ORDERS_SENTRY_DSN` o `INVENTORY_SENTRY_DSN`, los errores no manejados se envían a Sentry (con integración FastAPI).
- **Health / Ready:** `GET /health` y `GET /ready` en cada servicio. Swagger en `/docs`.

## Decisiones de diseño

- **DDD:** dominio, aplicación e infraestructura separados; repositorios como puertos.
- **Auth:** JWT compartido (users emite, orders valida); contraseñas con bcrypt.
- **Eventos:** Kafka con schemas en `shared/events`; consumers con handlers por tipo de evento.
- **Trazabilidad:** Request ID en middleware compartido para logs distribuidos.
- **Observabilidad:** Logs estructurados (structlog), métricas Prometheus (`/metrics`), Sentry opcional, health/ready; ver `docs/ROADMAP_ENTERPRISE.md` para evolución (OpenTelemetry, dashboards).
- **Contenedores:** Imágenes slim, usuario no root, healthchecks.
