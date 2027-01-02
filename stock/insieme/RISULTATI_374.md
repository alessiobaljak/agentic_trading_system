# Prova 374: le strategie a tempo, intere, in un conto solo (2 gennaio 2027; solo fino al 31/12/2024)

**La versione fissata (A) passa le tre condizioni sul 2016-2024. Sul 2000-2015, identica, va male: discesa -62% e sette anni in rosso.** Nessun revisore. 2025-2026 non aperto.
Regole `REGOLE_374.md`, letture `AMBIGUITA_374.md`, parità superata per tutte le 11 (`risultati_374/parita.csv`). Esame con 3 versioni; in tutto 35 versioni di conti insieme su queste strategie.

## Versioni e confronti, 4/1/2016 - 31/12/2024, 10.000 $
| | l'anno | discesa | Sharpe oltre i contanti | mesi in guadagno su 100 | mese peggiore | anni in rosso (netto) |
|---|---|---|---|---|---|---|
| **A (fissata)** | 31,2% | -24,4% | 1,26 | 73 | -13,5% | nessuno |
| B | 29,7% | -33,7% | 1,03 | 68 | -14,5% | 2022 |
| C | 25,4% | -24,5% | 1,00 | 69 | -17,6% | 2022 |
| SPY | 14,4% | -33,7% | 0,73 | 71 | -12,5% | 2018, 2022 |
| migliore da sola (VIX) | 17,1% | -16,8% | 1,09 | 70 | -9,1% | 2018 |
| VIX alla discesa di A (x 1,43) | 21,4% | -24,4% | 1,00 | 67 | -13,3% | 2018, 2022 |
| le 11 a 1/11 | 12,7% | -14,5% | 1,00 | 69 | -5,3% | 2022 |
| le quattro di A a 1/4 | 11,4% | -5,6% | 1,41 | 75 | -3,8% | nessuno |

## Le condizioni
| Condizione | A | B | C |
|---|---|---|---|
| 1. più dello SPY, discesa non peggiore | sì (31,2 contro 14,4; -24,4 contro -33,7) | no (discesa uguale allo SPY, -33,7, di un filo peggiore) | sì |
| 2. due probabilità di battere lo SPY da 0,80 | sì (0,96; 1,00) | sì (0,84; 0,99) | no (0,82; 0,78) |
| 3. esame intero | **passa** (t 4,39; con lo sconto 1,00) | no (2022; t 3,61) | passa (t 3,55) |

## Anno per anno (netto, %)
| anno | A | B | C | SPY | VIX | 11 parti | contanti | A oltre interessi |
|---|---|---|---|---|---|---|---|---|
| 2016 | 10,0 | 9,5 | 7,5 | 12,0 | 8,5 | 8,3 | 0,3 | 9,7 |
| 2017 | 28,7 | 31,8 | 18,9 | 21,7 | 19,4 | 16,1 | 0,9 | 27,5 |
| 2018 | 9,9 | 1,8 | 15,9 | -4,6 | -3,1 | 0,9 | 1,9 | 7,8 |
| 2019 | 54,6 | 55,7 | 52,2 | 31,2 | 22,6 | 21,4 | 2,1 | 51,4 |
| 2020 | 71,7 | 75,5 | 55,5 | 18,3 | 32,4 | 19,5 | 0,4 | 71,1 |
| 2021 | 44,5 | 60,4 | 33,8 | 28,7 | 26,2 | 19,4 | 0,0 | 44,5 |
| 2022 | 0,5 | -18,2 | -2,5 | -18,2 | 0,4 | -8,3 | 2,0 | -1,5 |
| 2023 | 36,6 | 35,7 | 27,5 | 26,2 | 25,0 | 21,1 | 5,2 | 29,9 |
| 2024 | 39,6 | 45,1 | 31,2 | 24,9 | 28,0 | 19,8 | 5,1 | 32,9 |

**2022 di A**: +0,5% netto; oltre gli interessi composto -1,5%. L'esame (`esame.py`) conta l'anno sulla media dei giorni (+3,6%) e lo dà positivo.
Senza 2020 e 2021: A 24,5% l'anno, SPY 12,0%, VIX 13,8%.

## Controlli (l'anno / discesa / anni in rosso netti)
| | A | B | C | VIX da sola |
|---|---|---|---|---|
| spese doppie | 27,0 / -26,0 / 2022 | 24,6 / -35,4 / 2018, 2022 | 19,2 / -25,6 / 2022 | 16,7 / -17,0 / 2018, 2022 |
| un giorno di ritardo | 24,4 / -31,4 / 2022 | 20,6 / -38,8 / 2018, 2022 | 22,1 / -29,0 / 2022 | 14,8 / -23,6 / 2022 |

A resta sopra lo SPY con discesa non peggiore in tutti e due, ma perde il «nessun anno in rosso».

