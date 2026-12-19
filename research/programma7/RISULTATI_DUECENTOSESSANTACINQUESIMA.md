# Risultati prova 265: F5 con il funding delle due borse

### Riepilogo
Esito secondo l'esame scritto prima: **non promettente**. Passano solo la discesa e gli anni; mancano Sharpe più alto e guadagno più alto, esame in vigore e t della differenza (-0,11).

### La prova come è scritta e scala di tempo
Regole `research/programma7/DUECENTOSESSANTACINQUESIMA.md` (commit 68ffaa0): F5 al 300%, motore della 174 variante A (stop del conto vero), giorni fino al 29 dicembre 2024, funding di rango = media Binance e Bybit del giorno. Passa se: Sharpe almeno 0,10 sopra e guadagno più alto, discesa non più profonda, nessun anno negativo, esame in vigore, t della differenza settimanale (settimane efficaci) almeno 2. Scala di tempo: settimanale (ribilancio il lunedì), conto seguito ora per ora.

### Implementazione
`research/programma7/duecentosessantacinquesima.py` (importa `duecentocinquantasettesima` senza cambiarlo: `periodi_F5`, `simula`, `metriche`). Commit di base 1f dell'esecuzione: vedi registro delle varianti. Seme 265.

### Varianti provate
1 variante (A) più 1 controllo. Registro: `research/trials/duecentosessantacinquesima.csv`.

### Risultati (1456 giorni, 208 settimane, 2021-01-04..2024-12-29)
| | composto | Sharpe 365 | discesa (ore) | 2021 | 2022 | 2023 | 2024 | costo annuo (punti) |
|---|---|---|---|---|---|---|---|---|
| F5 (Binance) | +28,21 | 2,15 | -43,0% | +415% | +58% | +50% | +139% | vedi tabella.json |
| A (media) | +25,76 | 2,01 | -33,0% | +420% | +44% | +36% | +163% | vedi tabella.json |
Controllo del motore: F5 con il solo funding di Binance ridà base_F5 della 257, differenza relativa massima 2,2e-16 (finale 29,2131).
Quota delle scelte: 80,9% delle monete scelte da F5 sono scelte anche da A; 80,2% anche con lo stesso lato; 77,2% del peso in comune; nessuna settimana con scelte identiche (10236 scelte F5, 10322 scelte A).
Differenza settimanale A meno F5: media -0,00029, t -0,11 (211 settimane efficaci). Esame in vigore: probabilità che non sia fortuna 0,72 (sotto 0,80), t 3,28, NON PROMETTENTE. Punti 1-5: 0, 1, 1, 0, 0.
Dettaglio: `risultati_duecentosessantacinquesima/tabella.json`, `esame.json`, `giorni_A.csv.gz` (colonne come la 257), `base_F5.csv.gz`.

### Variante migliore e sensibilità
Una sola variante: non c'è una vicina da confrontare.

### Anomalie e possibili errori
Nessun errore di motore. Dati Bybit: 924.946 righe lette dei file 2020-2024; 120.254 sono di monete che non sono nel pannello di Binance (non usate); nessuna riga con ora 0 del 1970 nei file letti (è in funding_1970, non letto). Giorni moneta con funding Bybit: 249.086, di cui 37.032 con il funding di Binance a zero (moneta già a Bybit e non ancora nel pannello Binance: lì la media dimezza il valore di Bybit; letto alla lettera).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Letture scelte: (1) «Bybit ha la moneta quel giorno» = almeno un regolamento Bybit in quel giorno di tenuta; (2) giorno di Bybit con la stessa regola di Binance nel pannello ((minuti-1)//1440, regolamento delle 00:00 al giorno prima); (3) media = (Binance+Bybit)/2 sulla somma giornaliera, poi somma di 7 giorni come funding_7; (4) quota = scelte di F5 ritrovate in A; (5) costi di Bybit non usati (nessun ordine a Bybit, solo il rango); (6) t della differenza come nella 257. Il funding del 2025-2026 non è stato aperto.
