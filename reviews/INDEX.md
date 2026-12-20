# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, minimo `07b6bff3`, ripartenza da sola `55526a4`, gennaio non committato del 15 dic; sezione 15: il trader AI, storia). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 20 dic 2026)
- **Ultima revisione** (20 dic, secondo giro): F5TC e F5TB nel paper e il **secondo conto demo** (`bot/portafoglio/demo_binance_2.py` 8450a3c4,
  test a086f4b7, `test_strategie_restano_accese.py` 1e034caf), non committati sopra `3155b1d` (diff senza `reviews/` be073046): **APPROVE** per il
  commit senza `ops/demo_binance_2_acceso` e, dal codice, per il riavvio; C414 chiuso (conto non vuoto alla prima accensione → non tocca niente;
  chiave di un altro conto rifiutata). Bassi nuovi C420 (limite che resta: serve la conferma di Alessio che i conti sono due), C421, C422; aperti
  C416 Medio, C415, C417-C419. Primo giro REQUEST CHANGES (C414 Alto). Rapporto `reports/2026-12-20-secondo-demo.md`. Sonde `secondo_demo/sonde_d2.py`
  S1-S8 e `sonde_d2_2.py` T1-T7, mutazioni `mutazioni.py`, `mutazioni2.py` su `copia/` (cp, non git; `rsync` non c'è). Terzo controllo: cambio al 50% e interruttore APPROVE (C423 Basso).
- F5T committato come `7502f3f` (impronte approvate; test con C410 chiuso). G1T/G1TM `4c21f84`; miscela `15e8b18`; Bybit `dce72a7`.
- **Macchina**: gira `7f90de5` dal riavvio del 19 dic 20:48 UTC (log 0851:118-128): dentro G1T, G1TM, F5T e la miscela (bot uguale a HEAD
  `3155b1d`); prova a secco 3 min 50 s per paper senza stato (log 0851); conto vero spento.
- **Conto vero, per l'accensione**: Alto 54 (ii); Medi C371, C373, C365 (decisione), C352, C353, 70, 180, 181, C281, C283 (anche C375), C289, C311,
  C312 (in parte), 14 del primo avvio; Bassi C355-C359, C367-C370, C372, C374-C376, 78, 182, 217 (solo demo), 221, 271-273,
  275, C282, C284 (b), C290 (in parte), C291, C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte), C404;
  decisioni 1-5 del rapporto del 16 dic; verifiche: «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%; revisione finale.
  Per accendere la miscela (non per gennaio): decisioni C352, C392, C394; Bassi C393, C395; revisione del commit di `STRATEGIA`.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C424.**
- Voci aperte: 9 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia; canali per
  area dell'11 dic per C346; Bybit del 18 dic fino al lancio; secondo demo del 20 dic fino all'interruttore e al riavvio con l'ok di Alessio).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb` con `vero`, `muto`,
  `scritture_ferme`, `_riga`, `_riavvio` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `_riga_t`, `_acceso_al_primo_lunedi`,
  `_sale_a_1300_e_scende_a_900`, `M0-M3` di `tests/test_conto_vero_f5.py`; secondo demo `_demo2`, `_stop_di_mercoledi` di `tests/test_demo_binance_2.py`).
  In testa `import tests.conftest`; lancio `PYTHONPATH=<radice> python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`.
- Cartelle di lavoro in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/` (`gen/`, `gen16/`, `g1t/`,
  `secondo_demo/`). Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato; il gancio dei segreti blocca i comandi con «.env».
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`, secondo demo `tests/test_demo_binance_2.py:128-131`. Il 20 dic: suite 3359 passed in 194 s; ricerca 3142, 9 skipped.
- La storia di git è corta (repository «shallow»): confrontare le impronte. Lo stato (`scripts/state_snapshot.py`) gira anche su GitHub.
  In `reviews/` si scrive con Write o uno script Python (niente Edit).
