# Prova 293: i reclami dei clienti come allarme sui conti futuri (calcolo del 31 dicembre 2026, solo fino al 31/12/2024)

## Riepilogo
**La prova non passa. Esame intero: no.** La versione fissata (V1) da maggio 2016 a dicembre 2024 perde il 10,6% (-1,28% l'anno), mentre lo SPY degli stessi giorni fa +227% (+14,7% l'anno). Discesa 24,1% contro 33,7%.
Anni in perdita di V1 oltre gli interessi: 2017, 2018, 2021, 2024.

| Condizione scritta prima | Numero (V1) | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -10,6% contro +227,0%; 24,1% contro 33,7% | no (rendimento) |
| 2a. Probabilità Sharpe sopra lo SPY almeno 0,80 | 0,001 | no |
| 2b. Probabilità della serie differenza, sconto per 3 versioni, almeno 0,80 | 0,003 | no |
| 3. Segnale rimescolato: criterio 1 al massimo 5 su 100 | 0 su 100 | soddisfatta (non dice niente: il criterio non passa mai) |
| 4. Nessun anno in perdita | 2017, 2018, 2021, 2024 | no |
| 4. t robusto almeno 3 | -0,96 (con i giorni efficaci non sopra i veri: -0,91) | no |
| 4. Probabilità con lo sconto almeno 0,80 | 0,089 (senza sconto, giorni non sopra i veri: 0,18) | no |

Il periodo 2025-2026 non si apre.

## La prova come è scritta
`REGOLE.md` (con la nota della sessione sui 30 reclami). Scelte di lettura in `AMBIGUITA.md`, chiuse prima di ogni rendimento.

## Implementazione
In `stock/ricerca/prova_293/`: `scarica.py` (reclami), `fai_legame.py` -> `legame_reclami.csv`, `scarica_barre.py`, `dati.py` (universo e segnali), `conto.py` (motore), `prova.py` (aste, versioni, esame). Dati in `stock/ricerca/dati/p293/` (3,2 MB). Nessun salvataggio in git (non mi è permesso).
Rifare: i comandi in testa a ogni file, in quest'ordine; seme 293.

Numeri dei dati: 6.903.320 reclami 2015-2024; 1.150 nomi con almeno 30 reclami in 12 mesi; 237 nomi legati a 218 simboli; 185 società passate dall'universo; per mese da 78 a 121 società (mediana 91), per V2 da 68 a 116.
Le regole ne stimavano 40-70: sono molte di più. V2: 677 società-mese su 10.248 senza numero di azioni. Aste: 27 titoli-giorno su 10.468 senza asta (usata la barra).

## Versioni provate
Tre, quelle scritte: V1 (fissata), V2, V3. In `varianti.csv` anche le sei righe di informazione (prestito zero e debito compensato) e il segnale rimescolato.

## Risultati per versione (2 maggio 2016 - 31 dicembre 2024, conto di 10.000 $)
| | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| Posizioni aperte (comprate + vendute) | 3.382 + 3.095 | 3.154 + 3.057 | 3.382 + 3.128 | 1 |
| Scambi | 7.726 | 6.500 | 7.743 | 1 |
| Rendimento totale | -10,6% | -44,4% | -42,4% | +227,0% |
| Rendimento l'anno | -1,28% | -6,55% | -6,17% | +14,66% |
| Discesa più grande | -24,1% | -53,1% | -49,9% | -33,7% |
| Sharpe (252 giorni) | -0,09 | -0,49 | -0,40 | 0,85 |
| Sharpe oltre i contanti | -0,31 | -0,65 | -0,54 | 0,74 |
| Commissioni e tasse | 192 $ | 94 $ | 235 $ | 0 |
| Prestito dei titoli | 1.996 $ | 2.062 $ | 2.440 $ | 0 |
| Interessi sul debito | 108 $ | 125 $ | 2.162 $ | 0 |
| Corti non aperti (quote intere) | 289 su 3.384 | 95 su 3.155 | 256 su 3.384 | |
| Chiusure forzate | 0 | 0 | 1 | |
| t robusto | -0,96 | -2,03 | -1,67 | |
| Probabilità con lo sconto | 0,089 | 0,009 | 0,022 | |

Con i giorni efficaci non sopra i veri (2.182): t -0,91 / -1,92 / -1,60; probabilità di battere lo SPY 0,001 / 0,000 / 0,000; della serie differenza (senza sconto) 0,004 / 0,003 / 0,001. L'esame contava più giorni dei veri (2.423 / 2.431 / 2.386).

