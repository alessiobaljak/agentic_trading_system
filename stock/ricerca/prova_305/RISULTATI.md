# Prova 305: comprare alla ripresa dopo una pausa al ribasso. Primo passo (31 dicembre 2026)

## Riepilogo
**Esame intero: no. La prova non passa al primo passo** (terza nota): la versione fissata V1 perde oltre gli interessi nel 2021, 2022 e 2024 (e nel pezzo di 2019). Il secondo passo (2016 - agosto 2019) non si fa. Periodo chiuso mai aperto.

## La prova come è scritta
`REGOLE.md` con le tre note. Letture in `AMBIGUITA.md` (1-29, con dove sta ogni costo). Conto 10.000 $, sedute dal 23/8/2019 al 31/12/2024.

## Controllo dei dati (prima dei rendimenti): passato
16 sedute di Nasdaq dal 23/8/2019 (chieste almeno 15). Pause di Nasdaq 567, di New York 554. Nasdaq ritrovate a New York 97,7%, New York in Nasdaq 100% (chiesto 95%). `controllo.json`.

## Eventi
Titoli-giorno con pausa 15.477; azioni ordinarie 11.599; con serie 9.965; ammessi 2.047. Eventi 654: 2019 19, 2020 211, 2021 130, 2022 102, 2023 84, 2024 108. Saltati: 4 senza due barre, 1 senza ripresa.
Con i file di prezzi vecchi erano 625 negli stessi anni. Titoli a caso: fra 17 e 20 per evento (mediana 20).

## Versioni provate: 3, tutte in `varianti.csv` (ognuna con 0,30%, 0,10% e 1% per lato, più il rimescolato)
SPY stessi giorni: 15,7% l'anno, discesa -33,7%, Sharpe 0,82.

| Versione (0,30% per lato) | Operazioni | L'anno | Discesa | Sharpe | Spese $ | Anni persi oltre interessi |
|---|---|---|---|---|---|---|
| V1 chiusura | 607 | -7,6% | -56,6% | -0,11 | 2.461 | 2019, 2021, 2022, 2024 |
| V2 30 minuti | 640 | -5,3% | -49,6% | -0,25 | 3.717 | 2021, 2022, 2024 |
| V3 apertura dopo | 605 | 14,6% | -48,7% | 0,52 | 4.875 | 2019, 2022, 2024 |

Gli anni persi contati sul guadagno composto del conto meno gli interessi sono gli stessi.

## Lettura, condizione per condizione (V1)
1. Batte lo SPY: **no** (-7,6% contro 15,7% l'anno; discesa -56,6% contro -33,7%; totale -34,5% contro +118,3%).
2. Probabilità di battere lo SPY, almeno 0,80: **no** (0,02 e 0,02; con i giorni veri 0,02 e 0,02).
3. Rimescolato: criterio passato in 0 giri su 100 (al massimo 5: rispettata, ma non dice niente a segnale bocciato). Totale mediano del caso -15,8%, massimo +2,9%: **V1 (-34,5%) fa peggio del caso**.
4. Esame intero: **no** (netto non positivo; t robusto -0,45 sotto 3, con i giorni veri -0,43; probabilità con lo sconto per 3 versioni 0,10, con i giorni veri 0,10; 4 anni in perdita).

## Risultati per anno (conto; SPY; oltre gli interessi)
| Anno | SPY | V1 | V2 | V3 |
|---|---|---|---|---|
| 2019 (da agosto) | 11,1% | -5,2% | 4,8% | -7,0% |
| 2020 | 18,3% | 47,9% | 10,3% | 111,3% |
| 2021 | 28,7% | -35,2% | -14,9% | 3,9% |
| 2022 | -18,2% | -19,7% | -28,4% | -28,9% |
| 2023 | 26,2% | 22,2% | 12,4% | 82,8% |
| 2024 | 24,9% | -26,5% | -5,3% | -22,0% |

## Sensibilità (spesa per lato 0,10% / 0,30% / 1%, l'anno)
V1 -5,5% / -7,6% / -14,5%. V2 -0,7% / -5,3% / -19,6%. V3 17,1% / 14,6% / 6,2%. V1 perde anche con 0,10%: non è solo lo scarto. V3 non è la versione fissata, ha due anni interi in perdita, discesa peggiore dello SPY, probabilità 0,29 e t 1,04: non passa comunque.

## Posizioni
Eventi saltati perché già 10 aperte: V1 47, V2 14, V3 47. Ridotte per il volume: 10, 18, 16. Con prezzo sopra 1.000 $ o impossibili a quote intere: 0.

## Anomalie e possibili errori
* 4 eventi V1 senza asta di chiusura (ultima barra con 0,30%); 8 V2 senza barra a 30 minuti; 3 V3 senza asta d'apertura.
* 10 eventi (giornate di crollo del 2020 fra questi) con asta di chiusura oltre il 5% diversa dalla chiusura giornaliera: difetto già scritto in `stock/README.md`; si usa l'asta.
* 6 eventi senza la seduta dopo nella serie: fattore della notte preso uguale a 1 (tocca solo la V3).
* TLSA: frazionamento vero, nessuna correzione.

## Implementazione (`stock/ricerca/prova_305/`, niente salvato in git)
`scarica_pause.py` (fermo), `controllo.py`, `comune.py`, `eventi.py`, `motore.py`, `test_motore.py` (7 controlli, passati). Uscite: `controllo.json`, `conta_giorni.json`, `conta_eventi.json`, `risultati.json`, `varianti.csv`.
Ordine: `controllo`, `eventi giorni|minuti|scegli|caso|aste`, `motore`. Seme 305. Memoria massima circa 3 GB.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
2016 - 22 agosto 2019 (non serve per la bocciatura). Revisione indipendente. Prezzi ottenuti davvero in un'asta di riapertura o in seduta sul conto.
