---
description: Construye una función nueva pasando por todos los agentes (plan, datos, backend, diseño, frontend, integraciones, pruebas, seguridad y UX).
argument-hint: <descripción de la función>
---

Función a construir: $ARGUMENTS

Sigue este proceso y no saltes pasos. Al terminar cada paso, muestra un resumen corto antes de continuar.

1. **arquitecto**: crea el plan con el formato de su definición. Muéstramelo y ESPERA mi aprobación.
2. **db-engineer**: si el plan tiene cambios de datos, aplícalos (migración + RLS + seed). Si no, omite este paso y dilo.
3. **backend-api**: servicios en packages/core, esquemas Zod, server actions con permisos y pruebas Vitest.
4. **integraciones**: solo si el plan toca WhatsApp, Qwen, correo, pagos, facturación, archivos o colas.
5. **ui-designer** y **frontend-dev**: en paralelo si el contrato de datos ya existe (usa worktrees separados); si no, primero ui-designer.
6. **qa-tester**: pruebas unitarias y E2E, aislamiento entre empresas, capturas móvil/escritorio en claro y oscuro.
7. **security-auditor**: revisión del diff. Corrige todo lo Crítico y Alto antes de continuar.
8. **ux-reviewer**: textos, accesibilidad y consistencia; aplica correcciones de texto.
9. Ejecuta `pnpm lint && pnpm typecheck && pnpm test && pnpm e2e` y muéstrame el resultado.
10. Propón el mensaje de commit en español (formato `feat(área): descripción`) y la lista de capturas que debo revisar.
