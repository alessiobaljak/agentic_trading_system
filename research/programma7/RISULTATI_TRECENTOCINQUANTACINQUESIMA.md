# Prova 355 — risultati (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame: tutte in perdita. Il periodo chiuso non si apre e la rilettura al minuto (solo per chi passa) non si fa.

| Versione | Entrate | Netto composto | Netto (somma) | Sharpe 365 | Discesa | t robusto | Probabilità | Esito |
|---|---|---|---|---|---|---|---|---|
| A | 200 | -39.6% | -45.8% | -0.76 | -43.6% | -1.74 | 0.04 | non promettente |
| B | 476 | -44.8% | -52.2% | -0.69 | -48.2% | -1.45 | 0.07 | non promettente |
| C | 229 | -41.6% | -47.2% | -0.65 | -48.2% | -1.31 | 0.09 | non promettente |

## La prova come è scritta
`research/programma7/TRECENTOCINQUANTACINQUESIMA.md`, compresi i 12 punti chiusi prima del calcolo (salvataggio 7bd5901c). A: soglia 50% con copertura in Bitcoin (principale). B: 30% con copertura. C: 50% senza copertura.

## Implementazione
`research/programma7/trecentocinquantacinquesima.py`; uscite in `research/programma7/risultati_trecentocinquantacinquesima/` (giorni, operazioni, settimane, esito.json). Dati: solo `lettori.giornaliere()` e `funding()`, più i minimi e passi dei contratti. Niente salvato in git dal ricercatore.
Verifiche fatte: lordo meno spese meno funding uguale al netto di ogni giorno; somma delle operazioni uguale alla variazione del conto; le 229 uscite di C rifatte a parte dai prezzi (0 differenze); dati cancellati dopo il 30 settembre 2021 e dopo il 15 marzo 2023 lasciano uguali le entrate precedenti.

