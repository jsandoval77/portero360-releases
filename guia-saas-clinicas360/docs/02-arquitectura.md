# 02 · Arquitectura

## Vista general

```
                 ┌──────────────────────────────────────────────┐
 Navegador  ───► │ apps/web  (Next.js 15)                        │
 (panel,         │  ├─ middleware: resuelve empresa por subdominio│
  portal,        │  ├─ server actions / route handlers            │
  pública)       │  └─ /api/webhooks/* (WhatsApp, pagos)          │
                 └───────────────┬──────────────────────────────┘
                                 │ usa
                 ┌───────────────▼──────────────┐
                 │ packages/core (dominio puro)  │  scheduling, appointments,
                 │  servicios + esquemas Zod     │  permissions, notifications…
                 └───────────────┬──────────────┘
                                 │
     ┌───────────────────────────┼─────────────────────────────┐
     ▼                           ▼                             ▼
 PostgreSQL 16              Redis + BullMQ                MinIO (S3)
 (Prisma + RLS)             (colas)                       (adjuntos)
                                 ▲
                 ┌───────────────┴──────────────┐
                 │ apps/worker                   │  recordatorios, envíos WhatsApp,
                 │ (procesos BullMQ)             │  lista de espera, reportes, IA
                 └───────┬──────────────┬───────┘
                         ▼              ▼
              Gateway WhatsApp propio   Qwen (API compatible OpenAI)
```

## Estructura del monorepo

```
clinicas360-app/
├─ apps/
│  ├─ web/
│  │  └─ src/
│  │     ├─ app/
│  │     │  ├─ (marketing)/           # clinicas360.com
│  │     │  ├─ (tenant-public)/       # {empresa}.clinicas360.com  página + reservar
│  │     │  ├─ (portal)/portal/       # portal del cliente
│  │     │  ├─ (panel)/panel/         # panel de la empresa
│  │     │  ├─ (platform)/admin/      # backoffice superadmin
│  │     │  └─ api/                   # webhooks, auth, archivos
│  │     ├─ components/               # componentes de la app (usan packages/ui)
│  │     ├─ lib/                      # auth, tenant, i18n, utilidades web
│  │     └─ middleware.ts
│  └─ worker/
│     └─ src/jobs/                    # reminders.ts, whatsapp-send.ts, waitlist.ts, ai-reply.ts
├─ packages/
│  ├─ db/          # schema.prisma, migraciones, seed, getTenantDb(), SQL de RLS
│  ├─ core/        # dominio: scheduling/, appointments/, permissions/, schemas/, env.ts
│  ├─ ui/          # sistema de diseño (shadcn personalizado, tokens)
│  └─ config/      # eslint, tsconfig, tailwind preset
├─ docs/           # esta guía + adr/
├─ e2e/            # pruebas Playwright
├─ docker/         # Dockerfiles, docker-compose.yml, Caddyfile
└─ CLAUDE.md
```

## Multiempresa (tenancy)

**Modelo:** una base de datos compartida, columna `tenantId` en cada tabla de negocio.

1. **Resolución de la empresa:** `middleware.ts` lee el host:
   - `admin.clinicas360.com` → backoffice.
   - `clinicas360.com` / `www` → marketing.
   - `{slug}.clinicas360.com` → busca empresa por `slug` (caché en Redis 60 s) y reescribe a `/(tenant)/…` con cabecera `x-tenant-id`.
   - Dominio personalizado (v1.0) → tabla `TenantDomain`.
   - En desarrollo: `{slug}.localhost:3000`.
2. **Acceso a datos:** `getTenantDb(tenantId)` devuelve un Prisma Client extendido que:
   - agrega `where: { tenantId }` a todas las lecturas/actualizaciones/borrados,
   - agrega `tenantId` en las creaciones,
   - ejecuta dentro de una transacción con `SET LOCAL app.tenant_id = '<id>'` para que apliquen las políticas **RLS**.
3. **Sesión:** la sesión de Better Auth guarda `activeTenantId`; el servidor verifica que el usuario es miembro de esa empresa en cada petición.
4. **Prueba obligatoria:** suite E2E `aislamiento.spec.ts` intenta leer/escribir datos de otra empresa por URL, server action y API; todo debe fallar.

