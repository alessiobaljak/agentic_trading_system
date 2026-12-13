#!/usr/bin/env bash
# Installa (o aggiorna) il servizio delle azioni sulla macchina Hetzner. Lo lancia il proprietario, dalla cartella del repository:
#
#   sudo bash stock/servizio/installa.sh
#
# Non tocca niente delle crypto: solo /opt/trading-stock, /etc/trading-stock, trading-stock.service e trading-stock.timer.
# Le chiavi si scrivono una volta sola, chieste a schermo senza farle vedere; restano in file di root (permessi 600), mai nel repository.
# NON accende il timer: l'accensione la decide il proprietario, con il comando stampato alla fine.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "serve sudo"; exit 1; }
QUI="$(cd "$(dirname "$0")" && pwd -P)"

install -d -m 755 /opt/trading-stock/codice
install -d -m 700 /etc/trading-stock
install -m 644 "$QUI/servizio_azioni.py" /opt/trading-stock/codice/servizio_azioni.py
install -m 644 "$QUI/strategia_vix.py" /opt/trading-stock/codice/strategia_vix.py
[ -x /opt/trading-stock/venv/bin/python ] || python3 -m venv /opt/trading-stock/venv
/opt/trading-stock/venv/bin/pip install -q --upgrade "requests>=2.31" "firebase-admin>=6.5"

if [ ! -s /etc/trading-stock/alpaca.env ]; then
  echo "Chiavi del conto DEMO di Alpaca (Paper Trading). Non si vedono mentre le scrivi."
  read -rsp "API Key ID: " K; echo
  read -rsp "Secret Key: " S; echo
  umask 077
  printf 'APCA_API_KEY_ID=%s\nAPCA_API_SECRET_KEY=%s\nAPCA_BASE_URL=https://paper-api.alpaca.markets\n' "$K" "$S" > /etc/trading-stock/alpaca.env
  unset K S
fi
CHIAVE_FB=/etc/trading-stock/azioni-service-account.json
if [ ! -s "$CHIAVE_FB" ]; then
  read -rp "Percorso del file JSON della chiave Firebase delle azioni (fuori dal repository): " F
  F="${F/#\~/$HOME}"
  F="$(realpath -e "$F")" || { echo "file non trovato"; exit 1; }
  REPO="$(cd "$QUI/../.." && pwd -P)"
  case "$F" in "$REPO"/*) echo "NO: la chiave sta dentro il repository (pubblico). Spostala fuori e rilancia."; exit 1;; esac
  install -m 600 -o root -g root "$F" "$CHIAVE_FB"
  echo "Chiave copiata. Ora cancella l'originale:  sudo shred -u '$F'"
fi
if [ ! -s /etc/trading-stock/servizio.conf ]; then
  read -rp "Indirizzo del database Firebase (https://....firebaseio.com o ...firebasedatabase.app): " U
  printf 'FIREBASE_DATABASE_URL=%s\n' "$U" > /etc/trading-stock/servizio.conf
fi
chmod 600 /etc/trading-stock/* 2>/dev/null || true

install -m 644 "$QUI/trading-stock.service" /etc/systemd/system/trading-stock.service
install -m 644 "$QUI/trading-stock.timer" /etc/systemd/system/trading-stock.timer
systemctl daemon-reload

echo
echo "Installato. Un giro di prova:    sudo systemctl start trading-stock.service && journalctl -u trading-stock -n 20 --no-pager"
echo "Accensione (dopo il tuo ok):     sudo systemctl enable --now trading-stock.timer"
echo "Spegnimento:                     sudo systemctl disable --now trading-stock.timer"
