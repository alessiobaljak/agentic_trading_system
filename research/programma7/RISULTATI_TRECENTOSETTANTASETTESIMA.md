# Prova 377: l'ordine dei rendimenti (idea 420). Risultati sul 2021-2024

## Riepilogo
Nessuna delle tre versioni passa l'esame, né con 1.000 né con 10.000 USDT. Il periodo chiuso non è stato letto.

| versione | conto USDT | netto composto | somma settimane | t robusto | probabilità | discesa | discesa ai prezzi peggiori | Sharpe 365 giorni | Sharpe 52 settimane | esito |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 1000 | -5.8% | -3.7% | -0.17 | 0.43 | -20.3% | -25.1% | -0.08 | -0.09 | non passa |
| A | 10000 | -23.7% | -24.5% | -1.16 | 0.11 | -31.2% | -37.5% | -0.51 | -0.56 | non passa |
| B | 1000 | -54.6% | -70.1% | -1.41 | 0.07 | -60.6% | -65.7% | -0.73 | -0.86 | non passa |
| B | 10000 | -45.7% | -51.8% | -1.05 | 0.14 | -52.6% | -58.8% | -0.51 | -0.61 | non passa |
| C | 1000 | +0.5% | +11.6% | 0.28 | 0.61 | -43.7% | -82.5% | 0.16 | 0.13 | non passa |
| C | 10000 | -4.9% | +6.0% | 0.15 | 0.56 | -45.4% | -83.1% | 0.11 | 0.07 | non passa |

Condizioni dell'esame con 1.000 USDT (netto positivo; ogni anno positivo; t da 3; probabilità da 0,80):

* A: NON PROMETTENTE: netto non positivo; anni non positivi 2021,2024; t robusto -0.17 sotto 3; probabilita' che non sia fortuna 0.43 sotto 0,80
* B: NON PROMETTENTE: netto non positivo; anni non positivi 2021,2024; t robusto -1.41 sotto 3; probabilita' che non sia fortuna 0.07 sotto 0,80
* C: NON PROMETTENTE: anni non positivi 2022,2023; t robusto 0.28 sotto 3; probabilita' che non sia fortuna 0.61 sotto 0,80

## La prova come è scritta
`research/programma7/TRECENTOSETTANTASETTESIMA.md`, con «Chiuso prima del calcolo» (9 punti), e i punti 63 e 64 di `METODO_PROVE.md`. A è la principale (28 giorni, quattro gruppi), B rifà tutto ogni lunedì, C usa 52 settimane.

## Implementazione
`research/programma7/trecentosettantasettesima.py` (non salvato in git: niente commit). File in `research/programma7/risultati_trecentosettantasettesima/`. Seme 377. Regole al commit 47de3dd9.

