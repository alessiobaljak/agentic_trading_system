# Prova 101: verifica delle regole (scritta PRIMA di ogni rendimento, 18 dicembre 2026)

Regole: `REGOLE.md` (nessuna modifica in sospeso nel repo; la storia di git non si apre: il controllo delle aree la blocca, come nelle 88 e 96).
Prima di questo file ho guardato solo date, righe, vuoti e segno dei dati: nessun rendimento di strategia calcolato.

## Dati (nessun rendimento)
* FRED scaricato con curl senza intestazione: `DFII10` 5.739 righe (2/1/2003 - 31/12/2024, 235 vuote), `DTWEXBGS` 4.957 righe (2/1/2006 - 31/12/2024, 194 vuote, nessun valore <= 0), ordinate, senza date doppie. Salvati in `prova_101/dati_fred/p101_fred_*.csv` (la regola diceva `dati/`: il brief mi limita alla cartella della prova; la sessione principale può spostarli). Tagliati al 31/12/2024 con `vault`.
* GLD `p61_yahoo_GLD.csv` (dal 2007, AdjClose) e controllo `alpaca_GLD ... all`; EEM `alpaca_EEM ... all` (2.264 righe 2016-2024, stesse date dello SPY, Open e Close già aggiustati: 24,61 contro 31,31 del file `raw`). Contanti: `contanti_giornalieri`. Nulla dal 2025.

## Ambiguità e come le ho chiuse (lettura più prudente)
1. **Variazione**: «valore (media degli ultimi 5 giorni) meno il valore di 63 o 126 giorni prima». Lettura: media di 5 osservazioni oggi meno la media di 5 osservazioni di 63 (o 126) osservazioni prima (stessa lisciatura, meno rumore dei singoli giorni). «Giorni» = osservazioni non vuote della serie FRED (non giorni di borsa).
2. **Ritardo del tasso reale**: osservazioni con data <= data del giorno di borsa PRIMA del giorno del segnale T0. **Dollaro**: osservazioni con data <= T0 meno 7 giorni di calendario. Le medie e il «63 prima» si contano solo sulle osservazioni già disponibili.
3. **«Sceso»** = variazione strettamente negativa; uguale a zero = non sceso = contanti. Variante 4: tutte e due strettamente negative.
4. **Segnale**: ultimo giorno di borsa di ogni mese, da dicembre 2015 a novembre 2024 (quello di dicembre 2024 vale per il 2025: fuori). Ordine all'apertura del giorno dopo. Prima del primo segnale: contanti; per essere dentro dal 4/1/2016 vale il segnale del 31/12/2015 (costi pagati).
5. **Posizione**: 100% dello strumento o 100% contanti; i contanti rendono sulla quota non investita (peso medio delle due tappe del giorno). Rendimento: notte (chiusura corretta di ieri -> apertura corretta con la posizione vecchia), giorno (apertura -> chiusura con la nuova). GLD: Open corretto = Open x AdjClose / Close (Yahoo). EEM: Open e Close già aggiustati.
6. **Costi**: commissione 0,05% (a mercato, lettura prudente) + scarto 0,02% (GLD, EEM) per lato sul valore scambiato, solo quando la posizione cambia. Niente tassa SEC (non scritta).
7. **Serie ed esame**: serie sul conto (tipo C0) con `E.esame(x, spy_tenuto, contanti=c)`; SPY tenuto = AdjClose su AdjClose senza costi, stessi giorni, 2016-2024.
8. **Sconto**: N = 10 (6 + 4 famiglie vicine 61, 73, 74, 80); accanto, senza giudicare, N = 6 e N = 101 (tutte le prove fino alla 101). V = Sharpe oltre i contanti delle varianti 1-5 con `v_simmetrica`; giorni = min(giorni efficaci, giorni), come nella 96.
9. **Controllo a caso (V6)**: «sfasamenti di almeno 6 mesi» = 126 giorni di borsa; sequenza giornaliera delle posizioni della V1 spostata in modo circolare di `s` in [126, giorni-126] con `default_rng(7)`, 1.000 volte; costi ricalcolati. Si giudica solo la V1 contro il suo 95° percentile. «Prob. di battere il controllo» = probabilità con soglia = Sharpe del 95° percentile.
10. **Esame passa se**: oltre i contanti positivo, nessun anno non positivo, t robusto >= 3, prob. con sconto N=10 >= 0,80, prob. di battere lo SPY >= 0,80, e (solo V1) Sharpe sopra il 95° percentile del controllo. «Promettente» = almeno una variante passa tutto. Accanto la regola delle promosse del 17 dicembre (Sharpe oltre i contanti > 0,73).
11. **Accanto, senza giudicare**: GLD e EEM sempre tenuti (stesso motore, ingresso all'apertura del 4/1/2016); correlazione giornaliera (oltre i contanti) con lo SPY e con le promosse 88 (V3) e 96 (V4) (solo le loro serie giornaliere); 2018, 2020, 2022 (composto oltre i contanti); giorni in posizione; cambi l'anno; costo medio l'anno.
12. **Limite dei dati** (non lo posso correggere): FRED dà i valori di oggi (ultima revisione); l'indice largo del dollaro non è stagionale e di norma non si rivede, ma non ho la versione di allora. Il ritardo scritto è l'unica protezione.
13. **Registro**: `varianti.csv` (6 righe, anche fallite, in sola aggiunta; copia in `risultati/`), commit = HEAD con nota «codice non ancora committato».