## Il caso (solo A)
* 330 scelte di 4 fra le 11: A è 1ª per Sharpe (99,7° percentile; mediana 0,75, 95° 1,01) e 5ª per rendimento annuo (98,5°; mediana 21,2%, 95° 27,4%).
* **Fra le 330, l'unica senza anni in rosso dal 2018 è A** (scelta dopo aver visto gli anni: non è una prova di bravura). 52 su 330 battono lo SPY con discesa non peggiore.
* 200 giri con i segnali fatti scorrere: A al 100° percentile (mediana 10,4% l'anno, 95° 16,8%).

## Il passato lungo: A identica, 3/1/2000 - 31/12/2015
A 6,9% l'anno, discesa **-62,1%** (9/2000 - 2/2003, recuperata a 11/2009), 58 mesi in guadagno su 100, t 1,65, probabilità contro lo SPY 0,66. SPY 4,0% e -55,2%. **Non passerebbe né la condizione 1, né la 2, né la 3.**
| anno | A | SPY | 88 | 35 | 20 | VIX |
|---|---|---|---|---|---|---|
| 2000 | -0,8 | -9,7 | 0,0 | 6,2 | -6,0 | 4,2 |
| 2001 | -23,4 | -11,8 | 0,0 | -5,5 | -4,9 | -18,0 |
| 2002 | -21,5 | -21,6 | 3,8 | 18,6 | -18,2 | -21,9 |
| 2003 | 49,6 | 28,2 | -0,7 | 16,8 | 11,7 | 28,1 |
| 2004 | 15,6 | 10,7 | -1,0 | 4,0 | 8,6 | 11,2 |
| 2005 | -5,2 | 4,8 | 0,9 | -7,8 | 4,0 | 1,2 |
| 2006 | 9,1 | 15,8 | 4,6 | 6,7 | 8,0 | 18,5 |
| 2007 | 8,7 | 5,1 | 6,8 | 10,3 | 10,1 | 8,6 |
| 2008 | -4,1 | -36,8 | 5,5 | 16,4 | -3,9 | -6,0 |
| 2009 | 29,4 | 26,4 | -1,0 | 20,4 | -9,3 | 18,6 |
| 2010 | 48,8 | 15,1 | 4,7 | 11,5 | 11,3 | 21,2 |
| 2011 | -13,2 | 1,9 | 1,3 | -9,0 | 8,5 | 6,6 |
| 2012 | 12,1 | 16,0 | 2,9 | 3,3 | 10,3 | 10,9 |
| 2013 | 30,0 | 32,3 | -0,8 | 7,8 | 11,1 | 20,8 |
| 2014 | 8,6 | 13,5 | 1,4 | -3,0 | 7,6 | 9,8 |
| 2015 | -1,6 | 1,2 | 0,4 | 3,6 | 0,6 | 0,5 |

Spese doppie: 3,4% / -64,9%. Un giorno di ritardo: 8,1% / -70,6%. Senza le chiusure di borsa non previste: 6,9% / -62,1% (non pesano). 2003-2015: 12,9% contro 8,8% dello SPY, discesa -47,0% contro -55,2%.

## Come lavora A (2016-2024)
* In mercato 92 giorni su 100; di notte in media 1,27 volte il conto, massimo 1,98; margine sempre bastato.
* Spese 3,2 punti l'anno, debito 2,6, interessi incassati 0,2. Scambi 120 volte il conto l'anno, circa 155 ordini. Ordine più piccolo 269 $, nessuno sotto 1 $. Comprato e venduto lo stesso fondo nello stesso giorno: 22 volte in nove anni.
* Discesa peggiore: 27/12/2021 - 16/6/2022, recuperata a 11/2022.

## Cosa regge e cosa no
**Regge** (2016-2024): più del doppio dello SPY con discesa più piccola; regge a spese doppie, a un giorno di ritardo e senza 2020-2021; i segnali contano (a segnali scorsi non si avvicina); le strategie intere rendono molto più delle fette.
**Non regge**: «nessun anno in rosso» è in buona parte costruito dalla scelta, si perde con spese doppie o un giorno di ritardo, e nel 2000-2015 ci sono sette anni in rosso e -62%. Scende più della VIX da sola (-24,4 contro -16,8) e ha uno Sharpe sotto le stesse quattro a quote di un quarto.

## Problemi
* **Bloccanti**: nessuno trovato nel calcolo.
* **Alto**: A è stata scelta dopo aver letto gli anni 2016-2024 delle singole.
* **Alto**: sul 2000-2015 discesa -62,1% contro -55,2% dello SPY, 2001 -23,4%, 2002 -21,5%.
* **Alto**: il 2022 è in pari per un soffio (+0,5% netto, -1,5% oltre gli interessi composto).
* **Alto**: il 2025-2026 non è pulito.
* Medio: il 35 e la VIX sul 2000-2015 erano già stati visti dalle loro prove; contanti prima del 2006 a zero; 88 spenta fino a luglio 2002.
* Non verificato: nessun revisore; ordini veri alle 9:35 e 15:50 (il conto usa apertura e chiusura); frazioni con leva su Alpaca; codice non salvato in git.

## File
`calcolo_374.py` (`parita | versioni | caso N M | scorri N M | passato | riassunto_caso`), `varianti_374.csv`, `risultati_374/` (`versioni.json`, `caso.json`, `passato.json`, `serie.csv.gz`, `serie_sole.csv.gz`, `serie_2000_2015.csv.gz`, `per_anno.csv`, `per_anno_2000_2015.csv`, `parita.csv`).
