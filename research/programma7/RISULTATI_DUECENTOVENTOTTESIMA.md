# Risultati prova 228: ogni lunedì la strategia in corso andata meglio di recente

## Riepilogo
Nessuna delle tre varianti passa. Dei cinque punti: A ne passa 1, B 2, C 1. L'esame in vigore dà NON PROMETTENTE a tutte e tre (probabilità 0,28 / 0,42 / 0,31; t robusto 2,45 / 2,87 / 2,66). Tutte e tre hanno Sharpe sotto F5 da sola (2,09) e sotto le quattro a quote fisse (2,11). Solo periodo di sviluppo, 208 settimane (lunedì 4 gennaio 2021 – 23 dicembre 2024). Periodo chiuso non toccato.

## La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOVENTOTTESIMA.md` (commit e9b14bb): «Ogni lunedì si mette il 100% nella strategia con il rendimento composto più alto nelle N settimane finite prima [...] Per le prime N settimane si tiene F5», A = 4, B = 13, C = 26 settimane; spesa del cambio 0,28% (sensibilità 0,14% e 0,56%); confronti: F5 da sola, quattro a quote fisse, scelta a caso (200 giri, seme 228); cinque punti del «quando passa». Scala di tempo: settimana (lunedì-domenica), Sharpe su 52 settimane.

## Implementazione
`research/programma7/duecentoventottesima.py` (commit del repo al momento del calcolo: lo stesso di e9b14bb più i file non committati di questa prova; il commit lo fa la sessione principale). Esecuzione: `python3 -m research.programma7.duecentoventottesima` (circa 1 minuto). Le righe dei file delle serie dopo il 23 dicembre 2024 si scartano alla lettura; `vault.controlla_serie` prima di salvare; il mazzo dell'esame è tagliato come nella prova 223.

## Varianti provate
9 righe in `research/trials/duecentoventottesima.csv`: A, B, C, e per ciascuna spese a metà (`_spese_meta`) e doppie (`_spese_doppie`). Nessuna fallita. Altro: nessuna variante non prevista eseguita.

