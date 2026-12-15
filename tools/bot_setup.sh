#!/usr/bin/env bash
# Подключение Telegram-бота на сервере (запускать от root в Termius после stroyprice-update):
#   bash /var/www/stroyprice/tools/bot_setup.sh
# Токен бота берётся у @BotFather. Он вводится только здесь и хранится в config.php на сервере.
set -euo pipefail
ROOT="/var/www/stroyprice"
DOMAIN="stroyprice.kz"
NGX="/etc/nginx/sites-available/stroyprice"
[ "$(id -u)" = "0" ] || { echo "Запустите от root"; exit 1; }
[ -f "$ROOT/bot.php" ] || { echo "Нет $ROOT/bot.php. Сначала выполните: stroyprice-update"; exit 1; }

echo "Откройте в Telegram @BotFather, команда /newbot, и скопируйте токен (вида 123456:ABC...)."
read -r -s -p "Вставьте токен бота (на экране не виден) и нажмите Enter: " TOKEN
echo
ME="$(curl -fsS "https://api.telegram.org/bot${TOKEN}/getMe" || true)"
case "$ME" in *'"ok":true'*) ;; *) echo "Токен не подошёл. Проверьте его и запустите ещё раз."; exit 1;; esac
USERNAME="$(printf '%s' "$ME" | python3 -c 'import sys,json;print(json.load(sys.stdin)["result"]["username"])')"

SECRET="$(openssl rand -hex 24)"
# убираем старые строки бота из config.php и добавляем новые
sed -i '/BOT_TOKEN\|BOT_SECRET/d' "$ROOT/config.php"
cat >> "$ROOT/config.php" <<PHP
\$BOT_TOKEN  = '${TOKEN}';
\$BOT_SECRET = '${SECRET}';
PHP
chown www-data:www-data "$ROOT/config.php"; chmod 640 "$ROOT/config.php"
mkdir -p /var/lib/stroyprice-bot && chown www-data:www-data /var/lib/stroyprice-bot && chmod 700 /var/lib/stroyprice-bot

# nginx: разрешаем запуск bot.php
SOCK="$(ls /run/php/php*-fpm.sock | head -1)"
python3 - "$NGX" "$SOCK" <<'PY'
import re, sys
path, sock = sys.argv[1], sys.argv[2]
s = open(path).read()
if "location = /bot.php" not in s:
    block = ("    location = /bot.php {\n        include snippets/fastcgi-php.conf;\n        fastcgi_pass unix:%s;\n    }\n" % sock)
    s = re.sub(r"(\n)(\s*location ~ \\\.php\$ \{ return 404; \})", lambda m: "\n" + block + m.group(2), s)
    open(path, "w").write(s)
PY
nginx -t && systemctl reload nginx

# вебхук и описание бота
curl -fsS "https://api.telegram.org/bot${TOKEN}/setWebhook" \
  --data-urlencode "url=https://${DOMAIN}/bot.php" \
  --data-urlencode "secret_token=${SECRET}" \
  --data-urlencode 'allowed_updates=["message"]' \
  --data-urlencode "drop_pending_updates=true"
echo
curl -fsS "https://api.telegram.org/bot${TOKEN}/setMyCommands" \
  --data-urlencode 'commands=[{"command":"start","description":"Начать"},{"command":"help","description":"Меню"},{"command":"cancel","description":"Отменить"}]' >/dev/null
unset TOKEN SECRET
echo
echo "Готово. Бот: https://t.me/${USERNAME}  — откройте и нажмите Start."
