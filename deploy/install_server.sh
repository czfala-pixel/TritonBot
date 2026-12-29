#!/usr/bin/env bash
set -Eeuo pipefail

# Kompletní první instalace TritonBotu na Linux server.
# Spouštěj jako root z kořene projektu nebo nastav PROJECT_DIR.

PROJECT_DIR="${PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
SERVICE_NAME="tritonbot"
SERVICE_USER="tritonbot"
ENV_DIR="/etc/tritonbot"
ENV_FILE="${ENV_DIR}/tritonbot.env"
UNIT_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
BACKUP_UNIT="/etc/systemd/system/${SERVICE_NAME}-backup.service"
BACKUP_TIMER="/etc/systemd/system/${SERVICE_NAME}-backup.timer"
ADMIN_UNIT="/etc/systemd/system/${SERVICE_NAME}-admin.service"

log() {
  printf '[tritonbot-install] %s\n' "$*"
}

fail() {
  printf '[tritonbot-install] CHYBA: %s\n' "$*" >&2
  exit 1
}

require_root() {
  [[ "${EUID}" -eq 0 ]] || fail "Skript spusť jako root: sudo bash deploy/install_server.sh"
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || fail "Chybí příkaz '$1'. Nainstaluj ho přes správce balíčků systému."
}

require_root
require_command python3
require_command systemctl
require_command install
require_command find
require_command runuser

[[ -f "${PROJECT_DIR}/main.py" ]] || fail "V PROJECT_DIR=${PROJECT_DIR} nebyl nalezen main.py."
[[ -f "${PROJECT_DIR}/requirements.txt" ]] || fail "V projektu chybí requirements.txt."
[[ -f "${PROJECT_DIR}/deploy/backup_sqlite.py" ]] || fail "Chybí deploy/backup_sqlite.py."

PYTHON_BIN="${PROJECT_DIR}/.venv/bin/python"

if ! python3 -m venv --help >/dev/null 2>&1; then
  fail "Python venv modul není dostupný. Na Debian/Ubuntu nainstaluj python3-venv."
fi

if ! getent group "${SERVICE_USER}" >/dev/null 2>&1; then
  log "Vytvářím systémovou skupinu ${SERVICE_USER}."
  groupadd --system "${SERVICE_USER}"
fi

if ! id "${SERVICE_USER}" >/dev/null 2>&1; then
  log "Vytvářím systémového uživatele ${SERVICE_USER}."
  useradd --system --gid "${SERVICE_USER}" --home-dir "${PROJECT_DIR}" --shell /usr/sbin/nologin "${SERVICE_USER}"
fi

log "Vytvářím datové a zálohovací složky."
install -d -o "${SERVICE_USER}" -g "${SERVICE_USER}" -m 750 "${PROJECT_DIR}/data"
install -d -o "${SERVICE_USER}" -g "${SERVICE_USER}" -m 750 "${PROJECT_DIR}/backups"

if [[ ! -x "${PYTHON_BIN}" ]]; then
  log "Vytvářím virtuální prostředí."
  python3 -m venv "${PROJECT_DIR}/.venv"
fi

log "Instaluji Python závislosti."
"${PYTHON_BIN}" -m pip install --upgrade pip
"${PYTHON_BIN}" -m pip install -r "${PROJECT_DIR}/requirements.txt"

install -d -o root -g root -m 755 "${ENV_DIR}"

if [[ ! -f "${ENV_FILE}" ]]; then
  log "Chybí ${ENV_FILE}; vytvořím ho interaktivně."
  read -r -s -p "DISCORD_TOKEN: " discord_token
  printf '\n'
  read -r -p "TRITON_FIREBASE_URL [ponech prázdné, pokud není potřeba]: " firebase_url
  read -r -p "DISCORD_GUILD_ID [volitelné testovací guild ID]: " guild_id
  read -r -p "LOG_LEVEL [INFO]: " log_level
  log_level="${log_level:-INFO}"
  read -r -p "ADMIN_USERNAME [admin]: " admin_username
  read -r -s -p "ADMIN_PASSWORD: " admin_password
  printf '\n'
  read -r -s -p "WEB_SESSION_SECRET (min. 24 znaků): " web_session_secret
  printf '\n'
  admin_username="${admin_username:-admin}"

  [[ -n "${discord_token}" ]] || fail "DISCORD_TOKEN nesmí být prázdný."
  [[ -n "${admin_password}" ]] || fail "ADMIN_PASSWORD nesmí být prázdné."
  [[ "${#web_session_secret}" -ge 24 ]] || fail "WEB_SESSION_SECRET musí mít alespoň 24 znaků."
  umask 077
  {
    printf 'DISCORD_TOKEN=%s\n' "${discord_token}"
    printf 'TRITON_FIREBASE_URL=%s\n' "${firebase_url}"
    printf 'DISCORD_GUILD_ID=%s\n' "${guild_id}"
    printf 'LOG_LEVEL=%s\n' "${log_level}"
    printf 'ADMIN_USERNAME=%s\n' "${admin_username}"
    printf 'ADMIN_PASSWORD=%s\n' "${admin_password}"
    printf 'WEB_SESSION_SECRET=%s\n' "${web_session_secret}"
    printf 'WEB_HOST=127.0.0.1\n'
    printf 'WEB_PORT=8080\n'
  } > "${ENV_FILE}"
  unset discord_token firebase_url guild_id log_level admin_username admin_password web_session_secret
  chown root:root "${ENV_FILE}"
  chmod 600 "${ENV_FILE}"
else
  log "Používám existující ${ENV_FILE}; tajné hodnoty nepřepisuji."
  chmod 600 "${ENV_FILE}"
  chown root:root "${ENV_FILE}"
fi

