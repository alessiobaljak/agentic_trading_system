# Prova 212: comprare i fondi chiusi quando scade l'offerta di diritti (2016-2024)

## Riepilogo
**V1 non passa**: cadono tutte e quattro le condizioni. Rende meno dello SPY (13,75% contro 14,48% l'anno) con una discesa peggiore (-35,9% contro -33,8%). Perde anche senza spese (13,87%). Il periodo chiuso non si apre.

## La prova come è scritta
`REGOLE.md`: V1 entra alla chiusura della prima seduta dopo la scadenza E ed esce dopo 40 sedute, 10% del conto per evento, al massimo 5 insieme, resto in SPY. V2 usa 20 sedute. V3 è V1 solo se il fondo ha reso almeno 3 punti meno dello SPY. Barre giornaliere.

## Implementazione
In ordine, dalla radice con `python3 -B -m stock.ricerca.prova_212.<nome>`: `cerca`, `documenti`, `leggi`, `annunci`, `eventi`, `prova`. Nessun salvataggio in git. Dati in `stock/ricerca/dati/p212/` (9,7 MB; i testi dei documenti sono stati cancellati e si riscaricano). Riusati: indice EDGAR di `prova_148/dati/indice.tsv`, `legame.py`, `rettifiche.py` (nessuna voce riguarda questi titoli), `contanti.py`, `prova_001/esame.py`.

## Eventi
89 offerte con scadenza letta. Utili 70: fuori 13 per prezzo o scambio, 3 perché su azioni privilegiate, 1 non più fondo, 1 senza legame, 1 con prezzo diverso dal prospetto. Per anno: 2016 2, 2017 8, 2018 10, 2019 8, 2020 4, 2021 16, 2022 9, 2023 3, 2024 10. Operazioni 69 (una saltata per i posti pieni).

## Versioni provate (tre; registro `varianti.csv`)
| | annuo | discesa | Sharpe | Sharpe oltre i contanti | t robusto | operazioni |
|---|---|---|---|---|---|---|
| V1 | 13,75% | -35,9% | 0,83 | 0,72 | 2,30 | 69 |
| V2 | 13,32% | -34,6% | 0,81 | 0,69 | 2,26 | 69 |
| V3 | 13,89% | -35,9% | 0,83 | 0,72 | 2,32 | 53 |
| SPY | 14,48% | -33,8% | 0,86 | 0,75 | | |

## Lettura di V1
1. Più dello SPY con discesa non peggiore: **no** (13,75% contro 14,48%; -35,85% contro -33,80%).
2. Probabilità, con lo sconto, di Sharpe sopra lo SPY: **0,448**, soglia 0,80 (senza sconto 0,464).
3. Serie V1 meno SPY, con lo sconto: **0,087**, soglia 0,80.
4. Segnale rimescolato: la condizione 1 passa **101 volte su 1.000**, soglia 50. Le condizioni 1, 2 e 3 insieme 0 volte, la 2 da sola 0, la 3 da sola 4. Il 68,7% dei giri rimescolati rende almeno quanto V1 (media 14,04%, fra 13,03% e 15,06% al 90%).

Accanto, fuori dalla lettura: esame intero non superato (2018 -6,5% e 2022 -19,4%; t robusto 2,30 sotto 3). La probabilità con lo sconto contro zero è 0,98.

## Per evento (solo informazione, senza spese)
| | eventi | fondo, media | meno PCEF, media (mediana) | meno SPY, media (mediana) | sopra PCEF |
|---|---|---|---|---|---|
| V1 | 70 | +2,02% | +0,93% (+1,49%) | -0,76% (-0,84%) | 61% |
| V2 | 70 | +0,17% | 0,00% (-0,04%) | -1,10% (-1,29%) | 50% |
| V3 | 54 | +1,89% | +1,02% (+1,19%) | -0,80% (-0,61%) | 59% |

## Anomalie e limiti (cosa non è verificato)
* Il primo annuncio è il primo deposito alla SEC: i comunicati non depositati non si vedono. Tocca il filtro dell'universo e V3. Lo stesso per le proroghe annunciate solo con un comunicato.
* Le offerte il cui supplemento finale non ha tutte e tre le espressioni scritte nelle regole non sono contate. Il numero delle offerte mancanti non è misurato.
* Tutti i 70 legami sono di tipo «simbolo» (il simbolo nei moduli degli amministratori, non l'impronta dei prezzi). 68 combaciano con un prezzo del prospetto, 2 non si sono potuti controllare. Un legame era sbagliato (NXG NextGen portato su SCZ) ed è stato escluso dal controllo.
* Il valore dei diritti staccati non è nei prezzi corretti di Alpaca (tocca solo il filtro di V3).
* Lo scarto denaro-lettera vero dei fondi sottili non è misurato.
* Nessuna revisione indipendente.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
In `AMBIGUITA.md` (18 punti, tutti con l'ora e prima di ogni rendimento).
