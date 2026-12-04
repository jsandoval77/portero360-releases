# 01 · Producto

## Visión
Un solo sistema donde **cualquier negocio que trabaja con citas** administra su agenda, sus clientes y su
comunicación, y donde **sus clientes** reservan, confirman y gestionan sus citas desde WhatsApp o desde un portal,
con verificaciones que dan confianza a ambos lados.

## Tipos de usuario y portales

| Portal | Usuario | URL | Qué hace |
|---|---|---|---|
| **Backoffice de plataforma** | Superadmin (Desarrollo Sitios CR SRL) | `admin.clinicas360.com` | Crea empresas, planes, límites, ve uso, soporte con impersonación auditada, plantillas por especialidad. |
| **Panel de empresa** | Dueño / Administrador | `{empresa}.clinicas360.com/panel` | Configura empresa, sedes, servicios, horarios, usuarios, automatizaciones, asistente IA, facturación del plan. |
| | Recepción | mismo panel | Agenda de todos, pacientes/clientes, bandeja WhatsApp, cobros, check-in. |
| | Profesional | mismo panel | Su agenda, sus clientes, notas clínicas/expediente, sus reportes. |
| **Portal del cliente** | Cliente / paciente | `{empresa}.clinicas360.com/portal` | Reserva, mis citas, reprogramar/cancelar, confirmar, documentos y consentimientos, pagos, perfil y dependientes (hijos, mascotas). |
| **Página pública** | Cualquiera | `{empresa}.clinicas360.com` | Perfil de la empresa, servicios, equipo, reseñas y **reservar en línea**. |
| **Sitio de la plataforma** | Prospectos | `clinicas360.com` | Landing comercial, precios, registro de prueba, directorio (futuro). |

## Módulos

### 1. Multiempresa y suscripción (SaaS)
- Empresas (tenants) con subdominio propio y, más adelante, dominio personalizado.
- Planes (Solo Panel, Conecta, Profesional, Clínica 360) con **límites**: profesionales, usuarios, sedes, conversaciones IA, minutos de voz, almacenamiento.
- Periodo de prueba, estado de la suscripción (activa, en mora, suspendida) y avisos.
- **Especialidad** de la empresa (dental, estética, fisioterapia, veterinaria…) que activa módulos y cambia terminología.

### 2. Accesos y roles
- Roles base: `owner`, `admin`, `reception`, `professional`, `client`; permisos finos `recurso:acción`.
- Roles personalizados por empresa (fase 2).
- Un mismo correo puede pertenecer a varias empresas (selector de empresa).
- Personal: correo + contraseña + **2FA obligatorio** para owner/admin.
- Clientes: **sin contraseña**, con código de un solo uso (OTP) por WhatsApp o correo.

### 3. Agendas
- Profesionales y **recursos** (sillón, cabina, consultorio, sala) por sede.
- Horario semanal por profesional, excepciones (vacaciones, feriados de Costa Rica precargados), bloqueos.
- Servicios con duración, margen entre citas, precio de referencia, depósito opcional, quién lo atiende, qué recurso usa, visibilidad (pública, solo panel, solo IA).
- Vistas: día por profesional / por recurso, semana, lista; arrastrar para mover; colores por estado.

### 4. Citas
- Estados: `pending` → `confirmed` → `checked_in` → `in_progress` → `completed`; `cancelled`, `no_show`.
- Origen: panel, portal, página pública, WhatsApp IA, voz.
- Reprogramación y cancelación con políticas (por ejemplo, no cancelar con menos de 12 h).
- Lista de espera y ofrecimiento automático de espacios liberados.
- Citas recurrentes (fisioterapia, ortodoncia) — fase 2.
- Citas para dependientes (hijo, mascota).

### 5. Verificaciones (ver `05-verificaciones-y-seguridad.md`)
- Verificación de teléfono y correo (OTP).
- Confirmación de cita (WhatsApp/portal) con enlace firmado.
- **Check-in** en la sede con código QR o código corto.
- Consentimientos informados firmados digitalmente (firma en pantalla + OTP).
- Verificación de comprobantes de pago (SINPE Móvil) por la recepción.
- Verificación de identidad opcional (cédula) para servicios que lo requieran.

### 6. Clientes / pacientes (CRM)
- Ficha, etiquetas, consentimiento de mensajes, historial de citas, pagos y conversaciones.
- Expediente por especialidad (notas, adjuntos; odontograma en dental) con permisos estrictos.
- Importación desde Excel/CSV.

### 7. Comunicación
- Bandeja compartida de WhatsApp (gateway propio) y correo.
- Plantillas con variables por empresa; recordatorios 48 h / 3 h, post-cita, cumpleaños, reactivación.
- Asistente IA (Qwen) con herramientas de agenda; pausa cuando un humano toma control.

### 8. Pagos y facturación
- Depósitos para reservar, pagos en sede, abonos, saldos.
- SINPE Móvil con comprobante (verificación manual) y tarjeta mediante proveedor de pagos.
- Facturación electrónica (Hacienda CR) con la API propia.

### 9. Reportes
- Tablero: citas del día, confirmadas, ausencias, ingresos, ocupación por profesional, origen de citas, clientes nuevos.
- Exportación CSV.

### 10. Backoffice de plataforma
- Empresas, planes, uso contra límites, salud del sistema, registros de auditoría, impersonación con motivo obligatorio, plantillas por especialidad, anuncios a empresas.

## Alcance por versión

| Versión | Incluye |
|---|---|
| **MVP (v0.1)** | Multiempresa, accesos, agendas, servicios, citas desde panel y página pública, portal del cliente con OTP, confirmación por enlace, check-in QR, recordatorios por WhatsApp/correo, tablero básico. |
| **v0.2** | Asistente IA en WhatsApp, bandeja compartida, lista de espera, consentimientos firmados, expediente básico. |
| **v0.3** | Pagos (depósitos, SINPE, tarjeta), facturación electrónica, odontograma, presupuestos. |
| **v0.4** | Suscripciones y cobro del SaaS, backoffice completo, segunda especialidad, roles personalizados. |
| **v1.0** | Dominios personalizados, app móvil (PWA), directorio público, voz integrada. |
