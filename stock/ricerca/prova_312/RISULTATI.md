# Prova 312: risultati (2016-2024)

## Riepilogo
**La V1 (fissata) non passa. Esame intero: no** (3 anni in perdita: 2016, 2022, 2024; t robusto 0,86; probabilità con lo sconto 0,75). Nessuna delle tre versioni passa. Il 2025-2026 non è stato visto.

Da sapere subito: sui soli titoli che oggi sono facili da prestare la V1 **perde** (-5,3% l'anno, discesa -55%). Il poco guadagno viene dai titoli che nella realtà forse non si potrebbero vendere.

| Lettura scritta prima (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 6,0% contro 15,2% l'anno; discesa -44,4% contro -33,7% | no |
| 2. Probabilità di battere lo SPY, Sharpe (almeno 0,80) | 0,08 | no |
| 2. Probabilità sulla serie differenza con lo sconto (almeno 0,80) | 0,20 | no |
| 3. Rimescolato: il criterio passa al massimo in 5 giri su 100 | 0 giri | sì |
| 4. Nessun anno in perdita oltre gli interessi | 2016, 2022, 2024 (col guadagno composto anche 2020 e 2023: cinque) | no |
| 4. t robusto almeno 3 | 0,86 | no |
| 4. Probabilità con lo sconto almeno 0,80 | 0,75 | no |

I giorni efficaci (2.254) superano i giorni veri (2.245): con il tetto i numeri non cambiano.

## La prova come è scritta
`REGOLE.md`, con la nota della sessione in fondo (scarto in entrata 0,30%). Vendita allo scoperto alle 9:35 dopo un salto all'apertura di almeno 20% di una piccola società con un modulo di scaffale, ricompra all'asta di chiusura, un decimo del conto per caso, al massimo 10 al giorno, conto da 10.000 $.

## Implementazione
File in `stock/ricerca/prova_312/` (non ancora salvati in git): `casi.py` (universo e casi), `scarica.py` e `ripiego.py` (prezzi al minuto e aste), `prova.py` (conto, esame, rimescolato), `serie.csv` (serie giornaliere), `AMBIGUITA.md`, `varianti.csv`. Dati in `stock/ricerca/dati/p312/` (`esiti.json` ha tutti i numeri). `universo.parquet` è un file di passaggio cancellato: `casi.py` lo rifà. Seme 312.

## Dati
* Casi della V1: 1.369. Con `asof` alla data del caso, come scritto, mancavano 128 casi senza barre e 8 di un altro titolo (9,9%, sopra il 5% delle regole). La causa era il simbolo di oggi usato a una data in cui non esisteva. La correzione (richiesta senza `asof` solo per quei casi, controllata sulla serie giornaliera) è in `AMBIGUITA.md`, punto 12, scritta prima di ogni rendimento. Dopo: mancano 11 casi (0,8%).
* Senza barra delle 9:35 (sospensione o minuto senza scambi): 69 casi saltati (5%).
* Uscite: 1.357 all'asta, 1 alla chiusura del giorno, nessun titolo rimasto sospeso.

## Versioni provate
Tre versioni e undici informazioni sulla V1, tutte in `varianti.csv`.

| Versione | Operazioni | Guadagno l'anno | Discesa | Sharpe oltre i contanti | 10.000 $ diventano | t | Probabilità con sconto | Serie differenza | Anni in perdita |
|---|---|---|---|---|---|---|---|---|---|
| V1 (20%) | 1.286 | 6,0% | -44,4% | 0,29 | 16.766 | 0,86 | 0,75 | 0,20 | 2016, 2022, 2024 |
| V2 (15%) | 2.062 | 6,2% | -49,9% | 0,29 | 17.127 | 0,82 | 0,74 | 0,24 | 2022, 2023, 2024 (composto: anche 2020) |
| V3 (30%) | 647 | 7,9% | -33,8% | 0,41 | 19.754 | 1,19 | 0,83 | 0,20 | 2016, 2022, 2024 |
| SPY stessi giorni | | 15,2% | -33,7% | 0,77 | | | | | 2018, 2022 |

Spese comprese in ogni riga. La V1 vende in media il 14% del conto nei giorni con posizioni. Nessun giorno sotto il margine minimo alla chiusura.

## V1 per anno
| Anno | Operazioni | Medio per caso, lordo | Medio per caso, netto | Oltre gli interessi (somma) | SPY |
|---|---|---|---|---|---|
| 2016 | 68 | -0,0% | -0,4% | -3,3% | 17,9% |
| 2017 | 102 | 1,3% | 0,9% | 8,8% | 21,7% |
| 2018 | 104 | 1,2% | 0,8% | 8,2% | -4,6% |
| 2019 | 99 | 2,9% | 2,5% | 24,9% | 31,2% |
| 2020 | 252 | 0,6% | 0,1% | 3,6% | 18,3% |
| 2021 | 251 | 2,1% | 1,7% | 42,2% | 28,7% |
| 2022 | 107 | -1,1% | -1,5% | -16,4% | -18,2% |
| 2023 | 112 | 0,5% | 0,0% | 0,3% | 26,2% |
| 2024 | 191 | -0,2% | -0,7% | -12,2% | 24,9% |

## Sensibilità (informazioni sulla V1, fuori dal giudizio)
| Caso | Operazioni | Guadagno l'anno | Discesa | Anni in perdita |
|---|---|---|---|---|
| Spese di README (0,05% e 0) | 1.286 | 10,6% | -42,6% | 2016, 2022, 2024 |
| Spese doppie (0,60% e 0,10%) | 1.286 | 0,8% | -46,6% | 5 |
| Entrata 0,10% | 1.286 | 9,1% | -43,1% | 2016, 2022, 2024 |
| Entrata 1% | 1.286 | -4,0% | -50,8% | 5 |
| Prestito zero | 1.286 | 6,1% | -44,4% | 2016, 2022, 2024 |
| Prestito 15% | 1.286 | 5,6% | -44,6% | 4 |
| Senza modulo di scaffale | 1.038 | 4,1% | -37,1% | 2016, 2017, 2019, 2020 |
| Solo facili da prestare oggi | 476 | -5,3% | -55,3% | 2019, 2020, 2022, 2023, 2024 |
| Entrata 9:31 | 1.298 | 16,4% | -40,4% | 2016, 2022 |
| Entrata 10:00 | 1.306 | 1,6% | -41,8% | 5 |
| Senza i cinque casi migliori | 1.281 | 2,4% | -44,4% | 2016, 2022, 2024 |

* Titoli oggi non facili: 812 operazioni su 1.286, medio netto +1,45%; i facili -1,31%.
* Il risultato dipende molto dal minuto d'entrata: il calo si concentra nei primi minuti.
* La domanda delle regole (conta lo scaffale?): con modulo 0,87% lordo per caso, senza 0,73%. Differenza piccola, senza prova statistica fatta.
* Rimescolato: guadagno mediano -3,2% l'anno, massimo 0,4%, contro 6,0% della V1.

## Anomalie, possibili errori e cose non verificate
* I cinque casi peggiori perdono fra 104% e 177% del valore venduto (MLGO 24/6/2024, GRTS 19/1/2021, VERU 11/4/2022, PRFX 19/12/2024, SLS 10/12/2020): senza stop, fino a 18% del conto in un giorno.
* "Facile da prestare" è l'elenco di oggi; i titoli usciti dalla borsa non ci sono e risultano non facili. Sul passato non si sa.
* La regola che limita la vendita allo scoperto dopo un forte calo del giorno prima non è modellata.
* La regola del giornaliero sotto 25.000 $ non è applicata al passato.
* L'universo tiene solo chi ha avuto almeno due mesi sopra 0,5 milioni al giorno, anche dopo il caso: possibile scelta a posteriori, non misurata.
* Giorni tolti: 187 per l'elenco dei frazionamenti, 151 per la correzione dei prezzi oltre il 10%. Fondi tolti: 36 serie.
* L'elenco dei moduli di scaffale viene da `conta.py` e non è stato ricontrollato. Non si sa se ogni modulo lascia davvero azioni ancora vendibili.
* Difetto da segnalare alla sessione (non negli strumenti comuni): la richiesta al minuto con `asof` e il simbolo di `barre_tutte` perde le società che hanno cambiato simbolo.

## Versioni non previste (non eseguite)
Nessuna da proporre.

## Domande aperte
Nessuna.

## Letture scelte
Sono in `AMBIGUITA.md`, punti 1-12.
