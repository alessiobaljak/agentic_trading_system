#!/usr/bin/env bash
# Un giro del secondo conto demo, pensato per una routine nel cloud che parte ogni giorno di borsa verso le 15:40 di New York in una copia
# NUOVA del repository: prende l'ultimo stato dal branch, lancia il giro, salva nel branch SOLO i file dello stato di stock/demo2/.
# Mai push forzati. Il programma (esegui.py) decide da solo se ordinare: fuori dalla finestra di 5-30 minuti dalla chiusura non ordina.
set -uo pipefail

RAMO="claude/brave-albattani-1b12fv"
FILE_STATO=(stock/demo2/stato.json stock/demo2/giornale.csv stock/demo2/STATO_DEMO2.md)
TRAILER="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01RPSK4moBBmrFiANN18oZ7F"

cd "$(git rev-parse --show-toplevel)" || exit 1
# autore dei commit, solo se la copia nuova non ne ha uno (mai l'indirizzo del proprietario)
git config user.name >/dev/null || git config user.name "Claude"
git config user.email >/dev/null || git config user.email "noreply@anthropic.com"

# 1. l'ultimo stato dal branch (se fetch o merge non riescono, nessun giro: lo stato sarebbe vecchio)
git fetch origin "$RAMO" || { echo "giro.sh: fetch del branch non riuscito, nessun giro"; exit 1; }
if [ "$(git rev-parse --abbrev-ref HEAD)" != "$RAMO" ]; then
    git checkout "$RAMO" 2>/dev/null || git checkout -b "$RAMO" "origin/$RAMO" || { echo "giro.sh: checkout non riuscito"; exit 1; }
fi
git merge --no-edit "origin/$RAMO" || { git merge --abort 2>/dev/null; echo "giro.sh: merge non riuscito, nessun giro"; exit 1; }

# 2. il giro (un errore non ferma il salvataggio: un ordine «in volo» va salvato comunque)
python3 -m stock.demo2.esegui
ESITO=$?

# 3. commit dei SOLI file dello stato, con il trailer fisso
PRESENTI=()
for f in "${FILE_STATO[@]}"; do [ -f "$f" ] && PRESENTI+=("$f"); done
if [ ${#PRESENTI[@]} -eq 0 ]; then
    echo "giro.sh: nessun file di stato da salvare (esito del giro: $ESITO)"
    exit "$ESITO"
fi
git add -- "${PRESENTI[@]}"
if git diff --cached --quiet -- "${PRESENTI[@]}"; then
    echo "giro.sh: stato invariato (esito del giro: $ESITO)"
    exit "$ESITO"
fi
MESSAGGIO="azioni, secondo demo: giro del $(TZ=America/New_York date +%F) (esito $ESITO)

$TRAILER"
git commit -m "$MESSAGGIO" -- "${PRESENTI[@]}" || { echo "giro.sh: commit non riuscito"; exit 1; }

# 4. push, fino a 4 tentativi; fra un tentativo e l'altro fetch e merge, mai forzato
for i in 1 2 3 4; do
    if git push origin "HEAD:$RAMO"; then
        echo "giro.sh: stato salvato nel branch (esito del giro: $ESITO)"
        exit "$ESITO"
    fi
    sleep $((2 ** i))
    git fetch origin "$RAMO" && git merge --no-edit "origin/$RAMO" || { git merge --abort 2>/dev/null; echo "giro.sh: merge non riuscito"; exit 1; }
done
echo "giro.sh: push non riuscito dopo 4 tentativi: lo stato del giro NON e' salvato nel branch"
exit 1
