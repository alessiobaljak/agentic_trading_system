#!/usr/bin/env bash
# Una volta sola, lo lancia il proprietario sulla macchina: aggiunge alla lista dei comandi permessi (ops/allowlist, che vive solo qui) l'installazione delle azioni e le letture del loro servizio.
#   cd /root/agentic_trading_system && git pull && sudo bash scripts/abilita_installazioni.sh
# Rilanciarlo non cambia niente. Per tornare indietro: cancellare le righe che cominciano con «installa-azioni» e «azioni-» da ops/allowlist.
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "serve sudo"; exit 1; }
cd "$(dirname "$0")/.."
LISTA=ops/allowlist
[ -f "$LISTA" ] && [ ! -L "$LISTA" ] || { echo "manca $LISTA: prima va installato il canale delle richieste (ops/README.md)"; exit 1; }
[ -e "$LISTA.prima" ] || cp -p "$LISTA" "$LISTA.prima"
[ -z "$(tail -c 1 "$LISTA")" ] || echo >> "$LISTA"
AGGIUNTE=0
while IFS= read -r riga; do
  case "$riga" in installa-azioni:*|azioni-*:*) ;; *) continue;; esac
  if ! grep -q "^[[:space:]#]*${riga%%:*}[[:space:]]*:" "$LISTA"; then echo "$riga" >> "$LISTA"; echo "aggiunta: $riga"; AGGIUNTE=$((AGGIUNTE + 1)); fi
done < ops/allowlist.example
echo "FATTO: $AGGIUNTE voci nuove. Da adesso le installazioni delle azioni le fa la sessione, dopo il sì del guardiano degli ordini."
