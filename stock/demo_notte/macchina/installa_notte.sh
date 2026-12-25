#!/usr/bin/env bash
# Installa (o aggiorna) la notte fra azioni (176) sul SECONDO conto demo delle azioni. La lancia il proprietario, dalla cartella del repository:
#
#   sudo bash stock/demo_notte/macchina/installa_notte.sh
#
# Tocca solo /opt/trading-stock-notte, lo stato in /var/lib/trading-stock-notte e i file trading-stock-notte*.service/.timer. Usa l'utente e le chiavi del
# secondo demo, già sulla macchina: non chiede niente. Non tocca le crypto, il primo demo né le altre strategie del secondo demo.
# NON accende i timer: li accende il proprietario con il comando stampato alla fine.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "serve sudo"; exit 1; }
QUI="$(cd "$(dirname "$0")" && pwd -P)"
REPO="$(cd "$QUI/../../.." && pwd -P)"
BASE=/opt/trading-stock-notte
CONF=/etc/trading-stock
STATO=/var/lib/trading-stock-notte
UTENTE=azioni-demo2
FUORI=0
no() { echo "NO: $*"; exit 1; }

# 0. prima di toccare qualcosa
[ -s "$CONF/alpaca2.env" ] && [ -s "$CONF/servizio.conf" ] && id "$UTENTE" >/dev/null 2>&1 || no "manca il secondo demo: prima stock/demo2/macchina/installa_demo2.sh"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' || no "serve Python 3.12 o più nuovo"
[ "$(df -Pm /opt | awk 'NR==2 {print $4}')" -ge 3000 ] || no "servono almeno 3 GB liberi sul disco"
if [ ! -s "$STATO/stato.json" ] && [ -s "$STATO/notti.csv" ]; then no "ci sono le notti ma manca lo stato: non copio e non sovrascrivo niente. Dillo alla sessione delle azioni."; fi
for u in prepara entra esci; do
  case "$(systemctl show -p ActiveState --value "trading-stock-notte@$u.service" 2>/dev/null || true)" in active|activating) no "il compito «$u» sta girando adesso: riprova fra qualche minuto";; esac
done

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
# questo passo gira da root e crea anche una cartella che una delle prove vuole trovare: dopo, il codice è di sola lettura
( cd "$V/codice" && "$V/venv/bin/python" -B -W ignore -m stock.demo_notte.macchina.controllo ) || no "il codice nuovo non funziona su questa macchina: resta quello di prima"

# 2. lo stato: una parte da 10.000 $ finti, una volta sola; l'impronta del conto (nessun segreto) viene dal secondo demo
install -d -m 755 -o "$UTENTE" -g "$UTENTE" "$STATO"
if [ ! -s "$STATO/stato.json" ]; then
  ( cd "$V/codice" && "$V/venv/bin/python" -B -W ignore -m stock.demo_notte.macchina.controllo --stato /var/lib/trading-stock-demo2/stato.json "$STATO" ) || no "stato non creato"
  install -m 644 "$REPO/stock/paper/universo_1500.csv" "$STATO/universo_1500.csv"
  chown -R "$UTENTE:$UTENTE" "$STATO"
fi

# 3. si passa alla versione nuova, tutta insieme; si tengono le ultime due
ln -sfn "$V" "$BASE/attuale.nuovo"
mv -T "$BASE/attuale.nuovo" "$BASE/attuale"
FUORI=1
for u in trading-stock-notte@.service trading-stock-notte-prova.service trading-stock-notte-allarme@.service trading-stock-notte-prepara.timer trading-stock-notte-entra.timer trading-stock-notte-esci.timer; do
  install -m 644 "$QUI/$u" "/etc/systemd/system/$u"
done
systemctl daemon-reload
find "$BASE" -maxdepth 1 -type d -name 'v-*' | sort | head -n -2 | while IFS= read -r x; do rm -rf "$x"; done

echo
echo "Installata la versione $SALVATAGGIO. I timer non li ho toccati."
echo "1. Prova, circa 10 minuti, nessun ordine:"
echo "   sudo systemctl start trading-stock-notte-prova.service; journalctl -u trading-stock-notte-prova -n 12 --no-pager"
echo "   deve finire con «PROVA, TUTTO A POSTO». Se dice «PROVA, PROBLEMI», copia la riga alla sessione e non accendere."
echo "2. Accensione:   sudo systemctl enable --now trading-stock-notte-prepara.timer trading-stock-notte-entra.timer trading-stock-notte-esci.timer"
echo "Ferma le entrate (le uscite vanno avanti):  sudo touch $STATO/FERMO     (si riparte con: sudo rm $STATO/FERMO)"
