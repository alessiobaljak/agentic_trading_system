# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, prelievo in proporzione `f7926a6`, minimo e versamento in proporzione non committati; sezione 15: il trader AI, versione 9 `5aaf950`). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 4 dic 2026, mattina)
- **Ultima revisione** (4 dic, quarto giro, sezione «Quarto giro» di `reports/2026-12-03-conto-vero-senza-tetto.md`; md5 `conto_vero.py`
  588117eb): minimo 500, versamento in proporzione, prelevato alla decisione, file prima del prelievo. **REQUEST CHANGES** per il
  commit: Alto nuovo **C304** (sotto il minimo dopo un prelievo la fase nuova non parte: posizioni vecchie aperte senza fine, stop sul
  valore del bot, allarme che promette chiusure; prova Z2). Strada 2: APPROVE per il commit **senza il minimo** (resto identico).
  Chiusi C298 (due prelievi), C299, C285 per la prima accensione. Medi nuovi C305 (quota del versamento sul saldo: stop subito con
  utili non realizzati, Z1), C306 (file sotto il minimo, Z3), C307 (redditi in errore → prelevato 0 → stop subito, Z5: la strada
  «prelevato = 0» l'avevo proposta io nel terzo giro, era sbagliata); Basso C308.
- **Macchina**: gira `afa7c94` (riavvio del 4 dic 01:16 UTC; contiene `f7926a6`, `conto_vero.py` a159324f); conto vero spento.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md`): APPROVE con condizioni per la 9; gira la 8 (`5b7dde6e`); Bassi aperti 270-275.
- **Conto vero, per l'accensione**: 54 (ii), C304 Alti; 70, 180, 181, C281, C283, C289, C305-C307 Medi; C290-C292, C295-C297, C301, C302,
  C308, 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi; regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il
  minimo vista sul demo; margine di mantenimento delle monete di F5; rifare S1b, S2b, S4, `mutazioni2.py`, W13, Z1, Z2, Z3b, Z5; decisioni
  di Alessio sul minimo (500? chiudere o tenere sotto il minimo) e sulla proporzione; revisione nuova sul commit dell'accensione.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto, T trader AI; da confermare con Alessio per il trader AI). **I prossimi crypto da C309.**
- Voci aperte: 7 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  conto vero quarto giro del 4 dic).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero` con `non_realizzato`, `_conto`, `_Fb`,
  `_riga` di `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`. L'aiuto `_conto`
  toglie il minimo di 500: per provarlo rimetterlo con `monkeypatch.setattr(cv.ContoVeroG1, "CAPITALE_MINIMO", cv.CAPITALE_MINIMO)`.
- Cartella di lavoro `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/`: `rev3dic_d/`
  (prove W, `mutazioni_d.py`), `rev4dic/` (`copia/tests/test_prove_4dic.py` (10 prove Z), `mutazioni_e.py`, `controprova.py`). Copia
  fatta con `cp -a`: cancellare i `__pycache__` (portano i percorsi del repository). Mai un `test_*.py` in `reviews/`; niente `git init`
  lì; `env -i` negato; `find` sulla radice negato; `sleep` lungo bloccato (usare i comandi in sottofondo).
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1520`, conto vero
  `tests/test_conto_vero.py:170-200`. Suite al 4 dic: 3148 passed in 178 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub**: ciò che legge la macchina va guardato con `GITHUB_ACTIONS`. Il gancio
  dei segreti blocca i comandi che nominano il file d'ambiente: cercare con Grep. In `reviews/` si scrive con Write o un breve script Python.
