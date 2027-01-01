# Prova 329: risultati (solo 2016-2024)

## Riepilogo
**Esame intero: no** per tutte e tre le versioni. La versione fissata (V1) perde il 12,1% l'anno con una discesa del 70,7%, in perdita in tutti i nove anni. Lo SPY negli stessi giorni rende il 15,2% l'anno con discesa 33,7%.
Prima delle spese il vantaggio è circa zero (V1: -0,6% l'anno senza spese né prestito); le spese (circa 11,8% del conto l'anno) fanno la perdita. Il periodo 2025-2026 resta chiuso.

## La prova come è scritta
`REGOLE.md`: si comprano i titoli chiusi appena sopra un dollaro intero (centesimi 01-10) e si vendono allo scoperto quelli chiusi appena sotto (90-99), 20 per lato fra le 500 società più scambiate, prezzo 5-250 $.
V1 apertura-chiusura di t+1 (fissata); V2 segnale alle 15:45 di t, chiusura di t-chiusura di t+1; V3 come V1 con centesimi 01-05 e 95-99 e prezzo fino a 100 $.

## Implementazione
`universo.py`, `scarica.py` (3.244 richieste ad Alpaca, sotto 40 al minuto, sola lettura), `conto.py`, `controllo.py` (ricalcolo indipendente sulle barre). Nessun commit (lo fa la sessione).
Dati in `stock/ricerca/dati/p329/` (157 MB). Si rifà in quest'ordine: `universo`, `scarica`, `conto`; seme 329. Letture delle regole: `AMBIGUITA.md`.

## Versioni provate
Tre (V1, V2, V3), nessuna in più. Registro `varianti.csv`: un primo giro interrotto prima di ogni risultato (date diverse fra le versioni), poi calcolate. In più il controllo del segnale rimescolato.

## Risultati
Conto di partenza 10.000 $.

| Voce | V1 (fissata) | V2 | V3 | SPY |
|---|---|---|---|---|
| Operazioni (posizioni aperte) | 85.618 | 87.393 | 70.905 | 1 |
| Rendimento l'anno | -12,09% | -10,69% | -15,18% | 15,21% (V2: 15,46%) |
| Discesa più grande | -70,7% | -65,6% | -78,6% | -33,7% |
| Sharpe (252 giorni) | -1,39 | -1,01 | -1,67 | 0,89 |
| Sharpe oltre i contanti | -1,61 | -1,20 | -1,88 | 0,77 |
| Conto finale | 3.173 $ | 3.656 $ | 2.308 $ | 35.295 $ |
| Spese pagate (dollari) | 6.710 | 6.619 | 6.358 | - |
| Spese l'anno, in parte del conto | 11,8% | 11,8% | 12,3% | - |
| Senza spese né prestito, l'anno | -0,61% | +0,89% | -4,38% | - |
| Comprato / venduto in media | 82,7% / 82,1% | 84,0% / 83,3% | 70,2% / 70,3% | - |
| Comprato / venduto massimo | 97,8% / 96,8% | 96,7% / 96,4% | 99,5% / 122,6% | - |
| Posizioni non aperte: prezzo sopra la quota | 3.930 | 2.099 | 0 | - |
| Posizioni non aperte: divieto del 10% | 176 | 200 | 177 | - |
| Posizioni non aperte: senza prezzo | 36 | 28 | 31 | - |

### La lettura scritta prima (decide la V1)
| Condizione | V1 | V2 | V3 | Passa |
|---|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -12,1% contro 15,2%; -70,7% contro -33,7% | no | no | no |
| 2a. Probabilità di battere lo SPY (Sharpe), almeno 0,80 | 0,00 | 0,00 | 0,00 | no |
| 2b. Probabilità sulla serie differenza con lo sconto | 0,00 | 0,00 | 0,00 | no |
| 3. Rimescolato: il criterio 1 passa al massimo 5 volte su 100 | 0 su 100 | - | - | sì (ma non dice niente: la V1 stessa non passa il criterio) |
| 4. Nessun anno in perdita | 9 in perdita | 7 in perdita | 9 in perdita | no |
| 4. t robusto da 3 | -4,87 | -3,71 | -5,62 | no |
| 4. Probabilità da 0,80 (sconto per 3 versioni) | 0,00 | 0,00 | 0,00 | no |

Con i giorni efficaci mai sopra i veri: t -4,80 / -3,57 / -5,60; le probabilità restano sotto 0,001. Niente cambia.
Rimescolato (V1): rendimento l'anno mediano -11,6%, da -16,9% a -2,8%; la V1 vera (-12,1%) fa meglio di soli 39 giri su 100: il segnale non si distingue dal caso.

### Per anno
Rendimento composto del conto; fra parentesi lo stesso oltre gli interessi sui contanti.

| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | -4,4 (-4,7) | +1,5 (+1,2) | -6,3 (-6,6) | +17,9 |
| 2017 | -12,9 (-13,8) | -17,4 (-18,3) | -11,8 (-12,7) | +21,7 |
| 2018 | -7,0 (-9,0) | -17,8 (-19,8) | -13,4 (-15,3) | -4,6 |
| 2019 | -14,0 (-16,1) | -22,5 (-24,6) | -19,1 (-21,2) | +31,2 |
| 2020 | -9,1 (-9,5) | +7,8 (+7,4) | -10,3 (-10,7) | +18,3 |
| 2021 | -22,7 (-22,8) | -14,2 (-14,2) | -17,1 (-17,2) | +28,7 |
| 2022 | -18,1 (-20,2) | -10,6 (-12,7) | -29,4 (-31,5) | -18,2 |
| 2023 | -10,4 (-15,6) | -17,9 (-23,1) | -16,7 (-21,9) | +26,2 |
| 2024 | -7,3 (-12,4) | +0,9 (-4,2) | -8,7 (-13,8) | +24,9 |

Gli anni in perdita contati col composto sono gli stessi di quelli contati sommando i giorni (9, 7, 9).

### Solo come informazione (nessuna cambia l'esito)
| Rendimento l'anno | V1 | V2 | V3 |
|---|---|---|---|
| Prestito zero | -9,3% | -8,0% | -13,6% |
| Prestito cinque volte | -18,9% | -17,1% | -20,6% |
| Senza i titoli oggi non facili da prestare (o assenti dall'elenco: 517 su 1.648) | -11,5% | -8,7% | -14,1% |
| Scarto 0,02% per lato | -21,4% | -19,3% | -24,2% |
| Con gli interessi sui contanti accreditati | -11,0% (9 anni in perdita) | -8,2% (6) | -13,4% (9) |

### Le due gambe, prima delle spese (punti base al giorno, sul conto)
| Gamba | V1 | V2 | V3 |
|---|---|---|---|
| Comprati | +1,0 | +6,8 | +0,5 |
| Venduti | -1,3 | -6,3 | -2,0 |
| Differenza | -0,3 | +0,4 | -1,5 |

Lo studio prometteva da 5 a 20 punti base di differenza al giorno. Il ricalcolo indipendente sulle barre giornaliere (`controllo.py`) dà +1,19 (sopra) e +1,20 (sotto) per titolo, differenza zero.

## Sensibilità alle versioni vicine
Segnale più stretto (V3): peggio. Entrata alla chiusura di t (V2): vantaggio lordo ancora quasi nullo. Nessuna versione si avvicina.

## Anomalie e possibili errori
1. **Dati comuni** (`barre_tutte.parquet`): ci sono serie `IBO` (2017-2018), `IGZ`, `CBX` che sembrano titoli di prova della borsa (probabile, non verificato su un elenco ufficiale), con controvalori fino a decine di milioni al giorno. Tolti in questa prova, file non toccato.
2. `titoli_alpaca.csv` dà a serie di società il nome del fondo che oggi usa lo stesso simbolo (`BITA`, `ULTI`, `SDC`, `INFO`): chi esclude i fondi dal nome perde società.
3. Le spese sono più alte del conto a mente delle regole (circa 5 punti di commissione d'asta): la voce per azione pesa sui titoli a basso prezzo.
4. Aste mancanti o lontane oltre 5% dalla barra fra le posizioni scelte: V1 891 su 89.760, V2 420, V3 960; usata la barra.
5. V2: 624 giorni con meno di 500 titoli (minimo 471), dal margine dei candidati troppo stretto. 11.524 candidati-giorno senza scambio nel minuto (circa 0,9%), 1.553 scartati per prezzo lontano oltre 20% (un altro titolo).
6. V3: il venduto arriva al 122,6% in un giorno per il salto d'apertura (le quote si fissano sulla chiusura di t); in 2.099 giorni su 2.244 ha meno di 20 nomi in un lato.
7. Con il conto sceso, la quota scende sotto 250 $ e le posizioni sui titoli cari non si aprono (3.930 in V1).

## Versioni non previste che proporrei (non eseguite)
Nessuna: prima delle spese il vantaggio è circa zero.

## Domande aperte
Nessuna.

## Non verificato
Nessun revisore. Le aste non sono verificate su una seconda fonte. I prezzi d'asta come prezzi di esecuzione restano da provare sul conto demo. La prestabilità storica non esiste. Nessun dato dopo il 31 dicembre 2024.

## Letture scelte
Tutte in `AMBIGUITA.md` (16 punti scritti prima di ogni rendimento, due aggiunte dopo, dichiarate).
