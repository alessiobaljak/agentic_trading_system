# Prova 371: i rendimenti di ieri delle altre monete (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. Il netto è negativo in tutte e tre: le spese superano il lordo.
Il periodo chiuso non è stato aperto.

| | A (principale) | B | C |
|---|---|---|---|
| netto positivo (conto composto / somma) | -74.7% / -128.4% | -17.5% / -17.4% | -64.4% / -94.2% |
| ogni anno positivo (2021 / 2022 / 2023 / 2024, somma) | -7.8% / -42.6% / -33.3% / -45.5% | +2.3% / +14.4% / -19.1% / -13.2% | -10.2% / -18.2% / -33.3% / -36.0% |
| t robusto (serve 3) | -3.03 | -0.82 | -2.49 |
| probabilità che non sia fortuna (serve 0,80) | 0.00 | 0.21 | 0.01 |
| esito | non passa | non passa | non passa |

## La prova come è scritta
Regole in `research/programma7/TRECENTOSETTANTUNESIMA.md`, chiuse prima del calcolo (salvataggio `5ad08f7a`).
In breve: per ogni moneta una regressione con penalità 180 sui rendimenti del giorno prima delle 15 monete più scambiate e sul proprio;
comprato il quinto con la previsione più alta, venduto il più basso, metà conto per lato, a mercato all'apertura.
A: ogni giorno. B: media delle quote di A di 5 giorni. C: senza il rendimento proprio.

## Implementazione
* Programma: `research/programma7/trecentosettantunesima.py` (non salvato in git: nessun commit da chi calcola).
* Risultati: `research/programma7/risultati_trecentosettantunesima/` (`risultati.json`, `settimane_?`, `giorni_?`, `operazioni_?`).
* Dati: `lettori.giornaliere()`, `lettori.ore`, `lettori.funding`, `lettori.pronti_2018_2020()`. Seme 371.
* Periodo chiuso, solo a prova aperta: stesso programma con `--apri N --dal 2025-01-01 --al <data>`. Mai eseguito.

## Versioni provate
Tre (A, B, C), una riga ciascuna in `research/trials/trecentosettantunesima.csv`.
Il programma è stato eseguito due volte: la prima con il conto ai prezzi peggiori calcolato male (discesa oltre il 100%),
la seconda (`--senza-registro`) con quel numero rifatto sulle posizioni vere. Le serie settimanali di A sono identiche byte per byte.

## Risultati per versione
| | A (principale) | B | C |
|---|---|---|---|
| giorni / settimane d'esame | 1461 / 208 | 1461 / 208 | 1461 / 208 |
| conto finale da 1.000 USDT | 253 | 825 | 356 |
| lordo (somma / composto) | +16.1% / +7.5% | +10.8% / +9.4% | +51.9% / +53.3% |
| spese (somma) | 142.7% | 27.2% | 144.0% |
| funding pagato (somma, positivo = costo) | +1.8% | +1.0% | +2.1% |
| ricambio medio al giorno | 1.40 | 0.27 | 1.41 |
| spesa media al giorno | 0.098% | 0.019% | 0.099% |
| Sharpe 52 settimane / 365 giorni | -1.43 / -1.53 | -0.42 / -0.46 | -1.13 / -1.09 |
| discesa più grande (mezzanotti) | 76.1% | 33.1% | 69.7% |
| discesa ai prezzi peggiori | 78.7% | 36.6% | 73.4% |
| senza la settimana migliore (composto) | -77.7% | -19.3% | -70.1% |
| monete per lato (media comprate / vendute) | 15.1 / 15.2 | 23.7 / 23.5 | 15.3 / 15.4 |
| peso più grande di una moneta | 10.0% | 7.9% | 10.2% |
| sbilancio medio fra comprato e venduto | 3.5% | 2.1% | 3.2% |
| ordini saltati sotto il minimo (numero / USDT) | 9185 / 24812 | 31651 / 69809 | 9146 / 23454 |
| ordini non fatti perché la moneta non scambia | 6 | 43 | 6 |
| entrate (operazioni) | 33449 | 16350 | 33723 |
| durata media (giorni) | 1.32 | 4.22 | 1.33 |
| quota vinte | 49.3% | 50.1% | 48.7% |
| vincita / perdita media (USDT) | 1.03 / -1.04 | 0.81 / -0.83 | 1.17 / -1.15 |
| uscite: segnale / fine periodo / moneta sparita | 33412 / 29 / 8 | 16290 / 50 / 10 | 33688 / 29 / 6 |
| spese / funding in USDT | 906 / 7.7 | 277 / 11.5 | 1048 / 14.8 |

