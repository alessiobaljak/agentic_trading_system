# Prova 071: risultati (2 gennaio 2027, 2016-2024)

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni. La versione fissata (A) perde il 9,3% l'anno, è in perdita in tutti i nove anni e perde anche prima delle spese. Nessuna delle 48 coppie da sola passa.

Il terzo controllo sui dati era scritto male (contrastava con l'entrata del martedì) ed è stato chiarito dalla sessione principale prima di leggere i prezzi.

## La prova come è scritta
`forex/ricerca/prova_071/REGOLE.md`, con l'aggiunta in fondo.

## Controlli sui dati
| Controllo | Numero | Esito |
|---|---|---|
| 1. Almeno 51 rapporti per valuta e anno | minimo 52, massimo 53 | passa |
| 2. Tre righe a caso per anno richieste di nuovo (anni 2015-2024) | 30 righe, 0 diverse | passa |
| 3. Nessun ordine prima della pubblicazione; 40 ore dopo il venerdì ordinario | 0 prima (minimo 19,5 ore nelle settimane di festa); minimo 66,5 ore dal venerdì | passa |
| 4. Settimane senza segnale, al massimo 25 | 20 su 470, tutte per i ritardi dichiarati | passa |

## Controllo a mano (prima del calcolo intero)
Tre operazioni di A scelte a caso (seme 71), ricalcolate dai minuti originali e dal rapporto senza usare il motore (`forex/ricerca/prova_071/mano.py`). Valori per unità di posizione.

| Coppia, lato | Segnale (classifica) | Entrata e uscita (ora di Greenwich) | Differenza, scarto | Interessi | Netto |
|---|---|---|---|---|---|
| USDCAD venduta | dollaro canadese terzo (0,07): comprato | 2 gennaio 2018 16:00, 8 gennaio 16:00 | 0,015%, 0,004% | -0,019% (il dollaro rende di più) | +0,622% |
| NZDUSD comprata | neozelandese terzo (1,28): comprato | 20 gennaio 2020 16:00, 10 febbraio 16:00 | 0,024%, 0,004% | -0,079% | -3,289% |
| USDMXN venduta | peso secondo (2,79): comprato | 15 luglio 2024 15:00, 29 luglio 15:00 | 0,036%, 0,020% | +0,141% (il peso rende di più) | -4,209% |

Le ore sono le 11:00 di New York con e senza ora legale. Motore e mano coincidono in ogni voce (`forex/ricerca/prova_071/confronto_mano.txt`). Prezzi non riportati.

## Implementazione
In `forex/ricerca/prova_071/`: `segnale.py`, `prepara.py`, `motore.py`, `calcolo.py`, `accanto.py`, `controlli.py`, `mano.py`. Dati intermedi in `forex/ricerca/dati/p071/`. Niente salvato in git da chi calcola.

## Versioni provate
Tre (A fissata, B, C), più un controllo (A con differenza doppia) e le 48 coppie da sole. Tutte in `forex/ricerca/prova_071/varianti.csv` (52 righe).

## Esame per versione
| | A gestori (fissata) | B fondi a leva | C contro i piccoli |
|---|---|---|---|
| Guadagno netto positivo | no | no | sì |
| Rendimento l'anno | -9,30% | -7,35% | +0,54% |
| Anni in perdita | tutti e 9 | 8 (salvo 2019) | 4 (2017, 2020, 2021, 2022) |
| t robusto (serve 3) | -3,18 | -2,25 | 0,31 |
| Probabilità (serve 0,80) | 0,00 | 0,00 | 0,11 |
| Sharpe | -1,06 | -0,75 | 0,10 |
| Discesa più grande (alle 17:00) | -60,2% | -56,9% | -25,6% |
| Mesi in guadagno su 100 | 36 | 45 | 47 |
| Giorno peggiore (chiusura) | -3,1% (11 giugno 2020) | -5,4% (9 marzo 2020) | -3,6% (18 marzo 2020) |
| Peggiore dentro il giorno | -3,5% (9 marzo 2020) | -12,1% (9 novembre 2016, peso) | -4,3% (18 marzo 2020) |
| Operazioni (l'anno) | 827 (92) | 826 (92) | 969 (108) |
| Conto scambiato l'anno | 92 volte | 92 volte | 108 volte |
| Somma delle posizioni, media (massima alle 17:00; leva massima all'apertura) | 2,68 (3,58; 3,54) | 2,69 (3,55; 3,55) | 2,61 (3,18; 3,13) |
| Cambi saltati per prezzo mancante | 7 | 6 | 4 |

La somma delle posizioni supera 3 solo per il movimento dei prezzi e del conto dopo l'apertura, perché le posizioni dallo stesso lato non si rimisurano; resta sotto 5.

A con differenza doppia: -10,06% l'anno.

### Rendimento per anno
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -0,85% | -0,44% | +9,11% |
| 2017 | -15,57% | -1,54% | -0,90% |
| 2018 | -3,07% | -22,60% | +0,98% |
| 2019 | -12,67% | +0,03% | +2,48% |
| 2020 | -8,41% | -24,95% | -8,02% |
| 2021 | -2,59% | -3,32% | -6,99% |
| 2022 | -8,49% | -2,74% | -3,50% |
| 2023 | -12,85% | -1,67% | +4,43% |
| 2024 | -17,50% | -4,37% | +8,83% |

### Prima e dopo le spese (media per anno, somma dei giorni)
| Voce | A | B | C |
|---|---|---|---|
| Lordo | -5,58% | -3,69% | +4,33% |
| Differenza fra i prezzi (con commissione) | -0,84% | -0,86% | -0,95% |
| Scarto | -0,28% | -0,28% | -0,31% |
| Interessi dai tassi | -0,19% | +0,12% | +0,30% |
| Margine dell'intermediario | -2,47% | -2,46% | -2,40% |
| Netto | -9,36% | -7,17% | +0,97% |
| Notti: pagati e incassati (tassi e margine insieme) | -3,87% e +1,21% | -3,60% e +1,27% | -3,42% e +1,32% |
| Prima delle spese, composto l'anno | -5,79% | -4,05% | +3,97% |

### Giorni da ricordare
| Giorno | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | +1,17% | +0,07% | -0,23% |
| 3 gennaio 2019 | 0 (chiuso) | 0 (chiuso) | 0 (chiuso) |
| 5 agosto 2024 | -0,34% | +0,48% | +0,29% |

Il 15 gennaio 2015 è fuori dal periodo.

### Per coppia e per valuta (somma dei nove anni, in punti del conto)
Nel gruppo ogni valuta ha la sua sola coppia contro il dollaro.

| Valuta | A | B | C |
|---|---|---|---|
| euro | -14,5 | -5,8 | +1,1 |
| yen | +3,4 | -10,4 | +0,2 |
| sterlina | +7,5 | -14,3 | -4,0 |
| franco svizzero | -33,1 | +3,2 | +12,5 |
| dollaro canadese | -8,2 | -9,3 | -5,6 |
| dollaro australiano | -15,2 | -0,3 | -20,2 |
| dollaro neozelandese | -10,3 | -17,9 | +14,1 |
| peso messicano | -13,8 | -9,8 | +10,7 |

La quota del guadagno da una sola valuta ha senso solo in C: il neozelandese (14,1) e il franco (12,5) valgono ciascuno più del totale (8,8). Il dettaglio per anno è in `forex/ricerca/prova_071/riepilogo.json`.

### Esposizione per valuta
Media per anno, con segno, in `forex/ricerca/prova_071/esposizione_[versione].csv`. Per A sta sempre fra -0,11 e +0,14 volte il conto (peso fra -0,10 e +0,04); media sui nove anni al massimo 0,04.

## Coppie da sole (segnale di A, 1 volta il conto)
3 in guadagno su 29 con dati (le altre 19 restano a zero); 0 passano l'esame. Migliore t robusto 0,60, migliore probabilità 0,13.

| Prime cinque | l'anno | Ultime cinque | l'anno |
|---|---|---|---|
| GBPUSD | +1,46% | EURCAD | -5,59% |
| AUDCAD | +0,71% | EURGBP | -5,77% |
| GBPAUD | +0,48% | NZDCHF | -6,03% |
| GBPCAD | -0,64% | AUDJPY | -6,83% |
| USDCAD | -0,94% | USDCHF | -7,61% |

Tutto in `forex/ricerca/prova_071/per_coppia.csv`.

## Sensibilità alle versioni vicine
Le tre versioni cambiano la categoria, non un numero. A e B (seguire) perdono prima delle spese, C (contro i piccoli) guadagna prima delle spese e dopo resta intorno a zero. La differenza doppia toglie ad A altri 0,8 punti. Finestra del flusso e numero di valute non sono stati variati: non erano dichiarati.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni o nei dati.
* Verso del segnale controllato (non è una versione): il cambio di posizione dei gestori in quattro rapporti si muove insieme alla valuta nelle stesse quattro settimane in tutte e otto (legame da 0,22 a 0,58). Le perdite non vengono da un segno rovesciato nei dati.
* La perdita di B dentro il giorno il 9 novembre 2016 è vera: comprata in peso, che ha toccato -13%, con le altre cinque posizioni contro nello stesso momento.

## Versioni non previste che proporrei
Nessuna. Rovesciare A dopo averne visto il risultato sarebbe scegliere sui risultati.

## Domande aperte
Nessuna.

## Non verificato
* Calendario vero di pubblicazione della Commissione: le date vengono dalla regola sulle feste.
* I numeri del rapporto sono quelli di oggi, con le eventuali correzioni successive, non quelli pubblicati allora.
* Lo scarto e il margine dell'intermediario sono quelli prudenti della scheda, non confermati nel paper.
* Nessuna revisione indipendente.

## Fatti per la scheda
* Il rapporto americano per categorie (`publicreporting.cftc.gov`, `gpe5-46if`, gratis) ha 52-53 rapporti l'anno nel 2016-2024 per le otto valute principali e il peso; il rand quasi non c'è nel 2016.
* Nel 2016-2024 il cambio di posizione dei gestori di fondi e quello dei piccoli operatori in quattro settimane si muovono insieme al cambio delle stesse settimane (legame 0,22-0,58 e 0,44-0,73); quello dei fondi a leva molto meno (da -0,17 a 0,33).
* Il 9 novembre 2016 il peso ha toccato il 13% contro il dollaro dentro il giorno, mentre anche le altre valute principali si muovevano di 2-4%.

## Letture delle regole scelte
Elenco in `forex/ricerca/prova_071/AMBIGUITA.md` (otto letture). Nessun comando fermato dal blocco.
