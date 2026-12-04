# 04 · Sistema de diseño

Objetivo: que se sienta **premium, tranquilo y confiable** (salud), rápido de usar en recepción y
agradable para el cliente en el celular. Nada de "plantilla genérica de admin".

## Identidad

| Token | Claro | Oscuro | Uso |
|---|---|---|---|
| `--primary` | `#0E7C86` (teal) | `#2EC4B6` | Botones principales, enlaces, foco |
| `--primary-foreground` | `#FFFFFF` | `#0B2545` | Texto sobre primario |
| `--navy` | `#0B2545` | `#E6EEF5` | Títulos, barra lateral |
| `--accent` | `#2EC4B6` (menta) | `#2EC4B6` | Detalles, indicadores positivos |
| `--warning` | `#F4A259` | `#F4A259` | Pendientes, lista de espera |
| `--danger` | `#C8553D` | `#E07A62` | Cancelaciones, ausencias, errores |
| `--background` | `#F7FAFB` | `#0A1220` | Fondo general |
| `--card` | `#FFFFFF` | `#111C2E` | Tarjetas |
| `--muted` | `#5B6B7B` | `#94A3B8` | Texto secundario |
| `--border` | `#E1EAEE` | `#1E2A3D` | Bordes |

- **La marca de cada empresa** (`tenant.brandColor` y logo) reemplaza `--primary` en su página pública y portal.
  Verificar contraste AA automáticamente; si no cumple, oscurecer el color.
- **Tipografía:** *Inter* (UI) con números tabulares en tablas y agenda; *Inter Display* para títulos grandes.
  Escala: 12 / 14 / 16 / 18 / 20 / 24 / 30 / 36 / 48.
- **Radios:** 10 px tarjetas, 8 px controles, 999 px chips. **Sombras** suaves (`0 1px 2px` + `0 8px 24px` al 6 %).
- **Espaciado** en múltiplos de 4. Ancho máximo de contenido 1280 px.
- **Iconos:** lucide-react, trazo 1.75.
- **Movimiento:** 150–220 ms, `ease-out`; respetar `prefers-reduced-motion`. Sin animaciones decorativas en el panel.

### Colores de estado de cita (consistentes en todo el sistema)
| Estado | Color | Etiqueta |
|---|---|---|
| pending | ámbar | Por confirmar |
| confirmed | teal | Confirmada |
| checked_in | azul | En sala |
| in_progress | violeta | En atención |
| completed | gris verdoso | Completada |
| cancelled | gris + tachado | Cancelada |
| no_show | rojo | No asistió |

## Componentes clave (`packages/ui`)
- Base shadcn/ui personalizada con los tokens: Button, Input, Select, Combobox, DatePicker, Dialog, Sheet, Tabs, Toast (sonner), Tooltip, Badge, Avatar, Skeleton, Command (Ctrl+K).
- **AgendaGrid**: columnas por profesional/recurso, filas cada 15 min, línea de "ahora", arrastrar y soltar (dnd-kit), redimensionar duración, colores por estado, vista móvil en lista por día.
- **SlotPicker** (portal y página pública): calendario de días con disponibilidad + chips de horas agrupadas en mañana/tarde/noche.
- **StatusBadge**, **ClientCard**, **AppointmentDrawer** (detalle lateral con acciones), **KpiCard** con sparkline, **EmptyState** con ilustración, **OtpInput** de 6 dígitos con pegado automático, **SignaturePad**, **QrCheckIn**.
- **Stepper** de reserva: Servicio → Profesional → Fecha y hora → Datos → Verificación → Listo.

## Inventario de pantallas

### Página pública de la empresa (`{empresa}.clinicas360.com`)
- Hero con foto/portada, nombre, calificación, dirección, botón **Reservar cita** y botón WhatsApp.
- Servicios en tarjetas (duración y precio desde), equipo con fotos, reseñas, mapa, horarios.
- Reserva en 5 pasos, sin crear cuenta: verificación por OTP al final. Pantalla de éxito con "Agregar al calendario" y enlace al portal.

### Portal del cliente (`/portal`)
- Ingreso: teléfono o correo → OTP de 6 dígitos.
- **Inicio:** próxima cita destacada (fecha grande, profesional, dirección, botones Confirmar / Reprogramar / Cómo llegar / Código QR de check-in).
- Mis citas (próximas e historial), Reservar, Documentos (consentimientos por firmar y firmados), Pagos (pendientes, subir comprobante SINPE), Mi familia (dependientes), Perfil y preferencias de notificación.
- Barra inferior de navegación en móvil.

### Panel de la empresa (`/panel`)
- Barra lateral colapsable: Inicio, Agenda, Clientes, Bandeja, Pagos, Reportes, Configuración. Selector de sede y de empresa arriba. Búsqueda global Ctrl+K.
- **Inicio:** saludo, KPIs del día, próximas citas, pendientes de confirmar, mensajes sin responder, alertas (comprobantes por verificar).
- **Agenda:** AgendaGrid, filtros por profesional/recurso/estado, botón "+ Cita" con SlotPicker, drawer de detalle con acciones (confirmar, check-in, iniciar, completar, no asistió, cobrar).
- **Recepción / Check-in:** lista del día con búsqueda y escaneo de QR desde la cámara.
- **Clientes:** tabla con filtros y etiquetas; ficha con pestañas Resumen, Citas, Expediente (según permiso), Documentos, Pagos, Conversaciones.
- **Bandeja:** lista de conversaciones + chat + panel lateral con datos del cliente y citas; botón "Tomar control" / "Devolver al asistente".
- **Configuración:** Empresa y marca, Sedes, Profesionales y horarios, Recursos, Servicios, Políticas de reserva, Plantillas de mensajes, Consentimientos, Asistente IA, Usuarios y roles, Plan y facturación.
- **Onboarding** guiado de 6 pasos para empresas nuevas con barra de progreso.

### Backoffice (`admin.clinicas360.com`)
- Empresas (tabla con plan, estado, uso), detalle de empresa, Planes, Uso y límites, Auditoría, Plantillas por especialidad, Estado del sistema (colas, errores).

### Marketing (`clinicas360.com`)
- Landing con hero, cómo funciona, módulos, precios (los 4 planes), testimonios, preguntas frecuentes, registro de prueba / solicitar demo.

## Reglas de calidad visual
- Cada pantalla tiene: **skeleton** al cargar, **estado vacío** con ilustración y acción principal, **error** amable con "Reintentar".
- Formularios: etiquetas visibles, ayuda debajo, validación en línea al salir del campo, botón principal deshabilitado mientras envía.
- Tablas: en móvil se convierten en tarjetas.
- Toques mínimos de 44 px. Contraste AA. Foco visible.
- Fechas en formato local: "miércoles 10 de diciembre, 3:30 p. m.".
- Monedas: `₡25 000` y `$45.00` según la moneda.
- Capturas obligatorias en 390 × 844 y 1440 × 900, claro y oscuro, guardadas en `e2e/screenshots/`.
