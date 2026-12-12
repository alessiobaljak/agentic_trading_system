# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, prelievo in proporzione `f7926a6`, versamento in proporzione `d9304d68`, minimo `07b6bff3`, ripartenza da sola non committata; sezione 15: il trader AI, versione 9 `5aaf950`). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 12 dic 2026)
- **Ultima revisione** (12 dic, secondo giro, `reports/2026-12-12-conto-vero-ripartenza-2.md`): patch `in_attesa/2026-12-12-ripartenza-da-sola.patch`
  (md5 bec36b59; `conto_vero.py` 55046cf2, `demo_binance.py` 90723b3a, `test_conto_vero_f5.py` 4366fa8a, dashboard) sopra `fa44bf7`.
  **APPROVE per il commit**: C350, C351 chiusi; Bassi nuovi C357 (consumo prima del salvataggio, R7), C358 (testi), C359 (test). Primo giro
  (`-e-mancanti.md`): Medi C352-C354, Bassi C355, C356 e la lista completa per l'accensione. Sonde `sonde_rip2.py` R1-R12, `mutazioni2.py`.
- Prima (11 dic, canali per area, terzo giro): APPROVE, committata come `928f938`; resta C346 e la decisione 1 (permessi delle chiavi).
- **Macchina**: gira `4ecc0e06` (riavvio del 7 dic 05:03 UTC); C320 (`7670b75`) e C324-C327 (`9415ab7`) non caricati; conto vero spento.
- **Trader AI**: area tolta l'11 dic (`CLAUDE.md`); le righe sue nel registro restano come storia.
- **Conto vero, per l'accensione** (tabella del rapporto del 12 dic): Alto 54 (ii) (C350, C351 chiusi nel secondo giro); Medi C352-C354, 70, 180, 181, C281, C283,
  C289, C311, C312 (in parte); Bassi C355-C359, 78, 182, 217 (solo demo), 221, 271-273, 275, C282, C284 (b), C290 (in parte), C291,
  C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte); verifiche: «solo riduzione» sotto
  i 5 USDT sul demo, quota dei limiti eseguiti al 300%; revisione finale con S1b, S2b, S4, `mutazioni2.py`, W13, Z6, Z13 e S1-S10 del 12 dic.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C360.**
- Voci aperte: 10 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia;
  C320 del 7 dic e C324-C327 dell'8 dic fino al riavvio; canali per area dell'11 dic per C346; ripartenza da sola del 12 dic).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero` con `non_realizzato`, `_conto`, `_Fb`,
  `_riga` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `M0-M3` di `tests/test_conto_vero_f5.py`). In testa
  `import tests.conftest`; lancio `PYTHONPATH=<radice> python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`. L'aiuto `_conto`
  toglie il minimo di 500: rimetterlo con `monkeypatch.setattr(_ContoVeroF5, "CAPITALE_MINIMO", cv.CAPITALE_MINIMO)`.
- Cartelle di lavoro del 12 dic: `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/rip/`
  (`sonde_rip.py` S1-S10, `mutazioni.py` M1-M8 su `copia/`, una copia con `git worktree add --detach`: toglierla con `git worktree remove --force`).
  Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Il 12 dic: 4 file del conto vero e del demo 260 passed in 12,66 s; limiti e avvio 36 passed.
- La storia di git è corta (repository «shallow»): `git log` di un file vecchio mostra un commit che lo «aggiunge»; confrontare le impronte.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub**: ciò che legge la macchina va guardato con `GITHUB_ACTIONS`. Il gancio
  dei segreti blocca i comandi che nominano il file d'ambiente: cercare con Grep; in `reviews/` si scrive con Write o uno script Python scritto con Write (niente Edit).
