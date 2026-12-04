# 06 · Fases y prompts para Claude Code

Cómo usar este documento:
- Copie **un** prompt a la vez en Claude Code, dentro del repositorio.
- Cada prompt pide primero un plan (modo plan). Revíselo, ajuste y apruebe.
- No pase a la siguiente fase hasta que se cumplan los criterios de aceptación.
- Al final de cada fase: `/revision-completa` y un commit.

Los nombres en `negrita` son los agentes de `.claude/agents/`.

---

## Prompt maestro (pegar una sola vez al iniciar el proyecto)

```
Vamos a construir Clínicas360, un SaaS multiempresa de agendas, citas, portal de clientes y
verificaciones. Lee CLAUDE.md y todos los archivos de docs/ completos antes de responder.

Tu rol en esta sesión es de director técnico: no escribas código todavía. Usa el agente
arquitecto para:
1. Resumir en 15 líneas lo que entendiste del producto.
2. Señalar contradicciones o huecos en docs/ y proponer cómo resolverlos.
3. Confirmar el plan de fases de docs/06-fases-y-prompts.md o proponer ajustes.
4. Crear docs/adr/0001-stack.md y docs/adr/0002-multiempresa.md con las decisiones.
Al terminar, espera mi aprobación.
```

---

## Fase 0 · Cimientos del proyecto

```
Fase 0. Usa los agentes en este orden: arquitecto (plan), db-engineer, backend-api, ui-designer,
qa-tester. Primero muéstrame el plan.

Objetivo: monorepo funcionando con la estructura de docs/02-arquitectura.md.
- pnpm + Turborepo con apps/web, apps/worker, packages/db, packages/core, packages/ui, packages/config.
- Next.js 15 (App Router, TypeScript estricto), Tailwind v4, shadcn/ui con los tokens de docs/04-diseno.md
  (claro y oscuro), fuente Inter, next-intl con es-CR.
- packages/core/env.ts que valida variables con Zod.
- docker/docker-compose.yml con postgres 16, redis, minio para desarrollo.
- Prisma conectado, primera migración vacía, script db:seed.
- ESLint, Prettier, Vitest, Playwright (con --trace off por defecto), GitHub Actions con lint,
  typecheck, test, e2e.
- Página temporal en apps/web que muestre los componentes base del sistema de diseño
  (/dev/ui) para revisar colores, tipografía, botones, inputs, badges de estado y modo oscuro.

Criterios: `pnpm dev` levanta web y worker; `pnpm lint typecheck test e2e` en verde; captura de /dev/ui
en móvil y escritorio, claro y oscuro.
```

## Fase 0.5 · Primer despliegue en InMotion + Cloudflare

Hágalo temprano: así cada fase se puede ver en línea en `staging` desde el principio.

```
Fase 0.5. Agentes: arquitecto → integraciones → security-auditor. Plan primero.
Lee docs/07-despliegue-inmotion-cloudflare.md. Este es el resultado de scripts/revisar-servidor.sh en mi
servidor de InMotion:

<PEGAR AQUÍ LA SALIDA DEL SCRIPT>

1. Dime qué camino corresponde (A Docker, B cPanel o C compartido) y por qué. Si el sistema operativo no
   tiene soporte vigente, detente y dime las opciones.
2. Genera los archivos del camino elegido: docker-compose.prod.yml + Caddyfile (A) o ecosystem.config.js de
   PM2 + proxy.conf de Apache (B), .env.production.example, /api/health, apps/web/src/lib/ip.ts con
   getClientIp() basado en CF-Connecting-IP, y un script de respaldo diario.
3. Workflow de GitHub Actions que despliega a staging por SSH al hacer merge a main, con verificación de
   /api/health y reversión si falla.
4. Escribe docs/despliegue-paso-a-paso.md con la lista EXACTA de comandos que yo debo ejecutar en el
   servidor y los clics en Cloudflare (DNS @ y *, SSL Full strict, certificado de origen, reglas de caché).
No ejecutes nada contra mi servidor: yo correré los comandos y te pegaré los resultados.

Criterios: https://clinicas360.com/api/health responde 200 detrás de Cloudflare con SSL Full (strict);
https://demo.clinicas360.com muestra la página temporal; la IP registrada en logs es la del visitante.
```

## Atajo · Publicar primero la página comercial

