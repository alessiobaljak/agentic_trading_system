# risultati/simboli_eventi.csv: tabella dei simboli degli eventi (prova 77, riutilizzabile dalla prova 79)

Creata il 16 dicembre 2026 da `prova_077/simboli.py` (regole `prova_077/REGOLE.md`, letture in `VERIFICA.md`). Nessun rendimento dentro. Dati fino al 31/12/2024.
Una riga per evento (2.260 eventi 2016-2023: primo deposito di `SC14D9C`, `SC 14D9`, `PREM14A`, `DEFM14A`, nessun altro evento della società nei 180 giorni di borsa prima).

Colonne: `cik`, `societa`, `modulo`, `deposito`, `D` (indice sul calendario dello SPY dal 2/1/2015), `data_D`, `simbolo_A` (prefisso del documento dell'ultimo 10-K/10-Q, come la 70), `simbolo_B` (per nome contro l'elenco Alpaca, con le finestre di volume), `simbolo` (finale: A=B, o solo A, o solo B; vuoto se diversi o assenti), `via` (`A`, `B`, `AB` o vuoto), `valido` (il simbolo finale passa i controlli a-e e il frazionamento), `valido_A`, `valido_B` (la strada da sola), `scartato` (motivo).

Attenzione: la prova 77 è risultata **non misurabile** (copertura 43,5%, accordo A/B 79,2%), quindi la tabella è un fatto sui dati, non un permesso di usare i simboli: per la 79 vale la sua regola. Fra i 983 `valido`: 931 hanno la strada A valida (come la 70), 367 la B valida, 255 A=B.
Rifare: `python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_077/simboli.py` (serve `scarica_prezzi.py` per i prezzi dei candidati, già scaricati in `dati/alpaca_*`).
