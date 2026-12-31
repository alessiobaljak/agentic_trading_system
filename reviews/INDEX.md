# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, minimo `07b6bff3`, ripartenza da sola `55526a4`, Medi del 25 dic non committati; sezione 15: il trader AI, storia). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 31 dic 2026)
- **Ultima revisione** (31 dic, due passate, conto paper delle monete di tendenza, prova 339, non committata sopra `25f6b914`): **APPROVE** alla seconda (C512-C519, C522 chiusi); Bassi C520 in parte, C521, C523 (gamba del gruppo orfana). `reports/2026-12-31-paper-monete-di-tendenza.md`, sonde `tendenza/` (`sonde_a-g.py`, `cura/`, `vero.py`: regole vere di Binance da `www.binance.com`). Prima (31 dic, due passate, sopra `254e4611`, poi committata: in `f5.py` candele e funding non letti non valgono più zero né chiudono tutto; due rinvii da 30 minuti per poche monete, senza limite oltre il 10%): **APPROVE**; Medio **C509 (candele giù a lungo: protezioni dei demo ogni tre ore; cura provata nel rapporto; Alto per il conto vero)**, Bassi C508 in parte, C510, C511. `reports/2026-12-31-funding-non-letto.md`, sonde `funding31/sonde/` (`mondo.py`, `giro.py`: il giro di `main.py` con dieci paper e i conti finti). Prima (30 dic, risposte dalla dashboard, `/risposte`): **APPROVE**; Medio C497, Bassi C498-C501. `reports/2026-12-30-risposte-dalla-dashboard.md`, sonde `risposte/sonde/` (`regole.js`: regole di Firebase nel simulatore `targaryen`, prima e dopo). Prima (28 dic, non committata sopra `7a77890`: dieci conti paper sui dati del mercato vero, due gemelli sul demo): **APPROVE**; Medio C493 (un giro può durare 5-8 minuti con due mercati lenti: tetto unico **prima del conto vero**, con C482), Bassi C494-C496. `reports/2026-12-28-paper-mercato-vero.md`, sonde `paper_mercato/` D1-D6 (`due.py`: due mercati finti da 600 contratti).
- 27 dic sera: `paper_rete.py` e F5 con la tendenza solo sulle comprate, committate `021bde8` (C490 chiuso, 50 minuti): APPROVE alla seconda passata; aperti C482 in parte, Bassi C491, C492. `reports/2026-12-27-paper-rete.md`, sonde `paper_rete/`.
- 27 dic, conti paper con il codice dei demo (`50d3fb9`, in funzione dalle 17:26 UTC): APPROVE alla seconda passata, C464-C474 chiusi; C476-C479 corretti nel codice (letti, non riprovati); resta C475. `reports/2026-12-27-paper-come-demo.md`, sonde `paper_come_demo/`.
- 25 dic (terza passata, non committata sopra `a315f0c`: segnale di vita, guardia, conto vero fra un paper e l'altro): APPROVE; Medio C461 solo se si accende il riavvio da solo, Bassi C462, C463. Rapporto `reports/2026-12-25-conto-vero-medi.md` (tre parti; prima `36b2bf5`, seconda `a315f0c`; in fondo l'**elenco finale per l'accensione**), sonde `medi25/`, `medi25b/`, `medi25c/` (`sonde/guardia_s.py`).
- 24 dic: controlli del conto vero `f42fad6` (C443-C446 chiusi, Bassi C447, C448), `reports/2026-12-24-controlli-conto-vero.md`, sonde `controlli_vero/sonde/`; non ancora caricata dal bot.
- 23 dic: F5 con la tendenza pronta e spenta sul conto vero `f55a6fd`, secondo giro `373f5f5`, APPROVE (C440, C441 chiusi; resta C442); `reports/2026-12-23-tendenza-conto-vero.md`. Prima: «Prova i pulsanti» `65cf906`, `570fe87` (C435-C439); `736d670`.
- Prima: lo «stato» committato come `337b092` (impronte approvate); il secondo demo gira (avvio su Firebase 12:32 UTC, 0863:74-77), conto vuoto
  e diverso dal primo demo; C416 chiuso (resto Basso: chiavi mancanti senza allarme); aperti C415, C417-C422. Sonde `secondo_demo/`, `stato_d2/`. F5T `7502f3f`, G1T/G1TM `4c21f84`, miscela `15e8b18`, Bybit `dce72a7`.
- **Macchina**: riavviata il 27 dic 17:25 UTC (0889, conti paper come il demo); prima il 25 dic 06:08 e 18:36; conto vero spento.
- **Conto vero, per l'accensione**: Alti 54 (ii: manca la chiave nuova di Alessio) e C456 (mancano riavvio e servizio esterno); **C509 (vale Alto)** e tetto di tempo unico (C482, C493); C511; C461 solo con il riavvio da solo;
  decisioni C365, C375, 70, C289, lettere del piano; Bassi C457 (N1, N6), C462, C463, C355-C359, C368-C370, C374-C376, 78, 182, 217 (solo demo), 221, 271-273,
  275, C442, C447, C448, C282, C284 (b), C290 (in parte), C291, C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte), C404;
  decisioni 1-5 del rapporto del 16 dic; verifiche: «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%; revisione finale.
  La tendenza: 11 test, `docs/conto_vero.md` e testata (rapporto del 24 dic), revisione del commit di `STRATEGIA`. La miscela (non per gennaio): decisioni C352, C392, C394; Bassi C393, C395; revisione del commit di `STRATEGIA`.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C524.**
