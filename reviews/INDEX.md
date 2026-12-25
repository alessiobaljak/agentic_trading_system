# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, minimo `07b6bff3`, ripartenza da sola `55526a4`, Medi del 25 dic non committati; sezione 15: il trader AI, storia). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 25 dic 2026)
- **Ultima revisione** (25 dic, i Medi per l'accensione; non committata sopra `e28370a`): APPROVE, C371-C373, C312, C353 chiusi; nuovi Medi C449, C450, Bassi C451-C454.
  Rapporto `reports/2026-12-25-conto-vero-medi.md`, sonde `medi25/sonde/` (`fuzz.py` copie guaste, `casi*.py`, `parita.py`, `mutazioni.py`).
- 24 dic: controlli del conto vero `f42fad6` (C443-C446 chiusi, Bassi C447, C448), `reports/2026-12-24-controlli-conto-vero.md`, sonde `controlli_vero/sonde/`; non ancora caricata dal bot.
- 23 dic: F5 con la tendenza pronta e spenta sul conto vero `f55a6fd`, secondo giro `373f5f5`, APPROVE (C440, C441 chiusi; resta C442); `reports/2026-12-23-tendenza-conto-vero.md`. Prima: «Prova i pulsanti» `65cf906`, `570fe87` (C435-C439); `736d670`.
- Prima: lo «stato» committato come `337b092` (impronte approvate); il secondo demo gira (avvio su Firebase 12:32 UTC, 0863:74-77), conto vuoto
  e diverso dal primo demo; C416 chiuso (resto Basso: chiavi mancanti senza allarme); aperti C415, C417-C422. Sonde `secondo_demo/` S1-S8, T1-T7; `stato_d2/` S1-S5.
- F5T committato come `7502f3f` (impronte approvate; test con C410 chiuso). G1T/G1TM `4c21f84`; miscela `15e8b18`; Bybit `dce72a7`.
- **Macchina**: riavviata il 23 dic 09:36 UTC (0870, ordine nuovo dei giri); prima il 20 dic (0860, 0862); conto vero spento.
- **Conto vero, per l'accensione**: Alto 54 (ii); Medi C449, C450, 180, C283 (con C375), 14 del primo avvio; decisioni C365, C352, C311, 70, C289;
  Bassi C451-C454 (C453: resto di C281), C355-C359, C367-C370, C374-C376, 78, 182, 217 (solo demo), 221, 271-273,
  275, C442, C447, C448, C282, C284 (b), C290 (in parte), C291, C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte), C404;
  decisioni 1-5 del rapporto del 16 dic; verifiche: «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%; revisione finale.
  La tendenza: 11 test, `docs/conto_vero.md` e testata (rapporto del 24 dic), revisione del commit di `STRATEGIA`. La miscela (non per gennaio): decisioni C352, C392, C394; Bassi C393, C395; revisione del commit di `STRATEGIA`.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C455.**
- Voci aperte: 10 (Medi del 25 dic fino al commit e al riavvio; controlli del 24 dic fino al riavvio; proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia; canali per
  area dell'11 dic per C346; Bybit del 18 dic fino al lancio).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb` con `vero`, `muto`,
  `scritture_ferme`, `_riga`, `_riavvio` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `_riga_t`, `_acceso_al_primo_lunedi`,
  `_sale_a_1300_e_scende_a_900`, `M0-M3` di `tests/test_conto_vero_f5.py`; secondo demo `_demo2`, `_stop_di_mercoledi` di `tests/test_demo_binance_2.py`).
  In testa `import tests.conftest`; lancio `PYTHONPATH=<radice> python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`.
- Cartelle di lavoro in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/` (`gen/`, `gen16/`, `g1t/`,
  `secondo_demo/`, `controlli_vero/`, `medi25/`). Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato; il gancio dei segreti blocca i comandi con «.env».
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`, secondo demo `tests/test_demo_binance_2.py:128-131`. Il 20 dic: suite 3359 passed in 194 s; ricerca 3142, 9 skipped. Il 24: suite 3394, ricerca 3146. Il 25: suite 3420.
- La storia di git è corta (repository «shallow»): confrontare le impronte. Lo stato (`scripts/state_snapshot.py`) gira anche su GitHub.
  In `reviews/` si scrive con Write o uno script Python (niente Edit).
