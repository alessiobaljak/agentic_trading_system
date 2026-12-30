# Prova 337 — le monete adolescenti contro le veterane: risultati

30 dicembre 2026. Solo periodo di sviluppo (fino al 2024) e anni vecchi a pronti. Il 2025-2026 non è stato toccato.

### Riepilogo
**Non promettente.** Nessuna delle tre varianti passa l'esame da sola (netto 2021-2024 negativo per tutte; t robusto fra -0,6 e 0,0) e nessuna passa come compagna di F5, F5 con la tendenza o G1.
La meno peggio è la B (somma -1.8%, composto -11.2%). Il 2021 pesa molto: A -35.7%, B -36.6%, C -85.0% (somma).
Anni vecchi: A composto -10.8%, C +26.2%. Verso il periodo chiuso non va niente.

| variante | esito in vigore | t robusto | probabilità | conto finale 2021-24 (da 1.000) | costo medio a settimana % |
|---|---|---|---|---|---|
| A | NON PROMETTENTE: netto non positivo; anni non positivi 2021,2024; t robusto -0.16 sotto 3; probabilita' che non sia fortuna 0.44 sotto 0,80 | -0.16 | 0.44 | 831 USDT | 0.010 |
| B | NON PROMETTENTE: netto non positivo; anni non positivi 2021; t robusto -0.04 sotto 3; probabilita' che non sia fortuna 0.48 sotto 0,80 | -0.04 | 0.48 | 888 USDT | 0.009 |
| C | NON PROMETTENTE: netto non positivo; anni non positivi 2021,2022; t robusto -0.63 sotto 3; probabilita' che non sia fortuna 0.26 sotto 0,80 | -0.63 | 0.26 | 535 USDT | 0.006 |

### La prova come è scritta (citata) e scala di tempo
File `research/programma7/TRECENTOTRENTASETTESIMA.md`, commit `c93a17c`. «**Adolescenti**: età da 181 a 730 giorni. **Veterane**: oltre 730 giorni. Meno di 181: fuori.»
«**A** (la principale): vendute tutte le adolescenti, comprate tutte le veterane, metà capitale per lato, parti uguali dentro il lato, peso massimo 10% per moneta.»
«**B**: come A, con i due lati scalati perché abbiano lo stesso beta verso il Bitcoin (90 giorni prima), lordo sempre 1.» «**C**: vendute le adolescenti, comprato il Bitcoin per lo stesso valore.»
«Entrate e uscite all'apertura del lunedì (00:00 UTC), a mercato; si scambia solo la differenza, con banda: una posizione si ritocca se si è scostata di oltre un quarto dal peso voluto.»
«Conto da 1.000 USDT, lordo 1. Minimi veri di Binance, quantità in giù; sotto il minimo si salta e si conta.» Più i punti di «Chiuso prima del calcolo». Scala: settimana.

### Implementazione
`research/programma7/trecentotrentasettesima.py` (non committato; HEAD al calcolo 0d487d0). Dati: `pannello_pieno.sviluppo()`, `eta_monete_binance.csv`, pannello 2017-2020 di `trecentotrentaduesima.py`; esame `asticella.esame` con le sole serie della prova; compagna `trecentocinquesima.compagna`.
Uscite in `research/programma7/risultati_trecentotrentasettesima/`. Riproduzione: `python3 -W ignore -m research.programma7.trecentotrentasettesima` (seme 337; chi riproduce non aggiunge righe). `tests/test_vault.py`: 4 test superati.

### Conteggi
| anno | adolescenti mediana (minimo) | veterane mediana (minimo) | settimane in contanti A-B / C | senza le correzioni dei nomi (adolescenti; veterane) |
|---|---|---|---|---|
| 2019 | 77 (38) | 16 (0) | 11 / 0 |  |
| 2020 | 31 (22) | 63 (51) | 0 / 0 |  |
| 2021 | 43 (11) | 46 (32) | 0 / 0 | 45 (11); 43 (31) |
| 2022 | 43 (25) | 55 (48) | 0 / 0 | 45 (25); 53 (46) |
| 2023 | 20 (14) | 77 (74) | 0 / 0 | 20 (15); 76 (73) |
| 2024 | 22 (14) | 64 (53) | 0 / 0 | 22 (15); 64 (53) |

