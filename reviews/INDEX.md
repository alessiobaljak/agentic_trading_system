# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, minimo `07b6bff3`, ripartenza da sola `55526a4`, gennaio non committato del 15 dic; sezione 15: il trader AI, storia). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato al 15 dic 2026)
- **Ultima revisione** (15 dic, `reports/2026-12-15-conto-vero-gennaio.md`): modifica non committata sopra `38f998c` (`git diff` md5 b8733593;
  `conto_vero.py` 38556db9, `test_conto_vero.py` 2172fc80, `test_conto_vero_f5.py` 4afd2105, `test_conto_vero_g1.py` ac835069; demo, `main.py`,
  `bot/risk/`, `firebase/`, dashboard invariati). Decisioni del 13 dic: settimana mai saltata, prelievo subito, versamento della stessa cifra, copia
  dello stato su Firebase. **APPROVE per il commit**, non per l'accensione. **C360 Alto preesistente** (disco pieno: `chiudi_tutto` salva prima di
  chiudere, stop e pulsante non chiudono, demo compreso). Medi nuovi C361-C366, Bassi C367-C370; C354 chiuso. Sonde `scratchpad/gen/sonde_gen.py` G1-G9.
- 12 dic: ripartenza da sola committata come `55526a4` (uguale alla patch approvata salvo il testo dell'avviso dello stop).
- **Macchina**: gira `4ecc0e06` (riavvio del 7 dic 05:03 UTC); C320 (`7670b75`), C324-C327 (`9415ab7`), `55526a4` non caricati; conto vero spento.
- **Conto vero, per l'accensione**: Alti 54 (ii) e C360; Medi C361-C366, C352, C353, 70, 180, 181, C281, C283 (in parte chiuso dal prelievo subito),
  C289, C311, C312 (in parte); Bassi C355-C359, C367-C370, 78, 182, 217 (solo demo), 221, 271-273, 275, C282, C284 (b), C290 (in parte), C291,
  C292 (in parte), C295-C297, C301, C302, C308, C313, C315-C317, C321, C323, C326-C329 (in parte); decisioni 1-5 del rapporto del 15 dic (prelievo
  vicino allo stop, spento e riacceso, ribilancio a metà); verifiche: «solo riduzione» sotto i 5 USDT sul demo, quota dei limiti eseguiti al 300%;
  revisione finale con le sonde G1-G9, S1-S10 e R1-R12 del 12 dic, `mutazioni.py` del 15 dic.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto). **I prossimi crypto da C371.**
- Voci aperte: 10 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima e diciannovesima, storia;
  C320 del 7 dic e C324-C327 dell'8 dic fino al riavvio; canali per area dell'11 dic per C346; gennaio del 15 dic fino al commit).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero`, `_conto`, `_Fb` con `vero`, `muto`,
  `scritture_ferme`, `_riga`, `_riavvio` di `tests/test_conto_vero.py`; F5: `_conto_f5`, `_f5`, `_giorno`, `_riga_t`, `_acceso_al_primo_lunedi`,
  `_sale_a_1300_e_scende_a_900`, `M0-M3` di `tests/test_conto_vero_f5.py`). In testa `import tests.conftest`; lancio `PYTHONPATH=<radice>
  python3 -m pytest <sonde> -p no:cacheprovider --rootdir=<radice>`. L'aiuto `_conto` toglie il minimo di 500 e scrive il file del capitale 280.
- Cartella di lavoro del 15 dic: `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/gen/`
  (`sonde_gen.py`, `mutazioni.py` su `copia/`, una copia con `git worktree add --detach`: toglierla con `git worktree remove --force`).
  Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Il 15 dic: suite 3248 passed in 188 s; ricerca 3142 passed, 9 skipped; 4 file 279 passed; limiti 47 passed.
- La storia di git è corta (repository «shallow»): confrontare le impronte. Lo stato (`scripts/state_snapshot.py`) gira anche su GitHub.
  Il gancio dei segreti blocca i comandi che nominano il file d'ambiente; in `reviews/` si scrive con Write o uno script Python (niente Edit).
