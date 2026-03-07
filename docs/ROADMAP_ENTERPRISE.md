# Roadmap: hacia una arquitectura enterprise real

Mejoras priorizadas para evolucionar la arquitectura hacia microservicios con eventos en entornos productivos. Adopción por fases según impacto y capacidad del equipo.

---

## 1. API Gateway (o BFF)

**Qué:** Un único punto de entrada para clientes (web/móvil) que enruta a users, orders e inventory.

**Motivación:** Centralizas autenticación (validar JWT una vez), rate limiting, CORS, y evitas exponer N URLs de servicios. Los clientes solo conocen un único dominio.

**Opciones:**
- **Kong / APISIX / Traefik:** gateway genérico, plugins (JWT, rate limit, logging).
- **BFF (Backend for Frontend):** un servicio ligero (ej. FastAPI) que orquesta llamadas a users/orders/inventory y devuelve un modelo unificado; el gateway apunta solo al BFF.

**Recomendación:** Empezar con **Traefik o Kong** en Docker delante de los tres servicios; después, si hace falta una API unificada por cliente, añadir un BFF.

---

## 2. Observabilidad “de verdad”

**Qué:** Trazado distribuido, métricas y logs centralizados.

**Motivación:** En producción necesitas seguir una request de punta a punta (gateway → users → Kafka → orders → inventory), ver latencias por servicio y buscar logs por `request_id` o `trace_id`.

**Mejoras concretas:**
- **Distributed tracing:** OpenTelemetry en cada servicio; export a Jaeger o Tempo. El `X-Request-ID` actual se convierte en `trace_id` y se propaga en headers y en eventos de Kafka.
- **Métricas:** Prometheus (contadores de requests, latencias, errores por endpoint); Grafana para dashboards. Endpoint `/metrics` en cada servicio.
- **Logs:** Formato JSON con `trace_id`, `service`, `level`; envío a Loki, Elasticsearch o Datadog. Evitar solo stdout suelto.

**Orden sugerido:** 1) OpenTelemetry + Jaeger, 2) Prometheus + `/metrics`, 3) logs estructurados a un agregador.

---

## 3. Resiliencia y comunicación entre servicios

**Qué:** Que un fallo o lentitud de un servicio no tumbe el resto; timeouts, reintentos y circuit breaker.

**Motivación:** En empresa asumes que servicios y redes fallan; la arquitectura debe degradar de forma controlada.

**Mejoras:**
- **Timeouts y reintentos:** En cualquier cliente HTTP (si en el futuro orders/users llaman a otro servicio), timeouts razonables y reintentos con backoff (ej. 1s, 2s, 4s).
- **Circuit breaker:** Si “users” no responde, orders deja de llamarlo durante X segundos y devuelve una respuesta controlada (ej. 503 o “servicio no disponible”) en lugar de colgar.
- **Kafka:** Reintentos ya los tienes en el consumer; añadir **dead letter queue (DLQ)**: si un mensaje falla N veces, enviarlo a un topic `orders.events.dlq` y seguir consumiendo. Así no bloqueas el consumer y puedes reprocesar o analizar fallos.

**Herramientas:** Para HTTP, algo tipo **Tenacity** (reintentos) y **pybreaker** (circuit breaker) o un sidecar (Istio) si más adelante usas malla de servicios.

---

## 4. Eventos y Kafka “enterprise”

**Qué:** Contratos claros de eventos, evolución sin romper consumidores, y consumo fiable.

**Motivación:** En la vida real hay muchos consumidores, versiones distintas y requisitos de auditoría y reproceso.

**Mejoras:**
- **Schema Registry (Confluent o Redpanda):** Definir schemas (Avro o JSON Schema) para cada evento; el registry valida que productores y consumidores usen versiones compatibles. Evita “te mandé un campo nuevo y te rompí”.
- **Idempotencia en consumers:** Clave por `event_id` (o `order_id` + `event_type`); antes de procesar, comprobar si ya lo procesaste (tabla o cache). Así un reproceso o doble entrega no duplica reservas de stock.
- **Outbox pattern (opcional):** En vez de publicar a Kafka justo después de guardar la orden, escribir el evento en una tabla `outbox` en la misma transacción que la orden; un proceso lee la outbox y publica a Kafka. Así no pierdes eventos si Kafka cae después del commit.
- **Particionado y orden:** Si necesitas orden por `order_id` o `user_id`, publicar con esa key para que todos los eventos de la misma entidad vayan a la misma partición.

---

## 5. Persistencia y datos por servicio

**Qué:** Cada microservicio con su propia base de datos (o esquema) y sin acceder a las tablas de otros.