Controlli fatti: il segnale di un lunedì (il 101°), rifatto con il pannello tagliato alla domenica, è identico per le tre versioni; netto = lordo - spese + funding ogni giorno (scarto massimo sotto 1e-10); il lordo per anno di B, rifatto con un programma separato e semplice (pesi per rendimento da lunedì a lunedì), dà -30,7% / +21,2% / +10,0% / -26,6% contro -26,5% / +19,6% / +10,7% / -27,4% del conto con 10.000 USDT (modi di sommare diversi); `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 passati.

## Versioni provate
Tre (A, B, C), nessun'altra. Registro: `research/trials/trecentosettantasettesima.csv` (3 righe).

## Risultati per versione e per anno
Spese e funding in percento del conto, sommati giorno per giorno (funding positivo = incassato). «Comprato» e «venduto» sono il contributo di ogni lato, netto di spese e funding, dentro lo stesso conto. Vincita e perdita medie in USDT.

### Versione A, 1000 USDT

| anno | netto | lordo | spese | funding | comprato | venduto | operazioni | durata media (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -9.6% | -8.8% | +1.2% | +1.3% | +61.9% | -70.6% | 761 | 24 | 54% | 2.96 | -3.75 |
| 2022 | +11.2% | +11.3% | +1.2% | +0.9% | -26.6% | +37.6% | 918 | 23 | 55% | 1.62 | -1.68 |
| 2023 | +6.3% | +9.9% | +1.4% | -2.0% | +30.9% | -24.4% | 972 | 25 | 53% | 1.69 | -1.71 |
| 2024 | -11.9% | -11.1% | +1.3% | +0.2% | -1.7% | -10.5% | 1017 | 24 | 50% | 1.82 | -2.12 |

### Versione A, 10000 USDT

| anno | netto | lordo | spese | funding | comprato | venduto | operazioni | durata media (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -16.8% | -15.8% | +1.6% | +0.5% | +63.3% | -80.2% | 895 | 25 | 54% | 27.00 | -35.41 |
| 2022 | +4.3% | +5.4% | +1.5% | +0.7% | -35.8% | +40.4% | 1046 | 24 | 53% | 14.63 | -15.87 |
| 2023 | +0.9% | +5.2% | +1.5% | -2.4% | +30.8% | -29.5% | 1041 | 25 | 53% | 13.43 | -14.40 |
| 2024 | -12.8% | -11.9% | +1.6% | +0.3% | -1.3% | -11.9% | 1145 | 25 | 51% | 14.63 | -17.61 |

### Versione B, 1000 USDT

| anno | netto | lordo | spese | funding | comprato | venduto | operazioni | durata media (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -39.8% | -38.7% | +4.6% | -1.2% | +78.4% | -123.0% | 1199 | 10 | 52% | 3.67 | -4.76 |
| 2022 | +16.4% | +20.2% | +4.4% | +0.6% | -58.6% | +75.0% | 1319 | 10 | 52% | 2.01 | -2.00 |
| 2023 | -0.3% | +9.1% | +4.7% | -3.4% | +39.1% | -38.1% | 1368 | 10 | 51% | 1.93 | -2.01 |
| 2024 | -35.0% | -36.4% | +4.6% | +0.2% | -9.6% | -31.3% | 1379 | 10 | 51% | 2.00 | -2.48 |

### Versione B, 10000 USDT

| anno | netto | lordo | spese | funding | comprato | venduto | operazioni | durata media (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -33.2% | -26.5% | +5.3% | -1.4% | +89.5% | -122.7% | 1335 | 10 | 53% | 37.89 | -48.03 |
| 2022 | +14.9% | +19.6% | +5.0% | +0.6% | -64.9% | +80.1% | 1450 | 10 | 52% | 22.68 | -22.97 |
| 2023 | +0.0% | +10.7% | +5.1% | -4.3% | +44.7% | -43.4% | 1439 | 10 | 51% | 21.57 | -22.56 |
| 2024 | -29.4% | -27.4% | +5.2% | +0.0% | -7.1% | -25.4% | 1483 | 10 | 52% | 22.65 | -28.09 |

### Versione C, 1000 USDT

| anno | netto | lordo | spese | funding | comprato | venduto | operazioni | durata media (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -5.1% | +14.3% | +1.7% | -4.2% | +90.7% | -82.3% | 215 | 34 | 60% | 12.19 | -18.02 |
| 2022 | -3.6% | -1.3% | +1.7% | +0.5% | -71.3% | +68.8% | 401 | 33 | 54% | 5.33 | -5.92 |
| 2023 | -7.5% | +7.1% | +1.7% | -11.8% | +41.9% | -48.2% | 371 | 33 | 54% | 3.83 | -5.02 |
| 2024 | +18.6% | +21.1% | +1.8% | -0.1% | +24.4% | -5.1% | 369 | 34 | 53% | 6.37 | -7.07 |

### Versione C, 10000 USDT

| anno | netto | lordo | spese | funding | comprato | venduto | operazioni | durata media (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -3.4% | +16.8% | +1.9% | -4.8% | +91.8% | -81.8% | 219 | 35 | 59% | 127.28 | -182.08 |
| 2022 | -8.6% | -7.0% | +1.9% | +1.2% | -76.8% | +69.0% | 409 | 34 | 52% | 53.96 | -59.12 |
| 2023 | -8.5% | +6.4% | +1.8% | -12.1% | +42.6% | -50.1% | 374 | 33 | 53% | 37.51 | -47.49 |
| 2024 | +17.8% | +20.7% | +2.0% | -0.1% | +24.5% | -5.9% | 375 | 34 | 53% | 61.72 | -68.83 |

## Spese, posizioni, ordini saltati

| versione | conto | spese e scarto sullo scambiato | monete comprate / vendute in media | peso comprato / venduto medio | esposizione massima | moneta più grande | aperture saltate | ritocchi saltati | valore saltato USDT | ordini fermi | giorni con funding stimato |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1000 | 0.070% | 30 / 30 | +25.7% / +25.7% | +96.2% | +14.5% | 1927 | 5269 | 14785 | 29 | 2 |
| A | 10000 | 0.070% | 34 / 35 | +29.5% / +29.6% | +107.0% | +14.6% | 101 | 2590 | 9708 | 42 | 2 |
| B | 1000 | 0.070% | 18 / 18 | +44.5% / +45.0% | +146.1% | +18.9% | 635 | 1732 | 8404 | 17 | 1 |
| B | 10000 | 0.070% | 20 / 20 | +49.9% / +49.8% | +155.3% | +18.8% | 0 | 404 | 1601 | 17 | 1 |
| C | 1000 | 0.070% | 15 / 16 | +47.2% / +48.0% | +204.5% | +65.7% | 157 | 3130 | 9194 | 16 | 0 |
| C | 10000 | 0.070% | 16 / 16 | +49.9% / +50.2% | +210.8% | +65.8% | 0 | 654 | 3537 | 16 | 0 |

Uscite per tipo (conto da 1.000): «segnale» uscita, «cambio» cambio di lato, «sparita» contratto finito, «fine» chiusura del 30 dicembre 2024.

* A: {'segnale': 3161, 'cambio': 431, 'fine': 65, 'sparita': 11}; perdite peggiori (moneta, lato, USDT): CHZUSDT venduta -118, 1000SHIBUSDT venduta -56, GRTUSDT venduta -43, ALPHAUSDT venduta -41, FTMUSDT venduta -40
* B: {'segnale': 4294, 'cambio': 923, 'fine': 37, 'sparita': 10, 'dopo fermo': 1}; perdite peggiori (moneta, lato, USDT): CHZUSDT venduta -142, FTMUSDT venduta -72, DOGEUSDT venduta -66, BNBUSDT venduta -63, ENJUSDT venduta -58
* C: {'segnale': 1302, 'fine': 33, 'cambio': 13, 'sparita': 7, 'dopo fermo': 1}; perdite peggiori (moneta, lato, USDT): DOGEUSDT venduta -376, BNBUSDT venduta -133, TRBUSDT venduta -101, ETCUSDT venduta -95, COMPUSDT venduta -66

## Controlli scritti prima (informano, non bloccano; conto da 1.000)

| versione | netto | entrata un'ora dopo | conto severo (scarto 0,10%) | senza i 5 giorni migliori | senza la settimana migliore |
|---|---|---|---|---|---|
| A | -5.8% | -9.6% | -13.5% | -18.7% | -9.5% |
| B | -54.6% | -52.9% | -62.4% | -66.1% | -57.3% |
| C | +0.5% | +3.6% | -6.3% | -38.2% | -11.4% |

Controllo a caso, 200 estrazioni: quante il vero batte.

| versione | netto (vero / mediana a caso / battute) | Sharpe netto | lordo | Sharpe lordo |
|---|---|---|---|---|
| A | -5.8% / -6.1% / 102 | -0.09 / -0.15 / 108 | -1.2% / -0.5% / 96 | 0.03 / 0.02 / 101 |
| B | -54.6% / -24.6% / 19 | -0.86 / -0.31 / 31 | -43.2% / -6.1% / 19 | -0.59 / -0.01 / 28 |
| C | +0.5% / -27.4% / 156 | 0.13 / -0.28 / 158 | +26.0% / -9.0% / 157 | 0.37 / 0.00 / 154 |

### Anni 2018-2020 (a pronti, dal 30 ottobre 2017, senza funding, 0,15% per lato; il lato venduto a pronti non si poteva fare; informa soltanto)
C parte più tardi perché servono 26 settimane. Il 2017 sono due mesi.

| versione | anno | netto | comprato | venduto |
|---|---|---|---|---|
| A | 2017 | +7.5% | +65.8% | -57.7% |
| A | 2018 | -21.4% | -31.0% | +9.3% |
| A | 2019 | -3.7% | -8.4% | +5.1% |
| A | 2020 | -21.8% | +11.9% | -35.8% |
| B | 2017 | -37.2% | +67.1% | -108.2% |
| B | 2018 | -18.4% | -47.7% | +33.2% |
| B | 2019 | +11.2% | -10.1% | +22.7% |
| B | 2020 | -18.9% | +45.2% | -63.1% |
| C | 2017 | +0.0% | +0.0% | +0.0% |
| C | 2018 | +28.1% | -39.2% | +65.5% |
| C | 2019 | +20.9% | +1.7% | +19.6% |
| C | 2020 | -6.5% | +55.7% | -59.9% |

Netto composto sull'intero tratto: A -36.4% (discesa -47.8%), B -53.8% (discesa -61.9%), C +44.8% (discesa -30.3%).

## Casi contati
208 lunedì. Monete con i 30 giorni richiesti (minimo-massimo): 2021 76-100, 2022 100-100, 2023 100-100, 2024 100-100 (torna con le regole). Monete con il segnale di C: 2021 31-91, 2022 87-96, 2023 78-96, 2024 73-85. Le regole davano i minimi 31 / 87 / 78 / 75: il numero giusto nel 2024 è 73.

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni. Il netto va da -54,6% (B) a +0,5% (C) con 1.000 USDT; nessuna ha tutti gli anni positivi. A e B usano lo stesso segnale e cambiano solo la tenuta.

## Anomalie e possibili errori
* **Il conto da 1.000 e quello da 10.000 danno numeri diversi** (A -5,8% contro -23,7%). Con 1.000 USDT molte aperture e ritocchi restano sotto il minimo di 5 USDT e si saltano: in A il conto da 1.000 è meno investito e non è la strategia scritta per intero. L'esito non cambia.
* **Esposizione sopra il 100% dopo l'apertura**: C arriva al 205% del conto, con una sola moneta al 66%, il 30 gennaio 2021 (moneta venduta salita di diverse volte in pochi giorni; DOGEUSDT, FTMUSDT e ALPHAUSDT quella settimana). Ai prezzi peggiori la discesa di C è -83%. La liquidazione non è simulata.
* 84 delle 303 monete usate non sono nel file dei minimi (tolte dal listino): minimo 5 USDT e nessun passo.
* Funding stimato (0,05% a sfavore per regolamento): 2 giorni-moneta in A, 1 in B, 0 in C; il netto «senza quelle operazioni» (punto 40) non l'ho calcolato.
* Nessun dato di ore o di funding mancante fra le monete usate. Nessun errore trovato nei motori o nei dati.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
I dieci giorni peggiori al minuto (solo per versioni che passano). La formula sullo studio originale. Nessuna revisione indipendente.

## Letture delle regole che ho dovuto scegliere
1. Funding al prezzo di apertura dell'ora del regolamento, uno per uno.
2. Ritardo: si compra all'apertura dell'ora 01:00; un regolamento alle 01:00 esatte tocca alla posizione nuova (effetto trascurabile).
3. Per anno: lordo, spese, funding e lati sono somme dei contributi giornalieri; il netto è composto sui giorni veri; l'esame usa le settimane.
4. Controllo a caso fatto sul conto da 1.000, estraendo fra le monete con il segnale e con scambi quel lunedì.
5. Un cambio di lato è una chiusura intera (sempre) più un'apertura soggetta al minimo.
6. Nel 2018-2020 ho tolto per nome le stabili, le copie e l'oro in gettoni; minimi e passi per nome, quelli di oggi.

## Fatti per la scheda
DOGEUSDT è salita di oltre 5 volte fra l'apertura del 23 e quella del 30 gennaio 2021.
