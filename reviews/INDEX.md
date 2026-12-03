# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, prelievo non committato; sezione 15: il trader AI, versione 9 `5aaf950`).
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 3 dic 2026, notte)
- **Ultima revisione** (3 dic notte, terzo giro, sezione «Terzo giro» di `reports/2026-12-03-conto-vero-senza-tetto.md`): dopo un
  prelievo massimo dello stop e capitale di partenza portati avanti in proporzione; versato dai movimenti letti. **APPROVE** per il
  commit spento (md5 `conto_vero.py` a159324f). Chiusi C287 (per un prelievo solo), C293, C294 (test nel `4ec7d7e`). Nuovi Medi per
  l'accensione: **C298** (due prelievi in una settimana → stop subito, W2b), **C299** (prelievo e numero nuovo nel file → stop subito,
  W3), **C300** (versamento in soldi, prelievo in proporzione: versa-e-riprendi abbassa lo stop, W4; decisione di Alessio); Bassi C301-C303.
- **Macchina**: gira `d4ce6c0` (riavvio del 3 dic 08:39 UTC, `ops/results/0800`; contiene `448f213`); il cambio senza tetto entra solo al riavvio.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md` e riesame): APPROVE con condizioni per la versione 9; gira la 8
  (`5b7dde6e`); la 9, «azzera» e «riparti» con l'ok di Alessio e la procedura del riesame. Aperti 270, 274 in parte, 271-273, 275 Bassi.
- **Conto vero, per l'accensione**: 54 (ii) Alto; 70, 180, 181, C281, C283, C285, C289, C298-C300 Medi; C290-C292, C295-C297, C301-C303, 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi;
  regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il minimo vista sul demo; margine di mantenimento delle monete
  di F5; rifare S1b, S2b, S4 (`giro12nov/test_prove_12nov.py`), `mutazioni2.py`, W2b, W3, W4, W13; revisione nuova sul commit dell'accensione.
- **Numeri dei problemi**: una serie fino al 202 (187 no); sovrapposizioni 203-275 fra trader AI e crypto (26-28 nov): fra 203 e 275 un
  numero si cita con il suo rapporto. **Dal 276 la lettera dell'area** (C crypto, T trader AI); da confermare con Alessio per il trader
  AI. **I prossimi crypto da C304.**
- Voci aperte: 7 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  conto vero senza tetto, terzo giro del 3 dic notte).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb`, `_riga` di
  `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`.
- Cartella di lavoro `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/` (`giro12nov/`,
  `rev3dic_c/`; `rev3dic_d/` con `copia/tests/test_prove_3dic_c.py` (23), `test_prove_3dic_d.py` (17) e `mutazioni_d.py`). Mai un `test_*.py` in `reviews/` (la lista bianca lancia
  pytest su tutto); le prove vanno nel rapporto come testo. Niente `git init`/`git commit` lì; `env -i` negato; `find` sulla radice negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1520`, conto vero
  `tests/test_conto_vero.py:170`. Suite al 3 dic notte: 3145 passed in 183 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub** (`snapshot.yml`, ogni 2 ore e al push): ciò che legge la macchina va
  guardato con `GITHUB_ACTIONS` (come `riga_della_macchina`). Il gancio dei segreti blocca i comandi che nominano il file d'ambiente:
  cercare con Grep. Dall'area `trader_ai` non si scrive in `reviews/`; in `reviews/` si scrive con Write o con un breve script Python.