**Motivación:** Es el estándar “database per service”; evita acoplamiento y permite escalar y desplegar servicios de forma independiente.

**Mejoras:**
- Sustituir **InMemory** por **PostgreSQL (o SQLite para dev)** en users, orders e inventory.
- **Migrations** (Alembic o similar) para esquema versionado.
- Si orders necesita “datos de usuario”, obtenerlos por **eventos** (réplica local de “user created/updated”) o por **API** (llamada HTTP a users con el token o un token de servicio), no por acceso directo a la DB de users.

---

## 6. Seguridad “enterprise”

**Qué:** Secrets fuera del código, tokens con refresh y, si hace falta, comunicación interna cifrada.

**Motivación:** En empresa se audita cómo se gestionan secretos y se exige rotación y límite de impacto de un token robado.

**Mejoras:**
- **Secrets:** No dejar `JWT_SECRET` (ni DSNs de DB) en `.env` en repo; usar **Vault**, **AWS Secrets Manager** o variables de entorno inyectadas por el orquestador (K8s secrets, etc.).
- **Refresh tokens:** Access token corto (ej. 15 min) + refresh token largo; el cliente renueva sin pedir password otra vez. Invalidación de refresh tokens en blacklist o en DB.
- **Comunicación servicio a servicio:** Si orders llama a users por HTTP, usar **mTLS** o al menos un **service account / API key** en lugar del JWT del usuario para llamadas internas.
- **Rate limiting y protección:** En el API Gateway (o en cada servicio): límite por IP o por `user_id` para evitar abusos.

---

## 7. Despliegue y operación

**Qué:** Contenedores orquestados, varias réplicas, health/ready y límites de recursos.

**Motivación:** Alta disponibilidad y despliegues sin caídas (rolling updates).

**Mejoras:**
- **Kubernetes (o similar):** Deploy de users, orders, inventory y Kafka en un cluster; servicios como `Deployment` con 2+ réplicas. Health/ready que ya tienes sirven para que K8s no envíe tráfico a pods no listos.
- **Resource limits:** CPU/memoria por contenedor para que un servicio desbocado no mate al nodo.
- **Config por entorno:** Diferentes valores de `JWT_SECRET`, DSNs, bootstrap de Kafka, etc. para dev / staging / prod (ConfigMaps, Helm values, etc.).

---

## 8. Testing y contratos

**Qué:** Tests de integración con dependencias reales (DB, Kafka) y contratos entre servicios.

**Motivación:** En microservicios, los fallos suelen estar en la integración y en cambios de contrato (API o eventos).

**Mejoras:**
- **Testcontainers:** En CI, levantar PostgreSQL y Kafka en contenedores; tests de integración que crean usuario, publican evento y comprueban que inventory reserva. Así validas el flujo completo sin mocks de Kafka.
- **Contract testing (Pact o similar):** Orders define “espero que users exponga este formato de usuario”; users tiene tests que verifican cumplir ese contrato. Así puedes evolucionar users sin romper orders por sorpresa.
- **Contract para eventos:** Igual pero para payloads de Kafka (schema registry ayuda); tests que comprueban que el producer emite el schema que los consumers esperan.

---

## Orden sugerido (prioridad práctica)

| Fase | Enfoque | Acciones |
|------|--------|----------|
| **1** | Observabilidad y operación | OpenTelemetry + Jaeger, Prometheus + `/metrics`, logs JSON con `trace_id`. |
| **2** | Datos y eventos | PostgreSQL por servicio, migrations; idempotencia en consumer; opcional DLQ y Schema Registry. |
| **3** | Entrada única y seguridad | API Gateway (Traefik/Kong), JWT en gateway; secrets en Vault o env inyectado; refresh tokens si aplica. |
| **4** | Resiliencia | Timeouts/reintentos en clientes HTTP; circuit breaker donde haya llamadas entre servicios; DLQ en Kafka. |
| **5** | Escala y despliegue | K8s (o ECS), 2+ réplicas, resource limits; Testcontainers en CI. |

---

## Resumen

- **API Gateway:** Sí, recomendable; centraliza auth, rate limit y simplifica el cliente.
- **Rendimiento:** Primero observabilidad (métricas y traces) para medir; luego optimizar cuellos de botella (DB, Kafka, serialización). Cache (Redis) solo donde los datos lo permitan.
- **Lo que más acerca a “empresa real”:** Schema Registry + idempotencia en eventos, DB por servicio, observabilidad distribuida, secrets fuera del código y despliegue orquestado con health checks.

Este roadmap se puede ir aplicando por fases según prioridad de negocio y tiempo del equipo.
