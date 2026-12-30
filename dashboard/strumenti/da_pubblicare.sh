#!/usr/bin/env bash
# Vercel chiede prima di costruire il sito (dashboard/vercel.json, ignoreCommand): uscita 1 = costruisci, 0 = salta.
# Si confronta con l'ULTIMA PUBBLICAZIONE RIUSCITA, non con il commit prima (30 dicembre 2026, backlog P51): quando Vercel rifiuta un commit che tocca la
# dashboard (limite di circa 100 pubblicazioni al giorno), il primo che accetta dopo, anche se tocca solo la ricerca, porta online anche quello rimasto fermo.
# Vercel scarica solo gli ultimi commit: quello vecchio si prende da GitHub (il repository è pubblico). Se non si trova, vale la regola di prima.
prima="${VERCEL_GIT_PREVIOUS_SHA:-}"
if [ -n "$prima" ]; then
  git cat-file -e "$prima^{commit}" 2>/dev/null || git fetch -q --depth=1 "${ORIGINE:-https://github.com/alessiobaljak/agentic_trading_system.git}" "$prima" 2>/dev/null
  if git cat-file -e "$prima^{commit}" 2>/dev/null; then
    git diff --quiet "$prima" HEAD -- . && exit 0
    exit 1
  fi
fi
git diff --quiet HEAD^1 HEAD -- . || exit 1
git rev-parse -q --verify HEAD^2 >/dev/null || exit 0
git diff --quiet HEAD^2 HEAD -- . && exit 0
exit 1
