# Revisioni del percorso degli ordini — indice

Memoria del revisore `live-path-reviewer` (istruzioni in `.claude/agents/live-path-reviewer.md`). Si legge all'inizio di ogni
invocazione, insieme a `LIVE_PATH_MAP.md`. Massimo 40 righe.

## File
- `LIVE_PATH_MAP.md` — mappa e invarianti con file:riga (sezione 14: il conto vero, F5 dal 3 dic `448f213`, senza tetto `4ec7d7e`, prelievo in proporzione `f7926a6`, versamento in proporzione `d9304d68`, minimo non committato; sezione 15: il trader AI, versione 9 `5aaf950`). Al limite delle 300 righe: si corregge in riga, non si aggiunge.
- `REVIEW_LOG.md` — una riga per revisione, voci aperte e ultime 10; `ARCHIVE.md` le più vecchie chiuse; `reports/` un rapporto per revisione.

## Stato (aggiornato all'11 dic 2026)
- **Ultima revisione** (11 dic, secondo giro, `reports/2026-12-11-canali-per-area-2.md`): canali per area, working tree = patch
  md5 a50a0045 (`ops_agent.py` 1eb6506d). **REQUEST CHANGES**: Alto C342 (`ops/allowlist` committata come collegamento vale: R03h, root
  con le chiavi; C332 aperto); chiusi C330, C331 nel codice, C334, C335, C337, C338; in parte C333 (128), C336, C340; Medi nuovi C343,
  C344, C346, C347 (risposte spostate → 59 riavvii); Basso C345. Patch migliore o uguale a HEAD. Primo giro (`-canali-per-area.md`): Alti C330-C332.
- Prima (8 dic, `-c324-c327.md`): C324, C325 chiusi; C326, C327 in parte; Bassi C328, C329; APPROVE; md5 `demo_binance.py` 623c421f.
- **Macchina**: gira `4ecc0e06` (riavvio del 7 dic 05:03 UTC, 300% e filtri; `docs/SESSION_STATE.md:119-121`); C320 non caricato; conto vero spento.
- **Trader AI** (28 nov, `trader_ai/revisioni/2026-11-28-diciannovesima.md`): APPROVE con condizioni per la 9; gira la 8 (`5b7dde6e`); Bassi aperti 270-275.
- **Conto vero, per l'accensione**: 54 (ii) Alto; 70, 180, 181, C281, C283, C289, C311, C312 Medi; C290-C292, C295-C297, C301, C302,
  C308, C313 (in parte), C315-C317, C321-C323, C326, C327 (in parte), C328, C329, 78, 182, 271-273, 275, C282, C284, 217, 221 Bassi; regole di Firebase pubblicate e pulsanti provati; la «solo riduzione» sotto il
  minimo vista sul demo; margine di F5; la finestra di `/fapi/v1/income` oltre 7 giorni; rifare S1b, S2b, S4, `mutazioni2.py`, W13, Z6, Z13;
  decisioni di Alessio (minimo 500, sotto il minimo con perdite o «riparti», proporzione); revisione nuova sul commit dell'accensione.
- **Numeri**: fino al 202 una serie (187 no); 203-275 sovrapposti fra trader AI e crypto (citare il rapporto); dal 276 la lettera
  dell'area (C crypto, T trader AI; da confermare con Alessio per il trader AI). **I prossimi crypto da C348.** Le sonde S1-S16 e R01-R19 dell'11 dic sono dell'agente, non quelle del conto vero.
- Voci aperte: 9 (proposta mai applicata; primo avvio; correzioni 25-31; conto vero 12 nov; trader AI settima; trader AI diciannovesima;
  C320 del 7 dic, fino al riavvio; C324-C327 dell'8 dic, fino al commit e al riavvio; canali per area dell'11 dic, secondo giro, fino a C342 corretto e a un terzo giro).

## Promemoria
- Prove a mano con il Binance finto di `tests/test_demo_binance.py` (`_Demo`; conto vero `_Vero` con `non_realizzato`, `_conto`, `_Fb`,
  `_riga` di `tests/test_conto_vero.py`; `_attese`). In testa `import tests.conftest`; lancio con `PYTHONPATH=<radice>`. L'aiuto `_conto`
  toglie il minimo di 500: per provarlo rimetterlo con `monkeypatch.setattr(cv.ContoVeroG1, "CAPITALE_MINIMO", cv.CAPITALE_MINIMO)`.
- Cartelle di lavoro: `/tmp/claude-0/s/070003159586/scratchpad/rev8dic_c324/` (demo e conto vero, `copia/`, `mutazioni.py`);
  `/tmp/claude-0/s/070003159586/scratchpad/sonde_canali/sonde.py` (agente con git vero: remoto nudo, «macchina», chi committa; vecchio e nuovo
  agente come file; `python3 sonde.py S1_...`); secondo giro `.../sonde_canali2/sonde2.py` (R01-R19, `mut/` per le mutazioni). Copie separate con `git worktree add --detach` nello scratchpad, poi `git worktree remove --force`;
  in una copia separata `test_allowlist_runnable.py::...[test]` cade sempre (guardia di `research`). Mai un `test_*.py` in `reviews/`; niente `git init` nel repo; `env` negato.
- Test dei limiti: `tests/test_risk.py`, `tests/test_sizing.py:104`, demo `tests/test_demo_binance.py:1560`, conto vero
  `tests/test_conto_vero.py:173-200`. Suite all'11 dic (patch dei canali, copia separata): 3196 passed, 1 failed d'ambiente, 1 skipped in 194 s.
- Lo stato (`scripts/state_snapshot.py`) gira **anche su GitHub**: ciò che legge la macchina va guardato con `GITHUB_ACTIONS`. Il gancio
  dei segreti blocca i comandi che nominano il file d'ambiente: cercare con Grep; in `reviews/` si scrive con Write o uno script Python scritto con Write (niente Edit).
