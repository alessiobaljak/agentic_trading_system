# Prova 336 — il giorno nero: risultati (periodo di sviluppo 2021-2024 e controllo 2018-2020)

### Riepilogo

**Non promettente.** Nessuna delle tre varianti passa l'esame da sola e nessuna passa come compagna, con nessuna delle tre basi. Nessuna va verso il periodo chiuso. Il 2025-2026 non è stato letto.

| variante | netto 2021-2024 (somma / composto) | anni negativi | t robusto | probabilità | 2018-2020 composto | compagna |
|---|---|---|---|---|---|---|
| A | +24.3% / +18.5% | 2022, 2024 | 0.61 | 0.73 | -11.7% | no |
| B | +35.5% / +37.0% | 2022, 2024 | 1.25 | 0.91 | non calcolabile | no |
| C | -16.6% / -17.4% | 2021, 2024 | -0.66 | 0.25 | +30.7% | no |

### La prova come è scritta e scala di tempo

Regole: `research/programma7/TRECENTOTRENTASEIESIMA.md`, con «Chiuso prima del calcolo» (commit 0d487d0). Citazioni:

* «**Giorno nero** d: la mediana dei rendimenti semplici (chiusura su chiusura) delle monete dell'universo è **−7% o meno**»; «Si prendono le **10** con lo scarto più basso»; «almeno 4 giorni dall'ultimo giorno nero usato».
* «**A**: acquisto a mercato all'apertura di d+1, 50% del capitale in parti uguali sulle 10, vendita del perpetuo sul Bitcoin per lo stesso valore. Uscita all'apertura di d+4.»
* «**B**: stesse 10 monete; ordine limite d'acquisto al 3% sotto la chiusura di d, valido dalle 00:00 alle 24:00 di d+1 [...] Uscita all'apertura di d+4.»
* «**C**: come A, uscita all'apertura di d+2.»

Scala: giornaliera (la B usa le candele orarie per il riempimento).

### Implementazione