Anni in perdita oltre gli interessi:
- somma dei giorni (esame): V1 2017, 2018, 2021, 2024; V2 2017, 2018, 2019, 2020, 2021, 2023, 2024; V3 2017, 2018, 2020, 2021, 2024;
- guadagno composto: V1 e V2 gli stessi; V3 uno in più (2022).

## Per anno (rendimento del conto; 2016 da maggio)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | +2,4% | +3,7% | +1,2% | +9,2% |
| 2017 | -9,2% | -2,9% | -16,9% | +21,7% |
| 2018 | -5,7% | +0,1% | -12,7% | -4,6% |
| 2019 | +5,7% | +1,6% | +4,1% | +31,2% |
| 2020 | +1,8% | -22,0% | -5,8% | +18,3% |
| 2021 | -14,9% | -3,4% | -24,4% | +28,7% |
| 2022 | +3,0% | +9,5% | +1,5% | -18,2% |
| 2023 | +15,2% | -28,9% | +20,7% | +26,2% |
| 2024 | -6,0% | -7,5% | -13,5% | +24,9% |

In V1 i comprati rendono in media l'1,31% al mese e i venduti l'1,28%: fra i due non c'è differenza.

## Sensibilità alle versioni vicine (informazione)
| | Totale | Discesa |
|---|---|---|
| V1 con prestito zero | +15,4% | -17,0% |
| V1 con debito compensato | -9,6% | -23,9% |
| V2 con prestito zero | -31,8% | -48,0% |
| V3 con prestito zero | -16,0% | -37,1% |
| V1 da gennaio 2016 (quattro mesi in contanti), SPY +240,0% | -10,5% | -24,1% |

Segnale rimescolato (100 giri): totale mediano -12,9% (dal -34,7% al +18,7% fra il 5% e il 95%); 44 giri fanno meglio di V1. Il segnale non si distingue dal caso.

## Anomalie e possibili errori
1. **Alto, dati comuni**: `dati/barre_complete.parquet` non ha le serie di alcune società. La più grande è TCF Financial fino a luglio 2019 (40 società-mese nell'universo); poi RM, HMPT, TFSL, BMTX (1-2 mesi) e altre mai arrivate alle soglie (Ditech/Walter fra queste). Scaricate in `dati/p293/barre_mancanti.parquet`; il file comune non è toccato.
2. **Medio**: nel file comune la serie porta il simbolo di oggi. BB&T è sotto TFC (il simbolo BBT è un'altra società), BancorpSouth sotto CADE, BNY Mellon sotto BNY, First Republic sotto FRCB, LendingClub sotto HAPN, Symantec sotto GEN. Qui è gestito a mano; un legame fatto coi simboli di allora sbaglia.
3. **Medio**: il legame è fatto a memoria, non controllato con una fonte esterna (chi possiede quale nome e da quando). Una decina di nomi ambigui è rimasta fuori.
4. **Medio**: per la lettura letterale delle date, un'acquisizione può far salire il segnale senza che i clienti siano peggiorati (Netspend in GPN, Shellpoint in NRZ, RoundPoint in TWO).
5. **Basso**: l'archivio dei reclami è quello di oggi; reclami tolti o corretti non si ricostruiscono.
6. **Basso**: `date_received_max` dell'archivio è compreso nel filtro (un primo scarico contava due volte il primo giorno di ogni mese; rifatto prima di ogni conto).
7. **Basso**: dei venduti allo scoperto, 2.840 posizioni-mese su titoli oggi facili da prestare, 197 oggi difficili, 347 su titoli spariti. Il prestito è 3% per tutti, senza il costo a lotti di 100 (sul passato non si sa chi era difficile). Con la prova già molto sotto non cambia l'esito.

## Versioni non previste che proporrei (non eseguite)
La storia dei reclami attribuita a chi possiede la società alla data della decisione (toglie i salti da acquisizione). Non mi aspetto che cambi l'esito.

## Domande aperte
Nessuna sull'esito. Per la sessione principale: completare `barre_complete.parquet` con TCF Financial (2016 - luglio 2019)?

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (punti 1-17 e 3bis). Le principali: serie dalla prima entrata (maggio 2016); reclami al proprietario del nome nel mese di ricevimento; società madre quotata, certificati esteri compresi; il ricavato dei corti non frutta.
