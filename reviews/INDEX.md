# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, minimo `07b6bff3`, ripartenza da sola `55526a4`, gennaio non committato del 15 dic; sezione 15: il trader AI, storia). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 18 dic 2026)
- **Ultima revisione** (18 dic, `reports/2026-12-18-bybit-dalla-macchina.md`): scaricatore di Bybit dalla macchina, non committato sopra `5db9652`
  (`scarica_bybit.py` f81d45af, `test_bybit_scarica.py` 9b4e6493, `allowlist.example` 2f2c6eca). **APPROVE** per il commit; percorso degli ordini
  invariato; per il lancio C377 Medio: `disco` prima, almeno 2 GB liberi; Bassi C378-C386. Sonde `scratchpad/bybit/sonde.py` P1-P6, stima `stima.py`.
- 16 dic: committata come `6c1796e` con le impronte approvate (visto il 18 dic); C371, C373 Medi e i Bassi C372, C374-C376 per l'accensione.
- **Macchina**: gira `4ecc0e06` (riavvio del 7 dic 05:03 UTC); C320 (`7670b75`), C324-C327 (`9415ab7`), `55526a4`, `1f4ad62`, `6c1796e` (C360: disco
  pieno) non caricati; conto vero spento.
- **Conto vero, per l'accensione**: Alto 54 (ii); Medi C371, C373, C365 (decisione), C352, C353, 70, 180, 181, C281, C283 (anche C375), C289, C311,
  C312 (in parte); Bassi C355-C359, C367-C370, C372, C374-C376, 78, 182, 217 (solo demo), 221, 271-273, 275, C282, C284 (b), C290 (in parte), C291,
  C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte); decisioni 1-5 del rapporto del 16 dic; verifiche:
  «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%; revisione finale con G1-G9, H1-H8, S1-S10, R1-R12 e le mutazioni.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C387.**
- Voci aperte: 11 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia;
  C320 del 7 dic e C324-C327 dell'8 dic fino al riavvio; canali per area dell'11 dic per C346; correzioni del 16 dic fino al riavvio; Bybit del 18 dic fino al commit e al lancio).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb` con `vero`, `muto`,
  `scritture_ferme`, `_riga`, `_riavvio` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `_riga_t`, `_acceso_al_primo_lunedi`,
  `_sale_a_1300_e_scende_a_900`, `M0-M3` di `tests/test_conto_vero_f5.py`). In testa `import tests.conftest`; lancio `PYTHONPATH=<radice>
  python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`. L'aiuto `_conto` toglie il minimo di 500 e scrive il file del capitale 280.
- Cartelle di lavoro: `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/gen/` e `gen16/`
  (`sonde_gen.py`, `sonde_16dic.py`, `mutazioni16.py` su `copia/`, una copia con `git worktree add --detach`: toglierla con `git worktree remove --force`).
  Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Il 18 dic: suite 3286 passed in 186 s; limiti (5 file) 35 passed.
- La storia di git è corta (repository «shallow»): confrontare le impronte. Lo stato (`scripts/state_snapshot.py`) gira anche su GitHub.
  Il gancio dei segreti blocca i comandi che nominano il file d'ambiente; in `reviews/` si scrive con Write o uno script Python (niente Edit).