Si quiere tener `clinicas360.com` en línea mientras se construye la plataforma, ejecute la **Fase 11**
justo después de la Fase 0.5 (funciona incluso en hosting compartido como sitio estático).

## Fase 1 · Multiempresa, accesos y roles

```
Fase 1. Agentes: arquitecto → db-engineer → backend-api → (ui-designer y frontend-dev en paralelo)
→ qa-tester → security-auditor → ux-reviewer. Plan primero.

Implementa:
- Modelos Plan, Tenant, TenantDomain, User, Membership y AuditLog de docs/03-datos.md.
- getTenantDb(tenantId) con extensión de Prisma + RLS (SQL de docs/03-datos.md) y rol de BD sin BYPASSRLS.
- middleware.ts que resuelve la empresa por subdominio ({slug}.localhost:3000 en desarrollo) y las
  zonas: marketing, admin, pública de empresa, portal, panel.
- Better Auth: personal con correo+contraseña+2FA (obligatorio owner/admin), invitaciones por correo,
  selector de empresa si el usuario pertenece a varias. Clientes con OTP (WhatsApp con adaptador falso
  por ahora, y correo).
- packages/core/permissions/matrix.ts y requirePermission(); hook can() para la UI.
- Pantallas: login de personal, 2FA, aceptar invitación, login de cliente con OtpInput, selector de
  empresa, layout del panel (barra lateral, encabezado, Ctrl+K vacío), layout del portal (barra inferior
  en móvil), página "sin acceso".
- Seed con 2 empresas y un usuario por rol.

Criterios: prueba E2E aislamiento.spec.ts (empresa A no puede leer ni modificar datos de B por URL,
server action ni API); pruebas de permisos por rol; OTP con límites de intentos y vencimiento probados.
```

## Fase 2 · Configuración de la empresa y agendas

```
Fase 2. Agentes: arquitecto → db-engineer → backend-api → ui-designer → frontend-dev → qa-tester →
ux-reviewer. Plan primero.

Implementa en /panel/configuracion:
- Empresa y marca (logo, color con verificación de contraste, zona horaria, moneda, políticas de reserva:
  anticipación mínima/máxima, ventana de cancelación, depósitos).
- Sedes, Profesionales (foto, color, servicios que atiende), Horario semanal por profesional con editor
  visual de bloques, Excepciones y vacaciones, Recursos, Servicios (duración, margen, precio, depósito,
  visibilidad, consentimiento requerido, indicaciones antes/después).
- Feriados de Costa Rica precargados y editables.
- Onboarding guiado de 6 pasos para empresas nuevas con barra de progreso.

Criterios: una empresa nueva queda lista para recibir citas en menos de 10 minutos siguiendo el
onboarding (probarlo con Playwright y medir pasos); validaciones Zod con mensajes en español.
```

## Fase 3 · Motor de disponibilidad y citas

```
Fase 3. Agentes: arquitecto → db-engineer → backend-api → qa-tester (primero pruebas del motor) →
ui-designer → frontend-dev → qa-tester → security-auditor. Plan primero.

Implementa packages/core/scheduling según docs/02-arquitectura.md:
- getAvailability, holdSlot, bookAppointment, rescheduleAppointment, cancelAppointment,
  changeStatus (máquina de estados de docs/01-producto.md) con AppointmentEvent en cada cambio.
- Restricciones de exclusión y advisory lock (docs/03-datos.md). Clave de idempotencia.
- Reloj inyectable. Pruebas unitarias exhaustivas: zonas horarias, feriados, margen entre citas,
  bloqueos, holds vencidos, anticipación, servicios con recurso, cambio de horario de verano en
  otros países (zona configurable).
- Prueba de concurrencia: 50 reservas simultáneas al mismo espacio → exactamente 1 éxito.

Pantallas del panel:
- Agenda con AgendaGrid (día por profesional, día por recurso, semana, lista móvil), arrastrar para
  mover con confirmación, línea de "ahora", filtros, colores de estado.
- Crear cita con buscador de cliente (o crear nuevo) + SlotPicker.
- AppointmentDrawer con acciones: confirmar, check-in, iniciar, completar, no asistió, reprogramar,
  cancelar con motivo, historial de eventos.

Criterios: cobertura ≥ 90 % en scheduling; capturas de la agenda llenas con datos del seed.
```

## Fase 4 · Página pública y portal del cliente

