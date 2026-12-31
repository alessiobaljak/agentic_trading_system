# Prova 297: il giorno in cui maturano le azioni dei dipendenti, previsto un anno prima

## Riepilogo
**Esame intero: no.** Versione 3 (fissata): -0,73% l'anno contro +14,41% dello SPY; 5 anni in perdita oltre gli interessi (2016, 2017, 2019, 2022, 2024). Nessuna delle tre versioni passa. Solo dati 2016-2024; il secondo periodo non è stato toccato.

## La prova come è scritta
Regole in `REGOLE.md` (con la nota della sessione). Letture chiuse in `AMBIGUITA.md` alle 14:24 del 31/12, prima di ogni rendimento.

## Implementazione
| File | Cosa fa |
|---|---|
| `scarica.py` | moduli 4 con codice F, 2015-2024 (40 pacchetti, cancellati dopo la lettura), e spesa per paga in azioni |
| `casi.py` | prezzi, giorni previsti, universo, grandezza |
| `aste297.py` | aste di chiusura (in casa e da Alpaca) |
| `conto.py` | il conto giorno per giorno |
| `prova.py` | versioni, esame, segnale rimescolato |

Dati in `stock/ricerca/dati/p297/` (7 MB). Regole già salvate in git; codice e risultati non salvati (nessun commit). Seme 297.

Casi: 44.380 giorni previsti; senza serie di prezzi 7.018, fondi 551, sotto 5 $ o 5 milioni 6.691, senza spesa 1.511, grandezza sotto 0,25 19.287, troppo vicini 2.537; **restano 6.785** (da 478 nel 2016 a 1.158 nel 2024). Moduli a più firme in 0,6% dei casi: non pesano.

## Versioni provate
Tre (le dichiarate). Ogni corsa è in `varianti.csv`, comprese le righe d'informazione (scarto, prestito zero, lotti di 100, barre senza aste).

## Risultati per versione (conto da 10.000 $, 2016-2024)
| | Operazioni | L'anno | Discesa più grande | Sharpe (252) | Spese $ (scambi + prestito) | Finale $ | Anni in perdita |
|---|---|---|---|---|---|---|---|
| V1 pressione | 4.225 | +2,89% | -31,1% | 0,29 | 1.385 + 1.501 | 12.918 | 4 |
| V2 rientro | 2.421 | -5,08% | -55,5% | -0,28 | 797 + 2.139 | 6.261 | 7 (8 col composto) |
| **V3 insieme** | 6.644 | **-0,73%** | -32,8% | 0,02 | 2.100 + 2.150 | 9.365 | 5 |
| SPY stessi giorni | 1 | +14,41% | -33,7% | 0,84 | - | circa 33.500 | - |

## L'esame, versione 3, condizione per condizione
| Condizione | Numero | Esito |
|---|---|---|
| 1. più guadagno dello SPY e discesa non peggiore | totale -6,3% contro +235,3%; discesa -32,8% contro -33,7% | no |
| 2a. probabilità di Sharpe sopra lo SPY, almeno 0,80 | 0,005 (Sharpe oltre interessi -0,11 contro 0,73) | no |
| 2b. serie differenza con lo sconto, almeno 0,80 | 0,007 | no |
| 3a. probabilità dell'esame, almeno 0,80 | 0,15 | no |
| 3b. t robusto almeno 3 | -0,33 | no |
| 4. nessun anno in perdita | 5 (2016, 2017, 2019, 2022, 2024), uguali col guadagno composto | no |
| 5. rimescolato: criterio 1 passa al massimo 5 volte su 100 | 0 | sì |

Giorni efficaci: l'esame ne conta 2.300 contro 2.264 veri. Col tetto ai giorni veri: t -0,33, probabilità contro lo SPY 0,006; l'esito non cambia.

V1: t 0,39; probabilità 0,039 / 0,024 / 0,385. V2: t -1,19; probabilità 0,001 / 0,000 / 0,032. Tutte e due «no».

