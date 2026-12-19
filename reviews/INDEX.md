# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, minimo `07b6bff3`, ripartenza da sola `55526a4`, gennaio non committato del 15 dic; sezione 15: il trader AI, storia). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 19 dic 2026)
- **Ultima revisione** (19 dic notte, terzo giro): classe comune `_ConTendenza` e F5T (F5 con la tendenza) non committati sopra `5498427`
  (`f5.py` b4942a11, `main.py` 54ec04be, `test_paper_g1t.py` 20f62396, `test_main_audit.py` 70f9d5c8, `ops/paper_f5t_acceso` d7eb13d5): **APPROVE**
  per il commit e il riavvio (`reports/2026-12-19-paper-g1-tendenza.md`, «Terzo giro»); G1T/G1TM committati come `4c21f84` con le impronte
  approvate; Bassi C403, C405, C406, C408-C413. Sonde `scratchpad/g1t/sonde_f5t.py` Q1-Q9, `mutazioni3.py` (copia `f5_vecchio.py` = `4c21f84`).
- Miscela del 18 dic: committata come `15e8b18` con le impronte approvate (visto il 19 dic). Bybit `dce72a7`: APPROVE, Bassi C396-C400, C386.
- **Macchina**: gira `0db259e` dal riavvio del 18 dic 06:10 UTC (log 0846:85-95; senza richiesta nel canale, chiesto al proprietario): dentro C320,
  C324-C327, `55526a4`, `1f4ad62`, `6c1796e`; fuori `15e8b18`, G1T/G1TM (`4c21f84`) e F5T; al riavvio primo giro circa +13 minuti; conto vero spento; disco 60 GB liberi (0841).
- **Conto vero, per l'accensione**: Alto 54 (ii); Medi C371, C373, C365 (decisione), C352, C353, 70, 180, 181, C281, C283 (anche C375), C289, C311,
  C312 (in parte), 14 del primo avvio; Bassi C355-C359, C367-C370, C372, C374-C376, 78, 182, 217 (solo demo), 221, 271-273,
  275, C282, C284 (b), C290 (in parte), C291, C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte), C404;
  decisioni 1-5 del rapporto del 16 dic; verifiche: «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%; revisione finale.
  Per accendere la miscela (non per gennaio): decisioni C352, C392, C394; Bassi C393, C395; revisione del commit di `STRATEGIA`.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C414.**
- Voci aperte: 9 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia; canali per
  area dell'11 dic per C346; Bybit del 18 dic fino al lancio; G1T, G1TM e F5T del 19 dic fino al commit e al riavvio).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb` con `vero`, `muto`,
  `scritture_ferme`, `_riga`, `_riavvio` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `_riga_t`, `_acceso_al_primo_lunedi`,
  `_sale_a_1300_e_scende_a_900`, `M0-M3` di `tests/test_conto_vero_f5.py`). In testa `import tests.conftest`; lancio `PYTHONPATH=<radice>
  python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`. L'aiuto `_conto` toglie il minimo di 500 e scrive il file del capitale 280.
- Cartelle di lavoro: `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/gen/` e `gen16/`
  (`sonde_gen.py`, `sonde_16dic.py`, `mutazioni16.py` su `copia/`, una copia con `git worktree add --detach`: toglierla con `git worktree remove --force`).
  Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Il 19 dic notte: suite 3333 passed in 231 s; limiti 22 passed.
- La storia di git è corta (repository «shallow»): confrontare le impronte. Lo stato (`scripts/state_snapshot.py`) gira anche su GitHub.
  Il gancio dei segreti blocca i comandi che nominano il file d'ambiente; in `reviews/` si scrive con Write o uno script Python (niente Edit).
