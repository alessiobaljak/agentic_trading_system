# Prova 83: letture scelte da chi ha cercato (2 gennaio 2027, ore di Greenwich)

Il terreno è `/home/user/agentic_trading_system/forex/ricerca/prova_083/REGOLE.md`. È una ricerca nei dati: qui stanno le letture che servono a chi giudica, con l'ora in cui sono state fissate.

| Ora | Punto | Lettura scelta |
|---|---|---|
| 14:12 | Anni letti | 2016-2020 con le spese vere; 2013-2015 (prezzi), dal 2007 (calendario economico) e dal 1999 (cambi della Banca centrale europea) solo come storia, tutto da `anni_di_ricerca`. Niente del 2021-2024, mai usata la variabile del giudizio |
| 14:12 | Ora degli ordini | 9:00 di New York: non è fra le ore con la spesa per 3 e i dati europei e asiatici sono già usciti |
| 14:23 | Date della Federal Reserve | nelle ricette solo `anni_di_ricerca.riunioni()` (riunioni programmate; quella cancellata di marzo 2020 e le straordinarie non ci sono). Solo per guardare indietro, le date 1999-2006 sono scritte a mano dal calendario pubblico della banca, a memoria: non entrano in nessuna ricetta |
| 14:20 | Giorno dei dati economici | la colonna `giorno`; un dato del giorno d si usa dalle 9:00 del giorno di scambio dopo, mai lo stesso giorno |
| 14:20 | «Crescita» | tutto ciò che non è prezzo né tasso secondo le parole nel nome del dato (elenco nel programma); qualche indice di prezzo all'ingrosso con una sigla non riconosciuta resta dentro |
| 14:36 | Rapporto sui fondi | fotografia del martedì, usata dal martedì dopo; i rapporti in ritardo (dicembre 2018 - marzo 2019 e gennaio - marzo 2023, scritti nella scheda) solo da quando c'erano tutti |
| 15:12 | Corona danese | `USDDKK` è nell'elenco dei cambi legati perché segue l'euro, ma contro dollaro si muove come l'euro: qui è usata contro dollaro |
| 15:14 | «Tenute da tre giorni a sei mesi» | almeno tre giorni di scambio fra l'ordine che apre e quello che chiude, e chiusura comunque dopo 126 giorni di scambio. Nelle ricette il minimo è 3 e il massimo 33 |
| 15:03 | Lotto minimo | 1.000 dollari: nella scheda non c'è scritto niente, è una mia ipotesi prudente; con 100 o 2.000 il risultato cambia meno di un punto l'anno |
| 15:08 | Conto | parte vuoto e compra alla prima decisione; unità fisse fra un ordine e l'altro; posizioni valutate alle 17:00 di New York |
| 15:13 | Borsa americana | chiusura della sera prima da `anni_di_ricerca.indici()`, colonna del dollaro; nei giorni di festa vale l'ultima. Il giorno è giusto: legame 0,997 con l'indice a un minuto a ritardo zero |
| 15:30 | Ricette | quelle delle 15:09 (senza i motivi di fine mese) non sono mai state consegnate; valgono solo quelle delle 15:30 |

## Dove sta ogni spesa della scheda (`/home/user/agentic_trading_system/forex/README.md`)
| Spesa | Dove, in `/home/user/agentic_trading_system/forex/ricerca/prova_083/ricette.py`, funzione `conto` |
|---|---|
| Differenza fra i prezzi e commissione | `spese.differenza(coppia, istante vero dell'ordine)`, intera a chi compra (anche chi chiude una vendita); chi vende riceve il prezzo |
| Scarto | `spese.scarto` a ogni ordine, in tutti e due i versi |
| Notizie e banche centrali, per 3 | le 9:00 di New York non cadono in nessuna delle ore elencate. Il rand di giovedì paga sempre per 3 differenza e scarto: la sua banca centrale decide alle 15:00 di Pretoria, che d'estate sono le 9:00 di New York, e le sue date non sono fra i dati |
| Interessi della notte | `spese.notte` per ogni notte tenuta, sul valore in dollari, con il margine in tutti e due i versi e le notti triple |
| Tetto di 5 volte | somma dei valori al momento dell'ordine mai oltre 5; dopo una perdita può salire e si scrive il massimo |
| Guadagno in dollari | sta nella seconda valuta finché si chiude; si converte al cambio della sera o dell'uscita |
| Prezzo mancante | si entra solo con un prezzo fra le 9:00 e le 9:05, se no si riprova il giorno dopo; si esce al primo prezzo dopo le 9:00 |
| Lira turca | in nessuna ricetta |
| Singapore | tasso stimato, come nella scheda |
| Cambi legati, buchi, feste | `anni_di_ricerca` e `dati.pulisci`; le chiusure con meno di 60 minuti non entrano nei segnali |

## Blocchi incontrati
* 15:03: fermato un comando che cercava una parola dentro la scheda del forex con una ricerca ricorsiva. Non rifatto: la scheda era già stata letta intera. La parte dello stesso comando che toccava solo i miei file è stata rilanciata da sola.
* 15:10: fermato un comando che conteneva il nome abbreviato del mio file dei risultati dentro un testo. Il registro è stato scritto con lo strumento di scrittura.