## Risultati (settimane in comune: 208; anni 2021-2024; esposizione 200% delle serie)
| | Sharpe | rendimento medio annuo | discesa | anni negativi | cambi | spese (punti l'anno) |
|---|---|---|---|---|---|---|
| F5 da sola | 2,09 | | -31,0% | 0 | | |
| quattro a quote fisse | 2,11 | | -26,8% | 0 | | |
| A (4 sett.) | 1,61 | 50,7% | -40,3% | 0 | 71 | 4,97 |
| B (13 sett.) | 1,86 | 58,4% | -27,6% | 0 | 34 | 2,38 |
| C (26 sett.) | 1,68 | 53,1% | -39,9% | 0 | 27 | 1,89 |

Composto sul periodo: F5 +1011%, quote fisse +817%, A +521%, B +744%, C +582%.

Esame in vigore (`asticella.esame`, famiglia nuova di tre serie): A probabilità 0,28, t 2,45; B 0,42, 2,87; C 0,31, 2,66; tutte e tre ogni anno positivo, ma NON PROMETTENTE. Settimane efficaci: in `risultati_duecentoventottesima/esame.json`.

I cinque punti (1 esame, 2 Sharpe almeno 0,10 sopra F5 e sopra le quote fisse, 3 discesa non più profonda di F5, 4 anni negativi non più di F5, 5 sopra il 95° percentile del caso):
* A: no, no, no (-40,3% contro -31,0%), sì (0 e 0), no
* B: no, no, sì (-27,6%), sì, no
* C: no, no, no (-39,9%), sì, no

Contro il caso (lettura principale, 200 giri, seme 228): percentile dello Sharpe della variante A 15, B 70,5, C 33; 95° percentile del caso 2,06 / 2,06 / 1,99. Controllo con lo stesso numero esatto di cambi: percentile 18,5 / 68,0 / 38,5.

Sensibilità delle spese (Sharpe a metà / normali / doppie): A 1,69 / 1,61 / 1,45; B 1,90 / 1,86 / 1,78; C 1,71 / 1,68 / 1,61. Anche con le spese a metà nessuna arriva a F5 (2,09). Le spese non spiegano il risultato.

## Variante migliore e sua sensibilità
B (13 settimane) è la migliore per Sharpe (1,86) e unica con la discesa più piccola di F5, ma resta 0,23 sotto F5, e al percentile 70 del caso. A (4) e C (26) sono peggiori e quasi uguali: non c'è una scala che funzioni; il risultato non è una curva liscia (B meglio di A e C), quindi la differenza fra le tre è rumore.

## Descrittivo
* Quota di settimane (F5 / G1 / G11 / G1N): A 45/8/27/19%, B 43/8/38/12%, C 55/6/32/7%.
* Per anno (composto) 2021 / 2022 / 2023 / 2024: F5 +209 / +43 / +29 / +95%; A +189 / +16 / +26 / +48%; B +257 / +25 / +4 / +81%; C +200 / +45 / +19 / +32%.
* La migliore delle N settimane prima è anche la migliore della settimana dopo: A 56 su 204 (27%), B 56 su 195 (29%), C 58 su 182 (32%), contro il 25% del caso: appena sopra il caso.
* Correlazione settimanale: F5-G1 0,81, F5-G11 0,73, F5-G1N 0,68, G1-G11 0,92, G1-G1N 0,90, G11-G1N 0,85. Le tre G sono quasi la stessa strategia; F5 è la meno correlata.

## Anomalie e possibili errori di motore o dati
Nessun errore di motore o dati. Le serie sono a «200%» come scritto nelle regole (non 300%). F5 ha 34 settimane a zero all'inizio, tutte prima del 4 gennaio 2021, fuori dalle settimane in comune.
Una mia svista: prima di scrivere il codice, per controllare le serie, ho stampato la prima e l'ultima riga dei quattro file (compresa una riga ciascuno dopo il 31 dicembre 2024: valori di una settimana del 2026 per file). Non è entrata in nessun calcolo e non ho letto altro dopo il 2024, ma il «nessun dato dopo letto» non è rispettato alla lettera su quelle quattro righe.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Chiuso prima del calcolo
* Settimane: tutte e quattro le serie sono già allineate al lunedì (indice in giorni, (giorno+3) divisibile per 7); non è servito riallineare. Primo lunedì in comune 18631 (4 gennaio 2021), ultimo 20080 (23 dicembre 2024; il successivo finirebbe il 5 gennaio 2025). I percorsi indicati esistono tutti.
* Le spese del cambio si tolgono dalla settimana in cui la nuova strategia comincia; nessuna spesa all'inizio. Il confronto fra strategie usa il rendimento netto proprio di ciascuna (senza spese del cambio).
* Quote fisse: media semplice delle quattro ogni settimana.
* Scelta a caso, lettura principale: dalla settimana N in poi, ogni lunedì si cambia con probabilità = cambi della variante / (settimane − N), verso una delle altre tre a caso (le prime N settimane F5, 0,28% a ogni cambio, un generatore con seme 228 per variante). Controllo accanto, non decisivo: lo stesso numero esatto di cambi in settimane a caso. Le due letture danno lo stesso esito sui cinque punti (punto 5 non passa in nessuna).
* «Anni negativi» (punto 4): conto sugli anni solari con la misura dell'esame (media settimanale per 52); con il composto per anno è uguale (zero per tutte).
* Esame: le tre varianti passate insieme come serie nuove, nomi «228 A/B/C», anni dalla funzione `per_anno` del programma.
* Sensibilità delle spese: Sharpe, discesa e spese; non rifatti esame e caso.

## Domande aperte
Nessuna.

## Nota della sessione principale (16 dicembre 2026)
Il ricercatore ha stampato, per controllare i file di partenza, la prima e l'ultima riga di ciascuna delle quattro serie: le quattro ultime
righe erano di una settimana del 2026. Sono serie di prove fatte prima della 184 (F5, G1, G11, G1 neutra), il cui 2025-2026 era già stato
visto da quelle prove e dal paper; nessuna di quelle righe è entrata in un calcolo, e nessuna regola è stata scritta o cambiata dopo. Il
periodo chiuso per questa prova non è aperto (nessuna variante passa).

## Nota del 16 dicembre 2026 (dopo il calcolo): il file di F5
Il file di F5 usato qui (`programma6/risultati_ventiquattresima/settimane_F5.csv.gz`) non ha la correzione del funding del 23 ottobre;
quello corretto (`programma6/risultati_controllo_parita/settimane_F5.csv.gz`) dà uno Sharpe un po' più basso (2021-2024: 2,04 contro 2,09;
2022-2024: 1,69 contro 1,77). L'esito non cambia: nessuna variante arriva nemmeno all'F5 corretto. Voce P44 del backlog.