```
Fase 4. Agentes: arquitecto → backend-api → ui-designer (esta fase es la cara del producto: diseño
excepcional) → frontend-dev → qa-tester → ux-reviewer → security-auditor. Plan primero.

Implementa:
- Página pública {empresa}.clinicas360.com con la marca de la empresa: hero, servicios, equipo,
  horarios, mapa, botón WhatsApp, SEO (metadatos, schema.org LocalBusiness/Dentist), Open Graph.
- Flujo de reserva en 5 pasos (Stepper) con holds de 5 minutos y verificación OTP al final; pantalla de
  éxito con "Agregar al calendario" (.ics) y enlace al portal.
- Portal /portal: inicio con próxima cita destacada, mis citas, reservar, reprogramar y cancelar según
  políticas, mi familia (dependientes), perfil y preferencias de notificación.
- Widget embebible de reserva (iframe) para el sitio propio de la empresa.

Criterios: flujo de reserva completo en móvil en menos de 60 segundos (E2E); Lighthouse ≥ 90 en
rendimiento, accesibilidad y SEO para la página pública; sin datos de otras empresas en ningún paso.
```

## Fase 5 · Verificaciones

```
Fase 5. Agentes: arquitecto → db-engineer → backend-api → integraciones → ui-designer → frontend-dev
→ qa-tester → security-auditor. Plan primero. Sigue docs/05-verificaciones-y-seguridad.md al pie de la letra.

Implementa:
- Enlaces firmados de confirmar / reprogramar / cancelar cita sin sesión.
- Check-in: QR en el portal (token de corta vida) y código corto; pantalla de recepción con lista del
  día y escáner de cámara; modo quiosco opcional.
- Consentimientos: editor de plantillas versionadas, firma con SignaturePad + OTP, hash del texto,
  PDF generado, bloqueo de inicio de cita si falta.
- Pagos SINPE: subir comprobante desde el portal, cola "Por verificar" en el panel.
- Verificación de identidad opcional por servicio.

Criterios: pruebas de tokens vencidos, manipulados y reutilizados; auditoría registrada en cada
verificación; capturas del flujo de firma en móvil.
```

## Fase 6 · Notificaciones y WhatsApp

```
Fase 6. Agentes: arquitecto → integraciones → backend-api → ui-designer → frontend-dev → qa-tester →
security-auditor. Plan primero.

Implementa:
- MessagingProvider con adaptador del gateway de WhatsApp propio (te paso la documentación del gateway
  en docs/integraciones/whatsapp-gateway.md) y correo SMTP; adaptador falso para pruebas.
- Webhook entrante firmado e idempotente → Conversation/Message.
- Colas BullMQ: recordatorios 48 h y 3 h, confirmación, indicaciones post-cita, cumpleaños; límites de
  velocidad por número para evitar bloqueos.
- Plantillas editables por empresa con variables y vista previa.
- Bandeja compartida en el panel: lista, chat, datos del cliente, tomar control / devolver al asistente,
  respuestas rápidas.
- Lista de espera: al cancelar, ofrecer el espacio al siguiente cliente (primero que acepta).

Criterios: trabajos idempotentes (no duplicar recordatorios al reintentar); horas correctas en
America/Costa_Rica; E2E del ciclo recordatorio → confirmación → estado en la agenda.
```

## Fase 7 · Asistente IA (Qwen)

```
Fase 7. Agentes: arquitecto → integraciones → backend-api → qa-tester → security-auditor. Plan primero.

Implementa el orquestador en apps/worker (cola ai):
- LlmProvider para Qwen (endpoint compatible OpenAI con function calling).
- Herramientas: get_clinic_info, list_services, find_patient, register_patient, check_availability,
  hold_slot, book_appointment, list_my_appointments, reschedule_appointment, cancel_appointment,
  join_waitlist, escalate_to_human. Todas llaman a packages/core con la cuenta de servicio ai_agent.
- Prompt de sistema por empresa generado desde la configuración + base de conocimiento editable en
  /panel/configuracion/asistente, con prueba en vivo (chat de prueba en el panel).
- Reglas: no inventar datos, no diagnosticar, urgencias → escalate_to_human urgente, confirmar antes de
  agendar, solo operar sobre el número que escribe, pausa si un humano tomó control.
- Registro de cada llamada a herramienta para depurar.

Criterios: suite de 30 conversaciones de prueba (agendar, reprogramar, cancelar, urgencia, pregunta
fuera de alcance, intento de ver citas de otro número) con resultados esperados; respuesta < 5 s p95.
```

