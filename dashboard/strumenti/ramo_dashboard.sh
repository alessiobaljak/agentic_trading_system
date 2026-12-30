#!/usr/bin/env bash
# Il ramo `dashboard` (lavoro di GitHub dashboard.yml): un salvataggio con dentro solo la cartella dashboard/, solo se è diversa da quella già pubblicata.
# Senza la cartella dei lavori di GitHub, che il permesso del lavoro non può scrivere, e senza spinte forzate.
set -euo pipefail
ramo="${RAMO:-dashboard}"
albero=$(printf '040000 tree %s\tdashboard\n' "$(git rev-parse 'HEAD:dashboard')" | git mktree)
genitore=()
if git fetch -q --depth=1 origin "refs/heads/$ramo" 2>/dev/null; then
  prima=$(git rev-parse FETCH_HEAD)
  if [ "$(git rev-parse "$prima^{tree}")" = "$albero" ]; then echo "dashboard già pubblicata"; exit 0; fi
  genitore=(-p "$prima")
fi
# l'autore è quello dell'ultimo salvataggio della dashboard, come sul ramo di lavoro
export GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
GIT_AUTHOR_NAME=$(git log -1 --format=%an -- dashboard); GIT_AUTHOR_EMAIL=$(git log -1 --format=%ae -- dashboard)
GIT_COMMITTER_NAME=$GIT_AUTHOR_NAME; GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL
nuovo=$(git commit-tree "$albero" ${genitore[@]+"${genitore[@]}"} -m "dashboard: $(git log -1 --format=%s -- dashboard | cut -c1-100) ($(git rev-parse --short HEAD))")
git push -q origin "$nuovo:refs/heads/$ramo"
echo "pubblicata: $nuovo"