## Versioni provate
Tre (A, B, C). Registro `research/trials/355.csv`: 12 righe. Righe 1-3: primo giro, errore mio (nel tetto del 100% contava il Bitcoin di posizioni appena chiuse). Righe 4-6: secondo giro, errore mio (l'arrotondamento del Bitcoin faceva superare il tetto fino al 3%); le righe 7-9 lo segnano. Righe 10-12: risultati validi. Gli esiti dei tre giri sono uguali: nessuna passa.

## Risultati per versione e per anno
Percentuali per anno: lordo, spese e funding sono la somma dei contributi giornalieri (lordo meno spese meno funding = netto somma). Funding negativo = incassato. Netto delle operazioni in USDT, con la parte di Bitcoin.

### Versione A (segnali 260)
| Anno | Entrate | Netto composto | Netto somma | Lordo | Spese | Funding | Giorni medi | Vinte | Vincita media | Perdita media | Obiettivo/stop/tempo | Spese+funding per operazione |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 117 | -25.5% | -26.2% | -26.7% | +2.6% | -3.1% | 3.6 | +53.0% | 9.11 | -14.91 | 63/52/2 | -0.0% |
| 2022 | 27 | -4.7% | -4.2% | -2.9% | +0.6% | +0.7% | 3.7 | +51.9% | 10.42 | -13.89 | 16/11/0 | +0.5% |
| 2023 | 35 | -3.3% | -2.9% | -1.6% | +0.7% | +0.6% | 2.8 | +51.4% | 7.31 | -9.11 | 18/17/0 | +0.4% |
| 2024 | 21 | -12.1% | -12.5% | -12.0% | +0.5% | -0.0% | 2.3 | +42.9% | 8.59 | -13.34 | 8/13/0 | +0.2% |
| 2021-2024 | 200 | -39.6% | -45.8% | -43.2% | +4.4% | -1.9% | 3.4 | +51.5% | 8.93 | -13.56 | 105/93/2 | +0.1% |

Sharpe su 52 settimane -0.74. Discesa ai prezzi peggiori -43.9%. Conto finale 604 USDT. Giorni con posizioni 402, al massimo 5 posizioni, peso massimo di una moneta +15.3%, esposizione massima +111.0% (solo per salita dei prezzi dopo l'apertura).
Saltate: posti pieni 30, Bitcoin sotto il passo 29, sotto il minimo 1, già in posizione 0, apertura sopra H 0. Ridotte per il tetto 8. Aumenti di copertura non eseguiti 21; scoperto medio +2.4%, massimo +10.5% del conto.
Perdite peggiori (USDT): BELUSDT 2022-06-01 -45.3; CHRUSDT 2021-07-17 -44.7; SANDUSDT 2021-11-01 -39.5; ENJUSDT 2021-01-22 -33.1; IOSTUSDT 2021-01-11 -32.8.

### Versione B (segnali 882)
| Anno | Entrate | Netto composto | Netto somma | Lordo | Spese | Funding | Giorni medi | Vinte | Vincita media | Perdita media | Obiettivo/stop/tempo | Spese+funding per operazione |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 257 | -30.2% | -31.2% | -31.1% | +5.1% | -5.0% | 3.1 | +51.4% | 7.57 | -10.41 | 127/127/3 | +0.0% |
| 2022 | 99 | -1.8% | -0.6% | +3.0% | +2.3% | +1.4% | 3.1 | +55.6% | 6.22 | -8.06 | 62/37/0 | +0.4% |
| 2023 | 104 | -21.2% | -22.6% | -18.3% | +2.3% | +2.0% | 2.6 | +42.3% | 7.10 | -7.63 | 45/59/0 | +0.4% |
| 2024 | 16 | +2.1% | +2.2% | +2.6% | +0.3% | +0.0% | 1.8 | +56.2% | 5.88 | -5.90 | 9/7/0 | +0.2% |
| 2021-2024 | 476 | -44.8% | -52.2% | -43.8% | +10.0% | -1.6% | 3.0 | +50.4% | 7.11 | -9.13 | 243/230/3 | +0.2% |

Sharpe su 52 settimane -0.68. Discesa ai prezzi peggiori -49.6%. Conto finale 552 USDT. Giorni con posizioni 653, al massimo 5 posizioni, peso massimo di una moneta +14.6%, esposizione massima +106.3% (solo per salita dei prezzi dopo l'apertura).
Saltate: posti pieni 239, Bitcoin sotto il passo 163, sotto il minimo 3, già in posizione 1, apertura sopra H 0. Ridotte per il tetto 23. Aumenti di copertura non eseguiti 43; scoperto medio +2.4%, massimo +13.4% del conto.
Perdite peggiori (USDT): BELUSDT 2022-06-01 -44.1; CHRUSDT 2021-07-17 -42.4; SANDUSDT 2021-11-01 -38.0; ENJUSDT 2021-01-22 -30.1; STMXUSDT 2023-09-18 -29.6.

### Versione C (segnali 260)
| Anno | Entrate | Netto composto | Netto somma | Lordo | Spese | Funding | Giorni medi | Vinte | Vincita media | Perdita media | Obiettivo/stop/tempo | Spese+funding per operazione |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 117 | -31.5% | -33.5% | -41.4% | +1.6% | -9.5% | 3.6 | +51.3% | 10.55 | -16.63 | 63/52/2 | -0.7% |
| 2022 | 27 | -0.0% | +0.7% | +1.6% | +0.4% | +0.6% | 3.7 | +51.9% | 11.34 | -12.21 | 16/11/0 | +0.4% |
| 2023 | 35 | -1.3% | -0.7% | +0.0% | +0.5% | +0.3% | 2.8 | +51.4% | 8.78 | -9.80 | 18/17/0 | +0.2% |
| 2024 | 50 | -13.7% | -13.7% | -14.0% | +0.7% | -1.1% | 3.2 | +46.0% | 8.06 | -10.31 | 26/24/0 | -0.1% |
| 2021-2024 | 229 | -41.6% | -47.2% | -53.8% | +3.2% | -9.8% | 3.4 | +50.2% | 9.87 | -13.61 | 123/104/2 | -0.3% |

Sharpe su 52 settimane -0.64. Discesa ai prezzi peggiori -48.3%. Conto finale 584 USDT. Giorni con posizioni 483, al massimo 5 posizioni, peso massimo di una moneta +15.0%, esposizione massima +59.0% (solo per salita dei prezzi dopo l'apertura).
Saltate: posti pieni 30, Bitcoin sotto il passo 0, sotto il minimo 1, già in posizione 0, apertura sopra H 0. Ridotte per il tetto 0. Aumenti di copertura non eseguiti 0; scoperto medio +0.0%, massimo +0.0% del conto.
Perdite peggiori (USDT): CHRUSDT 2021-07-17 -49.1; BELUSDT 2022-06-01 -41.4; SANDUSDT 2021-11-01 -39.7; ENJUSDT 2021-01-22 -36.7; IOSTUSDT 2021-01-11 -32.6.

## Controlli scritti prima (informano)
| Versione | Controllo | Entrate | Netto composto | Sharpe 52 | Discesa | Anni 2021, 2022, 2023, 2024 |
|---|---|---|---|---|---|---|
| A | ritardo di un giorno | 176 | -4.1% | -0.05 | -19.7% | +10.4% -7.8% +2.2% -7.8% |
| A | conto severo | 199 | -44.2% | -0.85 | -47.9% | -27.9% -5.4% -5.8% -13.2% |
| A | senza aspettare il calo | 331 | -29.8% | -0.54 | -40.0% | -2.1% -7.0% -13.9% -10.5% |
| A | senza i 5 giorni migliori | - | -51.9% | - | - | - |
| B | ritardo di un giorno | 427 | -20.6% | -0.33 | -26.9% | -5.8% -1.9% -15.3% +1.6% |
| B | conto severo | 469 | -49.0% | -0.78 | -54.3% | -35.3% -6.1% -21.8% +7.2% |
| B | senza aspettare il calo | 674 | -60.0% | -1.16 | -64.4% | -31.2% -8.5% -36.4% +0.0% |
| B | senza i 5 giorni migliori | - | -57.2% | - | - | - |
| C | ritardo di un giorno | 204 | -9.6% | -0.12 | -24.7% | +2.0% -3.0% +2.4% -10.9% |
| C | conto severo | 229 | -43.5% | -0.68 | -49.7% | -32.6% -0.4% -1.7% -14.5% |
| C | senza aspettare il calo | 353 | -43.3% | -0.90 | -46.9% | -11.5% -1.0% -16.5% -22.6% |
| C | senza i 5 giorni migliori | - | -56.0% | - | - | - |

| Versione | Netto mediano a caso | 5%-95% | Estrazioni peggiori della versione | Sharpe mediano a caso | Estrazioni con Sharpe peggiore | Entrate medie |
|---|---|---|---|---|---|---|
| A | -19.5% | -29.8% / -4.4% | +0.5% | -0.88 | +62.5% | 199 |
| B | -30.9% | -45.7% / -14.5% | +6.0% | -0.96 | +76.0% | 472 |
| C | -26.3% | -38.4% / -14.0% | +2.5% | -0.88 | +76.5% | 228 |

200 estrazioni, seme 355.

## Sensibilità alle versioni vicine
Solo confronto fra le tre versioni: soglia 30% o 50% e con o senza copertura non cambiano l'esito.

## Anomalie e possibili errori
1. **Il passo minimo di Bitcoin ha tolto molte entrate alle versioni coperte, soprattutto nel 2024.** Con il conto sceso e Bitcoin alto, il 10% del conto non arriva a 0,001 Bitcoin e la posizione si salta (regola chiusa al punto 6). A nel 2024: 21 entrate (C, senza copertura: 50). B nel 2024: 16 entrate (179 casi contati). L'anno 2024 in guadagno di B poggia su questi pochi casi.
2. Nel controllo senza attesa di B il 2024 è zero esatto per lo stesso motivo: nessuna entrata possibile. Quel controllo non è confrontabile con la versione per il 2024.
3. **Pochi casi** (meno di 30 entrate in un anno): A nel 2022 e nel 2024, B nel 2024, C nel 2022.
4. Con il ritardo di un giorno la perdita è molto minore in tutte le versioni. È un controllo: non è una versione e non ne propongo una da questo.
5. Liquidazione non simulata; il conto non scende mai sotto 500 USDT. Nessun regolamento di funding stimato, nessuna moneta senza funding.
6. Entrata all'01:00 (`CHI_CALCOLA.md`, errore 2) non calcolata: le regole ammettono solo dati giornalieri e funding.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte da me
* Funding: prezzo = apertura del giorno per i regolamenti dentro il giorno, apertura del giorno dopo per la mezzanotte.
* Controllo a caso: stesso limite di 5 posti, tetto e minimi del conto vero della prova; per questo le entrate medie estratte possono essere un poco diverse.
* Ritardo: nessun limite di posti né di una posizione per moneta (sono le stesse operazioni della versione); il tetto del 100% resta.
* Controllo senza attesa: universo con i 30 giorni prima dell'ultimo giorno di salita e 15 giorni di scambi fino a quel giorno.
* Costo del Bitcoin, funding e risultato della copertura divisi fra le operazioni in proporzione alla loro quota di Bitcoin.
* Perdita e vincita medie sono in USDT.

## Fatti per la scheda
* Con un conto di circa 1.000 USDT, una copertura del 10% del conto sta vicino al passo di 0,001 Bitcoin: nel 2024 (Bitcoin oltre 60.000) può non essere eseguibile.