* Codice: `research/programma7/trecentotrentaseiesima.py` (non ancora salvato in git; HEAD al calcolo 0d487d0). Uso: `python3 -W ignore -m research.programma7.trecentotrentaseiesima` (circa 1 minuto; seme 305 per il confronto col caso delle compagne, la strategia non ha estrazioni).
* Risultati in `research/programma7/risultati_trecentotrentaseiesima/`: `misure.json`, `cancello.json`, `settimane_<variante>.csv.gz` (208 righe), `operazioni_<variante>.csv.gz`, e i file `controllo_*` (2018-2020 e controlli).
* Cancello superato: giorni neri 43/33/10/19 e panieri 32/25/10/14; nel 2018-2020 52/18/23 e 33/14/20.
* Verifiche: ricalcolo a parte dei panieri della A senza passi (scarto medio 0,01 punti di capitale a paniere, massimo 0,83: passi e residuo del Bitcoin); funding per regolamenti uguale al funding del pannello su 545 entrate; serie tutte entro il 31 dicembre 2024; `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 54 passati.

### Varianti provate

Tre (A, B, C), più nessuna. Registro: `research/trials/trecentotrentaseiesima.csv` (tre righe).

### Risultati

Tutti i valori in punti percentuali del capitale (somma delle settimane, salvo «composto»). «Spese» e «funding» sono costi: funding negativo vuol dire incassato. Vincita, perdita, netto e lordo medi sono per paniere, sul capitale del momento.

#### Variante A (a mercato, 3 giorni)

| anno | netto somma | netto composto | lordo | spese | funding | gamba Bitcoin | panieri | entrate | durata (giorni) | vinte % | vincita media | perdita media | netto medio | peggiore | peggiore ai prezzi peggiori |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | -22.6 | -22.1 | -18.4 | 4.2 | +0.00 | +19.5 | 33 | 330 | 3.00 | 36 | +3.21 | -2.92 | -0.69 | -7.4 | -11.6 |
| 2019 | -1.5 | -2.2 | +0.3 | 1.8 | +0.00 | -1.3 | 14 | 140 | 3.00 | 43 | +2.46 | -2.03 | -0.11 | -9.3 | -9.9 |
| 2020 | +15.4 | +15.9 | +18.0 | 2.7 | +0.00 | -44.0 | 20 | 200 | 3.00 | 55 | +2.58 | -1.43 | +0.77 | -2.6 | -8.2 |
| 2018-2020 | -8.7 | -11.7 | -0.1 | 8.7 | +0.00 | -25.8 | 67 | 670 | 3.00 | 43 | +2.81 | -2.38 | -0.13 | -9.3 | -11.6 |
| 2021 | +48.0 | +55.8 | +51.1 | 4.1 | -1.04 | -33.0 | 32 | 319 | 3.00 | 59 | +4.07 | -2.24 | +1.50 | -5.5 | -17.0 |
| 2022 | -13.2 | -14.8 | -12.9 | 3.1 | -2.91 | +8.5 | 25 | 249 | 3.00 | 52 | +2.33 | -3.64 | -0.54 | -17.3 | -25.2 |
| 2023 | +8.8 | +9.0 | +10.1 | 1.3 | -0.06 | -9.7 | 10 | 100 | 3.00 | 60 | +2.19 | -1.07 | +0.88 | -1.9 | -6.6 |
| 2024 | -19.3 | -18.1 | -17.7 | 1.8 | -0.14 | +3.4 | 14 | 140 | 3.00 | 36 | +1.68 | -3.08 | -1.38 | -4.8 | -17.1 |
| 2021-2024 | +24.3 | +18.5 | +30.5 | 10.3 | -4.15 | -30.7 | 81 | 808 | 3.00 | 53 | +3.00 | -2.76 | +0.30 | -17.3 | -25.2 |

* 2018-2020: Sharpe su 52 settimane -0.19; discesa più grande -33.6%, ai prezzi peggiori -37.2%; conto finale 883 USDT; settimana peggiore -9.3%; uscite regolari 668, all'ultima chiusura 2; sotto il minimo 0; Bitcoin scoperto medio 0.5% del capitale, massimo 1.6%.
  * Cinque panieri peggiori (netto / ai prezzi peggiori): 2019-10-23 -9.3% / -9.9%; 2018-02-18 -7.4% / -10.9%; 2018-08-08 -5.4% / -5.3%; 2018-01-30 -5.3% / -8.9%; 2018-12-05 -4.4% / -8.5%.
* 2021-2024: Sharpe su 52 settimane 0.31; discesa più grande -32.7%, ai prezzi peggiori -39.2%; conto finale 1185 USDT; settimana peggiore -17.3%; uscite regolari 807, all'ultima chiusura 1; sotto il minimo 2; Bitcoin scoperto medio 1.4% del capitale, massimo 4.2%.
  * Cinque panieri peggiori (netto / ai prezzi peggiori): 2022-05-09 -17.3% / -25.2%; 2021-05-19 -5.5% / -15.6%; 2022-01-21 -5.1% / -12.0%; 2024-04-12 -4.8% / -17.1%; 2024-12-18 -4.7% / -11.0%.

#### Variante B (ordine limite al 3% sotto, 3 giorni)

| anno | netto somma | netto composto | lordo | spese | funding | gamba Bitcoin | panieri | entrate | durata (giorni) | vinte % | vincita media | perdita media | netto medio | peggiore | peggiore ai prezzi peggiori |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2021 | +43.8 | +51.5 | +45.2 | 2.6 | -1.09 | -30.2 | 29 | 246 | 2.82 | 66 | +3.27 | -1.83 | +1.51 | -5.4 | -16.4 |
| 2022 | -4.3 | -5.5 | -5.3 | 1.5 | -2.56 | +10.6 | 23 | 150 | 2.72 | 61 | +1.49 | -2.81 | -0.19 | -10.7 | -16.3 |
| 2023 | +1.6 | +1.6 | +2.0 | 0.4 | +0.02 | -1.3 | 9 | 41 | 2.63 | 67 | +0.54 | -0.56 | +0.18 | -0.8 | -4.8 |
| 2024 | -5.5 | -5.8 | -4.5 | 1.1 | -0.10 | +6.0 | 13 | 108 | 2.88 | 46 | +1.70 | -2.25 | -0.43 | -3.8 | -16.6 |
| 2021-2024 | +35.5 | +37.0 | +37.4 | 5.6 | -3.74 | -14.9 | 74 | 545 | 2.78 | 61 | +2.14 | -2.11 | +0.48 | -10.7 | -16.6 |

* 2018-2020: non calcolabile (mancano le ore).
* 2021-2024: Sharpe su 52 settimane 0.62; discesa più grande -18.7%, ai prezzi peggiori -24.1%; conto finale 1370 USDT; settimana peggiore -10.8%; uscite regolari 544, all'ultima chiusura 1; sotto il minimo 2; Bitcoin scoperto medio 1.2% del capitale, massimo 6.1%.
  * Cinque panieri peggiori (netto / ai prezzi peggiori): 2022-05-09 -10.7% / -14.8%; 2021-05-19 -5.4% / -16.1%; 2022-01-21 -4.3% / -11.4%; 2024-04-12 -3.8% / -16.6%; 2024-08-02 -3.2% / -13.7%.

#### Variante C (a mercato, 1 giorno)

| anno | netto somma | netto composto | lordo | spese | funding | gamba Bitcoin | panieri | entrate | durata (giorni) | vinte % | vincita media | perdita media | netto medio | peggiore | peggiore ai prezzi peggiori |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | -1.1 | -1.9 | +3.1 | 4.3 | +0.00 | -1.4 | 33 | 330 | 1.00 | 48 | +1.89 | -1.84 | -0.03 | -5.1 | -11.6 |
| 2019 | +0.7 | +0.5 | +2.5 | 1.8 | +0.00 | -6.2 | 14 | 140 | 1.00 | 50 | +1.19 | -1.09 | +0.05 | -1.9 | -5.0 |
| 2020 | +28.8 | +32.6 | +31.4 | 2.6 | +0.00 | -21.4 | 20 | 200 | 1.00 | 75 | +2.26 | -1.02 | +1.44 | -2.3 | -8.1 |
| 2018-2020 | +28.3 | +30.7 | +37.1 | 8.7 | +0.00 | -29.0 | 67 | 670 | 1.00 | 57 | +1.91 | -1.52 | +0.42 | -5.1 | -11.6 |
| 2021 | -3.0 | -4.0 | -0.0 | 4.0 | -0.99 | -18.8 | 32 | 318 | 1.00 | 47 | +1.97 | -1.90 | -0.09 | -5.4 | -16.9 |
| 2022 | +2.5 | +1.9 | +4.6 | 3.1 | -1.00 | +1.3 | 25 | 248 | 1.00 | 64 | +1.18 | -1.82 | +0.10 | -7.3 | -16.6 |
| 2023 | +4.4 | +4.4 | +5.6 | 1.3 | -0.06 | -5.5 | 10 | 100 | 1.00 | 60 | +1.03 | -0.44 | +0.44 | -0.7 | -4.8 |
| 2024 | -20.5 | -19.2 | -18.9 | 1.7 | -0.09 | -1.0 | 14 | 140 | 1.00 | 36 | +1.84 | -3.30 | -1.46 | -7.1 | -17.0 |
| 2021-2024 | -16.6 | -17.4 | -8.6 | 10.1 | -2.15 | -23.9 | 81 | 806 | 1.00 | 52 | +1.52 | -2.06 | -0.20 | -7.3 | -17.0 |

* 2018-2020: Sharpe su 52 settimane 0.92; discesa più grande -13.8%, ai prezzi peggiori -20.3%; conto finale 1307 USDT; settimana peggiore -5.1%; uscite regolari 668, all'ultima chiusura 2; sotto il minimo 0; Bitcoin scoperto medio 0.5% del capitale, massimo 1.6%.
  * Cinque panieri peggiori (netto / ai prezzi peggiori): 2018-12-05 -5.1% / -8.5%; 2018-02-04 -4.2% / -11.6%; 2018-11-19 -2.9% / -6.4%; 2018-08-13 -2.7% / -3.2%; 2018-03-06 -2.6% / -6.3%.
* 2021-2024: Sharpe su 52 settimane -0.37; discesa più grande -26.3%, ai prezzi peggiori -31.0%; conto finale 826 USDT; settimana peggiore -7.3%; uscite regolari 806, all'ultima chiusura 0; sotto il minimo 4; Bitcoin scoperto medio 2.3% del capitale, massimo 6.9%.
  * Cinque panieri peggiori (netto / ai prezzi peggiori): 2022-11-08 -7.3% / -16.6%; 2024-04-12 -7.1% / -17.0%; 2021-04-18 -5.4% / -8.1%; 2021-12-04 -4.9% / -7.1%; 2024-12-18 -4.2% / -8.6%.

#### Riempimenti della B

| anno | ordini validi | riempiti | % | giorni senza alcun riempimento |
| --- | --- | --- | --- | --- |
| 2021 | 319 | 246 | 77 | 3 |
| 2022 | 249 | 150 | 60 | 2 |
| 2023 | 100 | 41 | 41 | 1 |
| 2024 | 140 | 108 | 77 | 1 |

In tutto 545 riempiti, 262 non riempiti, 1 senza ore, 2 sotto il minimo. Panieri con monete ma senza vendita di Bitcoin: 0.

### Controlli scritti prima (non sono varianti)


| prova | panieri | netto somma | netto composto | netto medio a paniere | lordo medio a paniere | netto per dollaro comprato | vinte % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A (giorni neri) | 81 | +24.3 | +18.5 | +0.30 | +0.38 | +0.61 | 53 |
| 1. giorni normali | 272 | -44.4 | -41.0 | -0.16 | -0.05 | -0.33 | 46 |
| 2. tutto l'universo nei giorni neri | 81 | +37.0 | +38.7 | +0.46 | +0.56 | +0.91 | 54 |
| 3. un giorno di ritardo | 81 | +45.9 | +46.5 | +0.55 | +0.63 | +1.11 | 59 |

Netto medio a paniere per anno (2021, 2022, 2023, 2024):

* A: +1.50, -0.54, +0.88, -1.38
* normali: +0.42, -0.56, -0.06, -0.44
* mercato intero: +1.73, -0.54, +0.76, -0.90
* ritardo: +1.54, -0.64, +0.32, +0.59

Lettura: nei giorni normali lo stesso paniere perde (il guadagno della A non si vede fuori dai giorni neri). Comprare tutto l'universo nei giorni neri rende a paniere **più** della A: secondo la frase scritta nelle regole, quel che c'è è il rimbalzo delle altre monete sul Bitcoin e non la scelta delle più cadute (il controllo 2 è senza minimi né passi, quindi con copertura esatta). Con un giorno di ritardo il risultato non peggiora (è più alto). I controlli sono informativi.

4. Panieri peggiori: vedi le righe sopra. Il peggiore è il 9 maggio 2022 (nel paniere LUNA, chiusa all'ultima chiusura con scambi, quasi a zero).

5. 2018-2020: la A perde sul conto composto, la C guadagna (quasi tutto nel 2020). Quindi la A non soddisfa la condizione, la C sì, la B no (punto 9).

### Compagna di F5 (80% base, 20% variante, ogni lunedì)

Criteri: (a) Sharpe almeno +0,10; (b) discesa non peggiore; (c) non più anni negativi; (d) meglio della base con il 20% di Bitcoin; (e) guadagno di Sharpe oltre il 95° percentile del caso.

| variante | base | a | b | c | d | e | Sharpe base / miscela / base+Bitcoin | guadagno di Sharpe (95° del caso) | discesa base / miscela | correlazione |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | F5 | no | sì | sì | no | no | 2.04 / 2.07 / 2.20 | +0.034 (+0.049) | -40.5% / -33.5% | -0.06 |
| A | F5T | no | sì | sì | no | no | 2.19 / 2.22 / 2.32 | +0.035 (+0.040) | -33.7% / -27.8% | -0.09 |
| A | G1 | no | sì | sì | no | no | 1.79 / 1.82 / 1.93 | +0.027 (+0.045) | -43.8% / -36.8% | -0.02 |
| B | F5 | no | sì | sì | no | no | 2.04 / 2.09 / 2.20 | +0.046 (+0.059) | -40.5% / -33.2% | -0.03 |
| B | F5T | no | sì | sì | no | no | 2.19 / 2.23 / 2.32 | +0.041 (+0.049) | -33.7% / -27.6% | -0.06 |
| B | G1 | no | sì | sì | no | no | 1.79 / 1.84 / 1.93 | +0.042 (+0.057) | -43.8% / -36.6% | +0.01 |
| C | F5 | no | sì | sì | no | sì | 2.04 / 2.04 / 2.20 | -0.005 (-0.011) | -40.5% / -32.7% | -0.17 |
| C | F5T | no | sì | sì | no | sì | 2.19 / 2.19 / 2.32 | +0.004 (-0.009) | -33.7% / -27.6% | -0.23 |
| C | G1 | no | sì | sì | no | no | 1.79 / 1.78 / 1.93 | -0.012 (-0.011) | -43.8% / -36.1% | -0.13 |

Nella C il criterio (e) risulta «sì» con un guadagno di Sharpe nullo o negativo, perché anche il 95° percentile del caso è negativo: non è un merito.

#### I tre gruppi di settimane della base F5 (media settimanale della variante, zeri compresi)

| variante | gruppo | settimane (con operazioni) | media | somma | 2021 | 2022 | 2023 | 2024 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | F5 sotto -5% | 21 (9) | +0.35 | +7.3 | -0.21 (6) | +2.21 (5) | +0.16 (3) | -0.42 (7) |
| A | F5 da -5% a sotto 0 | 57 (20) | +0.14 | +7.7 | +0.77 (9) | -0.41 (17) | +0.34 (21) | +0.05 (10) |
| A | F5 da 0 in su | 130 (64) | +0.07 | +9.2 | +1.14 (37) | -0.58 (30) | +0.04 (28) | -0.48 (35) |
| B | F5 sotto -5% | 21 (8) | +0.20 | +4.2 | -0.27 (6) | +2.06 (5) | +0.23 (3) | -0.74 (7) |
| B | F5 da -5% a sotto 0 | 57 (18) | +0.13 | +7.2 | +0.64 (9) | -0.20 (17) | +0.02 (21) | +0.44 (10) |
| B | F5 da 0 in su | 130 (61) | +0.19 | +24.2 | +1.07 (37) | -0.37 (30) | +0.02 (28) | -0.14 (35) |
| C | F5 sotto -5% | 21 (7) | +0.29 | +6.0 | -0.17 (6) | +0.39 (5) | -0.01 (3) | +0.73 (7) |
| C | F5 da -5% a sotto 0 | 57 (17) | +0.07 | +4.2 | +0.03 (9) | -0.01 (17) | +0.09 (21) | +0.23 (10) |
| C | F5 da 0 in su | 130 (52) | -0.21 | -26.8 | -0.06 (37) | +0.03 (30) | +0.09 (28) | -0.80 (35) |

Nel primo gruppo la media è positiva per tutte e tre (quindi non è quello il motivo del no), ma per A e B è fatta dal 2022 e dal 2023, con 2021 e 2024 negativi.

### Variante migliore e sensibilità alle varianti vicine

La B ha il risultato migliore nel 2021-2024 (netto e Sharpe), ma è negativa nel 2022 e nel 2024, ha t 1,25 e non ha il conto del 2018-2020. Le vicine non la confermano: la C (uscita dopo un giorno) è negativa nel 2021-2024 e positiva nel 2018-2020; la A fa il contrario. Il segno dipende dalla durata e dal periodo. Probabilità alta con t basso (B): sono due condizioni diverse, e servono tutte.

### Anomalie e possibili errori di motore o dati

* Nessun errore di motore o dati trovato.
* 246 entrate su 810 sono di monete senza riga nel file dei filtri (tolte dal listino): minimo 5 USDT e nessun passo, come scritto.
* Il Bitcoin al passo di 0,001 lascia uno scoperto fino al 4% (A), 6% (B) e 7% (C) del capitale: il conto non è del tutto coperto.
* LUNA nel maggio 2022 pesa da sola molto sul 2022 della A e della B (il paniere perde il 17% e l'11% del capitale).
* 2018-2020: le uscite all'ultima chiusura sono 2 per variante; le candele a pronti non hanno massimi e minimi veri, quindi «ai prezzi peggiori» in quegli anni usa il più alto e il più basso fra apertura e chiusura: è ottimista.

### Varianti non previste che proporrei (non eseguite)

Nessuna: qualunque ritocco scelto ora nascerebbe dai risultati appena visti.

### Domande aperte

Nessuna che cambi il verdetto.

### Letture delle regole che ho dovuto scegliere

Oltre agli undici punti di «Chiuso prima del calcolo»:

1. Il no del primo gruppo («se nel primo gruppo la strategia non guadagna in media») vale per le tre basi: i gruppi sono quelli di F5.
2. Ai prezzi peggiori: per ogni giorno tenuto, minimi delle monete e massimo del Bitcoin insieme, contro il massimo raggiunto dal conto alle aperture; il giorno d'uscita conta solo l'apertura; nella B il primo giorno usa il minimo di tutto il giorno.
3. Controllo 2: senza minimi né passi anche sul Bitcoin. Controlli 1 e 3: con minimi e passi, come la A.
4. Ultimo giorno di segnale: quello che esce entro l'apertura del lunedì dopo l'ultima settimana (nessun paniere al limite).
5. Scarto del Bitcoin 0,01%, di SOL 0,01%, delle altre 0,02%; Ether non si compra mai.
6. B: il funding del Bitcoin nel giorno della vendita conta solo i regolamenti dopo l'ora della vendita; durata dal riempimento all'uscita.
7. Il conto «a mercato» di un paniere usa il capitale all'apertura di d+1; i panieri non si sovrappongono mai.
8. Nella riga «netto medio» e «vinte» l'operazione è il paniere con la copertura; i giorni senza nessuna moneta comprata non sono operazioni.

Nota di trasparenza: in verifica ho visto, in `research/vault/aperture.json`, la probabilità d'esame di due altre prove (205 e 223). Non l'ho usata.