log "Nastavuji vlastnictví projektu."
chown -R root:"${SERVICE_USER}" "${PROJECT_DIR}"
chown -R "${SERVICE_USER}":"${SERVICE_USER}" "${PROJECT_DIR}/data" "${PROJECT_DIR}/backups"
chmod 750 "${PROJECT_DIR}/data" "${PROJECT_DIR}/backups"

log "Kontroluji syntaxi a unit testy."
runuser -u "${SERVICE_USER}" -- bash -c "cd '$PROJECT_DIR' && '$PYTHON_BIN' -m compileall -q main.py admin_web cogs database services views tests"
runuser -u "${SERVICE_USER}" -- bash -c "cd '$PROJECT_DIR' && '$PYTHON_BIN' -m unittest discover -s tests -p 'test_*.py' -q"
runuser -u "${SERVICE_USER}" -- bash -c "cd '$PROJECT_DIR' && '$PYTHON_BIN' -m database.connection"

log "Vytvářím ${UNIT_FILE}."
cat > "${UNIT_FILE}" <<UNIT
[Unit]
Description=TritonBot Discord bot (SQLite)
Wants=network-online.target
After=network-online.target
StartLimitIntervalSec=60
StartLimitBurst=5

[Service]
Type=simple
User=${SERVICE_USER}
Group=${SERVICE_USER}
WorkingDirectory=${PROJECT_DIR}
EnvironmentFile=${ENV_FILE}
Environment=PYTHONUNBUFFERED=1
ExecStart=${PYTHON_BIN} ${PROJECT_DIR}/main.py
Restart=on-failure
RestartSec=10
UMask=0077

ReadWritePaths=${PROJECT_DIR}/data ${PROJECT_DIR}/backups
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectKernelLogs=true
ProtectControlGroups=true
ProtectClock=true
ProtectHostname=true
RestrictSUIDSGID=true
RestrictNamespaces=true
RestrictRealtime=true
LockPersonality=true
RemoveIPC=true
KeyringMode=private
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
SystemCallArchitectures=native
CapabilityBoundingSet=

[Install]
WantedBy=multi-user.target
UNIT

log "Vytvářím denní zálohovací service a timer."
cat > "${BACKUP_UNIT}" <<UNIT
[Unit]
Description=Záloha TritonBot SQLite databáze
After=${SERVICE_NAME}.service

[Service]
Type=oneshot
User=${SERVICE_USER}
Group=${SERVICE_USER}
WorkingDirectory=${PROJECT_DIR}
ExecStart=${PYTHON_BIN} ${PROJECT_DIR}/deploy/backup_sqlite.py --source ${PROJECT_DIR}/data/discord_bot.sqlite3 --destination ${PROJECT_DIR}/backups
ExecStartPost=/usr/bin/find ${PROJECT_DIR}/backups -type f -name '*.sqlite3' -mtime +14 -delete
UNIT

cat > "${BACKUP_TIMER}" <<UNIT
[Unit]
Description=Denní záloha TritonBot SQLite databáze

[Timer]
OnCalendar=*-*-* 03:15:00
Persistent=true
RandomizedDelaySec=15m
Unit=${SERVICE_NAME}-backup.service

[Install]
WantedBy=timers.target
UNIT

log "Ověřuji systemd soubory."
systemd-analyze verify "${UNIT_FILE}" "${BACKUP_UNIT}" "${BACKUP_TIMER}"
systemctl daemon-reload
log "Vytvářím ${ADMIN_UNIT}."
cat > "${ADMIN_UNIT}" <<UNIT
[Unit]
Description=TritonBot web administration
Wants=network-online.target
After=network-online.target ${SERVICE_NAME}.service

[Service]
Type=simple
User=${SERVICE_USER}
Group=${SERVICE_USER}
WorkingDirectory=${PROJECT_DIR}
EnvironmentFile=${ENV_FILE}
Environment=PYTHONUNBUFFERED=1
ExecStart=${PYTHON_BIN} -m admin_web.server
Restart=on-failure
RestartSec=10
UMask=0077
ReadWritePaths=${PROJECT_DIR}/data ${PROJECT_DIR}/backups
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectKernelLogs=true
ProtectControlGroups=true
ProtectClock=true
ProtectHostname=true
RestrictSUIDSGID=true
RestrictNamespaces=true
RestrictRealtime=true
LockPersonality=true
RemoveIPC=true
KeyringMode=private
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
SystemCallArchitectures=native
CapabilityBoundingSet=

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemd-analyze verify "${ADMIN_UNIT}"
systemctl enable "${SERVICE_NAME}.service" "${SERVICE_NAME}-admin.service" "${SERVICE_NAME}-backup.timer"
systemctl restart "${SERVICE_NAME}.service"
systemctl restart "${SERVICE_NAME}-admin.service"
systemctl start "${SERVICE_NAME}-backup.timer"

log "Instalace dokončena."
printf '\n'
printf 'Stav bota:       systemctl status %s\n' "${SERVICE_NAME}"
printf 'Log bota:        journalctl -u %s -f\n' "${SERVICE_NAME}"
printf 'Stav administrace: systemctl status %s-admin\n' "${SERVICE_NAME}"
printf 'Log administrace:  journalctl -u %s-admin -f\n' "${SERVICE_NAME}"
printf 'Stav záloh:      systemctl status %s-backup.timer\n' "${SERVICE_NAME}"
printf 'Ruční záloha:    systemctl start %s-backup.service\n' "${SERVICE_NAME}"
printf 'SQLite databáze: %s/data/discord_bot.sqlite3\n' "${PROJECT_DIR}"
printf '\n'
printf 'Další krok: vyplň deploy/TESTOVACI_DEPLOY_CHECKLIST.md na testovacím Discord serveru.\n'