## Risultati per anno (giorni veri)

**A**

| anno | netto composto | netto somma | lordo | spese | funding | discesa | entrate |
|---|---|---|---|---|---|---|---|
| 2021 | -7.0% | -3.2% | +32.6% | 36.7% | -0.9% | 26.1% | 7167 |
| 2022 | -37.3% | -44.7% | -7.2% | 36.3% | +1.2% | 42.2% | 9450 |
| 2023 | -28.8% | -32.9% | +4.7% | 36.1% | +1.5% | 31.3% | 8933 |
| 2024 | -38.9% | -47.5% | -13.9% | 33.7% | -0.0% | 38.9% | 7899 |

**B**

| anno | netto composto | netto somma | lordo | spese | funding | discesa | entrate |
|---|---|---|---|---|---|---|---|
| 2021 | +0.8% | +1.7% | +7.8% | 6.6% | -0.5% | 9.5% | 3293 |
| 2022 | +14.3% | +13.6% | +20.9% | 6.8% | +0.5% | 7.4% | 4628 |
| 2023 | -17.7% | -19.2% | -10.9% | 7.0% | +1.2% | 18.3% | 4586 |
| 2024 | -13.0% | -13.5% | -7.0% | 6.7% | -0.1% | 14.9% | 3843 |

**C**

| anno | netto composto | netto somma | lordo | spese | funding | discesa | entrate |
|---|---|---|---|---|---|---|---|
| 2021 | -8.6% | -4.8% | +31.4% | 36.3% | -0.0% | 29.6% | 7107 |
| 2022 | -18.6% | -18.5% | +19.1% | 36.7% | +0.9% | 29.6% | 9561 |
| 2023 | -28.9% | -33.1% | +4.7% | 36.9% | +0.9% | 30.4% | 9094 |
| 2024 | -32.8% | -37.8% | -3.3% | 34.2% | +0.3% | 33.2% | 7961 |

## Perdite peggiori
* A, operazioni peggiori (USDT): UNFIUSDT 2022-06-08 -128, ZRXUSDT 2021-02-06 -57, DOGEUSDT 2021-04-16 -37; giorni peggiori: 2022-06-07 -11.5%, 2021-02-04 -8.0%, 2021-05-11 -5.3%; fuori esame: 2021-01-01 +3.2%, 2021-01-02 -0.5%, 2021-01-03 +1.1%, 2024-12-30 +0.1%, 2024-12-31 -1.1%
* B, operazioni peggiori (USDT): DOGEUSDT 2021-04-19 -48, OMGUSDT 2021-02-22 -31, DOGEUSDT 2021-02-11 -28; giorni peggiori: 2021-02-12 -2.9%, 2021-05-20 -2.9%, 2021-10-30 -2.8%; fuori esame: 2021-01-01 -1.0%, 2021-01-02 -0.6%, 2021-01-03 +0.1%, 2024-12-30 +0.3%, 2024-12-31 -0.5%
* C, operazioni peggiori (USDT): DOGEUSDT 2021-04-18 -72, BNBUSDT 2021-02-20 -49, STORJUSDT 2021-03-24 -46; giorni peggiori: 2021-05-11 -5.1%, 2021-02-04 -4.7%, 2021-02-19 -4.3%; fuori esame: 2021-01-01 +3.0%, 2021-01-02 +0.6%, 2021-01-03 +1.0%, 2024-12-30 +0.1%, 2024-12-31 -0.8%

## Controlli scritti prima (informano)
**Ritardo di un'ora**

| | A (principale) | B | C |
|---|---|---|---|
| netto composto con un'ora di ritardo | -76.2% | -16.0% | -72.7% |
| somma | -134.4% | -15.7% | -120.3% |
| Sharpe settimanale | -1.53 | -0.37 | -1.42 |

**Controllo a caso** (200 estrazioni giornaliere, seme 371; per B la stessa media di 5 giorni; A e C usano le stesse estrazioni)

