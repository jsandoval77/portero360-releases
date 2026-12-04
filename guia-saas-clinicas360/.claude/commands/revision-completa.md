---
description: Revisión completa antes de entregar o desplegar, usando QA, seguridad, UX y arquitecto.
---

Haz una revisión completa del estado actual del repositorio (o de la rama actual frente a main).

1. **qa-tester**: ejecuta toda la suite (`pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm e2e`), incluida `e2e/aislamiento.spec.ts`, y genera capturas de las pantallas principales (página pública, reserva, portal, agenda, ficha de cliente, bandeja, configuración) en móvil y escritorio, claro y oscuro.
2. **security-auditor**: revisión de seguridad y privacidad completa según docs/05.
3. **ux-reviewer**: textos, accesibilidad (axe) y consistencia visual sobre las capturas.
4. **arquitecto**: verifica que el código respeta CLAUDE.md y los ADR; lista deuda técnica.

Entrega un informe único con: estado de pruebas, hallazgos priorizados (Crítico/Alto/Medio/Bajo), capturas a revisar y una recomendación final: **listo / listo con observaciones / no listo**. No corrijas nada sin mi aprobación, salvo textos.
