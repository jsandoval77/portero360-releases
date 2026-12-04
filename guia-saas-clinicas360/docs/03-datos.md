# 03 · Modelo de datos

Reglas generales:
- IDs `cuid2` (texto). Todas las tablas de negocio tienen `tenantId`, `createdAt`, `updatedAt`; las importantes tienen `deletedAt` (borrado lógico).
- Fechas en `timestamptz` (UTC). Dinero en enteros (`amountCents`) + `currency`.
- Better Auth crea sus tablas (`user`, `session`, `account`, `verification`, `twoFactor`). Este esquema agrega las de negocio y las relaciona con `User`.
- Índices compuestos empiezan por `tenantId`.

## Esquema Prisma inicial (`packages/db/prisma/schema.prisma`)

```prisma
generator client {
  provider        = "prisma-client-js"
  previewFeatures = ["postgresqlExtensions"]
}

datasource db {
  provider   = "postgresql"
  url        = env("DATABASE_URL")
  extensions = [btree_gist, citext]
}

// ───────────────────────────── Plataforma / SaaS
enum TenantStatus { trial active past_due suspended cancelled }
enum Specialty    { dental aesthetics physio psychology veterinary medical gym salon other }

model Plan {
  id               String   @id @default(cuid())
  code             String   @unique           // solo_panel, conecta, profesional, clinica360
  name             String
  priceCents       Int
  currency         String   @default("USD")
  maxProviders     Int
  maxUsers         Int
  maxLocations     Int
  aiConversations  Int                         // por mes, -1 = ilimitado
  voiceMinutes     Int
  storageMb        Int
  features         Json                        // { "ai": true, "voice": false, ... }
  tenants          Tenant[]
}

model Tenant {
  id            String        @id @default(cuid())
  slug          String        @unique          // subdominio
  name          String
  legalName     String?
  taxId         String?                         // cédula jurídica
  specialty     Specialty     @default(dental)
  timezone      String        @default("America/Costa_Rica")
  locale        String        @default("es-CR")
  currency      String        @default("CRC")
  logoUrl       String?
  brandColor    String?       @default("#0E7C86")
  status        TenantStatus  @default(trial)
  trialEndsAt   DateTime?
  planId        String?
  plan          Plan?         @relation(fields: [planId], references: [id])
  settings      Json          @default("{}")    // políticas de cancelación, anticipación, etc.
  createdAt     DateTime      @default(now())
  updatedAt     DateTime      @updatedAt
  deletedAt     DateTime?

  domains       TenantDomain[]
  memberships   Membership[]
  locations     Location[]
  providers     Provider[]
  resources     Resource[]
  services      Service[]
  clients       Client[]
  appointments  Appointment[]
}

model TenantDomain {
  id        String  @id @default(cuid())
  tenantId  String
  tenant    Tenant  @relation(fields: [tenantId], references: [id])
  domain    String  @unique
  verified  Boolean @default(false)
}

// ───────────────────────────── Accesos
enum Role { owner admin reception professional client ai_agent }

model User {                                   // tabla de Better Auth extendida
  id            String       @id
  name          String
  email         String?      @unique
  emailVerified Boolean      @default(false)
  phone         String?      @unique          // E.164, +50688887777
  phoneVerified Boolean      @default(false)
  image         String?
  isPlatformAdmin Boolean    @default(false)
  createdAt     DateTime     @default(now())
  updatedAt     DateTime     @updatedAt
  memberships   Membership[]
}

model Membership {
  id          String   @id @default(cuid())
  tenantId    String
  tenant      Tenant   @relation(fields: [tenantId], references: [id])
  userId      String
  user        User     @relation(fields: [userId], references: [id])
  role        Role
  permissions String[] @default([])            // permisos extra opcionales
  active      Boolean  @default(true)
  createdAt   DateTime @default(now())
  @@unique([tenantId, userId])
}

// ───────────────────────────── Estructura de la empresa
model Location {
  id        String    @id @default(cuid())
  tenantId  String
  tenant    Tenant    @relation(fields: [tenantId], references: [id])
  name      String
  address   String?
  mapsUrl   String?
  phone     String?
  resources Resource[]
  @@index([tenantId])
}

model Provider {                               // profesional que atiende
  id           String   @id @default(cuid())
  tenantId     String
  tenant       Tenant   @relation(fields: [tenantId], references: [id])
  userId       String?                         // si tiene acceso al panel
  displayName  String
  title        String?                         // "Odontóloga general"
  bio          String?
  photoUrl     String?
  color        String   @default("#0E7C86")
  active       Boolean  @default(true)
  services     ProviderService[]
  schedules    WorkSchedule[]
  timeOff      TimeOff[]
  appointments Appointment[]
  @@index([tenantId])
}

model Resource {                               // sillón, cabina, consultorio
  id         String   @id @default(cuid())
  tenantId   String
  tenant     Tenant   @relation(fields: [tenantId], references: [id])
  locationId String
  location   Location @relation(fields: [locationId], references: [id])
  type       String                            // etiqueta según especialidad
  name       String
  active     Boolean  @default(true)
  appointments Appointment[]
  @@index([tenantId])
}

enum ServiceVisibility { public panel_only ai_and_panel }

model Service {
  id                 String   @id @default(cuid())
  tenantId           String
  tenant             Tenant   @relation(fields: [tenantId], references: [id])
  name               String
  description        String?
  durationMin        Int
  bufferMin          Int      @default(0)
  priceCents         Int?
  depositCents       Int?                     // depósito para reservar
  currency           String   @default("CRC")
  visibility         ServiceVisibility @default(public)
  requiresResource   Boolean  @default(false)
  requiresConsentId  String?                  // plantilla de consentimiento obligatoria
  preInstructions    String?
  postInstructions   String?
  active             Boolean  @default(true)
  providers          ProviderService[]
  appointments       Appointment[]
  @@index([tenantId])
}

model ProviderService {
  providerId String
  serviceId  String
  provider   Provider @relation(fields: [providerId], references: [id])
  service    Service  @relation(fields: [serviceId], references: [id])
  @@id([providerId, serviceId])
}

model WorkSchedule {                           // horario semanal
  id         String   @id @default(cuid())
  tenantId   String
  providerId String
  provider   Provider @relation(fields: [providerId], references: [id])
  locationId String
  weekday    Int                               // 0 = domingo
  startTime  String                            // "08:00"
  endTime    String                            // "17:00"
  @@index([tenantId, providerId])
}

model TimeOff {                                // vacaciones, bloqueos, almuerzo
  id         String    @id @default(cuid())
  tenantId   String
  providerId String?
  provider   Provider? @relation(fields: [providerId], references: [id])
  resourceId String?
  startsAt   DateTime
  endsAt     DateTime
  reason     String?
  @@index([tenantId, startsAt])
}

model Holiday {                                // feriados (globales si tenantId es null)
  id        String   @id @default(cuid())
  tenantId  String?
  date      DateTime @db.Date
  name      String
  closed    Boolean  @default(true)
}

// ───────────────────────────── Clientes
model Client {
  id               String    @id @default(cuid())
  tenantId         String
  tenant           Tenant    @relation(fields: [tenantId], references: [id])
  userId           String?                    // acceso al portal
  guardianId       String?                    // dependiente de otro cliente
  guardian         Client?   @relation("Dependents", fields: [guardianId], references: [id])
  dependents       Client[]  @relation("Dependents")
  kind             String    @default("person") // person | pet
  fullName         String
  idNumber         String?                    // cédula / pasaporte
  idVerifiedAt     DateTime?
  phone            String?                    // E.164
  email            String?   @db.Citext
  birthdate        DateTime? @db.Date
  tags             String[]  @default([])
  messagingConsentAt DateTime?
  marketingConsentAt DateTime?
  notesAdmin       String?                    // notas NO clínicas
  createdAt        DateTime  @default(now())
  updatedAt        DateTime  @updatedAt
  deletedAt        DateTime?
  appointments     Appointment[]
  @@unique([tenantId, phone])
  @@index([tenantId, fullName])
}

// ───────────────────────────── Citas
enum AppointmentStatus { pending confirmed checked_in in_progress completed cancelled no_show }
enum AppointmentSource { panel portal public_page whatsapp_ai voice import }

model Appointment {
  id            String            @id @default(cuid())
  tenantId      String
  tenant        Tenant            @relation(fields: [tenantId], references: [id])
  clientId      String
  client        Client            @relation(fields: [clientId], references: [id])
  providerId    String
  provider      Provider          @relation(fields: [providerId], references: [id])
  resourceId    String?
  resource      Resource?         @relation(fields: [resourceId], references: [id])
  serviceId     String
  service       Service           @relation(fields: [serviceId], references: [id])
  locationId    String
  startsAt      DateTime
  endsAt        DateTime
  status        AppointmentStatus @default(pending)
  source        AppointmentSource
  notes         String?                       // notas administrativas
  confirmedAt   DateTime?
  checkInCode   String?                       // código corto para check-in
  checkedInAt   DateTime?
  cancelledAt   DateTime?
  cancelReason  String?
  idempotencyKey String?          @unique
  createdById   String?
  createdAt     DateTime          @default(now())
  updatedAt     DateTime          @updatedAt
  events        AppointmentEvent[]
  @@index([tenantId, startsAt])
  @@index([tenantId, providerId, startsAt])
  @@index([tenantId, clientId])
}

model AppointmentEvent {
  id            String   @id @default(cuid())
  tenantId      String
  appointmentId String
  appointment   Appointment @relation(fields: [appointmentId], references: [id])
  type          String                         // created, confirmed, rescheduled, cancelled, checked_in…
  fromStatus    AppointmentStatus?
  toStatus      AppointmentStatus?
  actorType     String                         // user | client | system | ai
  actorId       String?
  data          Json?
  at            DateTime @default(now())
  @@index([tenantId, appointmentId])
}

model SlotHold {
  id          String   @id @default(cuid())
  tenantId    String
  providerId  String
  resourceId  String?
  startsAt    DateTime
  endsAt      DateTime
  ownerKey    String                           // sesión del portal o conversación de WhatsApp
  expiresAt   DateTime
  @@index([tenantId, providerId, startsAt])
}

model WaitlistEntry {
  id          String   @id @default(cuid())
  tenantId    String
  clientId    String
  serviceId   String
  providerId  String?
  preferences Json                             // rangos de días/horas preferidos
  status      String   @default("waiting")     // waiting | offered | booked | expired
  createdAt   DateTime @default(now())
  @@index([tenantId, serviceId, status])
}

// ───────────────────────────── Verificaciones y documentos
model OtpCode {
  id         String   @id @default(cuid())
  channel    String                            // whatsapp | email | sms
  target     String                            // teléfono o correo
  codeHash   String
  purpose    String                            // login | verify_phone | sign_consent | confirm_appt
  attempts   Int      @default(0)
  expiresAt  DateTime
  usedAt     DateTime?
  createdAt  DateTime @default(now())
  @@index([target, purpose])
}

model ConsentTemplate {
  id        String  @id @default(cuid())
  tenantId  String
  title     String
  bodyMd    String
  version   Int     @default(1)
  active    Boolean @default(true)
}

model ConsentSignature {
  id            String   @id @default(cuid())
  tenantId      String
  templateId    String
  templateVersion Int
  clientId      String
  appointmentId String?
  signatureUrl  String                          // imagen de la firma en S3
  documentHash  String                          // SHA-256 del texto firmado
  otpVerified   Boolean  @default(false)
  ip            String?
  userAgent     String?
  signedAt      DateTime @default(now())
  @@index([tenantId, clientId])
}

// ───────────────────────────── Expediente (acceso restringido)
model ClinicalNote {
  id          String   @id @default(cuid())
  tenantId    String
  clientId    String
  providerId  String
  appointmentId String?
  body        String
  data        Json?                            // odontograma u otros módulos por especialidad
  createdAt   DateTime @default(now())
  @@index([tenantId, clientId])
}

model Attachment {
  id        String   @id @default(cuid())
  tenantId  String
  clientId  String
  kind      String                             // xray, photo, document, payment_proof
  fileKey   String
  mime      String
  sizeBytes Int
  uploadedById String?
  createdAt DateTime @default(now())
  @@index([tenantId, clientId])
}

// ───────────────────────────── Comunicación
model Conversation {
  id             String    @id @default(cuid())
  tenantId       String
  clientId       String?
  channel        String                         // whatsapp | email | web_chat
  externalId     String                         // teléfono o id del gateway
  botPausedUntil DateTime?
  assignedToId   String?
  lastMessageAt  DateTime?
  messages       Message[]
  @@unique([tenantId, channel, externalId])
}

model Message {
  id             String   @id @default(cuid())
  tenantId       String
  conversationId String
  conversation   Conversation @relation(fields: [conversationId], references: [id])
  direction      String                         // in | out
  body           String?
  mediaUrl       String?
  sentBy         String                         // client | user | ai | system
  externalId     String?  @unique               // id del gateway (idempotencia)
  status         String   @default("sent")      // queued | sent | delivered | read | failed
  createdAt      DateTime @default(now())
  @@index([tenantId, conversationId, createdAt])
}

model MessageTemplate {
  id        String  @id @default(cuid())
  tenantId  String
  key       String                              // reminder_48h, reminder_3h, post_visit…
  channel   String
  body      String                              // "Hola {{cliente}}, le recordamos su cita…"
  active    Boolean @default(true)
  @@unique([tenantId, key, channel])
}

// ───────────────────────────── Pagos
model Payment {
  id            String   @id @default(cuid())
  tenantId      String
  clientId      String
  appointmentId String?
  amountCents   Int
  currency      String
  method        String                          // sinpe | card | cash | transfer
  status        String   @default("pending")    // pending | verified | rejected | refunded
  proofFileKey  String?                         // comprobante SINPE
  verifiedById  String?
  verifiedAt    DateTime?
  externalRef   String?
  createdAt     DateTime @default(now())
  @@index([tenantId, createdAt])
}

// ───────────────────────────── Auditoría
model AuditLog {
  id         String   @id @default(cuid())
  tenantId   String?
  actorType  String                              // user | client | system | ai | platform_admin
  actorId    String?
  action     String                              // read | create | update | delete | impersonate | login
  entity     String
  entityId   String?
  diff       Json?
  ip         String?
  at         DateTime @default(now())
  @@index([tenantId, at])
}
```

