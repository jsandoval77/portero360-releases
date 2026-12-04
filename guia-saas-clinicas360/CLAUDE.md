# CLAUDE.md — Clínicas360

Plataforma SaaS multiempresa de agendas, citas, portal de clientes y verificaciones.
Propiedad de Desarrollo Sitios CR SRL. Primera vertical: clínicas dentales (Costa Rica).

Lea `docs/` antes de cualquier tarea grande. Las decisiones de arquitectura viven en `docs/adr/`.

## Stack (no cambiar sin un ADR)
- Monorepo **pnpm + Turborepo**: `apps/web` (Next.js 15, App Router), `apps/worker` (colas), `packages/db` (Prisma), `packages/core` (lógica de dominio pura), `packages/ui` (componentes).
- **TypeScript estricto** (`strict: true`, sin `any` salvo justificación en comentario).
- **PostgreSQL 16** + **Prisma**. Redis + **BullMQ** para trabajos programados.
- **Better Auth** (organizaciones, 2FA, OTP por teléfono/correo).
- **Tailwind CSS v4 + shadcn/ui + Radix + lucide-react**. Formularios: react-hook-form + Zod. Tablas: TanStack Table.
- Almacenamiento de archivos compatible con S3 (MinIO en propio servidor).
- Pruebas: **Vitest** (unidad/integración) y **Playwright** (E2E y capturas).
- Idioma de la interfaz: **español (es-CR)** por defecto; preparado para inglés con `next-intl`.

## Comandos
```bash
pnpm install
pnpm dev            # web + worker
pnpm db:migrate     # prisma migrate dev
pnpm db:seed        # datos demo (2 empresas, usuarios de cada rol)
pnpm lint && pnpm typecheck
pnpm test           # vitest
pnpm e2e            # playwright (usa --trace off salvo para depurar)
```

## Reglas NO negociables
1. **Multiempresa:** toda tabla de negocio tiene `tenantId`. Nunca consultar sin filtro de empresa. Use siempre `getTenantDb(tenantId)` (extensión de Prisma) — **prohibido** importar el cliente Prisma crudo en `apps/web` fuera de `packages/db`. Además existe RLS en PostgreSQL como segunda defensa.
2. **Autorización en el servidor:** cada server action / route handler llama a `requirePermission(ctx, "recurso:acción")`. Ocultar un botón NO es seguridad.
3. **Validación:** toda entrada pasa por un esquema Zod compartido en `packages/core/schemas`.
4. **Fechas:** guardar en UTC, mostrar en la zona horaria de la empresa (por defecto `America/Costa_Rica`). Usar `date-fns-tz`. Nunca `new Date()` para lógica de agenda sin zona.
5. **Agenda sin doble reserva:** la base de datos tiene restricción de exclusión (ver `docs/03-datos.md`). La lógica de disponibilidad vive solo en `packages/core/scheduling`.
6. **Datos de salud:** notas clínicas y adjuntos solo para roles autorizados; todo acceso queda en `AuditLog`. El asistente IA nunca recibe notas clínicas.
7. **Secretos** solo en variables de entorno validadas en `packages/core/env.ts`. Nunca en el código ni en los logs.
8. **Dinero** en enteros (céntimos) + código de moneda (`CRC`, `USD`).
9. **Accesibilidad AA**, diseño móvil primero, modo claro y oscuro.
10. **Textos de interfaz en español**, tono cálido y profesional, usando "usted".
11. **Producción detrás de Cloudflare** en el servidor de InMotion (ver `docs/07-despliegue-inmotion-cloudflare.md`):
    IP del visitante solo desde `getClientIp()` (`CF-Connecting-IP`), nunca `req.ip` directo; rutas privadas
    (`/panel`, `/portal`, `/admin`, `/api`) con `Cache-Control: private, no-store`; endpoint `/api/health` obligatorio.

## Flujo de trabajo con agentes (obligatorio para funciones nuevas)
Para cada función use los agentes en este orden (o el comando `/nueva-funcion`):
1. `arquitecto` → plan, impacto en datos, permisos y pantallas. Escribe/actualiza un ADR si cambia algo estructural.
2. `db-engineer` → esquema Prisma, migración, índices, RLS, seeds.
3. `backend-api` → servicios en `packages/core`, server actions, validación y permisos.
4. `ui-designer` → diseño visual de las pantallas usando el sistema de `docs/04-diseno.md` (y la skill frontend-design si está disponible).
5. `frontend-dev` → conectar las pantallas con datos, formularios, estados de carga/vacío/error.
6. `integraciones` → solo si toca WhatsApp, Qwen, correo, pagos o facturación.
7. `qa-tester` → pruebas Vitest + Playwright, capturas móvil/escritorio.
8. `security-auditor` → aislamiento entre empresas, permisos, datos sensibles.
9. `ux-reviewer` → textos, accesibilidad y consistencia visual.

Los pasos 4 y 5 pueden ir en paralelo cuando el contrato de datos ya está definido.

## Definición de "terminado"
- [ ] `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm e2e` en verde.
- [ ] Prueba E2E que demuestra que la empresa A **no** ve datos de la empresa B.
- [ ] Estados de carga (skeleton), vacío (con ilustración y acción) y error en cada pantalla.
- [ ] Capturas en 390 px y 1440 px revisadas, modo claro y oscuro.
- [ ] Permisos verificados en el servidor y probados.
- [ ] Textos en español revisados por `ux-reviewer`.
- [ ] Commit pequeño con mensaje en español: `feat(citas): reprogramación desde el portal`.

## Convenciones
- Carpetas en inglés (`appointments`, `services`), textos de UI en español.
- Componentes `PascalCase.tsx`, utilidades `camelCase.ts`, rutas en español para el usuario final (`/portal/mis-citas`).
- Server actions en `apps/web/src/app/**/actions.ts`, nunca lógica de negocio dentro de componentes.
- Errores de dominio tipados (`AppError` con `code`) y mensajes amigables en la UI.