La A negli anni vecchi è attiva dal 2019-09-16. Senza le correzioni dei nomi i numeri del 2021-2024 coincidono con il punto 11 delle regole; con i punti 2 e 3 applicati cambiano di 1-4 monete. Il punto 11 veniva dalla mia verifica, che non le applicava: ho seguito i punti 2 e 3.

### Varianti provate
Tre (A, B, C), tutte riportate; registro `research/trials/trecentotrentasettesima.csv` (3 righe). Nessuna variante in più. Ritardo, età a caso e anni vecchi sono i controlli scritti.

### Risultati
Percentuali sul conto di inizio settimana. «Somma» = somma delle settimane; «composto» = conto composto. Funding positivo = pagato. La discesa ai prezzi peggiori di un anno è misurata dal massimo di tutto il periodo fino a lì; negli anni vecchi il pannello non ha massimi e minimi veri (solo apertura e chiusura).

| variante | periodo | somma % | composto % | lordo % | spese % | funding pagato % | lato comprato % | lato venduto % | Sharpe 52 sett. | discesa % | discesa ai prezzi peggiori % | settimana peggiore % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2019 | -8.5 | -8.4 | -8.2 | 0.3 | +0.0 | -14.4 | +5.9 | -1.46 | -10.4 | -13.7 | -3.9 |
| A | 2020 | -1.0 | -2.6 | -0.4 | 0.7 | +0.0 | +64.0 | -65.1 | -0.06 | -26.7 | -32.6 | -7.1 |
| A | 2019-20 | -9.5 | -10.8 | -8.5 | 1.0 | +0.0 | +49.7 | -59.2 | -0.40 | -26.7 | -32.6 | -7.1 |
| A | 2021 | -35.7 | -34.7 | -33.2 | 0.5 | +1.9 | +96.1 | -131.8 | -0.99 | -37.7 | -52.9 | -19.8 |
| A | 2022 | +26.9 | +29.5 | +29.1 | 0.3 | +1.9 | -47.6 | +74.5 | 1.93 | -6.5 | -40.6 | -4.2 |
| A | 2023 | +2.4 | +1.5 | -0.1 | 0.5 | -3.0 | +37.0 | -34.6 | 0.18 | -12.4 | -32.8 | -4.4 |
| A | 2024 | -0.7 | -3.3 | -1.5 | 0.6 | -1.4 | +13.8 | -14.5 | -0.03 | -15.5 | -38.0 | -7.4 |
| A | 2021-24 | -7.1 | -16.9 | -5.8 | 2.0 | -0.6 | +99.2 | -106.4 | -0.08 | -37.7 | -52.9 | -19.8 |
| B | 2021 | -36.6 | -35.4 | -33.8 | 0.5 | +2.3 | +96.6 | -133.2 | -1.00 | -38.0 | -55.4 | -20.5 |
| B | 2022 | +24.6 | +26.6 | +26.7 | 0.4 | +1.8 | -47.1 | +71.7 | 1.83 | -6.3 | -40.8 | -4.1 |
| B | 2023 | +3.9 | +3.3 | +1.6 | 0.5 | -2.8 | +36.7 | -32.9 | 0.34 | -11.6 | -33.9 | -4.1 |
| B | 2024 | +6.4 | +5.0 | +6.6 | 0.6 | -0.4 | +18.0 | -11.6 | 0.37 | -13.6 | -38.3 | -5.2 |
| B | 2021-24 | -1.8 | -11.2 | +1.1 | 2.0 | +0.9 | +104.2 | -106.0 | -0.02 | -38.0 | -55.4 | -20.5 |
| C | 2019 | +9.4 | +8.3 | +9.6 | 0.2 | +0.0 | -15.4 | +24.8 | 0.75 | -15.4 | -16.6 | -4.3 |
| C | 2020 | +21.6 | +16.5 | +22.1 | 0.5 | +0.0 | +84.0 | -62.4 | 0.62 | -43.4 | -44.9 | -13.7 |
| C | 2019-20 | +31.0 | +26.2 | +31.7 | 0.7 | +0.0 | +68.6 | -37.6 | 0.64 | -43.4 | -44.9 | -13.7 |
| C | 2021 | -85.0 | -61.4 | -87.8 | 0.4 | -3.2 | +15.5 | -100.5 | -1.97 | -63.6 | -71.6 | -18.6 |
| C | 2022 | -4.7 | -6.1 | -2.1 | 0.1 | +2.5 | -42.7 | +37.9 | -0.27 | -23.8 | -70.3 | -9.7 |
| C | 2023 | +17.5 | +16.7 | +18.4 | 0.3 | +0.6 | +46.2 | -28.7 | 0.85 | -13.8 | -69.4 | -6.0 |
| C | 2024 | +28.4 | +26.4 | +27.9 | 0.4 | -0.8 | +40.0 | -11.6 | 0.90 | -16.1 | -63.5 | -7.8 |
| C | 2021-24 | -43.9 | -46.5 | -43.6 | 1.2 | -0.9 | +59.0 | -102.9 | -0.36 | -68.8 | -71.6 | -18.6 |