## SQL adicional (migración manual después de `prisma migrate`)

### Sin doble reserva (restricción de exclusión)
```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE "Appointment"
  ADD CONSTRAINT appointment_no_overlap_provider
  EXCLUDE USING gist (
    "providerId" WITH =,
    tstzrange("startsAt", "endsAt", '[)') WITH &&
  ) WHERE (status IN ('pending','confirmed','checked_in','in_progress'));

ALTER TABLE "Appointment"
  ADD CONSTRAINT appointment_no_overlap_resource
  EXCLUDE USING gist (
    "resourceId" WITH =,
    tstzrange("startsAt", "endsAt", '[)') WITH &&
  ) WHERE ("resourceId" IS NOT NULL AND status IN ('pending','confirmed','checked_in','in_progress'));
```
Además, `bookAppointment()` toma `pg_advisory_xact_lock(hashtext(providerId))` dentro de la transacción para
evaluar holds y citas de forma consistente.

### Aislamiento por empresa (RLS)
```sql
-- Repetir para cada tabla con "tenantId"
ALTER TABLE "Appointment" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Appointment" FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON "Appointment"
  USING ("tenantId" = current_setting('app.tenant_id', true))
  WITH CHECK ("tenantId" = current_setting('app.tenant_id', true));
```
- La aplicación se conecta con un rol **sin** `BYPASSRLS`. Las migraciones usan otro rol.
- El backoffice de plataforma usa una conexión separada y registra todo en `AuditLog`.

## Datos de prueba (`pnpm db:seed`)
- Planes: Solo Panel, Conecta, Profesional, Clínica 360.
- Empresa **"Clínica Dental Sonrisa"** (`sonrisa`, dental): 2 sedes, 3 profesionales, 4 sillones, 10 servicios, 50 clientes, 120 citas en las próximas 3 semanas.
- Empresa **"Fisio Vida"** (`fisiovida`, physio) para probar el aislamiento entre empresas.
- Un usuario por rol con contraseña conocida **solo en local**, listado en la consola al ejecutar el seed.
- Feriados nacionales de Costa Rica del año en curso.
