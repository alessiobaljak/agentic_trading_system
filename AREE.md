# Le aree del repository: chi scrive dove

Il proprietario, 11 novembre 2026: «una cartella con crypto dove ci scrivi solo tu, una cartella con stock dove ci scrive l'altra
sessione e altre cartelle che magari creo dopo tipo Forex». Ogni area ha la sua sessione; una sessione scrive solo nella sua area e
nei file in comune, e legge tutto. Il blocco è nel codice (`.claude/hooks/aree.py`, test `tests/test_hook_aree.py`), la mappa che
legge è `AREE.json`.

| Area | Chi scrive | Dove |
|---|---|---|
| **crypto** | la sessione delle crypto | tutto quello che non è di un'altra area né in comune: `bot/`, `research/`, `ops/`, `scripts/`, `docs/`, `tests/`, `backtesting/`, `firebase/`, `allocazione/`, `gate2/`, `reviews/`, `audits/` e il resto |
| **stock** (azioni) | la sessione «trading stock» | `stock/` e la sua scheda in dashboard, `dashboard/app/components/stock/` |
| **forex** (valute, dal 1° gennaio 2027) | la sessione «trading forex» | `forex/`, `dashboard/app/components/forex/`, `ops/aree/forex/`; testo d'avvio `docs/avvio_sessioni/forex.md` |
| **regole comuni** (dall'11 dicembre 2026) | solo la sessione custode (oggi «crypto»), su richiesta del proprietario | `REGOLE_COMUNI.md`, `AREE.md`, `CLAUDE.md`, `.claude/` |
| **in comune** | tutte, con attenzione | `dashboard/` (ogni area tocca la sua scheda e una riga in `dashboard/app/components/aree.ts`), `.github/` (ogni area i suoi lavori), `ops/installazioni/` (gli ordini per l'installatore: li scrive la sessione principale dell'area), `domande/` (ogni area il suo file: le domande per il proprietario in dashboard, dal 30 dicembre 2026), `AREE.json` (per registrarsi), `README.md`, `.gitignore` |

## Come funziona il blocco
* Ogni sessione è registrata in `AREE.json` (sezione `sessioni`) con il suo identificativo remoto e la sua area. Una sessione non
  registrata scrive solo nei file in comune finché non si registra: `python3 .claude/hooks/aree.py registra <area>`, poi commit di
  `AREE.json`.
* Blocca le scritture con Edit e Write e i comandi che scrivono in un'altra area (redirezioni, `rm`, `mv`, `cp`, `sed -i`,
  `git add`...). È una protezione contro gli errori, non contro chi la vuole aggirare: uno script che scrive da solo non lo vede.
* Leggere è sempre permesso: una sessione può guardare il lavoro delle altre per imparare (`stock/LEZIONI_DALLE_CRYPTO.md`).
* Scartare le proprie modifiche locali è sempre permesso, anche su un file di un'altra area: `git restore <file>` senza `--source`
  riporta il file alla versione salvata e non scrive niente di nuovo (13 dicembre 2026, dopo i tre file di `audits/` cambiati per sbaglio
  da un agente chiamato dalla sessione delle azioni). Con `--source` resta bloccato.
* Gli agenti (`.claude/agents/`) chiamati da una sessione lavorano per l'area di quella sessione: rapporti e memoria vanno nella sua
  cartella (per le azioni `stock/revisioni/`), mai nelle cartelle di memoria delle crypto (`audits/`, `reviews/`, `gate2/`,
  `allocazione/`, `research/`).

## Un'area nuova (così è nato il forex, 1° gennaio 2027)
1. Il custode prepara: la riga in `AREE.json` e qui sopra, chi cerca e chi calcola specifici (`.claude/agents/strategy-scout-<area>.md`, `strategy-researcher-<area>.md`, parte comune identica), la colonna in `REGOLE_COMUNI.md` 5b, il testo d'avvio in `docs/avvio_sessioni/`, che il proprietario legge prima.
2. Si apre la sessione nuova, che si registra con `python3 .claude/hooks/aree.py registra <area>` e costruisce la sua cartella.
3. In dashboard la stessa struttura delle altre aree, con una riga in `dashboard/app/components/aree.ts`. I salvataggi dell'area cominciano con il suo nome («Forex: …»): la pagina «Agenti» li divide così.

## Il trasloco delle crypto in `crypto/` (rimandato)
Spostare oggi il lavoro delle crypto in una cartella `crypto/` fermerebbe il bot sulla macchina (servizi, timer e percorsi da
aggiornare sulla VPS a mano) e tocca centinaia di file, le routine e il controllo della versione del conto vero. Il proprietario ha
scelto di farlo, se servirà, in un momento deciso insieme (11 novembre 2026).
