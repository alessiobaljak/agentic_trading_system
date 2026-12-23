#!/usr/bin/env bash
# Installa (o aggiorna) il SECONDO conto demo delle azioni sulla macchina. Lo lancia il proprietario, dalla cartella del repository:
#
#   sudo bash stock/demo2/macchina/installa_demo2.sh
#
# Tocca solo /opt/trading-stock-demo2, un file di chiavi nuovo in /etc/trading-stock, lo stato in /var/lib/trading-stock-demo2, l'utente di sistema
# azioni-demo2 e i file trading-stock-demo2*.service/.timer. Niente delle crypto, niente del primo demo (di cui usa solo la chiave Firebase e
# l'indirizzo già salvati). Ogni installazione va in una cartella nuova con le sue librerie: se non parte, resta in uso quella di prima.
# NON accende il timer: l'accensione la decide il proprietario, con il comando stampato alla fine.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "serve sudo"; exit 1; }
QUI="$(cd "$(dirname "$0")" && pwd -P)"
REPO="$(cd "$QUI/../../.." && pwd -P)"
BASE=/opt/trading-stock-demo2
CONF=/etc/trading-stock
STATO=/var/lib/trading-stock-demo2
UTENTE=azioni-demo2
FUORI=0
no() { echo "NO: $*"; exit 1; }

# 0. prima di toccare qualcosa
[ -s "$CONF/azioni-service-account.json" ] && [ -s "$CONF/servizio.conf" ] || no "manca il primo servizio delle azioni: prima stock/servizio/installa.sh"
command -v curl >/dev/null || no "manca curl (serve all'indice dell'incertezza): sudo apt-get install -y curl"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' || no "serve Python 3.12 o più nuovo"
[ -e "$REPO/stock/demo2/FERMO" ] || no "il giro dentro la sessione è ancora acceso (manca stock/demo2/FERMO nel repository). Dillo alla sessione delle azioni, poi git pull e rilancia."
[ -s "$REPO/stock/demo2/stato.json" ] && [ -s "$REPO/stock/demo2/giornale.csv" ] || no "nel repository mancano stato.json o giornale.csv del secondo demo"
if [ ! -s "$STATO/stato.json" ] && [ -s "$STATO/giornale.csv" ]; then
  no "sulla macchina c'è il giornale ma manca lo stato delle parti: non copio e non sovrascrivo niente. Dillo alla sessione delle azioni."
fi
ultimo() { python3 -c 'import json,sys; print(max(json.load(open(sys.argv[1])).get("giri") or {"": 0}))' "$1"; }
if [ -s "$STATO/stato.json" ]; then
  LI="$(ultimo "$STATO/stato.json")" || no "lo stato sulla macchina non si legge ($STATO/stato.json). Dillo alla sessione delle azioni."
  QUA="$(ultimo "$REPO/stock/demo2/stato.json")"
  echo "Ultimo giro: sulla macchina $LI, nel repository $QUA."
  if [[ "$QUA" > "$LI" ]]; then
    no "il repository è più nuovo della macchina: la sessione ha fatto dei giri dopo. Per ripartire dallo stato del repository segui «Ripassare alla macchina» in stock/demo2/macchina/INSTALLARE.md."
  fi
fi

