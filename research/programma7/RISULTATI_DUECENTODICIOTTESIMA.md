# Risultati prova 218 (interesse aperto in monete, crescita fra le monete) - 13 dicembre 2026

## Riepilogo
NON PROMETTENTE per A, B e C (nessuna passa la condizione 1, la 2 e la 4). 5 varianti registrate (F5, A, B, C, opposto di A) più i controlli. Solo sviluppo (3 gennaio 2022 - 31 dicembre 2024).
## La prova come è scritta e scala di tempo
`DUECENTODICIOTTESIMA.md` (5ac70df), con la correzione scritta prima del calcolo: interesse aperto in monete del giorno = `oi_valore_fine` / chiusura del giorno. Scala: settimanale, lunedì a lunedì, ordini a limite con candele a 1 ora.
## Implementazione
`research/programma7/duecentodiciottesima.py` (non committato). Motore come la 214. Seme 218 (+i nei controlli). Dati: `pannello_sviluppo`, `pannello_metrics`.
## Varianti provate
5 più i controlli: F5, A, B, C, opposto di A (riferimento non giudicato). Registro: `research/trials/duecentodiciottesima.csv`.
## Risultati (155 settimane; composto totale / annuo / discesa / Sharpe 52 / spese anno / funding anno / giro / per anno 2022, 2023, 2024)
- F5: +240,8% / +51,1% / -26,7% / 1,74 / 3,2% / -18,0% / 1,38 / +36,1, +33,5, +87,6
- A: -16,2% / -5,8% / -31,8% / -0,10 / 3,5% / -4,8% / 1,42 / -13,5, +6,5, -9,1
- B: -49,8% / -20,7% / -80,2% / 0,13 / 1,8% / +0,4% / 0,70 / -78,3, +112,4, +9,0
- C: -46,4% / -18,9% / -52,1% / -0,77 / 5,5% / -3,9% / 2,55 / +2,7, -20,7, -34,2
- opposto di A: -33,4% / -12,8% / -43,7% / -0,37 / 3,6% / +5,1% / 1,43 / -0,6, -24,2, -11,5
Costo medio per unità di giro: sotto 0,1% (vedi `risultati.json`). Senza la settimana migliore: A -34,8%, B -63,9%, C -54,0%, F5 +202,8%.
Esame in vigore: F5 non promettente (t 2,52; probabilità 0,37); A t -0,19; B t 0,21; C t -1,47 (probabilità sotto 0,01).
Miscela 75/25 con F5: A Sharpe 1,71 discesa -19,4%; B 1,51 / -20,4%; C 1,53 / -22,2% (F5 da sola 1,74): condizione 2 non passata da nessuna.
Correlazione settimanale con F5: A -0,17, B -0,27, C -0,21.
Controlli (200 giri, rango mescolato): percentile di A 60,5 (p95 0,61); B 88,5 (p95 0,19); C 23,5 (p95 0,57): nessuna sopra il 95°.
B a mercato fermo: B meno Bitcoin media -0,59 punti a settimana (t -1,07); costante della regressione -0,76 punti (t -1,44); beta 1,22.
Cancello 0: passa per tutte. Stesso lato di F5: A 30,0%, B 33,4%, C 29,7%; correlazione di rango con -S7: 0,05 / 0,05 / 0,05; con il rendimento a 28 giorni: 0,19 (g28), -0,02 (g7); monete per lato circa 25; giro A 1,35 (F5 1,33), B 0,68, C 2,51. Dettagli in `cancello0.json`.
## Variante migliore e sensibilità
Nessuna variante utilizzabile. B ha Sharpe 0,13 ma discesa -80% (2022 -78%). Il verso opposto di A è anch'esso negativo: non c'è nemmeno un segnale al contrario.
## Anomalie
- Lunedì saltato: 3 gennaio 2022 (giorno 18995): g28 chiede dati dal 29 novembre 2021, ma i file partono dal 1° dicembre. Le settimane sono 155, non 156.
- Il dato è l'ultimo valore del giorno in dollari diviso la chiusura, non la media dei 288 valori: è un'approssimazione (contratti, non media).
- Il cancello 0 contro G1 non è calcolato: le regole non definiscono per G1 una misura (solo F5).
## Varianti non previste che proporrei (non eseguite)
Nessuna.
## Domande aperte
Letture minori scelte (in più di VERIFICA.md): media di 7 giorni con almeno 5 giorni su 7 (non scritto); controllo contro il caso fatto anche per C con g7 mescolato (le regole dicono solo g28); B nel cancello 0 non è fermato dal «stesso lato» (33,4%, comunque sotto 35%); cancello e condizione 3 per C come per A.
