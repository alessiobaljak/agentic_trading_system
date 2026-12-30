# Prova 230: azioni collegate da proprietari comuni (13F) - risultati

## Riepilogo
**La prova non passa.** La versione fissata A rende meno dello SPY (110% contro 253% in totale, 8,7% contro 15,2% l'anno), con una discesa molto peggiore (-56,8% contro -33,7%).
Esame intero: **no** (t robusto 1,13, serve 3). Anche B e C non passano. Periodo: 2/2/2016 - 31/12/2024, 2.244 sedute, 10.000 $. Il 2025-2026 non è stato visto né scaricato.

## La prova come è scritta
`REGOLE.md` (non modificato). Scala mensile: segnale all'ultima seduta del mese, ordini all'asta di chiusura del primo giorno del mese dopo. Versione fissata: «**A**: fra il terzo di titoli con r più basso, i 50 con c più basso. Si comprano in parti uguali con il 100% del conto».

## La lettura scritta prima, sulla versione A
| Condizione | Numero | Esito |
|---|---|---|
| 1a. Rende più dello SPY | 110,1% contro 252,9% | no |
| 1b. Discesa non peggiore | -56,8% contro -33,7% | no |
| 2a. Probabilità che lo Sharpe sia sopra quello dello SPY, almeno 0,80 | 0,10 (Sharpe 0,43 contro 0,89; oltre gli interessi 0,36 contro 0,77) | no |
| 2b. Serie differenza con lo sconto per 3 versioni, almeno 0,80 | 0,26 | no |
| 3. Il criterio 1 passa al massimo in 5 giri rimescolati su 100 | 0 giri | sì, ma vedi sotto |
| 4. Al massimo un anno in perdita oltre gli interessi | somma dei giorni: 1 (2022). **Composto: 2 (2018 -1,2%, 2022 -48,8%)** | con il conto composto no |
| 4. t robusto almeno 3 | 1,13 | no |
| 4. Probabilità almeno 0,80 (con lo sconto per 3 versioni) | 0,83 (senza sconto 0,87) | sì |

La condizione 3 è rispettata solo di nome: **A rende meno di 99 giri rimescolati su 100** (mediana dei giri 192%, da 109% a 305%; discesa mediana -45%). Scegliere con i panieri veri è andato peggio che scegliere con panieri a caso.

## Versioni contro lo SPY
| Versione | Totale | L'anno | Discesa | Sharpe | Sharpe oltre interessi | t robusto | Probabilità (con sconto) | Anni in perdita: somma / composto | Costo di scambio l'anno | Esame |
|---|---|---|---|---|---|---|---|---|---|---|
| A (fissata) | 110,1% | 8,69% | -56,8% | 0,43 | 0,36 | 1,13 | 0,83 | 2022 / 2018, 2022 | 0,23% | no |
| B | 150,0% | 10,84% | -47,4% | 0,52 | 0,45 | 1,47 | 0,88 | 2018, 2022 / 2018, 2022 | 0,19% | no |
| C | 99,3% | 8,05% | -54,8% | 0,42 | 0,35 | 1,05 | 0,82 | 2018, 2022 / 2018, 2022 | 0,22% | no |
| SPY | 252,9% | 15,21% | -33,7% | 0,89 | 0,77 | | | | | |
| solo informazione: inversione di un mese | 154,9% | 11,08% | -56,8% | 0,49 | 0,42 | 1,25 | 0,87 | 2018, 2022 | 0,27% | no |
| solo informazione: B col debito compensato | 196,5% | 12,98% | -46,1% | 0,60 | 0,52 | 1,71 | 0,92 | 2018, 2022 | 0,19% | no |

B: probabilità Sharpe sopra SPY 0,14, differenza 0,28. C: 0,10 e 0,20. Ordini al mese (acquisti più vendite, in volte il conto): A 1,75, B 1,40, C 1,76.
B e le posizioni corte con 10.000 $: con conto fermo a 10.000 non si aprirebbero in media 22,6 posizioni corte su 50 ogni mese; con il conto che cresce 13,3 (12 nel primo mese). La B calcolata qui ha quindi una gamba corta più piccola del 50% scritto. Nessun giorno sotto il margine minimo.

### A per anno (conto e SPY, rendimento composto, interessi compresi)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 15,3% | 23,8% | 0,7% | 37,9% | 7,7% | 3,0% | -47,7% | 50,3% | 21,6% |
| SPY | 17,9% | 21,7% | -4,6% | 31,2% | 18,3% | 28,7% | -18,2% | 26,2% | 24,9% |

## Variante migliore e vicine
B è la meno lontana, ma resta sotto lo SPY in tutto. A e C sono quasi uguali (in media 22 titoli su 50 in comune). Nessuna variante è stata aggiunta.

## Controllo dei dati (`controllo_dati.csv`, `controllo_unita.csv`, `diagnosi_mesi.csv`)
* Passa: in ogni mese scambi dell'universo con CUSIP abbinato e presente nei 13F almeno 98,99% (serve 90%); gestori utili almeno 2.000 (servono 100).
* Universo: 500 titoli in ogni mese (107 segnali, 1.227 simboli). Settore SIC noto 99,2% (minimo mensile 98,0%). r disponibile per tutti.
* CUSIP controllato col prezzo scritto nei «fails»: 3 righe su 53.461 non tornano (CZR, FB, UA una volta ciascuno).
* Unità del valore: 210.883 depositi; prima del 2023 riportati 2.300 che erano in dollari e 29 in senso opposto; dal 2023 6.052 ancora in migliaia e 12 in senso opposto. Il 95,8% è entro un fattore 2 dalla mediana.
* Fra le scelte di A: 13 serie finite durante il mese (acquisizioni), tenute all'ultimo prezzo; nessun salto della chiusura aggiustata che non ci sia anche in quella grezza (oltre 25%).
* Ordini: 2 volte manca l'asta e si usa la barra; 21 volte (sull'intero universo) il titolo non si può comprare quel giorno.
* La simulazione di A, rifatta come media semplice dei rendimenti dei 50 titoli, differisce al massimo di 0,03% al mese (i costi). Un legame ricalcolato a mano coincide.