## Per anno (guadagno del conto, interessi compresi, %)
| Anno | V1 | V2 | V3 | SPY | Contanti | Casi | Resa lorda D-1→D+3 meno SPY | Resa lorda D+3→D+13 meno SPY |
|---|---|---|---|---|---|---|---|---|
| 2016 | -20,0 | +21,1 | -1,3 | +12,0 | 0,3 | 478 | +0,52 | +1,48 |
| 2017 | -2,1 | -10,5 | -11,2 | +21,7 | 0,9 | 658 | -0,02 | -0,34 |
| 2018 | +6,1 | +1,6 | +8,6 | -4,6 | 1,9 | 581 | -0,18 | +1,08 |
| 2019 | -2,7 | -16,0 | -17,2 | +31,2 | 2,1 | 679 | -0,15 | -1,22 |
| 2020 | +1,0 | -2,3 | +1,5 | +18,3 | 0,4 | 710 | -0,36 | -1,38 |
| 2021 | +15,1 | -6,3 | +10,5 | +28,7 | 0,0 | 682 | -0,01 | +0,53 |
| 2022 | -3,7 | -7,6 | -9,1 | -18,2 | 2,0 | 769 | -0,21 | -0,04 |
| 2023 | +20,9 | -3,0 | +18,2 | +26,2 | 5,2 | 1.070 | -0,41 | -0,34 |
| 2024 | +17,9 | -17,5 | -1,4 | +24,9 | 5,1 | 1.158 | -0,58 | -0,02 |

## Sensibilità (solo informazione)
| Versione 3 | L'anno | Discesa |
|---|---|---|
| Criterio (scarto 0 in asta) | -0,73% | -32,8% |
| Con scarto 0,02% / 0,05% | -6,83% | -54,3% |
| Prestito zero | +1,83% | -28,8% |
| Tutti i corti a lotti di 100 (limite superiore, irrealistico) | -23,79% | -91,8% |
| Barre al posto delle aste | -0,72% | -32,9% |

V1 con scarto: -1,38% l'anno; con prestito zero +4,69%. La prova non passa né con scarto 0 né con lo scarto.

Fuori dall'esame: beta verso lo SPY 0,10 (V1 -0,07, V2 0,17). Segnale rimescolato (prezzi delle barre): totale mediano -40,6% (da -79,8% a +89,6%); il segnale vero, sulle barre, è superato da 19 giri su 100. Resa lorda media per caso: D-1→D+3 -0,22% (a favore di chi vende allo scoperto), D+3→D+13 -0,11% (contro il rientro).

| Giorno del mese del giorno visto | Casi | D-1→D+3 meno SPY | D+3→D+13 meno SPY |
|---|---|---|---|
| 1 | 1.041 | -0,39% | -0,23% |
| 15 | 920 | -0,24% | -0,00% |
| altri | 4.824 | -0,19% | -0,11% |

## Anomalie e possibili errori
* **Posti pieni:** con l'8% e il tetto del 100% per lato, in V3 6.858 gambe su circa 13.570 non entrano. I giorni previsti si addensano; il conto vede circa metà dei casi.
* Per lo stesso motivo il rimescolato, che sparge i giorni nel trimestre, non ha la stessa esposizione del segnale vero (6.462 casi in media contro 6.785, e meno affollati). La condizione 5 passa perché il criterio 1 è lontanissimo per tutti.
* Aste: in V3 13.058 prezzi d'asta, 148 mancanti e 130 lontani oltre il 5% dalla barra (usata la barra).
* Con 10.000 $: 54 vendite non aperte perché un'azione costa più dell'8% del conto. Nessuna chiusura per margine; esposizione lorda massima 2,21 volte il conto.
* Mosse oltre il 50% fra i casi: 2 nella finestra di pressione, 10 in quella del rientro. Controllate le 12: corrette e grezze coerenti (le differenze di livello sono raggruppamenti di azioni).
* Controllo dei prezzi: 56 serie toccate da `correggi()`.
* Nessun errore trovato negli strumenti comuni.

## Limiti non verificati
* Che il personale maturi negli stessi giorni degli amministratori (assunzione delle regole).
* «Prestabile» nel passato: non si sa; il 3% è applicato a tutti i corti.
* La spesa per paga in azioni può contenere valori corretti in seguito.
* L'elenco dei fondi per nome esclude anche società con «Trust» nel nome e non vede i titoli assenti da `titoli_alpaca.csv`.
* Il conto non è stato rifatto da un secondo codice.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole
Vedi `AMBIGUITA.md` (18 punti). Quelle che contano: depositi contati solo prima dell'entrata; «anno Y» = anno di fine del bilancio; 12 posti per lato senza uscite anticipate; distanza di 15 sedute applicata dopo i filtri; i contanti non comprendono il ricavato dei corti.
