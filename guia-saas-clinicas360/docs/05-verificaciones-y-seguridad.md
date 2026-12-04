# 05 · Verificaciones y seguridad

## Verificaciones

### 1. Código de un solo uso (OTP) — acceso del cliente y verificación de contacto
- 6 dígitos, válido **5 minutos**, máximo **5 intentos**; se guarda solo el hash (`OtpCode.codeHash`).
- Canal preferido WhatsApp (gateway propio); respaldo por correo.
- Límite: 3 envíos por destino cada 15 min y 10 por IP por hora (Redis).
- Al verificar: marca `phoneVerified`/`emailVerified` y crea la sesión del portal (30 días, renovable).
- Mensaje: "Su código de Clínicas360 es 482193. No lo comparta con nadie. Vence en 5 minutos."

### 2. Confirmación de cita
- Recordatorio 48 h antes con **enlace firmado** (token HMAC con `appointmentId`, acción y vencimiento) → Confirmar / Reprogramar / Cancelar sin iniciar sesión.
- Por WhatsApp: respuesta "1" o botón interpretado por el asistente → `confirmed` + `AppointmentEvent`.
- Sin respuesta 3 h antes → alerta a recepción.

### 3. Check-in en la sede
- Cada cita confirmada tiene `checkInCode` (6 caracteres) y un **QR** en el portal con un token firmado de corta vida.
- Recepción escanea con la cámara (o escribe el código) → `checked_in` + hora de llegada.
- Opcional: modo quiosco en tableta donde el cliente escanea su QR.

### 4. Consentimientos informados
- Plantilla versionada por empresa. El cliente lee, firma en pantalla (`SignaturePad`) y confirma con OTP.
- Se guarda: imagen de la firma, **hash SHA-256 del texto exacto** firmado, versión, IP, navegador y hora.
- PDF generado del documento firmado, descargable por cliente y empresa.
- Servicios que requieren consentimiento no permiten iniciar la cita hasta que esté firmado.

### 5. Comprobantes de pago (SINPE Móvil)
- El cliente sube la imagen del comprobante; queda `Payment.status = pending`.
- Recepción ve una cola "Por verificar", compara monto/referencia y marca **Verificado** o **Rechazado** (con motivo). Se registra quién y cuándo.

### 6. Identidad (opcional por servicio)
- Captura de cédula (número + foto) y comparación manual por la recepción → `Client.idVerifiedAt`.
- Fotos de documentos en almacenamiento privado, URLs firmadas de 5 minutos.

## Seguridad

### Aislamiento entre empresas
- Filtro automático por `tenantId` (extensión de Prisma) + **RLS** en PostgreSQL.
- Los IDs nunca bastan: toda búsqueda por ID incluye `tenantId`.
- Archivos en S3 con prefijo `tenants/{tenantId}/` y URLs firmadas generadas solo tras validar permisos.
- Pruebas E2E dedicadas al aislamiento (deben correr en CI siempre).

### Autenticación
- Personal: contraseña (mínimo 10 caracteres, comprobación contra contraseñas filtradas) + **2FA TOTP** obligatorio para owner/admin, recomendado para todos.
- Bloqueo progresivo tras intentos fallidos. Sesiones con expiración y cierre remoto.
- Invitaciones de usuario por correo con enlace de un solo uso (48 h).
- Impersonación (solo superadmin): motivo obligatorio, banner visible, todo registrado en `AuditLog`, máximo 30 min.

### Protección de la aplicación
- CSRF: server actions de Next.js + verificación de origen.
- Cabeceras: CSP estricta, HSTS, `X-Frame-Options: DENY` (salvo widget de reserva embebible con lista de dominios), `Referrer-Policy`.
- Límites de velocidad en login, OTP, reserva pública y webhooks.
- Webhooks del gateway y de pagos: firma HMAC + marca de tiempo (rechazar si tiene más de 5 min) + idempotencia por `externalId`.
- Subida de archivos: tipos permitidos, tamaño máximo, escaneo antivirus (ClamAV) en cola.
- Dependencias: `pnpm audit` en CI y Renovate.

### Privacidad (Ley N.° 8968, Costa Rica)
- Consentimiento explícito para mensajes y para marketing (separados), con fecha.
- Opción de darse de baja en cada mensaje de campaña.
- Exportación y eliminación de datos de un cliente a solicitud (con conservación de lo que la ley exija para expedientes).
- Notas clínicas y adjuntos: solo roles autorizados; cada lectura se audita.
- El asistente IA solo recibe: nombre, teléfono, citas y servicios. Nunca expediente ni adjuntos.
- Logs sin datos personales (enmascarar teléfonos y correos).
- Contrato de encargado de tratamiento con cada empresa cliente; revisión legal de los términos y de la inscripción ante la PRODHAB.

### Respaldo y continuidad
- Respaldo cifrado diario de PostgreSQL y MinIO, retención 30 días, copia fuera del servidor principal.
- Prueba de restauración mensual documentada.
- Objetivos: RPO 24 h, RTO 4 h (mejorar con réplica en v1.0).
