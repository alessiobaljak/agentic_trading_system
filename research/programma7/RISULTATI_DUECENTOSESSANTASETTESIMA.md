# Risultati della prova 267 (monete su Binance dopo la corsa su Bybit)

### Riepilogo
Esito secondo l'esame scritto prima: **NON promettente**. 86 quotazioni di Binance (gen 2021 - nov 2024) già su Bybit da almeno 14 giorni. A (R >= +50%): 32 eventi, media -0,02%, p 0,50, mediana +8,7%, vinti 62%. B (R >= +25%): 44 eventi, media +1,13%, p 0,40, mediana +7,8%, vinti 52%. Controllo (tutti, 86): media +0,70% (uscita giorno 7) e +1,58% (giorno 14), p 0,39 e 0,28. R sotto +25% (42): +1,31% e +2,04%. La condizione sulla corsa non aiuta: A è sotto il controllo di -0,73 punti, B di -0,45.

### La prova come è scritta e scala di tempo
Regole `DUECENTOSESSANTASETTESIMA.md` (commit 68ffaa0), citate dal file. Scala: giorni (candele giornaliere), eventi; serie a settimane (quota uguale per evento aperto).

### Implementazione
`research/programma7/duecentosessantasettesima.py` (esame `trentesima.esame`, bootstrap per settimana di ingresso, seme 2026). Binance: pannello `vault.pannello_sviluppo()` (apertura, massimo, chiusura, funding). Bybit: solo `candele_2020..2024`, solo per R. Codice non committato dal ricercatore.

### Varianti provate
6, registro `research/trials/duecentosessantasettesima.csv`: A, B, controllo tutti (uscita 7 e 14 giorni), controllo R sotto +25% (7 e 14). Una sola corsa.

### Risultati
| variante | eventi | media | p | mediana | vinti | uscite a +30% | Sharpe 52 sett. |
|---|---|---|---|---|---|---|---|
| A | 32 | -0,02% | 0,500 | +8,67% | 62,5% | 12 | -0,06 |
| B | 44 | +1,13% | 0,397 | +7,78% | 52,3% | 18 | 0,32 |
| C7 tutti | 86 | +0,70% | 0,392 | +8,33% | 66,3% | 25 | |
| C14 tutti | 86 | +1,58% | 0,280 | +7,88% | 59,3% | 31 | |
| C7 R<25% | 42 | +1,31% | 0,345 | +6,33% | 69,0% | 9 | |
| C14 R<25% | 42 | +2,04% | 0,290 | +7,88% | 66,7% | 13 | |
Per anno (eventi, media): A 2022 2, +24,8% | 2023 19, -1,8% | 2024 11, -1,4%; B 2021 1, +24,6% | 2022 2, +30,0% | 2023 23, -3,0% | 2024 18, +1,8%; controllo 7 giorni 2021 1 | 2022 9, +7,5% | 2023 36, +2,1% | 2024 40, -2,4%. Costo fisso a evento: 2 x (0,07% + 0,06%) = 0,26%. Differenze con il controllo: A - tutti -0,73, A - R<25% -1,33, B - tutti -0,45, B - R<25% -0,91 punti. Dettagli: `risultati_duecentosessantasettesima/` (`settimane_A.csv.gz`, `settimane_B.csv.gz`, `elenco_quotazioni.csv`, `esame.json`).

### Variante migliore e sensibilità
Nessuna passa. B è appena sopra A ma entrambe valgono meno del controllo; il segno cambia fra anni (2023 negativo, 2024 poco).

### Anomalie e possibili errori
Nessun errore di motore o dati trovato. Pochi eventi (A 32, soprattutto nel 2023). Mediana alta e media vicina a zero: poche code forti contro (rialzi oltre +30% che scattano la protezione). `simboli.csv` non c'è: data di quotazione su Bybit = prima candela (le monete con prima candela nel 2020 hanno data troncata, ma sono comunque lì da più di 14 giorni).

### Varianti non previste che proporrei (non eseguite)
Costi con scarto 0,10% come nelle prove 30 e 266 (qui peggiorerebbero tutto di circa 0,16 punti); soglie R diverse: no, sarebbe ritoccare.

### Domande aperte e letture scelte
1. Giorno 1 = prima candela di Binance; «secondo giorno» = giorno 1 + 1; «giorno 7» e «giorno 14» = prima candela + 6 e + 13 (uscita alla chiusura). Alternativa: contare 7 e 14 giorni dall'ingresso.
2. Scarto: 0,02% sulla moneta come da regole scritte (la 30 e la 266 usavano 0,10% sulle monete nuove).
3. R: chiusura di 15 giorni prima della quotazione, se la candela non esiste (quotazione Bybit esattamente 14 giorni prima) la prima candela di Bybit.
4. Abbinamento per simbolo, anche con prefisso dei multipli; esclusi ETHBTCUSDT, stabili, non monete e ESCLUSI come la 266.
5. «Controllo» fatto su due orizzonti (7 e 14) e due gruppi (tutti, R<25%); differenza a punti di media, senza test.