## Permisos

- Archivo único `packages/core/permissions/matrix.ts`: `rol → lista de "recurso:acción"`.
- `requirePermission(ctx, "appointments:update")` en servidor; `can("appointments:update")` en cliente solo para mostrar/ocultar.
- Profesionales: filtro adicional "solo lo propio" donde aplique (`ownOnly`).
- El asistente IA es una **cuenta de servicio** con rol `ai_agent` y permisos mínimos.

## Motor de agenda (`packages/core/scheduling`)

Funciones puras y probadas al 100 %:
- `getAvailability({ tenant, service, providerId?, locationId?, from, to })` → espacios disponibles.
  Disponibilidad = horario semanal − excepciones − bloqueos − citas activas − holds vigentes, respetando duración + margen, paso de 15 min, anticipación mínima/máxima y zona horaria.
- `holdSlot()` → reserva temporal de 5 min (portal, página pública e IA).
- `bookAppointment()` → transacción; la restricción de exclusión de PostgreSQL es la última defensa contra doble reserva.
- Todas reciben un `clock` inyectable para pruebas.

## Colas (BullMQ en `apps/worker`)

| Cola | Trabajos |
|---|---|
| `notifications` | recordatorios 48 h / 3 h, confirmaciones, post-cita, cumpleaños |
| `whatsapp-out` | envío al gateway con límite de velocidad por número (evitar bloqueos) |
| `ai` | respuestas del asistente Qwen a mensajes entrantes |
| `waitlist` | ofrecer espacio liberado al siguiente en lista |
| `maintenance` | expirar holds, limpiar OTP, reportes nocturnos, respaldos |

Los trabajos son **idempotentes** (clave única por cita + tipo) y con reintentos exponenciales.

## Integraciones (adaptadores en `packages/core/integrations`)

Cada integración tiene una **interfaz** y un **adaptador falso** para pruebas:
- `MessagingProvider` → `whatsappGateway` (propio) y `email` (SMTP).
- `LlmProvider` → `qwen` (endpoint compatible OpenAI con function calling).
- `PaymentProvider` → `sinpeManual`, `cardProvider` (a definir).
- `InvoicingProvider` → API de facturación electrónica propia.
- `StorageProvider` → MinIO/S3 con URLs firmadas de corta duración.

## Variables de entorno (validadas con Zod en `packages/core/env.ts`)

```
DATABASE_URL=
REDIS_URL=
APP_ROOT_DOMAIN=clinicas360.com
BETTER_AUTH_SECRET=
WHATSAPP_GATEWAY_URL=
WHATSAPP_GATEWAY_TOKEN=
WHATSAPP_WEBHOOK_SECRET=
QWEN_BASE_URL=
QWEN_API_KEY=
QWEN_MODEL=
SMTP_URL=
S3_ENDPOINT=
S3_BUCKET=
S3_ACCESS_KEY=
S3_SECRET_KEY=
```

## Despliegue (detalle completo en `07-despliegue-inmotion-cloudflare.md`)

- Servidor: **el servidor existente de InMotion Hosting**. DNS, SSL público, WAF y caché: **Cloudflare**.
- Cloudflare con registros `@` y `*` en modo proxy y SSL **Full (strict)** con **certificado de origen** de
  Cloudflare (`clinicas360.com` + `*.clinicas360.com`) instalado en el servidor.
- Sin cPanel: `docker/docker-compose.prod.yml` con `caddy`, `web`, `worker`, `postgres`, `redis`, `minio`.
- Con cPanel/WHM: servicios del sistema (PM2 para `web` y `worker`, PostgreSQL, Redis) y proxy de Apache.
- La IP real del visitante se toma de `CF-Connecting-IP` (`apps/web/src/lib/ip.ts`); el firewall solo acepta
  80/443 desde rangos de Cloudflare.
- Respaldos: `pg_dump` cifrado diario + réplica de MinIO; prueba de restauración mensual.
- Entornos: `local`, `staging` (`*.staging.clinicas360.com`) y `production`.
- CI (GitHub Actions): lint, typecheck, test, e2e contra Postgres de servicio, build de imágenes.
- Observabilidad: logs JSON (pino) sin datos personales, métricas de colas, alertas de errores.
