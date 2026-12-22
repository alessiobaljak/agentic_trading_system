# Prova 135: leva sullo SPY nei giorni degli annunci importanti (22 dicembre 2026)

## Esito in breve
**Non passa.** Nessuna delle 6 varianti passa l'esame e nessuna passa il criterio del proprietario nel 2016-2024. La versione fissata V2
rende 14,72% l'anno contro 14,41% dello SPY (+0,31 punti) con discesa -38,25% contro -33,72%: il criterio fallisce sulla discesa.
**Il periodo chiuso non è stato aperto** (nessun prezzo dal 2025 scaricato o letto per questa prova).

## Cosa può sbagliare
* **Le date sono quelle effettive, non un calendario letto prima.** ALFRED non garantisce che la data fosse nota in anticipo; il calendario
  dell'ufficio del lavoro non è leggibile da qui (risposta 403). Nel 2016-2024 le date del lavoro seguono la regola pubblicata (104 su 108,
  le altre 4 spostate per festa) e i prezzi sono uno al mese a metà mese; nessun rinvio noto. Per i prezzi non c'è un controllo indipendente.
* Il filtro «un comunicato al mese» l'ha scritto chi ha eseguito (lavoro: la prima data; prezzi: la seconda), vedi `AMBIGUITA.md`.
* Quattro annunci del 2016-2024 cadono di venerdì santo, a borsa chiusa, e sono saltati (14/4/2017, 10/4/2020, 2/4/2021, 7/4/2023).
* Il debito si paga anche in V6, che in realtà non tiene nulla la notte (lettura prudente, circa 0,6% l'anno).
* 276 giorni in 9 anni sono pochi: l'errore della media giornaliera è circa 7 punti base, più grande del vantaggio cercato.

## Il controllo dei dati
Scritto per intero in `AMBIGUITA.md`, prima del calcolo. Date: `dati/date_annunci.csv` (12 l'anno per prezzi e lavoro; 8 riunioni
programmate l'anno, 7 nel 2020). Le 71 riunioni 2016-2024 coincidono con quelle della prova 17. Nessun prezzo mancante di SPY e IWM.

## La regola come è scritta
`REGOLE.md` (non modificata). Giorno d = giorno dell'annuncio, acquisto alla chiusura di d-1, vendita alla chiusura di d. Scala: giorni di
borsa. Versione fissata per il periodo chiuso: V2.

## Le varianti, 2016-2024 (2.264 giorni; costo 0,02% per lato, debito 6,75%)
| Variante | Giorni d | Annuo sul conto | Discesa | Sharpe oltre i contanti | t robusto | Prob. di battere lo SPY | Anni sotto i contanti | Esame | Criterio | Annuo a costo 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 200% solo nei giorni d | 276 | +3,30% | -21,7% | 0,16 | 0,51 | 0,04 | 2016, 2018, 2020, 2022, 2024 | no | no | +5,80% |
| **V2** 100% più 100% nei giorni d | 276 | +14,72% | -38,3% | 0,67 | 2,09 | 0,42 | 2018, 2022 | no | no | +16,10% |
| V3 solo prezzi e lavoro | 212 | +14,86% | -38,3% | 0,69 | 2,14 | 0,45 | 2018, 2022 | no | no | +15,95% |
| V4 parte in più in IWM | 276 | +14,14% | -39,5% | 0,62 | 1,92 | 0,36 | 2018, 2022 | no | no | +15,51% |
| V5 con la media a 200 giorni | 227 | +15,88% | -34,9% | 0,76 | 2,50 | 0,53 | 2018, 2022 | no | no (discesa) | +17,03% |
| V6 da apertura a chiusura | 276 | +12,01% | -34,4% | 0,57 | 1,86 | 0,30 | 2018, 2022 | no | no | +13,40% |
| SPY tenuto | | +14,41% | -33,7% | 0,73 | | | | | | |

Costi e interessi l'anno: V1 2,5% e 0,6%; V2 1,3% e 0,6%. Il costo di V2 è circa 4 punti base per annuncio.

### Anni (rendimento sul conto)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| SPY | +12,0 | +21,7 | -4,6 | +31,2 | +18,3 | +28,7 | -18,2 | +26,2 | +24,9 |
| V1 | -6,6 | +9,0 | -11,7 | +26,3 | -5,9 | +5,3 | -7,7 | +25,2 | +2,9 |
| V2 | +7,7 | +26,2 | -11,5 | +45,6 | +13,9 | +31,5 | -22,8 | +37,5 | +23,4 |
| V3 | +9,7 | +26,4 | -8,1 | +46,2 | +8,4 | +31,8 | -25,2 | +37,7 | +26,6 |
| V4 | +10,0 | +25,4 | -10,8 | +42,3 | +17,5 | +25,8 | -22,2 | +50,5 | +8,2 |
| V5 | +13,9 | +26,2 | -6,9 | +38,7 | +19,7 | +31,5 | -20,2 | +30,8 | +23,4 |
| V6 | +9,2 | +22,9 | -12,9 | +40,6 | +12,9 | +25,6 | -22,3 | +27,4 | +20,1 |

### Rischio
| | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| Beta sullo SPY | 0,25 | 1,13 | 1,09 | 1,15 | 1,06 | 1,08 |
| Media nei 82 giorni con SPY sotto -2% (SPY -3,12%) | -0,84% | -3,54% | -3,44% | -3,58% | -3,30% | -3,40% |

Correlazione dei rendimenti giornalieri con le promosse (`risultati/correlazioni.csv`):
| Promossa | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| V1 | -0,05 | 0,09 | 0,25 | 0,37 | 0,00 | 0,26 | 0,38 |
| V2 | -0,03 | 0,45 | 0,62 | 0,80 | 0,01 | 0,63 | 0,90 |
| V5 | 0,01 | 0,48 | 0,64 | 0,81 | 0,01 | 0,66 | 0,91 |

## I controlli
**Date a caso** (1.000 calendari con lo stesso numero di giorni per anno, seme 135; `risultati/date_a_caso.csv`):
| Variante | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| Annuo vero | +3,30% | +14,72% | +14,86% | +14,14% | +15,88% | +12,01% |
| Mediana a caso | +1,41% | +13,50% | +13,73% | +12,64% | +13,75% | +12,64% |
| 95° percentile a caso | +7,86% | +17,08% | +16,87% | +17,45% | +16,33% | +15,30% |
| Posizione del vero | 69% | 72% | 73% | 69% | 92% | 36% |

Nessuna variante supera il 95°: i giorni degli annunci non si distinguono da giorni qualunque.

**Giorno d+1** (stesse regole spostate di un giorno): V1 -6,9%, V2 +8,5%, V3 +9,8%, V4 +7,2%, V5 +13,1%, V6 +10,3% l'anno, tutte
peggiori del giorno giusto.

**Rendimento medio dello SPY per giorno, punti base** (`risultati/medie_per_giorno.csv`):
| | prezzi | lavoro | banca centrale | tutti | altri giorni |
|---|---|---|---|---|---|
| 1997-2015 | 5,4 | 16,5 | 33,2 | 14,2 (errore 5,3) | 2,1 |
| 2016-2024 | 4,6 | 14,8 | 8,1 | 8,8 (errore 6,9) | 5,6 |

Nel 1997-2015 l'effetto dello studio si vede; nel 2016-2024 il vantaggio è di circa 3 punti base, meno del costo di 4 punti base a
annuncio più il debito.

## 1997-2015 (solo informazione, fuori dal giudizio)
| | V1 | V2 | V3 | V4 | V5 | V6 | SPY |
|---|---|---|---|---|---|---|---|
| Annuo | +6,9% | +9,3% | +7,9% | +8,2% | +9,8% | +6,3% | +7,4% |
| Discesa | -45,9% | -63,3% | -61,6% | -59,3% | -57,2% | -63,7% | -55,2% |

## Esame e criterio
* Esame (V2): non passa (anni sotto i contanti 2018 e 2022, t robusto 2,09 sotto 3, probabilità di battere lo SPY 0,42 sotto 0,80).
* Criterio del proprietario (V2): non passa (rendimento sopra di 0,31 punti, ma discesa peggiore di 4,5 punti).
* Periodo chiuso: non aperto.

## File
`scarica.py`, `prova.py`, `varianti.csv` (30 righe: 6 varianti, a costo 0, al giorno d+1, date a caso, 1997-2015; tutte riuscite),
`risultati/riepilogo.csv`, `risultati/rendimenti_giornalieri.csv`, `verifiche_prova135.py`, `VERIFICA.md`. Commit: codice non committato.

## Varianti non previste che proporrei (non eseguite)
Nessuna: il vantaggio per annuncio nel 2016-2024 è più piccolo del suo costo, ritoccare la regola sarebbe solo adattamento ai dati.

## Domande aperte
Nessuna che blocchi il verdetto.
