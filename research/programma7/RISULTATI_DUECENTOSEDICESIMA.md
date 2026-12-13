# Risultati prova 216 (13 dicembre 2026)
## Riepilogo
Esito secondo l'esame scritto prima: **non promettente**, sia A sia B (nessuna delle condizioni 1-4 passata; solo il cancello 0). F5 fissa del 2021 è la combinazione migliore delle 135 da sola (0% sopra di lei). Sviluppo 2021-01-04..2024-12-30, 208 settimane. Nessun dato dal 2025.
## La prova come è scritta e scala di tempo
Regole in `DUECENTOSEDICESIMA.md` (correzione 5fa70fb): 135 combinazioni (finestra funding 3/7/14/21/28, banda 10-30/20-40/25-50, volatilità 14/30/60, secondo ingrediente nessuno/rend7/rend28); A = la migliore per Sharpe a 52 settimane prima, B = media delle 10 migliori. Scala settimanale (lunedì a lunedì), ordini limite con candele a 1 ora, esposizione 200%.
## Implementazione
`research/programma7/duecentosedicesima.py` (motore come 213, scelta in avanti come 213 A). Commit del repo: vedi trials; nulla committato da me. Una sola esecuzione, 870 s, un processore.
## Varianti provate
3 righe in `research/trials/duecentosedicesima.csv`: riferimento (F5), A, B. Le 135 sono dentro la procedura. Controlli: 200 giri per A e 200 per B (semi 216+i).
## Risultati (208 settimane)
| | F5 | A | B |
|-|-|-|-|
| composto 4 anni | +982% | +692% | +653% |
| annuo | 81,7% | 68,1% | 65,9% |
| discesa max | -26,7% | -30,6% | -29,7% |
| Sharpe 52 | 2,10 | 1,64 | 1,71 |
| 2021 / 2022 / 2023 / 2024 | +217/+37/+33/+88% | +217/+34/+5/+79% | +188/+31/+10/+82% |
| spese anno | 3,1% | 3,6% | 3,0% |
| funding anno | -20,4% | -19,8% | -19,6% |
| giro medio sett. | 1,39 | 1,58 | 1,38 |
| composto senza sett. migliore | +812% | +568% | +534% |
Costo medio per unità di giro: F5 0,043%, A 0,044%, B 0,042%.
Differenza con F5: A media -0,12%/sett., t robusto -0,60, anni positivi 1 su 4; B -0,17%/sett., t -1,10, anni positivi 0 su 4. Esame in vigore: A t 2,81 p 0,27; B t 2,79 p 0,31; F5 da sola p 0,56 (tutte non promettenti).
Cancello 0 passato (distanza da F5: A 70%, B 62% del capitale a settimana). A sceglie 20 combinazioni diverse, 38 cambi in 122 settimane dal via (22% delle settimane), F5 scelta l'1,1%. Quota monete sullo stesso lato di F5: A 76%, B 64%. Le 135 singole: Sharpe mediano 1,08, p95 1,66, massimo 2,03 = F5; F5 è fra le prime 5% (prima in assoluto).
Controlli contro il caso (Sharpe): A 1,64 contro media 1,49, p95 2,01 (percentile 64,5); B 1,71 contro media 1,80, p95 1,98 (percentile 19).
## Variante migliore e sensibilità
Nessuna batte F5. Fra le due, B ha Sharpe più alto ma composto più basso; entrambe sotto F5 in 3 o 4 anni su 4.
## Anomalie
Nessun errore di motore o dati. Le prime 34 settimane giudicate valgono F5 per costruzione. F5 ricalcolata coincide con la combinazione F5 interna (uguaglianza esatta).
## Varianti non previste proposte
Nessuna.
## Domande aperte
Nessuna. Letture scelte: `risultati_duecentosedicesima/VERIFICA.md`.
