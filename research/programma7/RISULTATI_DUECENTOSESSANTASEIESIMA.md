# Risultati della prova 266 (N3 sulle monete nuove di Bybit)

### Riepilogo
Esito secondo l'esame scritto prima: **NON promettente**. Con l'uscita a +30%: 239 eventi (100 settimane d'ingresso), media +1,46% a evento, intervallo -2,93%; +5,85%, p 0,268 (soglia 0,01), mediana -2,66%, vinti 47%. Uscita di protezione scattata 108 volte su 239 (45%). Senza l'uscita: media -0,38%, p 0,50, mediana +16,0%, vinti 69%. Prova 30 (Gate.io): +7,59%, p 0,0001, mediana +6,53%, vinti 53%, uscita nel 44%: la conferma su Bybit non c'è.

### La prova come è scritta (citata) e scala di tempo
Regole: `DUECENTOSESSANTASEIESIMA.md` (commit 68ffaa0): short all'apertura del giorno 7 dalla prima candela, long Bitcoin di Bybit, uscita a +30% (massimo del giorno) più 1% di scarto, altrimenti alla chiusura del giorno 30; costi moneta 0,055% + 0,10%, Bitcoin 0,055% + 0,01%, funding vero di Bybit; monete con prima candela 1 gen 2021 - 30 nov 2024 e senza perpetuo Binance all'ingresso. Esame: media > 0 con p <= 0,01 a una coda. Scala di tempo: giorni (candele giornaliere), eventi; serie a settimane (quota uguale per evento aperto).

### Implementazione
`research/programma7/duecentosessantaseiesima.py` (eventi con `trentesima.esame`, bootstrap `ventunesima.bootstrap_annunci`, seme 2026). Dati: solo file Bybit 2020-2024; pannello `vault.pannello_sviluppo()`. Commit di base 4d24bcc (codice non ancora committato dal ricercatore).

### Varianti provate (registro `research/trials/duecentosessantaseiesima.csv`)
Due varianti dichiarate: A (con l'uscita, la regola) e B (senza l'uscita, per capire). Il registro ha 4 righe di fila perché ho lanciato il calcolo due volte: la prima con 241 contratti (dentro ETHBTCUSDT, contratto su un rapporto fra due monete: media A +1,40%, p 0,278), la seconda con 240 (ETHBTCUSDT tolto). Valgono le righe della seconda corsa. L'esclusione l'ho decisa guardando i nomi dei contratti, non il risultato.

### Risultati
| variante | eventi | media | p | mediana | vinti | prima/seconda metà | senza i 5 migliori | Sharpe 52 sett. (167 sett.) |
|---|---|---|---|---|---|---|---|---|
| A con uscita | 239 | +1,46% | 0,268 | -2,66% | 47% | +0,45% / +2,47% | -0,21% | 0,49 |
| B senza uscita | 239 | -0,38% | 0,501 | +16,03% | 69% | -4,30% / +3,50% | -2,20% | 0,51 |
Per anno (eventi, media A; media B): 2021 22, -5,01%; +6,52% | 2022 32, +6,14%; +6,62% | 2023 53, -3,52%; -14,29% | 2024 132, +3,41%; +2,36%. Uscita scattata per anno: 9, 10, 27, 62. Costo fisso a evento (due gambe, andata e ritorno, scarti compresi): 2 x (0,155% + 0,110%) = 0,53%. Serie: `risultati_duecentosessantaseiesima/settimane_A.csv.gz` (e `_B`), eventi in `elenco_eventi.csv`, esame in `esame.json`.

### Variante migliore e sensibilità
Nessuna passa. A e B hanno stessa media vicina a zero e p molto alte; la differenza è nella forma: A taglia le code ma mediana negativa, B ha mediana +16% con code che si mangiano la media.

### Anomalie e possibili errori
- Nessun errore di motore o dati trovato. Il file `simboli.csv` non esiste in `ops/results/bybit/`: le date di quotazione vengono dalla prima candela giornaliera.
- 3 eventi con la serie troncata al 31 dicembre 2024 (periodo chiuso non letto); le ultime settimane parziali non entrano nella serie settimanale.
- 2021: i contratti con prima candela nel 2020 sono fuori per regola; la copertura 2020 di Bybit è scarsa (516 righe).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Letture delle regole che ho dovuto scegliere
1. Uscita a tempo: chiusura del giorno e+29 (30 giorni di tenuta, quasi l'apertura del e+30 della prova 30). Il massimo del giorno e (ingresso) conta per l'uscita di protezione.
2. Uscita di protezione: prezzo +30% più 1% a carico dello short; Bitcoin alla chiusura di quel giorno; funding di tutti i giorni da e a quello d'uscita, come la prova 30.
3. Abbinamento con Binance: per nome (`annunci.perpetuo`) anche senza il prefisso numerico (1000, 10000...), più prudente; 3 vecchie serie senza volume il giorno prima sono scartate come nella prova 30.
4. Costo: nessuna commissione a limite usata (tutto a mercato), scarto 0,10% moneta e 0,01% Bitcoin come scritto; mezzo costo all'ingresso e mezzo all'uscita nella serie settimanale.
5. Serie settimanale: lunedì come indice, per ogni settimana quota 1/n degli eventi aperti, rendimento giornaliero a somma semplice; settimane senza eventi = 0; da 167 settimane fino al 23 dicembre 2024.
6. Non monete: tolti ESCLUSI, stabili della prova 30, nomi non alfabetici ed ETHBTCUSDT; nessun elenco dei tipi di Bybit esiste, quindi altri contratti dubbi (per esempio FB, HPOS10I, RIFSOL) restano dentro.
7. Confronto con F5 non fatto (non richiesto nel brief a schermo).

### Domande aperte
Nessuna.
