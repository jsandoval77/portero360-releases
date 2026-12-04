#!/usr/bin/env bash
# Revisa si el servidor está listo para Clínicas360.
# Uso (como root o con sudo):  bash revisar-servidor.sh
# Solo LEE información; no instala ni modifica nada.

ok()   { printf "  \033[32m✔\033[0m %s\n" "$1"; }
warn() { printf "  \033[33m!\033[0m %s\n" "$1"; }
bad()  { printf "  \033[31m✘\033[0m %s\n" "$1"; }
have() { command -v "$1" >/dev/null 2>&1; }

echo "== Sistema operativo"
if [ -r /etc/os-release ]; then . /etc/os-release; echo "  $PRETTY_NAME"; fi
case "${ID:-}${VERSION_ID:-}" in
  centos7*|cloudlinux7*|rhel7*) bad "Sistema sin soporte vigente (EL7). Node.js 18+ no corre nativo. Migrar a AlmaLinux 8/9 o usar Docker." ;;
esac
GLIBC=$(ldd --version 2>/dev/null | head -1 | grep -oE '[0-9]+\.[0-9]+$')
echo "  glibc: ${GLIBC:-desconocida}"
if [ -n "$GLIBC" ] && [ "$(printf '%s\n2.28\n' "$GLIBC" | sort -V | head -1)" != "2.28" ]; then
  bad "glibc menor a 2.28: Node.js 18+ no funciona de forma nativa"
else
  ok "glibc compatible con Node.js 20"
fi
echo "  Kernel: $(uname -r)"
if [ "$(id -u)" -eq 0 ]; then ok "Ejecutando como root"; else warn "No es root: algunos datos pueden faltar"; fi

echo; echo "== Recursos"
echo "  CPU: $(nproc) núcleos"
MEM_GB=$(awk '/MemTotal/ {printf "%.1f", $2/1024/1024}' /proc/meminfo)
echo "  RAM: ${MEM_GB} GB"
awk -v m="$MEM_GB" 'BEGIN{ if (m+0 < 8) print "  \033[33m!\033[0m Se recomiendan 8 GB de RAM"; else print "  \033[32m✔\033[0m RAM suficiente" }'
df -h / | awk 'NR==2 {print "  Disco /: " $2 " total, " $4 " libre"}'

echo; echo "== Panel de control"
if [ -d /usr/local/cpanel ]; then
  warn "cPanel/WHM detectado → usar el Camino B de docs/07"
  [ -f /usr/local/cpanel/version ] && echo "  Versión cPanel: $(cat /usr/local/cpanel/version)"
elif [ -d /usr/local/psa ]; then
  warn "Plesk detectado → consultar antes de instalar"
else
  ok "Sin panel de control → se puede usar el Camino A (Docker)"
fi

echo; echo "== Software instalado"
for c in docker node pnpm pm2 psql redis-server redis-cli nginx httpd caddy git; do
  if have "$c"; then
    v=$("$c" --version 2>/dev/null | head -1)
    ok "$c: ${v:-instalado}"
  else
    echo "  - $c: no instalado"
  fi
done
if have docker; then docker compose version >/dev/null 2>&1 && ok "docker compose disponible" || warn "Falta el plugin docker compose"; fi
if have psql; then
  PGV=$(psql --version | grep -oE '[0-9]+' | head -1)
  [ "${PGV:-0}" -ge 14 ] && ok "PostgreSQL $PGV (>= 14)" || warn "PostgreSQL $PGV: se recomienda 16"
fi

echo; echo "== Puertos escuchando (públicos)"
if have ss; then
  ss -tlnH 2>/dev/null | awk '{print $4}' | grep -vE '^(127\.0\.0\.1|\[::1\])' | sort -u | sed 's/^/  /'
fi
echo "  (PostgreSQL 5432, Redis 6379 y MinIO 9000 NO deberían aparecer aquí)"

echo; echo "== Firewall"
if have csf; then ok "CSF instalado"; elif have firewall-cmd; then ok "firewalld: $(firewall-cmd --state 2>/dev/null)"; elif have ufw; then ok "ufw: $(ufw status 2>/dev/null | head -1)"; else warn "No se detectó firewall"; fi

echo; echo "== IP pública"
if have curl; then echo "  $(curl -s --max-time 5 https://api.ipify.org || echo 'no disponible')"; fi

echo; echo "Copie toda esta salida y compártala para elegir el camino de despliegue."
