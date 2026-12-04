# 07 · Despliegue en el servidor de InMotion con Cloudflare

Escenario: el dominio (por ejemplo `clinicas360.com`) está comprado y su DNS lo administra **Cloudflare**; la
aplicación corre en el **servidor existente de InMotion Hosting**.

```
Paciente / clínica ──HTTPS──► Cloudflare (DNS, SSL, WAF, caché) ──HTTPS (certificado de origen)──► Servidor InMotion
                                                                                                     ├─ web (Next.js)
                                                                                                     ├─ worker (BullMQ)
                                                                                                     ├─ PostgreSQL 16
                                                                                                     ├─ Redis
                                                                                                     └─ MinIO (archivos)
```

---

## Paso 1 · Saber qué servidor es

Copie `scripts/revisar-servidor.sh` al servidor y ejecútelo **con root** (o con `sudo`):

```bash
bash revisar-servidor.sh
```

Según el resultado, use **uno** de estos caminos:

| Resultado | Camino |
|---|---|
| VPS o dedicado **con acceso root y sin cPanel** | **A · Docker** (recomendado) |
| VPS o dedicado **con cPanel/WHM** y acceso root | **B · cPanel + PM2** |
| Hosting compartido (sin root) | **C · Solo la página comercial**; la plataforma necesita un VPS |

### Requisitos mínimos para la plataforma completa
- 4 vCPU, **8 GB de RAM**, 80 GB SSD (para empezar con hasta ~50 clínicas). Qwen corre en el servidor GPU propio, no aquí.
- Sistema operativo **con soporte vigente**: AlmaLinux/Rocky 8 o 9, Ubuntu 22.04/24.04 o Debian 12.

> ⚠️ **Servidor antiguo con CentOS 7 o CloudLinux 7:** ese sistema ya no recibe actualizaciones de seguridad
> (fin de soporte en junio de 2024) y su `glibc 2.17` **no puede ejecutar Node.js 18 o superior** de forma nativa.
> Opciones: migrar el servidor a AlmaLinux 8/9 (InMotion ofrece la migración o un VPS nuevo) o, como solución
> temporal, usar el camino A (Docker incluye su propio sistema base). No guarde datos de salud en un sistema sin
> parches de seguridad.

---

## Paso 2 · Cloudflare (igual para todos los caminos)

### DNS
| Tipo | Nombre | Contenido | Proxy |
|---|---|---|---|
| A | `@` | IP del servidor InMotion | **Activado** (nube naranja) |
| A | `*` | IP del servidor InMotion | **Activado** |
| CNAME | `www` | `clinicas360.com` | Activado |
| A | `staging` y `*.staging`* | IP del servidor | Activado |
| MX / TXT | correo | según su proveedor de correo | **Desactivado** (solo DNS) |

\* El certificado gratuito de Cloudflare cubre `clinicas360.com` y `*.clinicas360.com` (un nivel). Para
`*.staging.clinicas360.com` (dos niveles) necesita *Advanced Certificate Manager*; alternativa gratuita: usar
`staging-{empresa}.clinicas360.com` o un dominio aparte para pruebas.

Con el registro comodín `*`, cada empresa nueva (`sonrisa.clinicas360.com`) funciona automáticamente, sin tocar DNS.

### SSL/TLS
1. **SSL/TLS → Overview:** modo **Full (strict)**.
2. **SSL/TLS → Origin Server → Create Certificate:** hosts `clinicas360.com` y `*.clinicas360.com`, validez 15 años.
   Guarde el certificado como `origin.pem` y la llave como `origin-key.pem` (la llave solo se muestra una vez).
   Instálelos en el servidor (ver camino A o B).
3. **Edge Certificates:** *Always Use HTTPS* activado; *Minimum TLS* 1.2; *Automatic HTTPS Rewrites* activado.
   Active HSTS solo cuando todo funcione bien.

### Caché y reglas
- **Caching → Cache Rules:**
  - Omitir caché (*Bypass*) para: `/panel*`, `/portal*`, `/admin*`, `/api/*`.
  - Caché de 1 año para `/_next/static/*` e imágenes de `/_next/image`.
