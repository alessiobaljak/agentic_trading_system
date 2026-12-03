# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, di nuovo F5 dal 3 dic (non committato); sezione 15: il trader AI, versione 9 `5aaf950`).
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 3 dic 2026)
- **Ultima revisione** (3 dic, `reports/2026-12-03-conto-vero-F5-1000.md`): conto vero di nuovo su **F5** (194 ore, il lunedì), tetto
  **1.000** (valore 2.000), giro subito dopo il paper di F5. **APPROVE con una condizione** per il commit spento (impronte `conto_vero.py`
  92d0ba3e, `main.py` 6448c1a2; C280: «300 USDT» in `SchedaStrategia.tsx:66-67` nello stesso commit, senza: REQUEST CHANGES); REQUEST
  CHANGES per l'accensione. Nuovi Medi C281 (lettere del piano), C283 (prelievo: stop sul valore del bot fino al lunedì), C285 (nessun
  capitale minimo: a 250 USDT F5 bocciata); Bassi C282, C284; riaperti 180, 181 Medi, 182 Basso. Chiusi 268, 270, 274, C279 (`76c87a2`).
- **Macchina**: gira `16c5712` (riavvio del 27 nov, risposta 0782); `34989ea`, `b9959ac` (28 nov) e questo cambio entrano al riavvio.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md` e riesame): APPROVE con condizioni per la versione 9; gira la 8
  (`5b7dde6e`); la 9, «azzera» e «riparti» con l'ok di Alessio e la procedura del riesame. Aperti 270, 274 in parte, 271-273, 275 Bassi.
- **Conto vero, per l'accensione**: 54 (ii) Alto; 70, 180, 181, C281, C283, C285 Medi; 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi;
  regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il minimo vista sul demo; margine di mantenimento delle monete
  di F5; rifare S1b, S2b, S4 (`giro12nov/test_prove_12nov.py`) e `mutazioni2.py`; revisione nuova sul commit dell'accensione.
- **Numeri dei problemi**: una serie fino al 202 (187 no); sovrapposizioni 203-275 fra trader AI e crypto (26-28 nov): fra 203 e 275 un
  numero si cita con il suo rapporto. **Dal 276 la lettera dell'area** (C crypto, T trader AI); da confermare con Alessio per il trader
  AI. **I prossimi crypto da C286.**
- Voci aperte: 7 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  conto vero su F5 e 1.000 del 3 dic).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb`, `_riga` di
  `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`.
- Cartella di lavoro `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/` (`giro12nov/`,
  `rev28nov/`, `rev28nov_ter/`, `rev29nov/`, `rev3dic/` con `copia/tests/test_prove_3dic.py` e `mutazioni.py`). Mai un `test_*.py` in `reviews/` (la lista bianca lancia
  pytest su tutto); le prove vanno nel rapporto come testo. Niente `git init`/`git commit` lì; `env -i` negato; `find` sulla radice negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1520`, conto vero
  `tests/test_conto_vero.py:170`. Suite al 3 dic: 3139 passed in 203 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub** (`snapshot.yml`, ogni 2 ore e al push): ciò che legge la macchina va
  guardato con `GITHUB_ACTIONS` (come `riga_della_macchina`). Il gancio dei segreti blocca i comandi che nominano il file d'ambiente:
  cercare con Grep. Dall'area `trader_ai` non si scrive in `reviews/`; in `reviews/` si scrive con Write o con un breve script Python.
