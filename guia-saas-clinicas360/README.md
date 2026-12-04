# Guía para construir Clínicas360 con Claude Code

Plataforma **SaaS multiempresa** de agendas, citas, portal de clientes y verificaciones.
Primera vertical: clínicas dentales. Diseñada para servir a cualquier negocio que trabaje con citas
(clínicas estéticas, fisioterapia, psicología, veterinarias, consultorios, gimnasios, salones).

Propiedad: **Desarrollo Sitios CR SRL**.

---

## Qué hay en esta carpeta

| Archivo | Para qué sirve |
|---|---|
| `CLAUDE.md` | Memoria del proyecto: reglas que Claude Code lee en cada sesión. **Va en la raíz del repositorio nuevo.** |
| `docs/01-producto.md` | Qué se construye: tipos de usuario, módulos, alcance por fase. |
| `docs/02-arquitectura.md` | Stack, estructura de carpetas, multiempresa, colas, despliegue. |
| `docs/03-datos.md` | Modelo de datos completo (esquema Prisma inicial) y reglas de la base de datos. |
| `docs/04-diseno.md` | Sistema de diseño: colores, tipografía, componentes, inventario de pantallas. |
| `docs/05-verificaciones-y-seguridad.md` | OTP, confirmación de citas, check-in con QR, consentimientos, aislamiento entre empresas. |
| `docs/06-fases-y-prompts.md` | **El plan paso a paso con los prompts exactos para pegar en Claude Code.** |
| `docs/07-despliegue-inmotion-cloudflare.md` | Cómo publicar en el servidor de InMotion con el dominio en Cloudflare (DNS, SSL, caché, firewall, respaldos). |
| `scripts/revisar-servidor.sh` | Revisa el servidor de InMotion (sistema, RAM, cPanel, software, puertos) para elegir el camino de despliegue. Solo lee, no cambia nada. |
| `.claude/agents/*.md` | 9 agentes especializados (arquitecto, base de datos, backend, diseño UI, frontend, integraciones, QA, seguridad, UX). |
| `.claude/commands/*.md` | Comandos `/nueva-funcion`, `/revision-completa` y `/pulir-ui` que encadenan a los agentes. |

---

## Cómo usarla (paso a paso)

1. **Cree un repositorio nuevo** (por ejemplo `clinicas360-app`) y clónelo en su computadora o servidor.
2. **Copie en la raíz** del repositorio:
   - `CLAUDE.md`
   - la carpeta `docs/`
   - la carpeta `.claude/` (agentes y comandos)
3. Abra Claude Code en esa carpeta:
   ```bash
   cd clinicas360-app
   claude
   ```
4. Verifique que los agentes cargaron con el comando `/agents`. Deben aparecer los 9.
5. Si tiene disponible la skill **frontend-design**, actívela (el agente `ui-designer` la usa para que la interfaz no se vea genérica).
6. Abra `docs/06-fases-y-prompts.md` y pegue **el prompt de la Fase 0**. Cuando termine y pasen las pruebas, siga con la Fase 1, y así sucesivamente.
7. Para cada función nueva fuera del plan use:
   ```
   /nueva-funcion <descripción de la función>
   ```
   Ese comando hace pasar la función por todos los agentes: plan → datos → backend → diseño → frontend → pruebas → seguridad.
8. Antes de cada entrega a producción:
   ```
   /revision-completa
   ```

---

## Reglas de oro para trabajar con Claude Code

- **Una fase a la vez.** No pida "hágalo todo"; cada fase tiene criterios de aceptación.
- **Pida el plan antes del código.** Cada prompt empieza con el agente `arquitecto` y el modo plan (`Shift+Tab` dos veces).
- **Las pruebas deciden.** Una fase solo termina cuando `pnpm test` y `pnpm e2e` pasan.
- **Commits pequeños** al final de cada paso, con mensaje en español.
- **Revise las capturas.** El agente `qa-tester` toma capturas de cada pantalla en móvil y escritorio; mírelas antes de aprobar.
- **No pegue secretos en el chat.** Use `.env.local` (nunca se sube al repositorio).

---

## Antes de empezar, tenga listo

- [x] Dominio comprado en **Cloudflare** (se usarán los registros `@` y `*` para las empresas).
- [ ] Servidor de **InMotion**: ejecutar `scripts/revisar-servidor.sh` como root y guardar el resultado
      (define si se usa Docker o cPanel; ver `docs/07-despliegue-inmotion-cloudflare.md`).
- [ ] Certificado de origen de Cloudflare creado (`origin.pem` y `origin-key.pem`) y guardado en un lugar seguro.
- [ ] Datos de conexión del **gateway de WhatsApp propio** (URL, token, formato del webhook).
- [ ] Endpoint de **Qwen** compatible con OpenAI (URL base, modelo, token).
- [ ] Credenciales SMTP para correos.
- [ ] (Fase 8) Proveedor de pagos con tarjeta y API de facturación electrónica.
