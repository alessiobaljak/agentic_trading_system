# Risultati prova 268: il funding fra Binance e Bybit (264 A e B) come compagna di F5 e G1

### Riepilogo
Nessuna delle 4 miscele passa la scelta della 224 (80% base + 20% candidata, 2021-2024). Falliscono il criterio 1 (Sharpe almeno +0,10), il 4 (il riferimento con Bitcoin e meglio) e il 5 (contro il caso). Il periodo chiuso non e stato aperto.

### La prova come e scritta e scala di tempo
Regole in `DUECENTOSESSANTOTTESIMA.md` (aa5c141): quelle della 224 senza cambiare niente. Scala settimanale (lunedi-domenica), dal 4 gennaio 2021 al 23 dicembre 2024 (208 settimane).

### Implementazione
`research/programma7/duecentosessantottesima.py` (riusa funzioni e criteri della 224), commit di esecuzione nel registro delle varianti.

### Varianti provate
4 miscele (F5 e G1 con 264 A e B), registro `research/trials/duecentosessantottesima.csv`. 70/30 e 50/50 sono sensibilita, non varianti.

### Risultati (80/20, Sharpe su 52 settimane)
| miscela | corr | Sharpe miscela / base / rif. Bitcoin | discesa miscela / base / rif. | anni neg. miscela/base | guadagno / 95 percentile del caso / posizione del vero |
|---|---|---|---|---|---|
| F5+264 A | 0,10 | 2,17 / 2,09 / 2,25 | -24,7% / -31,0% / -16,4% | 0/0 | 0,08 / 0,10 / 10% |
| F5+264 B | 0,08 | 2,15 / 2,09 / 2,25 | -24,8% / -31,0% / -16,4% | 0/0 | 0,06 / 0,07 / 14% |
| G1+264 A | 0,07 | 1,93 / 1,84 / 1,95 | -22,8% / -28,8% / -16,8% | 0/0 | 0,09 / 0,10 / 23% |
| G1+264 B | 0,07 | 1,90 / 1,84 / 1,95 | -22,9% / -28,8% / -16,8% | 0/0 | 0,06 / 0,07 / 23% |
Criteri 1-5 (1 = si): [0,1,1,0,0] per tutte e 4. Sensibilita: 70/30 Sharpe F5A 2,23, F5B 2,19, G1A 1,99, G1B 1,94; 50/50 F5A 2,40, F5B 2,32, G1A 2,17, G1B 2,08; nessuna passa a 70/30 ne a 50/50. Dettagli per anno in `risultati_duecentosessantottesima/risultati.json`; serie `miscela_<base>_<candidata>.csv.gz`.

### Variante migliore e sensibilita
264 A e un po meglio di B in tutte; ma a 50/50 lo Sharpe sale (2,40 con F5) senza passare comunque: il guadagno viene dalla correlazione bassa, non dal momento.

### Criterio 5 quando il vantaggio viene dalla correlazione bassa
Il guadagno vero sta fra il 10% e il 23% della distribuzione dei 200 giri (quasi sempre sotto il caso): mescolare le settimane della candidata da un guadagno di Sharpe uguale o piu grande, perche la correlazione resta bassa anche nel caso e la candidata ha Sharpe alto. Il criterio 5 qui non distingue dove guadagna la compagna: il vantaggio e quello della correlazione bassa.

### Anomalie
Nessuna. Il riferimento con Bitcoin ha Sharpe piu alto e discesa piu bassa della miscela (rialzo 2021-2024). Le settimane della 264 hanno colonna `F5` identica alla base usata.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Letture scelte come nella 224: riferimento F5 = 205 A; G1 = serie «57 G1» dell'asticella, riferimento ricalcolato con lo 0,05%; percentile = quota dei giri con guadagno sotto il vero.