- Voci aperte: 17 (31 dic, monete di tendenza: fino al commit e al riavvio; 31 dic, funding: fino al riavvio; 30 dic: fino al commit e alla regola pubblicata; 28 dic: fino al commit e al riavvio; 27 dic sera: fino al riavvio; 25 dic: prime due passate fino al riavvio, terza fino al commit e al riavvio; controlli del 24 dic fino al riavvio; proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia; canali per
  area dell'11 dic per C346; Bybit del 18 dic fino al lancio).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb` con `vero`, `muto`,
  `scritture_ferme`, `_riga`, `_riavvio` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `_riga_t`, `_acceso_al_primo_lunedi`,
  `_sale_a_1300_e_scende_a_900`, `M0-M3` di `tests/test_conto_vero_f5.py`; secondo demo `_demo2`, `_stop_di_mercoledi` di `tests/test_demo_binance_2.py`).
  In testa `import tests.conftest`; lancio `PYTHONPATH=<radice> python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`.
- Cartelle di lavoro in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/` (`gen/`, `gen16/`, `g1t/`,
  `secondo_demo/`, `controlli_vero/`, `medi25/`, `medi25b/`, `medi25c/`, `paper_rete/` (`mercato.py`: `fapi` finto grande come il vero, con peso e guasti), `paper_come_demo/`: `FbComeVero`, il Firebase finto che risponde come quello vero, e `grande.py`). Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato; il gancio dei segreti blocca i comandi con «.env».
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`, secondo demo `tests/test_demo_binance_2.py:128-131`. Il 20 dic: suite 3359 passed in 194 s; ricerca 3142, 9 skipped. Il 24: suite 3394, ricerca 3146. Il 25: suite 3453. Il 27: suite 3527, la sera 3555, ricerca 3146. Il 28: suite 3557, ricerca 3146. Il 31: suite 3731, ricerca 3146 (485 s); più tardi suite 3767 e 2 falliti per i file delle prove 341 e 342 (passano su una copia pulita: `git archive` più i file del commit).
- La storia di git è corta (repository «shallow»): confrontare le impronte. Lo stato (`scripts/state_snapshot.py`) gira anche su GitHub.
  In `reviews/` si scrive con Write o uno script Python (niente Edit).
