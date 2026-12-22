# Verifica della prova 131 (22 dicembre 2026)
`python3 -W ignore /home/user/agentic_trading_system/stock/ricerca/prova_131/verifiche_prova131.py`: **10 controlli su 10 superati.**
Periodo fino al 31/12/2024; V2 ricalcolata identica; quadratura di tutti i giorni (scarto massimo 7e-07); al massimo 25 titoli di 1/25;
cambiando i prezzi dopo il 30/6/2022 i rendimenti di prima non cambiano; registro di 31 righe; periodo chiuso non aperto.

La prova «nessuno sguardo avanti» riguarda i prezzi. **Non** copre due conoscenze del futuro volute o inevitabili: la data del cambio di simbolo
(ipotesi dichiarata) e l'ultima barra di una serie (liquidazione all'ultimo prezzo).

## 3 casi veri ricalcolati dai file grezzi
| Titolo | Entrata (venerdì) | Segnale del giorno prima / valore | Uscita | Netto, contributo |
|---|---|---|---|---|
| SHLL (soglia) | 16/8/2019 a 9,85 | 9,80 / 10,071, 82 barre | 26/6/2020 a 24,57: giorno prima 17,40, nessun venerdì precedente sopra 12 | +148,7%, +5,95% |
| SCRM (prima del voto) | 26/8/2022 a 9,65 | 9,64 / 10,067, 124 barre | 30/4/2024 a 10,74: cambio il 14/5, 10 giorni di borsa prima | +11,0%, +0,44% |
| HUNT (ultimo prezzo) | 22/3/2019 a 9,35 | 9,39 / 10,336, 525 barre | 26/3/2019 a 95,00: ultima barra con scambi, nessun evento | +913,0%, +36,52% |