# 1. il codice e le librerie, in una cartella nuova
V="$BASE/v-$(date -u +%Y%m%d-%H%M%S)"
install -d -m 755 "$BASE" "$V" "$V/codice"
pulisci() { [ "$FUORI" = 1 ] || rm -rf "$V"; }
trap pulisci EXIT
while IFS= read -r f; do
  [ -n "$f" ] || continue
  case "$f" in *..*) no "file non previsto nell'elenco: $f";; stock/*) ;; *) no "file non previsto nell'elenco: $f";; esac
  install -D -m 644 "$REPO/$f" "$V/codice/$f"
done < "$QUI/file.txt"
find "$V/codice" -type d -exec chmod 755 {} +
SALVATAGGIO="$(git -c safe.directory="$REPO" -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo sconosciuto)"
echo "$SALVATAGGIO, installata il $(date -u +%F)" > "$V/codice/VERSIONE"
chmod 644 "$V/codice/VERSIONE"
python3 -m venv "$V/venv"
"$V/venv/bin/pip" install -q --disable-pip-version-check -r "$QUI/librerie.txt"
( cd "$V/codice" && STATO_PROVA="$REPO/stock/demo2" "$V/venv/bin/python" -B -W ignore -m stock.demo2.macchina.controllo ) \
  || no "il codice nuovo non funziona su questa macchina: resta quello di prima"

# 2. le chiavi del secondo conto demo, chieste una volta sola senza farle vedere (per cambiarle: cancellare il file e rilanciare)
if [ ! -s "$CONF/alpaca2.env" ]; then
  echo "Chiavi del SECONDO conto demo di Alpaca (Paper Trading, il conto con le cinque strategie). Non si vedono mentre le scrivi."
  read -rsp "API Key ID: " K; echo
  read -rsp "Secret Key: " S; echo
  [[ "$K" =~ ^PK[A-Z0-9]{14,30}$ ]] || no "la prima chiave non ha la forma di una chiave del conto demo (comincia con PK). Niente salvato: rilancia."
  [ "${#S}" -ge 20 ] || no "la seconda chiave è troppo corta. Niente salvato: rilancia."
  ( umask 077; printf 'APCA_API_KEY_ID=%s\nAPCA_API_SECRET_KEY=%s\nAPCA_BASE_URL=https://paper-api.alpaca.markets\n' "$K" "$S" > "$CONF/alpaca2.env" )
  unset K S
fi
chmod 600 "$CONF/alpaca2.env"

# 3. l'utente del servizio e lo stato: quote e contanti delle cinque parti e giornale, copiati dal repository una volta sola (nessun segreto dentro)
id "$UTENTE" >/dev/null 2>&1 || useradd --system --no-create-home --home-dir "$STATO" --shell /usr/sbin/nologin "$UTENTE"
install -d -m 755 -o "$UTENTE" -g "$UTENTE" "$STATO"
if [ ! -s "$STATO/stato.json" ]; then
  install -m 644 -o "$UTENTE" -g "$UTENTE" "$REPO/stock/demo2/giornale.csv" "$STATO/giornale.csv"
  install -m 644 -o "$UTENTE" -g "$UTENTE" "$REPO/stock/demo2/stato.json" "$STATO/stato.json"
  echo "Stato copiato dal repository, ultimo giro $(ultimo "$STATO/stato.json")."
fi

# 4. si passa alla versione nuova, tutta insieme; si tengono le ultime tre
ln -sfn "$V" "$BASE/attuale.nuovo"
mv -T "$BASE/attuale.nuovo" "$BASE/attuale"
FUORI=1
for u in trading-stock-demo2.service trading-stock-demo2-prova.service trading-stock-demo2-allarme.service trading-stock-demo2.timer; do
  install -m 644 "$QUI/$u" "/etc/systemd/system/$u"
done
systemctl daemon-reload
find "$BASE" -maxdepth 1 -type d -name 'v-*' | sort | head -n -3 | while IFS= read -r x; do rm -rf "$x"; done

echo
echo "Installata la versione $SALVATAGGIO. Il timer non l'ho toccato."
echo "1. Prova (nessun ordine):  sudo systemctl start trading-stock-demo2-prova.service; journalctl -u trading-stock-demo2-prova -n 25 --no-pager"
echo "   deve finire con «PROVA, TUTTO A POSTO». Se dice «PROVA, PROBLEMI», copia la riga alla sessione e non accendere."
echo "2. Accensione:             sudo systemctl enable --now trading-stock-demo2.timer"
echo "Ferma gli ordini:          sudo touch $STATO/FERMO        (si riparte con: sudo rm $STATO/FERMO)"
echo "Spegnimento:               sudo systemctl disable --now trading-stock-demo2.timer"