- **Security → WAF → Rate limiting** (plan gratuito: 1 regla): limitar `/api/auth/*` y el envío de OTP
  (por ejemplo, 20 solicitudes por minuto por IP). La aplicación tiene además sus propios límites.
- **Network:** WebSockets activado.
- Límite de subida en el plan gratuito: **100 MB** por solicitud (suficiente para radiografías y fotos).

### IP real del visitante
Detrás de Cloudflare, la IP real viene en la cabecera `CF-Connecting-IP`. La aplicación debe leerla en
`apps/web/src/lib/ip.ts` para los límites de velocidad y la auditoría. Para que nadie pueda falsificarla,
el firewall del servidor solo debe aceptar el tráfico web (80/443) desde los
[rangos de IP de Cloudflare](https://www.cloudflare.com/ips/).

### Correo
Si los correos salen por el servidor InMotion o por un proveedor SMTP, cree en Cloudflare los registros
**SPF, DKIM y DMARC** (sin proxy). Sin ellos, los códigos y recordatorios por correo caerán en spam.

---

## Camino A · Docker (VPS o dedicado sin cPanel)

1. Instalar Docker Engine y el plugin Compose (documentación oficial de Docker para la distribución).
2. Crear usuario `deploy`, clonar el repositorio en `/opt/clinicas360` y crear `.env.production` (nunca en el repositorio).
3. Copiar `origin.pem` y `origin-key.pem` a `/opt/clinicas360/docker/certs/` con permisos `600`.
4. `docker/docker-compose.prod.yml` con: `caddy` (80/443), `web`, `worker`, `postgres:16`, `redis:7`, `minio`.
   Solo `caddy` publica puertos; el resto queda en la red interna.
5. `docker/Caddyfile`:
   ```caddy
   {
       servers {
           trusted_proxies static 173.245.48.0/20 103.21.244.0/22 103.22.200.0/22 103.31.4.0/22 141.101.64.0/18 108.162.192.0/18 190.93.240.0/20 188.114.96.0/20 197.234.240.0/22 198.41.128.0/17 162.158.0.0/15 104.16.0.0/13 104.24.0.0/14 172.64.0.0/13 131.0.72.0/22
           client_ip_headers CF-Connecting-IP
       }
   }

   clinicas360.com, *.clinicas360.com {
       tls /certs/origin.pem /certs/origin-key.pem
       encode zstd gzip
       reverse_proxy web:3000
   }
   ```
   (Revise los rangos vigentes en cloudflare.com/ips antes de desplegar.)
6. Firewall (`ufw` o `firewalld`): SSH solo desde sus IP; 80/443 solo desde rangos de Cloudflare.
7. Despliegue: `docker compose -f docker/docker-compose.prod.yml up -d --build`, luego
   `docker compose exec web pnpm db:migrate:deploy`.
8. Respaldos: cron diario con `pg_dump` cifrado + copia de MinIO a un destino externo (por ejemplo, un bucket de
   Cloudflare R2), retención 30 días.

## Camino B · Servidor con cPanel/WHM

cPanel no es compatible oficialmente con Docker; por eso aquí todo corre como servicios del sistema.

1. **WHM → Create a New Account** para `clinicas360.com` (usuario, por ejemplo, `c360`).
2. **cPanel → Domains:** crear el subdominio comodín `*` dentro de `clinicas360.com`.
3. **SSL:** en *cPanel → SSL/TLS → Manage SSL sites*, instalar `origin.pem` + `origin-key.pem` para
   `clinicas360.com` y `*.clinicas360.com`. Desactivar AutoSSL para este dominio (Cloudflare ya da el certificado público).
4. **Node.js 20 LTS:** instalar con el paquete de EasyApache (`ea-nodejs20`) si está disponible, o con `nvm` en el
   usuario `c360`. Instalar `pnpm` y **PM2**.
5. **PostgreSQL:** *WHM → Configure PostgreSQL* (verificar que sea versión 14 o superior; si es más vieja, instalar
   PostgreSQL 16 desde el repositorio oficial PGDG). Crear la base y dos roles: `c360_migrate` y `c360_app`
   (sin `BYPASSRLS`). Habilitar las extensiones `btree_gist` y `citext`.
6. **Redis:** instalar desde el repositorio del sistema (`dnf install redis`), escuchar solo en `127.0.0.1` y con contraseña.
7. **Archivos:** MinIO como servicio `systemd` en `127.0.0.1:9000`, o un bucket externo compatible con S3 (Cloudflare R2).
8. **Proxy de Apache a Next.js:** crear
   `/etc/apache2/conf.d/userdata/ssl/2_4/c360/clinicas360.com/proxy.conf` (y el mismo en `std/2_4/…`):
   ```apache
   ProxyPreserveHost On
   ProxyPass        /.well-known !
   ProxyPass        / http://127.0.0.1:3000/
   ProxyPassReverse / http://127.0.0.1:3000/
   RequestHeader set X-Forwarded-Proto "https"
   ```
   Luego: `/scripts/rebuildhttpdconf && /scripts/restartsrv_httpd`. Verificar que `mod_proxy`, `mod_proxy_http`,
   `mod_headers` (y `mod_proxy_wstunnel` si se usan WebSockets) estén activos en EasyApache 4.
   Repetir para el subdominio comodín si cPanel le creó un vhost separado.
9. **Procesos:** `ecosystem.config.js` de PM2 con `web` (`next start -p 3000`, 2 instancias) y `worker`;
   `pm2 startup` + `pm2 save` para que arranquen al reiniciar.
10. **Firewall (CSF):** permitir 80/443 solo desde rangos de Cloudflare cuando todo funcione; PostgreSQL, Redis y
    MinIO solo locales.

## Camino C · Hosting compartido

En un plan compartido no se pueden ejecutar PostgreSQL con RLS, Redis ni el worker de colas, que la plataforma
necesita. Se puede:
- Publicar ya la **página comercial** (`clinicas360.com`) como sitio estático (Next.js `output: "export"`) en
  `public_html`, con el formulario de demo enviando a correo o a WhatsApp.
- Contratar un VPS (en InMotion o en otro proveedor) para la plataforma y apuntar `*.clinicas360.com` a ese VPS
  desde Cloudflare, mientras `clinicas360.com` sigue en el compartido.

---

## Paso 3 · Despliegues continuos

- **GitHub Actions** al hacer *merge* a `main`:
  1. lint, typecheck, test, e2e;
  2. compilar;
  3. conectar por SSH con una llave exclusiva de despliegue (guardada en los *secrets* de GitHub, nunca en el
     repositorio);
  4. camino A: `docker compose pull && up -d`; camino B: `git pull && pnpm install --frozen-lockfile && pnpm build && pnpm db:migrate:deploy && pm2 reload all`;
  5. verificar `https://clinicas360.com/api/health`; si falla, volver a la versión anterior.
- Purgar en Cloudflare solo `/_next/static` si hace falta (normalmente no, porque los archivos llevan hash).

## Lista de verificación antes de abrir a clínicas reales
- [ ] `https://clinicas360.com` y `https://demo.clinicas360.com` cargan con candado y sin advertencias.
- [ ] Modo SSL *Full (strict)* y certificado de origen instalado.
- [ ] La IP que registra la auditoría es la del visitante, no la de Cloudflare.
- [ ] Puertos de PostgreSQL, Redis y MinIO cerrados al exterior (probar desde fuera con `nc -zv`).
- [ ] Respaldo diario funcionando y **una restauración de prueba** hecha.
- [ ] SPF, DKIM y DMARC correctos (probar con mail-tester.com).
- [ ] Monitoreo de disponibilidad de `/api/health` con aviso por WhatsApp o correo.
- [ ] Sistema operativo con soporte vigente y actualizaciones automáticas de seguridad.
