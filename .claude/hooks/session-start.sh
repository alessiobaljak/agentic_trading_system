#!/bin/bash
# SessionStart hook per Claude Code on the web.
# Installa le dipendenze Python del bot e Node della dashboard così che test,
# linter e backtest funzionino nelle sessioni remote.
set -euo pipefail

# Esegui solo nell'ambiente remoto (Claude Code on the web).
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

# promemoria della lingua (24 ott 2026, richiesta del proprietario): finisce nel contesto a ogni avvio e ripresa
# (in cima: con set -e un errore dopo non lo deve far saltare)
echo "[session-start] PROMEMORIA DEL PROPRIETARIO: rispondi SEMPRE e SOLO in italiano, in ogni messaggio, anche dopo un riassunto o una ripresa."

echo "[session-start] LA REGOLA DI PIETRA (il proprietario, 29 dicembre 2026): ogni strategia nuova e' indipendente e non vede ne' gli anni ne' i risultati delle altre; prima 2021-2024 (esame e revisione), solo se passa 2025-2026, solo se passa anche quello il paper. Mai saltare un passo, mai mettere risultati di altre strategie negli incarichi (research/VAULT.md)."

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cd "$PROJECT_DIR"

# Il container remoto viene ricreato dallo SNAPSHOT dell'ambiente (un commit
# vecchio, es. d6108e5): a ogni nuova sessione il working tree riparte da li'.
# Qui ci riallineiamo SUBITO al branch remoto (fonte di verita'), ma SOLO se il
# working tree e' pulito: mai buttare via lavoro non committato.
echo "[session-start] Risincronizzazione col branch remoto..."
BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo '')"
if [ -n "$BRANCH" ] && [ "$BRANCH" != "HEAD" ] && [ -z "$(git status --porcelain 2>/dev/null)" ]; then
  if git fetch origin "$BRANCH" 2>/dev/null; then
    LOCAL="$(git rev-parse HEAD)"
    REMOTE="$(git rev-parse "origin/$BRANCH" 2>/dev/null || echo "$LOCAL")"
    if [ "$LOCAL" != "$REMOTE" ]; then
      git reset --hard "origin/$BRANCH" \
        && echo "[session-start] allineato a origin/$BRANCH ($(git rev-parse --short HEAD))" \
        || echo "[session-start] reset fallito (non bloccante)"
    else
      echo "[session-start] gia' allineato ($(git rev-parse --short HEAD))"
    fi
  else
    echo "[session-start] fetch fallito (non bloccante)"
  fi
else
  echo "[session-start] working tree non pulito o branch detached: salto il resync"
fi

echo "[session-start] Installazione dipendenze Python..."
python -m pip install --quiet --upgrade pip || echo "[session-start] upgrade pip saltato (non bloccante)"
# Prima, da sole, le dipendenze della ricerca (research/): le sessioni di campagna
# non possono installare pacchetti (il guardiano vieta pip in campagna), quindi
# devono arrivare qui anche se un pacchetto del bot non si installa. Il 10 ott
# 2026 la prima sessione della campagna di gruppo si e' fermata senza pytest e scipy.
# Le versioni fissate in requirements.txt (numpy 1.26.4) non si installano su
# Python 3.13, che e' il Python di alcune macchine di sessione (seconda sessione
# di gruppo, 10 ott): se le versioni fissate falliscono si installano le ultime
# compatibili. Gli strumenti della ricerca passano tutti i loro test anche con
# Python 3.13, numpy 2.5.3 e scipy 1.18.1 (prova del coordinamento, 10 ott).
# Si fa per ogni interprete distinto fra `python` e `python3`.
RICERCA="$(grep -i -E '^(numpy|scipy|pyyaml|pytest)==' requirements.txt | tr '\n' ' ')"
VISTI=""
for PY in python python3; do
  command -v "$PY" >/dev/null 2>&1 || continue
  ESEGUIBILE="$("$PY" -c 'import sys; print(sys.executable)' 2>/dev/null || echo "$PY")"
  case " $VISTI " in *" $ESEGUIBILE "*) continue ;; esac
  VISTI="$VISTI $ESEGUIBILE"
  "$PY" -m pip install --quiet $RICERCA 2>/dev/null \
    || "$PY" -m pip install --quiet numpy scipy pyyaml pytest \
    || echo "[session-start] ATTENZIONE: dipendenze della ricerca non installate per $ESEGUIBILE"
  "$PY" -c "import numpy, scipy, yaml, pytest, sys; print('[session-start] ricerca pronta per', sys.executable, sys.version.split()[0], 'numpy', numpy.__version__, 'scipy', scipy.__version__)" \
    || echo "[session-start] ATTENZIONE: manca una dipendenza della ricerca per $ESEGUIBILE (numpy, scipy, pyyaml o pytest)"
  # programma 6 (research/programma6/): il motore dei backtest a indicatori usa numba, la terza prova scikit-learn; non bloccante.
  # Dal 27 novembre con le versioni fisse di requirements-ricerca.txt, le stesse dei test di GitHub.
  "$PY" -m pip install --quiet -r requirements-ricerca.txt 2>/dev/null || echo "[session-start] numba o scikit-learn non installati per $ESEGUIBILE (servono solo al programma 6)"
done
python -m pip install --quiet -r requirements.txt \
  || echo "[session-start] ATTENZIONE: alcune dipendenze del bot non installate (non bloccante per la ricerca)"

echo "[session-start] Installazione dipendenze Node (dashboard)..."
if [ -f dashboard/package.json ]; then
  ( cd dashboard && npm install --no-audit --no-fund ) || echo "[session-start] npm install fallito (non bloccante)"
fi

# Rende importabile il package `bot` senza installazione.
echo 'export PYTHONPATH="."' >> "${CLAUDE_ENV_FILE:-/dev/null}"

# Nota sull'accesso di rete: le API esterne (Binance, Anthropic, LunarCrush,
# Coinglass, Firebase, Telegram, NewsAPI, alternative.me, CoinMetrics) richiedono
# rete in uscita. In Claude Code on the web l'accesso è regolato dalla network
# policy dell'ambiente: assicurarsi che consenta HTTPS verso questi domini.
echo "[session-start] Completato."