## Fase 8 · Pagos, facturación y expediente

```
Fase 8. Agentes: arquitecto → db-engineer → backend-api → integraciones → ui-designer → frontend-dev →
qa-tester → security-auditor. Plan primero.

Implementa:
- Depósitos al reservar (según servicio), pagos en sede, abonos, saldos por cliente; PaymentProvider
  para tarjeta (proveedor a definir) y SINPE manual.
- Facturación electrónica con la API propia (InvoicingProvider): emitir desde un pago, reintentos,
  estado del comprobante, envío por correo.
- Expediente: notas clínicas y adjuntos con permisos estrictos y auditoría de lectura; módulo
  "odontograma" activo solo para especialidad dental (componente interactivo por pieza y cara).
- Presupuestos / planes de tratamiento con aceptación del cliente en el portal.

Criterios: dinero siempre en céntimos; pruebas de redondeo CRC/USD; profesional no ve expedientes de
clientes que no atiende si la empresa lo configura así.
```

## Fase 9 · Reportes y tablero

```
Fase 9. Agentes: arquitecto → backend-api → ui-designer → frontend-dev → qa-tester → ux-reviewer.

Implementa el tablero de inicio del panel y /panel/reportes: citas por estado, tasa de ausencias,
ocupación por profesional y recurso, ingresos, clientes nuevos vs recurrentes, origen de las citas
(panel, portal, WhatsApp IA…), filtros por fechas y sede, exportación CSV. Gráficos accesibles y
consistentes con el sistema de diseño (usa la skill dataviz si está disponible).

Criterios: consultas con índices (revisar EXPLAIN), carga < 1 s con 10 000 citas del seed ampliado.
```

## Fase 10 · Backoffice y suscripciones SaaS

```
Fase 10. Agentes: arquitecto → db-engineer → backend-api → ui-designer → frontend-dev → qa-tester →
security-auditor.

Implementa admin.clinicas360.com: empresas (crear, suspender, cambiar plan), uso contra límites,
impersonación auditada con banner, auditoría global, plantillas por especialidad (dental, estética,
fisioterapia…), estado de colas y errores. Aplicar límites del plan en todo el sistema con mensajes
claros para subir de plan. Estados de suscripción (prueba, activa, en mora, suspendida) con avisos.

Criterios: una empresa suspendida no puede operar el panel pero su página pública muestra un aviso
neutral; toda impersonación queda auditada.
```

## Fase 11 · Sitio de marketing

```
Fase 11. Agentes: ui-designer (diseño de alto impacto) → frontend-dev → ux-reviewer → qa-tester.

Landing clinicas360.com (si se hace antes que la plataforma, como sitio estático con output: "export"
para poder publicarlo en el servidor de InMotion detrás de Cloudflare): hero con captura real del panel, cómo funciona (WhatsApp + Panel), módulos,
precios de los 4 planes, testimonios, preguntas frecuentes, formulario de demo y registro de prueba que
crea la empresa y arranca el onboarding. SEO y Lighthouse ≥ 95.
```

## Fase 12 · Endurecimiento y producción

```
Fase 12. Agentes: security-auditor → qa-tester → arquitecto.

Revisión completa de seguridad (docs/05), cabeceras, límites de velocidad, escaneo de dependencias,
pruebas de carga básicas (k6) a través de Cloudflare, respaldos y restauración probada en el servidor de
InMotion, firewall solo con rangos de Cloudflare, reglas de WAF y caché en Cloudflare, monitoreo de
/api/health, y la lista de verificación final de docs/07-despliegue-inmotion-cloudflare.md completa.
```

---

## Prompts útiles en cualquier momento

- **Pulir una pantalla:** `/pulir-ui /panel/agenda`
- **Función nueva:** `/nueva-funcion recordatorio de control cada 6 meses para pacientes dentales`
- **Revisión antes de entregar:** `/revision-completa`
- **Depurar:** "Reproduce el error con una prueba que falle antes de cambiar código. Luego corrígelo."
- **Paralelizar:** "Lanza ui-designer y frontend-dev en paralelo en worktrees separados; el contrato de
  datos es el de packages/core/schemas/appointments.ts."
