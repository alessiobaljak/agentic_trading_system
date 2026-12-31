# Prova 344: il valore «di prospettiva» su 52 settimane (idea 398) — risultati 2021-2024

Calcolata il 31 dicembre 2026 da strategy-researcher. Regole: `TRECENTOQUARANTAQUATTRESIMA.md` con «Chiuso prima del calcolo» (commit d02464f2). Solo periodo di sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024). Seme 344 (il calcolo non usa numeri casuali).

## Riepilogo
Nessuna delle tre varianti passa l'esame: tutte hanno netto negativo nel 2021-2024, il 2021 in perdita, t robusto sotto 3 e probabilità sotto 0,80.

| variante | somma delle settimane | conto composto | discesa più grande | t robusto | probabilità | esito |
|---|---|---|---|---|---|---|
| A (principale) | -23,0% | -29,4% | -43,8% | -0,56 | 0,29 | non promettente |
| B (4 gruppi) | -17,5% | -23,4% | -38,3% | -0,48 | 0,32 | non promettente |
| C (venduto il quinto alto, comprato Bitcoin) | -87,0% | -65,8% | -75,0% | -1,25 | 0,10 | non promettente |

## La prova come è scritta
Vedi il file delle regole. Cancelli superati prima del calcolo: 208 lunedì tutti con almeno 20 monete; correlazione per rango fra TK e il rendimento composto delle stesse settimane, mediana 0,755 (soglia 0,90). Descrittivo, non decide: correlazione per rango di TK con il massimo giornaliero degli ultimi 30 giorni, mediana 0,17.

## Implementazione
`research/programma7/trecentoquarantaquattresima.py` (commit d02464f2, più una modifica non committata di 3 righe per riprendere dalle varianti già salvate); riusa dalla 317 la lettura delle candele orarie e del funding, dal pannello pieno i cinque giorni del 2022, dalla 332 il pannello 2018-2020. Controlli su dati inventati: `python3 -m research.programma7.trecentoquarantaquattresima prove` (passati). Serie e operazioni in `risultati_trecentoquarantaquattresima/`.

## Versioni provate
Tre, quelle dichiarate (A, B, C), più il controllo 2018-2020 della sola A. Registro: `research/trials/trecentoquarantaquattresima.csv`. C'è una riga `B_interrotta`: il primo giro è stato fermato dal limite di tempo della riga di comando durante l'esame di B. La sua nota dice «prima di salvare risultati» ed è sbagliata: le serie di B erano già salvate, mancava il verdetto. B è stata rifatta con lo stesso calcolo; A non è stata rifatta. Fra i due giri nel programma è cambiato solo il salto delle varianti già salvate.

## Risultati per variante e per anno
Le colonne netto e composto vengono dalle settimane; lordo, spese, funding e lati sono somme di valori giornalieri sul capitale di inizio giorno, quindi non tornano esattamente con il netto (il netto compone i giorni dentro la settimana). Il t e la probabilità sono solo sulla serie intera.

### Variante A