| | A (principale) | B | C |
|---|---|---|---|
| netto composto | 140 su 200 sotto il vero (mediana del caso -0.78) | 139 su 200 sotto il vero (mediana del caso -0.23) | 190 su 200 sotto il vero (mediana del caso -0.78) |
| Sharpe netto | 172 su 200 sotto il vero (mediana del caso -2.00) | 147 su 200 sotto il vero (mediana del caso -0.73) | 186 su 200 sotto il vero (mediana del caso -2.00) |
| lordo composto | 135 su 200 sotto il vero (mediana del caso -0.07) | 149 su 200 sotto il vero (mediana del caso -0.02) | 185 su 200 sotto il vero (mediana del caso -0.07) |
| Sharpe lordo | 130 su 200 sotto il vero (mediana del caso -0.02) | 151 su 200 sotto il vero (mediana del caso -0.01) | 176 su 200 sotto il vero (mediana del caso -0.02) |

**2018-2020** (a pronti, dal 2018-04-23 al 2020-12-27, 0,15% per lato, senza funding; il lato venduto a pronti non si poteva fare)

| | A (principale) | B | C |
|---|---|---|---|
| netto composto | -76.5% | +0.1% | -85.6% |
| 2018 / 2019 / 2020 | -41.9% / -33.2% / -39.4% | -5.7% / +10.1% / -3.6% | -43.6% / -49.9% / -48.8% |
| lordo / spese (somme) | +79.4% / 218.8% | +42.3% / 41.2% | +19.1% / 207.1% |
| Sharpe settimanale | -2.85 | 0.04 | -3.79 |
| discesa | 77.4% | 15.7% | 86.4% |
| entrate | 23674 | 12145 | 22343 |

**Sguardo nel futuro**: quote di A e C rifatte in 12 date con tutti i dati da quel giorno in poi cancellati: 0 differenze.

**Casi contati**: monete con la finestra intera al 1° gennaio 31 / 90 / 94 / 83; giorni con almeno 50 monete 293 / 365 / 365 / 366; minimo 31; giorni sotto 30: 0. Tornano con le regole.

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni. La media di 5 giorni (B) porta il ricambio da 1.40 a 0.27 e le spese da 142.7% a 27.2% in quattro anni.
Senza il rendimento proprio (C) il lordo è +51.9% contro +16.1% di A. I valori vicini dei parametri non sono stati calcolati.

## Anomalie e possibili errori
* Ordini saltati per i minimi: molti, perché le quote per moneta sono piccole e i ritocchi giornalieri stanno sotto 5 USDT (Bitcoin sotto 50). In B sono quasi il doppio degli ingressi; le quantità restano quelle di prima.
* Liquidazione non simulata. Vendute salite molto in un giorno (da apertura a chiusura, massimo): A +450.0%, B +157.0%, C +101.2%. Il conto non è mai arrivato a zero, nemmeno ai prezzi peggiori.
* Funding: il regolamento è valutato all'apertura dell'ora del regolamento. Su quattro monete la somma differisce di circa il 4% al massimo dal tasso del giorno del pannello. Nessun funding stimato usato.
* Con il ritardo di un'ora, se l'ora delle 01:00 manca l'ordine non si fa quel giorno (semplificazione rispetto al punto 46).
* Nell'albero di lavoro risultano modificati `research/programma6/buchi_archivio.json`, `scarico_giorni.json` e `tipi_contratto.json`: l'ora dei file (06:18-06:21 UTC) è prima dell'inizio di questo calcolo; non li ho toccati.
* Discesa al minuto non riletta: il punto 43 la chiede solo per le versioni che passano. Nessuno scarico.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte da chi calcola
Oltre ai punti chiusi nel file delle regole:
1. Le 15 più scambiate e l'universo usano i 30 giorni fino a d; con parità di volume vale l'ordine alfabetico.
2. Moneta sparita: chiusa all'ultima chiusura con volume, con le spese, nel giorno stesso.
3. B su una moneta che non scambia: nessun ordine, la quantità resta.
4. Quota voluta calcolata sul conto all'apertura, prima di spese e funding.
5. Ritardo: conto valutato alle 01:00 e quantità al prezzo di quell'ora.
6. Nel 2018-2020 ho tolto a mano i nomi delle monete stabili (nessuna risulta nel pannello); si parte dal primo lunedì con almeno 30 monete, con i 4 giorni prima come preparazione di B.
7. Controllo a caso: "lordo" è il conto senza spese e funding.

## Fatti per la scheda
Nessuno.