Operazioni (dall'apertura alla chiusura completa di una moneta su un lato; anno di entrata; percentuali sul valore di entrata):

| variante | periodo | entrate | durata media (giorni) | vinte % | vincita media % | perdita media % | operazione peggiore sul conto % | uscite |
|---|---|---|---|---|---|---|---|---|
| A | 2019 | 218 | 118 | 53 | +38.4 | -49.9 | -5.5 | uscita dalla lista 130, cambio di lato 58, fine periodo 28, moneta tolta 2 |
| A | 2020 | 244 | 67 | 52 | +40.2 | -40.4 | -7.9 | uscita dalla lista 184, fine periodo 47, moneta tolta 8, cambio di lato 5 |
| A | 2019-20 | 462 | 91 | 52 | +39.3 | -44.8 | -7.9 | uscita dalla lista 314, fine periodo 75, cambio di lato 63, moneta tolta 10 |
| A | 2021 | 168 | 331 | 55 | +83.7 | -68.6 | -15.4 | uscita dalla lista 121, cambio di lato 33, fine periodo 8, moneta tolta 6 |
| A | 2022 | 193 | 151 | 48 | +46.2 | -33.3 | -3.7 | uscita dalla lista 162, cambio di lato 22, fine periodo 8, moneta tolta 1 |
| A | 2023 | 229 | 92 | 56 | +44.3 | -24.6 | -10.8 | uscita dalla lista 207, fine periodo 11, cambio di lato 10, moneta tolta 1 |
| A | 2024 | 232 | 59 | 40 | +32.0 | -23.9 | -3.0 | uscita dalla lista 169, fine periodo 61, cambio di lato 2 |
| A | 2021-24 | 822 | 145 | 49 | +50.9 | -34.5 | -15.4 | uscita dalla lista 659, fine periodo 88, cambio di lato 67, moneta tolta 8 |
| B | 2021 | 168 | 331 | 55 | +86.9 | -67.2 | -16.5 | uscita dalla lista 121, cambio di lato 33, fine periodo 8, moneta tolta 6 |
| B | 2022 | 193 | 151 | 48 | +46.3 | -33.2 | -2.9 | uscita dalla lista 162, cambio di lato 22, fine periodo 8, moneta tolta 1 |
| B | 2023 | 240 | 93 | 55 | +43.3 | -25.7 | -12.4 | uscita dalla lista 217, fine periodo 12, cambio di lato 10, moneta tolta 1 |
| B | 2024 | 241 | 58 | 42 | +33.1 | -22.6 | -1.8 | uscita dalla lista 178, fine periodo 61, cambio di lato 2 |
| B | 2021-24 | 842 | 144 | 50 | +51.1 | -33.9 | -16.5 | uscita dalla lista 678, fine periodo 89, cambio di lato 67, moneta tolta 8 |
| C | 2019 | 195 | 94 | 72 | +40.1 | -83.0 | -5.5 | uscita dalla lista 188, fine periodo 7 |
| C | 2020 | 86 | 73 | 36 | +24.2 | -58.1 | -7.4 | uscita dalla lista 66, fine periodo 19, moneta tolta 1 |
| C | 2019-20 | 281 | 88 | 61 | +37.2 | -70.6 | -7.4 | uscita dalla lista 254, fine periodo 26, moneta tolta 1 |
| C | 2021 | 56 | 265 | 45 | +45.8 | -90.4 | -11.5 | uscita dalla lista 52, moneta tolta 3, fine periodo 1 |
| C | 2022 | 44 | 176 | 68 | +34.7 | -47.3 | -3.6 | uscita dalla lista 43, moneta tolta 1 |
| C | 2023 | 66 | 75 | 56 | +13.4 | -55.8 | -14.2 | uscita dalla lista 63, fine periodo 3 |
| C | 2024 | 80 | 82 | 57 | +20.5 | -30.9 | -2.2 | uscita dalla lista 48, fine periodo 32 |
| C | 2021-24 | 246 | 139 | 56 | +26.3 | -56.8 | -14.2 | uscita dalla lista 206, fine periodo 36, moneta tolta 4 |

#### Come compagna (80% base, 20% variante)
| variante | base | (a) Sharpe +0,10 | (b) discesa | (c) anni negativi | (d) meglio di base+Bitcoin | (e) contro il caso | guadagno di Sharpe (soglia del caso) | Sharpe base / miscela / base+Bitcoin | discesa % base / miscela / base+Bitcoin | correlazione |
|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | no | sì | sì | no | no | -0.015 (+0.007) | 2.04 / 2.03 / 2.20 | -40.5 / -35.5 / -26.1 | -0.04 |
| A | F5T | no | sì | sì | no | no | -0.001 (+0.007) | 2.19 / 2.19 / 2.32 | -33.7 / -28.2 / -21.8 | -0.08 |
| A | G1 | no | sì | sì | no | no | -0.055 (+0.005) | 1.79 / 1.74 / 1.93 | -43.8 / -38.5 / -28.3 | +0.14 |
| B | F5 | no | sì | sì | no | no | +0.008 (+0.013) | 2.04 / 2.05 / 2.20 | -40.5 / -34.7 / -26.1 | -0.10 |
| B | F5T | no | sì | sì | no | sì | +0.018 (+0.011) | 2.19 / 2.20 / 2.32 | -33.7 / -28.4 / -21.8 | -0.14 |
| B | G1 | no | sì | sì | no | no | -0.035 (+0.013) | 1.79 / 1.76 / 1.93 | -43.8 / -37.7 / -28.3 | +0.09 |
| C | F5 | no | sì | sì | no | no | -0.081 (-0.051) | 2.04 / 1.96 / 2.20 | -40.5 / -35.0 / -26.1 | -0.01 |
| C | F5T | no | sì | sì | no | no | -0.051 (-0.031) | 2.19 / 2.14 / 2.32 | -33.7 / -27.8 / -21.8 | -0.04 |
| C | G1 | no | sì | sì | no | no | -0.081 (-0.052) | 1.79 / 1.71 / 1.93 | -43.8 / -37.8 / -28.3 | -0.01 |

#### Tre gruppi di settimane di F5
| variante | gruppo | settimane | media % | somma % | positive % |
|---|---|---|---|---|---|
| A | F5 sotto -5% | 21 | -1.34 | -28.1 | 43 |
| A | F5 da -5% a 0 | 57 | +0.06 | +3.4 | 51 |
| A | F5 da 0 in su | 130 | +0.14 | +17.6 | 58 |
| B | F5 sotto -5% | 21 | -1.16 | -24.3 | 48 |
| B | F5 da -5% a 0 | 57 | +0.24 | +13.7 | 53 |
| B | F5 da 0 in su | 130 | +0.07 | +8.9 | 55 |
| C | F5 sotto -5% | 21 | -2.47 | -51.8 | 24 |
| C | F5 da -5% a 0 | 57 | +0.33 | +19.0 | 51 |
| C | F5 da 0 in su | 130 | -0.09 | -11.1 | 52 |

Nel gruppo peggiore di F5 (sotto -5%) tutte e tre perdono in media: per la regola scritta, come compagna è un no.

#### Controlli scritti prima
1. **Età a caso** (A, 100 estrazioni): la A sta sopra 73 estrazioni per somma e 57 per composto. Somme delle estrazioni (%): minimo -104.9, 5 su 100 -91.5, mezzo -21.5, 95 su 100 +23.2, massimo +42.7.
2. **Ritardo di una settimana** e 3. **mercato**:

| variante | ritardo: somma / composto % | ritardo per anno (somma %) | piccole salgono tutte: settimane, netto medio, lato venduto, lato comprato (%) | scende tutto: idem |
|---|---|---|---|---|
| A | -30.6 / -37.0 | 2021 -41.0, 2022 +23.8, 2023 -14.0, 2024 +0.7 | 65, -1.60, -7.20, +5.59 | 65, +1.57, +6.62, -5.06 |
| B | -23.9 / -31.6 | 2021 -43.4, 2022 +24.0, 2023 -12.1, 2024 +7.5 | 65, -1.07, -6.89, +5.82 | 65, +1.07, +6.34, -5.28 |
| C | -36.4 / -42.6 | 2021 -81.3, 2022 -6.7, 2023 +21.6, 2024 +30.0 | 65, -2.07, -5.68, +3.62 | 65, +1.99, +5.21, -3.23 |

* **A**, dieci settimane peggiori (netto %): 2021-01-25 -19.8; 2021-02-01 -12.1; 2021-09-27 -9.2; 2024-07-15 -7.4; 2024-09-23 -6.4; 2021-08-16 -6.3; 2024-08-19 -5.9; 2021-02-22 -5.3; 2024-11-04 -5.3; 2021-11-01 -5.2
  Operazioni peggiori (sul conto / sul valore di entrata): DOGEUSDT venduta dal 2021-01-04 -15.4% / -338.7%; FTMUSDT venduta dal 2021-01-04 -12.4% / -272.9%; 1000PEPEUSDT venduta dal 2023-11-06 -10.8% / -365.5%
  Moneta venduta peggiore in una settimana: DOGEUSDT 2021-01-25: prezzo +322.7%, conto -10.1%; AXSUSDT 2021-09-27: prezzo +115.3%, conto -10.0%; 1000PEPEUSDT 2024-02-26: prezzo +330.3%, conto -8.3%
  Ordini eseguiti 2611; saltati sotto il minimo: 2057 entrate e 6703 ritocchi (contati ogni lunedì); senza filtri nel file 540; lordo medio comprato 0.416 e venduto 0.486 (voluto 0,500; in B varia).
* **B**, dieci settimane peggiori (netto %): 2021-01-25 -20.5; 2021-02-01 -10.1; 2021-09-27 -9.3; 2021-02-22 -6.3; 2021-08-16 -6.1; 2021-07-19 -5.4; 2024-07-15 -5.2; 2021-11-01 -5.0; 2024-01-01 -4.9; 2021-01-18 -4.5
  Operazioni peggiori (sul conto / sul valore di entrata): DOGEUSDT venduta dal 2021-01-04 -16.5% / -339.5%; FTMUSDT venduta dal 2021-01-04 -13.3% / -272.3%; 1000PEPEUSDT venduta dal 2023-11-06 -12.4% / -448.9%
  Moneta venduta peggiore in una settimana: DOGEUSDT 2021-01-25: prezzo +322.7%, conto -10.5%; AXSUSDT 2021-09-27: prezzo +115.3%, conto -10.1%; 1000PEPEUSDT 2024-02-26: prezzo +330.3%, conto -9.3%
  Ordini eseguiti 2584; saltati sotto il minimo: 1846 entrate e 6885 ritocchi (contati ogni lunedì); senza filtri nel file 540; lordo medio comprato 0.434 e venduto 0.463 (voluto 0,500; in B varia).
* **C**, dieci settimane peggiori (netto %): 2021-01-25 -18.6; 2021-02-01 -16.1; 2021-04-26 -10.7; 2021-01-11 -10.3; 2022-06-13 -9.7; 2021-01-18 -9.7; 2021-03-29 -9.3; 2024-09-23 -7.8; 2024-01-08 -7.8; 2024-11-04 -6.7
  Operazioni peggiori (sul conto / sul valore di entrata): 1000PEPEUSDT venduta dal 2023-11-06 -14.2% / -483.2%; DOGEUSDT venduta dal 2021-01-04 -11.5% / -253.4%; FTMUSDT venduta dal 2021-01-04 -9.7% / -214.0%
  Moneta venduta peggiore in una settimana: 1000PEPEUSDT 2024-02-26: prezzo +330.3%, conto -10.3%; DOGEUSDT 2021-01-25: prezzo +322.7%, conto -10.1%; EGLDUSDT 2021-02-01: prezzo +120.3%, conto -4.9%
  Ordini eseguiti 779; saltati sotto il minimo: 1663 entrate e 2139 ritocchi (contati ogni lunedì); senza filtri nel file 145; lordo medio comprato 0.489 e venduto 0.384 (voluto 0,500; in B varia).

4. **Funding** 2021-2024: A ha incassato 0.6% (netto -7.1%), B ha pagato 0.9% (netto -1.8%), C ha incassato 0.9% (netto -43.9%). Non è il funding a fare il risultato.
5. **Anni vecchi**: righe 2019, 2020 e 2019-20 nelle tabelle (funding zero).

### Variante migliore e varianti vicine
B, di poco sulla A: stesso segno, stesso 2021 negativo, stesse settimane peggiori. La C è molto peggiore nel 2021-2024 e l'unica positiva nel 2019-20. Nessuna è vicina all'esame.

### Anomalie e possibili errori di motore o dati
* **I minimi di Binance cambiano la strategia.** Con 1.000 USDT ogni posizione vale circa 10 USDT: ETH, LTC, LINK, ETC e BCH (minimo 20) restano fuori dal lato comprato, e quasi nessun ritocco di un quarto supera i 5 USDT. I lati reali non sono 50 e 50 (righe «lordo medio»).
* Effetto misurato sulla prima settimana: la lista intera avrebbe fatto circa +2,7% di prezzo, il conto eseguito +0,7% (le cinque saltate erano salite molto; gli arrotondamenti pesano 0,03%).
* Il corto su LUNA aperto nel maggio 2021 chiude in perdita nonostante il crollo del 2022: era salita molto prima, il corto è stato ridotto in alto e ricostruito piccolo. È l'effetto del peso costante, non un errore trovato.
* Nessun errore di motore o dati trovato nei controlli fatti.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna domanda che blocchi il verdetto.

### Letture delle regole che ho dovuto scegliere
1. «Chiusura» che si esegue sempre = chiusura intera (e cambio di lato); un ritocco parziale sotto il minimo si salta.
2. Funding: somma dei sette giorni da lunedì a domenica, sul valore all'apertura di ogni giorno.
3. Moneta tolta: chiusa all'ultima chiusura disponibile, con commissione e scarto. Fine periodo: tutto chiuso il 30 dicembre 2024 (28 dicembre 2020 negli anni vecchi), costi nell'ultima settimana.
4. Ritardo: universo, età e beta del lunedì prima, ordini il lunedì dopo.
5. Controllo 3: «le piccole salgono tutte» = almeno l'80% delle monete ai posti 51-100 per volume sale nella settimana; «scende tutto» = almeno l'80% dell'universo scende.
6. Conto ai prezzi peggiori: ogni giorno i comprati al minimo e i venduti al massimo, contro il massimo del conto a inizio settimana.
7. Anni vecchi: età per nome della moneta, con le stesse correzioni (BCHABC come BCH); minimi del file, 5 USDT e nessun passo se la moneta non c'è.
8. Nella compagna la serie «base con il 20% di Bitcoin» usa il pannello di sviluppo, come nella prova 318. Del risultato di `esame` si legge solo la parte in vigore.