Totale: conto composto -29,4% (-8,3% l'anno composto), somma delle settimane -23,0% (media per 52 -5,8%), Sharpe -0,24, discesa più grande -43,8% (ai prezzi peggiori -82,9%), saldo finale 706 USDT da 1.000.
Esame: t robusto -0,56, probabilità che non sia fortuna 0,29. NON PROMETTENTE: netto non positivo; anni non positivi 2021; t robusto -0.56 sotto 3; probabilita' che non sia fortuna 0.29 sotto 0,80.

| anno | netto (somma) | composto | lordo | spese | funding | lato comprato | lato venduto | ricambio a settimana | operazioni | durata (giorni) | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -46,2% | -39,9% | -35,9% | +1,4% | +1,2% | +108,6% | -144,6% | 38,6% | 144 | 41 | 57% | +33,4% | -31,7% |
| 2022 | +19,8% | +20,8% | +21,2% | +1,2% | -0,2% | -49,0% | +68,8% | 32,8% | 279 | 48 | 44% | +28,2% | -27,7% |
| 2023 | +3,1% | +1,4% | +17,3% | +1,5% | -12,9% | +51,6% | -48,6% | 41,3% | 330 | 37 | 53% | +20,6% | -16,4% |
| 2024 | +0,2% | -4,0% | +2,3% | +1,3% | -1,8% | +20,8% | -21,7% | 36,0% | 256 | 51 | 46% | +28,2% | -32,1% |

Tutto: 1009 operazioni, vinte 49%, uscite {'rotazione': 957, 'chiusura finale': 32, 'cambio di lato': 10, 'moneta finita': 10}. Spese 5,4%, funding -13,7%, lordo +4,9%, lato comprato +132,0%, lato venduto -146,1%. Costo medio per USDT scambiato 0,070%.
Lati medi a fine giornata: comprato 0,47, venduto 0,47 del capitale; massimo venduto 1,26; posizioni massime 38.
Settimane peggiori: 2021-01-25 -13,4%, 2024-03-04 -12,2%, 2021-04-12 -10,7%, 2021-11-22 -8,9%, 2023-10-23 -8,2%. Giorni peggiori: 2021-01-28 -27,4%, 2021-01-29 -10,5%, 2021-04-16 -9,7%.
Operazioni peggiori: DOGEUSDT venduto 2021-01-25/2022-04-18 -455 USDT, XLMUSDT venduto 2021-01-04/2021-03-15 -102 USDT, AXSUSDT venduto 2021-05-24/2021-07-26 -95 USDT, TRBUSDT venduto 2023-09-11/2024-02-05 -87 USDT, FTMUSDT venduto 2021-03-29/2022-09-05 -74 USDT.
Conteggi: {'lunedì': 208, 'lunedì sotto 20 ammesse': 0, 'lunedì senza apertura o volume (monete)': 17, 'ordini senza filtri (minimo 5)': 545, 'regolamenti': 142983, 'sotto il minimo: ritocco': 3769, 'sotto il minimo: apertura': 246, 'sotto il minimo: apertura Bitcoin': 27, 'funding stimato (giorni-moneta)': 1, 'moneta finita': 10, 'regolamento senza ora (ultima chiusura)': 224, 'chiusura finale': 32}
Settimane positive 101 su 208; netto senza le 5 migliori -72,7%; senza le 5 peggiori +30,4%.

### Variante B

Totale: conto composto -23,4% (-6,4% l'anno composto), somma delle settimane -17,5% (media per 52 -4,4%), Sharpe -0,20, discesa più grande -38,3% (ai prezzi peggiori -47,9%), saldo finale 766 USDT da 1.000.
Esame: t robusto -0,48, probabilità che non sia fortuna 0,32. NON PROMETTENTE: netto non positivo; anni non positivi 2021; t robusto -0.48 sotto 3; probabilita' che non sia fortuna 0.32 sotto 0,80.

| anno | netto (somma) | composto | lordo | spese | funding | lato comprato | lato venduto | ricambio a settimana | operazioni | durata (giorni) | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -41,4% | -36,2% | -38,1% | +0,9% | +1,5% | +92,7% | -130,2% | 25,4% | 95 | 76 | 63% | +43,6% | -46,2% |
| 2022 | +18,5% | +19,4% | +18,5% | +0,6% | +0,6% | -51,7% | +70,2% | 17,2% | 142 | 104 | 46% | +34,0% | -40,4% |
| 2023 | +1,6% | +0,6% | +9,0% | +0,8% | -6,5% | +49,4% | -47,7% | 21,0% | 198 | 88 | 58% | +25,1% | -19,0% |
| 2024 | +3,7% | -0,0% | +4,5% | +0,9% | -1,4% | +22,1% | -19,8% | 23,5% | 208 | 87 | 50% | +37,3% | -35,2% |

Tutto: 643 operazioni, vinte 53%, uscite {'rotazione': 577, 'chiusura finale': 40, 'moneta finita': 13, 'cambio di lato': 13}. Spese 3,2%, funding -5,7%, lordo -6,1%, lato comprato +112,5%, lato venduto -127,5%. Costo medio per USDT scambiato 0,070%.
Lati medi a fine giornata: comprato 0,46, venduto 0,46 del capitale; massimo venduto 0,85; posizioni massime 53.
Settimane peggiori: 2021-04-12 -13,5%, 2024-11-11 -13,1%, 2021-02-01 -9,6%, 2021-11-22 -7,6%, 2023-12-11 -5,7%. Giorni peggiori: 2021-01-28 -13,9%, 2021-04-16 -10,2%, 2021-01-06 -10,1%.
Operazioni peggiori: DOGEUSDT venduto 2021-01-11/2022-05-02 -325 USDT, XLMUSDT venduto 2021-01-04/2021-04-05 -118 USDT, IOSTUSDT venduto 2021-01-18/2021-11-22 -100 USDT, AXSUSDT venduto 2021-05-24/2021-07-26 -93 USDT, OMGUSDT venduto 2021-01-04/2021-09-13 -70 USDT.
Conteggi: {'lunedì': 208, 'lunedì sotto 20 ammesse': 0, 'lunedì senza apertura o volume (monete)': 52, 'ordini senza filtri (minimo 5)': 882, 'regolamenti': 184947, 'sotto il minimo: ritocco': 4260, 'sotto il minimo: apertura': 847, 'sotto il minimo: apertura Bitcoin': 41, 'regolamento senza ora (ultima chiusura)': 256, 'moneta finita': 13, 'funding stimato (giorni-moneta)': 1, 'chiusura finale': 40}
Settimane positive 107 su 208; netto senza le 5 migliori -62,1%; senza le 5 peggiori +32,0%.

### Variante C

Totale: conto composto -65,8% (-23,5% l'anno composto), somma delle settimane -87,0% (media per 52 -21,7%), Sharpe -0,70, discesa più grande -75,0% (ai prezzi peggiori -84,6%), saldo finale 342 USDT da 1.000.
Esame: t robusto -1,25, probabilità che non sia fortuna 0,10. NON PROMETTENTE: netto non positivo; anni non positivi 2021,2023; t robusto -1.25 sotto 3; probabilita' che non sia fortuna 0.10 sotto 0,80.

| anno | netto (somma) | composto | lordo | spese | funding | lato comprato | lato venduto | ricambio a settimana | operazioni | durata (giorni) | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -125,9% | -74,7% | -126,5% | +0,8% | +6,9% | +16,8% | -137,2% | 22,4% | 41 | 45 | 39% | +14,8% | -36,5% |
| 2022 | +34,7% | +38,9% | +38,6% | +0,4% | -3,1% | -29,1% | +64,1% | 11,8% | 106 | 69 | 64% | +28,5% | -43,5% |
| 2023 | -3,0% | -5,0% | +9,8% | +0,6% | -12,1% | +39,9% | -42,9% | 17,1% | 136 | 40 | 51% | +16,7% | -25,0% |
| 2024 | +7,3% | +2,5% | +6,6% | +0,6% | +0,4% | +29,2% | -22,7% | 16,7% | 102 | 77 | 49% | +22,3% | -51,5% |

Tutto: 385 operazioni, vinte 53%, uscite {'rotazione': 365, 'chiusura finale': 17, 'moneta finita': 3}. Spese 2,4%, funding -7,9%, lordo -71,5%, lato comprato +56,9%, lato venduto -138,7%. Costo medio per USDT scambiato 0,068%.
Lati medi a fine giornata: comprato 0,36, venduto 0,42 del capitale; massimo venduto 1,29; posizioni massime 19.
Settimane peggiori: 2021-01-25 -24,9%, 2021-04-12 -14,6%, 2021-04-26 -12,8%, 2024-03-04 -11,7%, 2024-09-23 -9,8%. Giorni peggiori: 2021-01-28 -26,3%, 2021-04-16 -12,5%, 2021-01-29 -11,9%.
Operazioni peggiori: DOGEUSDT venduto 2021-01-25/2022-04-18 -340 USDT, XLMUSDT venduto 2021-01-04/2021-03-15 -98 USDT, OMGUSDT venduto 2021-01-04/2021-08-23 -51 USDT, LINKUSDT venduto 2021-01-04/2021-02-08 -44 USDT, MATICUSDT venduto 2021-04-26/2022-05-16 -42 USDT.
Conteggi: {'lunedì': 208, 'lunedì sotto 20 ammesse': 0, 'lunedì senza apertura o volume (monete)': 0, 'ordini senza filtri (minimo 5)': 152, 'regolamenti': 71882, 'sotto il minimo: ritocco': 2154, 'sotto il minimo: apertura': 307, 'funding stimato (giorni-moneta)': 1, 'moneta finita': 3, 'regolamento senza ora (ultima chiusura)': 111, 'chiusura finale': 17}
Settimane positive 104 su 208; netto senza le 5 migliori -132,4%; senza le 5 peggiori -13,1%.

corr fra varianti {'A': {'A': 1.0, 'B': 0.87, 'C': 0.38}, 'B': {'A': 0.87, 'B': 1.0, 'C': 0.29}, 'C': {'A': 0.38, 'B': 0.29, 'C': 1.0}}

## Controllo 2018-2020 a pronti (solo A; informa e non blocca)
Dal 2 aprile 2018 al 27 dicembre 2020, senza funding, costi e minimi di questa prova; il lato venduto a pronti è teorico. Somma +13,0%, conto composto +7,3%, Sharpe 0,23, discesa -35,2% (ai prezzi peggiori -44,0%), 732 operazioni.

| anno | settimane | somma | composto | lordo | spese | lato comprato | lato venduto | operazioni |
|---|---|---|---|---|---|---|---|---|
| 2018 | 40 | +32,4% | +36,8% | +34,3% | +1,0% | -18,7% | +52,0% | 109 |
| 2019 | 52 | -10,4% | -11,0% | -8,1% | +1,5% | -17,8% | +8,2% | 322 |
| 2020 | 51 | -9,0% | -11,8% | -7,7% | +1,5% | +51,1% | -60,4% | 301 |

## Sensibilità alle versioni vicine
Solo quelle dichiarate. A e B sono simili (correlazione settimanale 0,87), stesso segno ogni anno nella somma; C è diversa (0,38 con A) e peggiore. Nessuna variante cambia l'esito.

## Anomalie e possibili errori
1. DOGE venduto in A: -455 USDT su 1.000 (B -325, C -340). La settimana del 25 gennaio 2021 il quinto era di circa 6-7 monete (circa 7-8% ciascuna) e DOGE è salito di 3,2 volte in più della partenza; poi di nuovo nell'aprile 2021 (+333%). Il 29 gennaio 2021 il lato venduto a fine giornata arriva a circa 1,0 volte il capitale in A (massimo di tutto il periodo 1,26 in A, 1,29 in C): il tetto del 10% vale solo al lunedì, come da regole.
2. Per lo stesso motivo nel 2021 la somma delle settimane di A (-46,2%) è 10 punti sotto la somma dei giorni (-35,7%): quasi tutto (9 punti) viene da una sola settimana.
3. La liquidazione e il margine richiesto non sono simulati; ai prezzi peggiori del giorno (tutti insieme) la discesa di A è -82,9%.
4. Minimi: in A 3.769 ritocchi e 246 aperture saltati, 27 aperture di Bitcoin; in B 4.260, 847 e 41. Il conto da 1.000 USDT segue quindi i pesi voluti solo in parte.
5. Monete senza filtri nel file di Binance (in genere tolte dalla quotazione): minimo 5 USDT senza passo (545 ordini in A).
6. Regolamenti di funding senza la candela oraria, valutati all'ultima chiusura: 224 su circa 143.000 in A. Un giorno-moneta con funding stimato.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
Nessun controllo indipendente del codice; nessun ritardo di esecuzione né confronto a caso (le regole non li chiedono); 2025-2026 non aperto; dei test del repository sono stati lanciati solo `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 70 passati e 1 fallito, per i file `operazioni_*` della prova 343 (in corso in parallelo), non per questa prova.

## Letture delle regole scelte
I nove punti di «Chiuso prima del calcolo». In più, nel programma: a parità di TK decide l'ordine di volume; le monete che smettono di avere volume si chiudono all'ultima chiusura; un lunedì senza apertura o volume la posizione resta com'è.
