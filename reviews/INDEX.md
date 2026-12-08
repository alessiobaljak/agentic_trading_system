# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, prelievo in proporzione `f7926a6`, versamento in proporzione `d9304d68`, minimo non committato; sezione 15: il trader AI, versione 9 `5aaf950`). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato all'8 dic 2026)
- **Ultima revisione** (8 dic, `reports/2026-12-08-c324-c327.md`): C324 (riprove per ultime nei resti, `demo_binance.py:2057`), C325
  (`and s in leve`, `:1874`), C326 (registro e allarme, `:1894-1915`), test C327. **APPROVE**; md5 `demo_binance.py` 623c421f,
  `test_demo_binance.py` fb1236ab (sopra `77f1e15`); C324, C325 chiusi; C326, C327 in parte; Bassi nuovi C328, C329; suite 3161 passed in 180 s.
  Prima (7 dic, `-c320.md`): C320 committato come `7670b75` (impronte uguali). 300% = `189fdf9b`, filtri = `a7a184c7`.
- **Macchina**: gira `4ecc0e06` (riavvio del 7 dic 05:03 UTC, 300% e filtri; `docs/SESSION_STATE.md:119-121`); C320 non caricato; conto vero spento.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md`): APPROVE con condizioni per la 9; gira la 8 (`5b7dde6e`); Bassi aperti 270-275.
- **Conto vero, per l'accensione**: 54 (ii) Alto; 70, 180, 181, C281, C283, C289, C311, C312 Medi; C290-C292, C295-C297, C301, C302,
  C308, C313 (in parte), C315-C317, C321-C323, C326, C327 (in parte), C328, C329, 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi; regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il
  minimo vista sul demo; margine di F5; la finestra di `/fapi/v1/income` oltre 7 giorni; rifare S1b, S2b, S4, `mutazioni2.py`, W13, Z6, Z13;
  decisioni di Alessio (minimo 500, sotto il minimo con perdite o «riparti», proporzione); revisione nuova sul commit dell'accensione.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto, T trader AI; da confermare con Alessio per il trader AI). **I prossimi crypto da C330.**
- Voci aperte: 8 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  C320 del 7 dic, fino al riavvio; C324-C327 dell'8 dic, fino al commit e al riavvio). Filtri e 300%: in funzione dal 7 dic 05:03 UTC (`4ecc0e06`).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero` con `non_realizzato`, `_conto`, `_Fb`,
  `_riga` di `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`. L'aiuto `_conto`
  toglie il minimo di 500: per provarlo rimetterlo con `monkeypatch.setattr(cv.ContoVeroG1, "CAPITALE_MINIMO", cv.CAPITALE_MINIMO)`.
- Cartella di lavoro (le vecchie dello scratchpad sono sparite l'8 dic): `/tmp/claude-0/s/070003159586/scratchpad/rev8dic_c324/` (`copia/` con
  `bot`, `tests`, `backtesting`, `scripts`, `research/src`, `research/programma6`; `copia/tests/test_prove_8dic.py` P1-P6; `mutazioni.py`). Copia
  con `cp -a`, poi `find <copia> -name __pycache__ -prune -exec rm -rf {} +`; nella copia 4 test di `test_conto_vero.py` cadono sempre (git, firebase,
  dashboard). Il Firebase finto in memoria non annida i figli: leggere il percorso esatto. Mai un `test_*.py` in `reviews/`; niente `git init`; `env -i` e `find` sulla radice negati.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Suite all'8 dic (C324-C327): 3161 passed in 180 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub**: ciò che legge la macchina va guardato con `GITHUB_ACTIONS`. Il gancio
  dei segreti blocca i comandi che nominano il file d'ambiente: cercare con Grep. In `reviews/` si scrive con Write o un breve script Python.
