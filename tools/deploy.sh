#!/usr/bin/env bash
# Установка сайта на чистый сервер Ubuntu 24.04 (запускать от root в Termius):
#   bash <(curl -fsSL https://raw.githubusercontent.com/NAZIK-source/stroy/main/tools/deploy.sh)
# Скрипт можно запускать повторно: он обновит сайт и настройки.
set -euo pipefail

DOMAIN="stroyprice.kz"
EMAIL="bekalgroup@mail.ru"
REPO="https://github.com/NAZIK-source/stroy.git"
ROOT="/var/www/stroyprice"
PHPVER="$(ls /etc/php 2>/dev/null | head -1 || true)"

[ "$(id -u)" = "0" ] || { echo "Запустите от root"; exit 1; }
export DEBIAN_FRONTEND=noninteractive
export NEEDRESTART_SUSPEND=1   # не перезапускать службы (в том числе SSH) во время установки
exec > >(tee -a /var/log/stroyprice-deploy.log) 2>&1

echo "== 1/7 Обновление системы и установка программ"
systemctl enable --now ssh >/dev/null 2>&1 || true
apt-get update -y
apt-get install -y nginx php-fpm php-mbstring git certbot python3-certbot-nginx msmtp msmtp-mta ufw fail2ban unattended-upgrades ca-certificates
PHPVER="$(ls /etc/php | sort -V | tail -1)"
PHPSOCK="/run/php/php${PHPVER}-fpm.sock"

git config --global --add safe.directory "$ROOT" 2>/dev/null || true
echo "== 2/7 Сайт с GitHub в ${ROOT}"
if [ -d "$ROOT/.git" ]; then
  git -C "$ROOT" fetch --depth 1 origin main
  git -C "$ROOT" reset --hard origin/main
else
  rm -rf "$ROOT"
  git clone --depth 1 "$REPO" "$ROOT"
fi

echo "== 3/7 Почта (SMTP mail.ru) для заявок с сайта"
if [ ! -f /etc/msmtprc ] || [ "${RESET_MAIL:-0}" = "1" ]; then
  echo "Нужен пароль для внешних приложений от ящика ${EMAIL}."
  echo "Создайте его в mail.ru: Настройки → Безопасность → Пароли для внешних приложений."
  read -r -s -p "Вставьте этот пароль (на экране он не виден) и нажмите Enter: " MAILPASS
  echo
  cat > /etc/msmtprc <<EOF
defaults
auth on
tls on
tls_trust_file /etc/ssl/certs/ca-certificates.crt
logfile /var/log/msmtp.log

account mailru
host smtp.mail.ru
port 465
tls_starttls off
from ${EMAIL}
user ${EMAIL}
password ${MAILPASS}

account default : mailru
EOF
  unset MAILPASS
fi
chown www-data:www-data /etc/msmtprc
chmod 600 /etc/msmtprc
touch /var/log/msmtp.log && chown www-data:www-data /var/log/msmtp.log
printf 'sendmail_path = "/usr/bin/msmtp -t"\n' > "/etc/php/${PHPVER}/fpm/conf.d/99-mail.ini"

echo "== 4/7 Настройки заявок (config.php)"
cat > "$ROOT/config.php" <<EOF
<?php
\$TO   = '${EMAIL}';
\$FROM = '${EMAIL}';
EOF
chown -R www-data:www-data "$ROOT"
chmod 640 "$ROOT/config.php"

echo "== 5/7 Веб-сервер nginx"
cat > /etc/nginx/sites-available/stroyprice <<EOF
server {
    listen 80;
    listen [::]:80;
    server_name ${DOMAIN} www.${DOMAIN};
    root ${ROOT};
    index index.html;
    charset utf-8;

    gzip on;
    gzip_types text/css application/javascript application/json image/svg+xml text/plain application/xml;
    client_max_body_size 1m;

    location / { try_files \$uri \$uri/ =404; }
    error_page 404 /404.html;

    # закрытые файлы
    location ~ /\.(?!well-known) { deny all; }
    location ~ ^/(tools|config\.php|config\.sample\.php|README\.md) { deny all; }
    location = /send.php {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:${PHPSOCK};
    }
    location = /bot.php {
        include snippets/fastcgi-php.conf;
        fastcgi_pass unix:${PHPSOCK};
    }
    location ~ \.php\$ { return 404; }

    # кэш картинок и файлов оформления
    location ~* \.(webp|jpg|jpeg|png|svg|css|js|woff2)\$ { expires 30d; add_header Cache-Control "public"; }
    location ~* \.json\$ { expires 1h; }
}
EOF
ln -sf /etc/nginx/sites-available/stroyprice /etc/nginx/sites-enabled/stroyprice
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl enable --now nginx "php${PHPVER}-fpm"
systemctl restart "php${PHPVER}-fpm"
systemctl reload nginx

echo "== 6/7 Защита сервера"
ufw allow 22/tcp >/dev/null
ufw allow 80/tcp >/dev/null
ufw allow 443/tcp >/dev/null
ufw --force enable >/dev/null
systemctl enable --now fail2ban >/dev/null 2>&1 || true

echo "== 7/7 Сертификат https (Let's Encrypt)"
SERVER_IP="$(curl -4 -fsS https://ifconfig.me 2>/dev/null || true)"
DNS_IP="$(getent ahostsv4 "$DOMAIN" | awk '{print $1; exit}' || true)"
if [ -n "$DNS_IP" ] && [ "$DNS_IP" = "$SERVER_IP" ]; then
  certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" -m "$EMAIL" --agree-tos -n --redirect || echo "Сертификат не выдан, попробуйте позже: certbot --nginx -d $DOMAIN -d www.$DOMAIN"
else
  echo "Домен ${DOMAIN} пока указывает на '${DNS_IP:-ничего}', а сервер: ${SERVER_IP}."
  echo "Добавьте A-записи @ и www на ${SERVER_IP}, подождите и запустите команду ещё раз."
fi

# команда обновления сайта одной строкой
cat > /usr/local/bin/stroyprice-update <<EOF
#!/usr/bin/env bash
set -e
git config --global --add safe.directory ${ROOT} 2>/dev/null || true
git -C ${ROOT} fetch --depth 1 origin main
git -C ${ROOT} reset --hard origin/main
chown -R www-data:www-data ${ROOT}
echo "Сайт обновлён"
EOF
chmod +x /usr/local/bin/stroyprice-update
echo
echo "Готово. Проверьте: http://${DOMAIN}/ (или https://${DOMAIN}/ после выдачи сертификата)."
echo "Обновить сайт в будущем: stroyprice-update"