## Implementazione
`comune.py`, `scarica_prezzi.py`, `universo.py`, `scarica_13f.py`, `finale.py`, `legami.py`, `prezzi.py`, `conto.py` (in quest'ordine; `python3 -I -B`). Serie in `serie_giornaliere.csv`, rimescolato in `rimescolato.csv` (seme 230), numeri completi in `risultati.json`. Commit: nessuno (nessuna lettura né scrittura di git).
Dati in `ricerca/dati/p230/`: archivi 13F cancellati dopo l'estrazione (38, dal terzo trimestre 2015 a novembre 2024); barre ridotte ai soli candidati; `posizioni.pkl` (1,6 GB) cancellato alla fine, si rifà con `legami.py`.

## Varianti provate
Tre (A, B, C), più le due righe di sola informazione e il rimescolato: `varianti.csv`, con anche il lancio interrotto e il primo calcolo.

## Anomalie e possibili errori
* Primo lancio di `conto.py` interrotto da un mio errore di programma nel debito di B; corretto senza aver visto risultati.
* Dopo il primo calcolo completo: la scelta fra due simboli della stessa serie dipendeva dall'ordine delle righe (CZR/ERI, due mesi). Resa stabile e rifatto tutto; la differenza nei totali è quella scritta in `varianti.csv` e non cambia nessun esito.
* Con la formula scritta (valore comune diviso valore totale) le 30 collegate più forti sono quasi sempre le società più grandi (per esempio per Apple e Exxon nel giugno 2018: Johnson & Johnson, Procter & Gamble, Verizon). Il paniere somiglia quindi a «le grandi» più che a «chi ha gli stessi proprietari»: è un'osservazione sul disegno, non un errore di calcolo, e le regole non sono state ritoccate.
* Il controllo delle aree ha bloccato due miei comandi con percorsi relativi (li leggeva come file delle crypto). Ripetuti con percorsi assoluti dentro la cartella della prova.
* Nessun errore trovato nel motore o nei caricatori comuni.

## Cosa non è verificato
Nessuna revisione indipendente; il segno di prestabilità storico dei corti (non c'è); la completezza del filtro su certificati esteri, fondi e accomandite (fatto su nomi, classi dei 13F, tipo di bilancio e 17 titoli messi a mano); l'abbinamento per nome di alcune società; la lettura dei 13F contro i documenti originali; i valori di tasse e margini di `stock/README.md`.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che richieda una decisione: la prova non passa e il 2025-2026 non si apre.

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-21 bis), con l'ora.
