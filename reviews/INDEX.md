# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto e versamenti non committati; sezione 15: il trader AI, versione 9 `5aaf950`).
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 3 dic 2026, sera)
- **Ultima revisione** (3 dic sera, secondo giro, sezione «Secondo giro» di `reports/2026-12-03-conto-vero-senza-tetto.md`): il
  versamento non fa più una fase nuova, alla decisione si aggiunge a capitale, capitale di partenza e massimo, senza chiudere.
  **APPROVE con una condizione** per il commit spento: **C294** (Medio), il test del massimo non cade togliendo lo spostamento (X2, X15):
  va corretto con la prova V11 nello stesso commit. Chiusi C286, C288, C287 per il versamento; **C287 resta Alto per il prelievo** (V16:
  845 → 578,5). Nuovi: **C293** Medio (versato con i redditi non letti → «prelievo» falso, V4b, V9b, V12), C295-C297 Bassi.
- **Macchina**: gira `d4ce6c0` (riavvio del 3 dic 08:39 UTC, `ops/results/0800`; contiene `448f213`); il cambio senza tetto entra solo al riavvio.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md` e riesame): APPROVE con condizioni per la versione 9; gira la 8
  (`5b7dde6e`); la 9, «azzera» e «riparti» con l'ok di Alessio e la procedura del riesame. Aperti 270, 274 in parte, 271-273, 275 Bassi.
- **Conto vero, per l'accensione**: 54 (ii), C287 (prelievo) Alti; 70, 180, 181, C281, C283, C285, C289, C293 Medi; C290-C292, C295-C297, 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi;
  regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il minimo vista sul demo; margine di mantenimento delle monete
  di F5; rifare S1b, S2b, S4 (`giro12nov/test_prove_12nov.py`) e `mutazioni2.py`; revisione nuova sul commit dell'accensione; al commit, vedere C294.
- **Numeri dei problemi**: una serie fino al 202 (187 no); sovrapposizioni 203-275 fra trader AI e crypto (26-28 nov): fra 203 e 275 un
  numero si cita con il suo rapporto. **Dal 276 la lettera dell'area** (C crypto, T trader AI); da confermare con Alessio per il trader
  AI. **I prossimi crypto da C298.**
- Voci aperte: 7 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  conto vero senza tetto, secondo giro del 3 dic sera).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb`, `_riga` di
  `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`.
- Cartella di lavoro `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/` (`giro12nov/`,
  `rev3dic_b/`; `rev3dic_c/` con `copia/tests/test_prove_3dic_c.py` (23 prove) e `mutazioni_c.py`). Mai un `test_*.py` in `reviews/` (la lista bianca lancia
  pytest su tutto); le prove vanno nel rapporto come testo. Niente `git init`/`git commit` lì; `env -i` negato; `find` sulla radice negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1520`, conto vero
  `tests/test_conto_vero.py:170`. Suite al 3 dic sera: 3142 passed in 173 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub** (`snapshot.yml`, ogni 2 ore e al push): ciò che legge la macchina va
  guardato con `GITHUB_ACTIONS` (come `riga_della_macchina`). Il gancio dei segreti blocca i comandi che nominano il file d'ambiente:
  cercare con Grep. Dall'area `trader_ai` non si scrive in `reviews/`; in `reviews/` si scrive con Write o con un breve script Python.
