# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, prelievo in proporzione `f7926a6`, versamento in proporzione `d9304d68`, minimo non committato; sezione 15: il trader AI, versione 9 `5aaf950`). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 7 dic 2026)
- **Ultima revisione** (7 dic, `reports/2026-12-07-c320.md`): correzione di C320 (apertura rifiutata con -2019 → a mercato dopo l'ora,
  `demo_binance.py:1869-1875`, `:2080`). **APPROVE**; md5 `demo_binance.py` f355c921, `test_demo_binance.py` 50bcb0f9 (sopra `495accaf`);
  C320 chiuso per il caso principale; Medio nuovo C324 (ordine dei resti), Bassi C325-C327; suite 3158 passed in 201 s.
  Prima (7 dic, `-trecento.md`): 300% committato come `189fdf9b` (codice uguale). Filtri del 6 dic = `a7a184c7`.
- **Macchina**: gira `afa7c94` (riavvio del 4 dic 01:16 UTC; contiene `f7926a6`, `conto_vero.py` a159324f); conto vero spento.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md`): APPROVE con condizioni per la 9; gira la 8 (`5b7dde6e`); Bassi aperti 270-275.
- **Conto vero, per l'accensione**: 54 (ii) Alto; 70, 180, 181, C281, C283, C289, C311, C312, C324 Medi; C290-C292, C295-C297, C301, C302,
  C308, C313 (in parte), C315-C317, C321-C323, C325-C327, 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi; regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il
  minimo vista sul demo; margine di F5; la finestra di `/fapi/v1/income` oltre 7 giorni; rifare S1b, S2b, S4, `mutazioni2.py`, W13, Z6, Z13;
  decisioni di Alessio (minimo 500, sotto il minimo con perdite o «riparti», proporzione); revisione nuova sul commit dell'accensione.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto, T trader AI; da confermare con Alessio per il trader AI). **I prossimi crypto da C328.**
- Voci aperte: 9 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  filtri riletti del 6 dic e 300% del 7 dic, fino al riavvio; C320 del 7 dic, fino al commit e al riavvio).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero` con `non_realizzato`, `_conto`, `_Fb`,
  `_riga` di `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`. L'aiuto `_conto`
  toglie il minimo di 500: per provarlo rimetterlo con `monkeypatch.setattr(cv.ContoVeroG1, "CAPITALE_MINIMO", cv.CAPITALE_MINIMO)`.
- Cartella di lavoro `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/`: `rev3dic_d/`
  (prove W, `mutazioni_d.py`), `rev4dic/` (prove Z1-Z5), `rev5dic/` (`copia/tests/test_prove_5dic.py`, Z6-Z15; `mutazioni_f.py`, `controprova_f.py`), `rev6dic/` (`test_prove_6dic.py` Z7d-Z7g, `mutazioni_g.py`), `rev7dic/` (`mutazioni_h.py`), `rev8dic_filtri/` (`confronta.py`, `mutazioni.py`), `rev7dic_300/` (`copia/` con `research/` e `scripts/`, `mutazioni.py`), `rev7dic_c320/` (`prove_c320.py` R1-R7; `copia/` con `backtesting/`, `mutazioni.py`). Copia
  fatta con `cp -a`: cancellare i `__pycache__` con `find <copia> -name __pycache__ -prune -exec rm -rf {} +` (`rm` su `$(...)` è negato). Mai un `test_*.py` in `reviews/`; niente `git init`
  lì; `env -i` negato; `find` sulla radice negato; `sleep` lungo bloccato (usare i comandi in sottofondo).
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Suite al 7 dic (C320): 3158 passed in 201 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub**: ciò che legge la macchina va guardato con `GITHUB_ACTIONS`. Il gancio
  dei segreti blocca i comandi che nominano il file d'ambiente: cercare con Grep. In `reviews/` si scrive con Write o un breve script Python.
