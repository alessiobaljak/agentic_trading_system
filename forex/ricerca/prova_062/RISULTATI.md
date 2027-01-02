# Forex, prova 62: risultati (2016-2024)

Scritto il 2 gennaio 2027. Nessun dato di cambio dopo il 31 dicembre 2024.

## Riepilogo
| Versione | Esame | Netto l'anno | Discesa più grande | Sharpe | t robusto | Probabilità | Mesi in guadagno su 100 |
|---|---|---|---|---|---|---|---|
| A (fissata, 5 giorni) | **esame intero: no** (anni in perdita 2018, 2021, 2023; t 0,62; probabilità 0,52) | +1,50% | -23,5% | 0,21 | 0,62 | 0,52 | 51,9 |
| B (20 giorni) | **esame intero: no** (netto non positivo; anni in perdita 2017, 2020, 2021, 2023, 2024; t -0,51; probabilità 0,15) | -4,52% | -47,0% | -0,18 | -0,51 | 0,15 | 48,1 |
| C (solo concordi) | **esame intero: no** (anni in perdita 2020, 2021, 2022; t 0,60; probabilità 0,51) | +1,16% | -20,6% | 0,20 | 0,60 | 0,51 | 54,6 |
| 28 coppie da sole (regola A) | **nessuna passa**; 14 su 28 in guadagno | da -3,30% a +2,10% | | | al massimo 1,26 | al massimo 0,24 | |

Condizioni dell'esame per la versione A, una per una:

| Condizione | Numero | Esito |
|---|---|---|
| Netto positivo dopo le spese | +1,50% l'anno, conto da 10.000 a 11.430 $ | sì |
| Nessun anno 2016-2024 in perdita | tre anni in perdita | no |
| t robusto almeno 3 | 0,62 | no |
| Probabilità almeno 0,80 (3 versioni) | 0,52 | no |

## La prova come è scritta
`REGOLE.md` di questa cartella, con la correzione del controllo sul giorno. Ambiguità chiuse prima dei rendimenti in `AMBIGUITA.md`.

## Controlli sul calendario (prima di ogni rendimento)
* Conteggi uguali alle regole: 622 sorprese (USD 89, EUR 88, GBP 97, JPY 119, AUD 33, NZD 31, CAD 89, CHF 76); da 62 a 76 l'anno. 1.382 righe usate, nessuna doppia, 46 senza pubblicato o previsto.
* Giorno fisso della settimana: occupazione australiana di giovedì 108 su 108, indice ZEW di martedì 108 su 108, occupazione canadese di venerdì 106 su 108, sussidi americani di mercoledì o giovedì 469 su 469.
* Voci di inflazione di sabato o domenica: 0 su 1.382.
* Giorno e valore contro l'ente ufficiale: **20 su 20**, quattro valute (seme 62, uscite prese in ordine casuale, saltando quelle di un ente non letto).
  * Canada, Statistics Canada, «The Daily» di quel giorno (9): 2016-03-18, 2017-06-23, 2017-11-17, 2018-11-23, 2019-12-18, 2020-07-22, 2020-10-21, 2021-07-28, 2023-12-19.
  * Area euro, comunicati Eurostat (4): 2017-04-28, 2019-06-28, 2020-04-30, 2021-02-03.
  * Regno Unito, ufficio di statistica (2): 2016-04-12, 2018-04-18 (per la seconda il valore è letto dalla serie storica di oggi; data dal bollettino).
  * Svizzera, ufficio federale di statistica (5): 2018-02-12, 2019-12-03, 2022-02-11, 2022-10-03, 2024-02-13.
* **Non verificati contro l'ente**: Stati Uniti (il sito rifiuta, errore 403), Australia (errore 503), Giappone (non trovata una pagina con la data di uscita), Nuova Zelanda (non capitata fra quelle controllate).
* Informazione, senza decidere: ampiezza dei 15 minuti dopo l'ora ufficiale divisa per la mediana dei 5 giorni prima e dopo, sulle 20 uscite: mediana circa 2,0; almeno 1 in 16 casi su 20.

## Implementazione
File in questa cartella: `calendario.py`, `calcola.py`, `eventi.py`, `a_mano.py`, `ampiezza.py`, `esegui.py`. Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`. Codice del repository al commit `bb049bb4`; i programmi di questa prova non sono ancora salvati in git. Prezzi estratti e pagine degli enti in `forex/ricerca/dati/p062/` (7 MB).

## Controllo a mano di tre operazioni (prima del calcolo intero)
Estratte a caso (seme 62), ricalcolate dai minuti e confrontate col motore: netto uguale fino all'ottava cifra in tutte e tre.

| Coppia e lato | Entrata (ora di Greenwich) | Uscita | Differenza | Scarto per ordine | Notti | Interessi più margine sul conto |
|---|---|---|---|---|---|---|
| sterlina-dollaro, comprata | 2021-02-18 08:05 | 2021-02-24 20:55 | 0,0132% | 0,002% | 4 (gio, ven, lun, mar) | -0,0086% |
| australiano-dollaro, venduta, un settimo | 2018-01-15 08:05 | 2018-01-19 20:55 | 0,0204% | 0,002% | 4, di cui il mercoledì tripla | -0,0021% |
| dollaro-franco, comprata | 2024-04-05 07:05 | 2024-04-11 19:55 | 0,0161% | 0,002% | 4, di cui il mercoledì tripla | +0,0521% |

Controllato a parte il segno degli interessi con i tassi del giorno (dollaro davanti e dietro) e l'ora legale (8:05 di Londra = 07:05 di Greenwich d'estate).

## Versioni provate
31 righe in `varianti.csv`: A, B, C sul gruppo di 7 coppie e le 28 coppie da sole con la regola A. Il conto con la differenza doppia è un controllo, non una versione. I tre ricalcoli a mano non sono versioni. Nessuna esecuzione fallita.

## Risultati per versione
| Voce | A | B | C |
|---|---|---|---|
| Sorprese giocate | 621 | 584 | 344 |
| Operazioni per coppia | 1.155 | 1.112 | 638 |
| Posizione media aperta (volte il conto) | 1,06 | 3,97 | 0,59 |
| Guadagno medio per sorpresa, prima delle spese | +0,059% | +0,023% (per unità di valore) | +0,067% |
| Guadagno medio per sorpresa, dopo le spese | +0,028% | -0,052% (per unità di valore) | +0,036% |
| Sorprese in guadagno su 100 | 48,1 | 50,9 | 48,8 |
| Prima delle spese, l'anno (somma semplice) | +4,06% | +1,28% | +2,57% |
| Differenza fra i prezzi, l'anno | -1,06% | -0,82% | -0,63% |
| Scarto, l'anno | -0,28% | -0,22% | -0,15% |
| Interessi pagati, l'anno | -0,68% | -2,45% | -0,30% |
| Interessi incassati, l'anno | +0,65% | +2,37% | +0,32% |
| Margine dell'intermediario, l'anno | -0,79% | -2,99% | -0,43% |
| Dopo le spese, l'anno (somma semplice) | +1,91% | -2,84% | +1,38% |
| Volte ridotte per il limite di 5 | 0 | 230 | 0 |
| Leva massima | 4,05 | 5,33 (dopo movimenti, non tagliata) | 4,01 |
| Perdita peggiore dentro il giorno | -4,05% (2023-12-07) | -7,76% (2022-05-05) | -2,84% (2022-10-21) |
| Giorno peggiore alla sera | -3,40% (2020-03-05) | -6,41% (2023-02-03) | -2,58% (2023-03-07) |

Interessi pagati e incassati sono divisi per operazione (somma delle operazioni con interesse negativo e positivo). In B il limite di 5 volte ha annullato 43 posizioni. Saltate per prezzo mancante: 1 in A, 1 in B, 0 in C.

### Rendimento per anno (conto composto)
| Anno | A | B | C | A, differenza doppia |
|---|---|---|---|---|
| 2016 | +12,88% | +1,61% | +3,74% | |
| 2017 | +6,15% | -4,60% | +3,54% | |
| 2018 | -3,53% | +4,97% | +4,50% | in perdita |
| 2019 | +4,33% | +5,66% | +7,06% | |
| 2020 | +1,29% | -5,67% | -8,48% | |
| 2021 | -12,00% | -12,48% | -1,03% | in perdita |
| 2022 | +4,99% | +1,14% | -3,63% | |
| 2023 | -3,88% | -26,35% | +5,13% | in perdita |
| 2024 | +5,36% | -0,22% | +0,55% | |

### Per coppia (somma dei guadagni netti in frazione del conto, 9 anni)
| Coppia | A | B | C |
|---|---|---|---|
| AUDUSD | +10,6% | +7,6% | +10,2% |
| GBPUSD | +10,2% | +10,5% | +2,2% |
| NZDUSD | +3,9% | -8,0% | +2,8% |
| USDCAD | +0,8% | -19,8% | -2,8% |
| USDJPY | -0,4% | -16,2% | +3,5% |
| USDCHF | -3,5% | +0,7% | -3,9% |
| EURUSD | -4,4% | -0,3% | +0,4% |

### Per valuta della sorpresa (stessa misura)
| Valuta | A | B | C |
|---|---|---|---|
| australiano | +9,1% | +9,4% | +10,4% |
| sterlina | +9,0% | +12,6% | +2,4% |
| dollaro americano | +7,2% | -5,3% | +0,5% |
| neozelandese | +3,3% | -7,7% | +3,3% |
| yen | +0,6% | -14,7% | +4,0% |
| canadese | -1,7% | -19,7% | -3,6% |
| franco | -4,5% | +1,7% | -4,5% |
| euro | -5,9% | -1,8% | -0,2% |
| **totale** | **+17,2%** | **-25,5%** | **+12,4%** |

In A la sola valuta che pesa di più (l'australiano) vale 9,1 punti su 17,2 (53 su 100); sterlina e australiano insieme fanno più di tutto il totale.

### Coppie da sole (regola A, 1 volta il conto)
14 su 28 chiudono in guadagno; nessuna passa; il meno di anni in perdita è 1 (GBPCAD: +1,32% l'anno, t 0,72, probabilità 0,14). Tutti i numeri per anno in `per_coppia.csv`.

| Prime cinque | Netto l'anno | Ultime cinque | Netto l'anno |
|---|---|---|---|
| AUDUSD | +2,10% | AUDCHF | -1,68% |
| CHFJPY | +1,78% | EURNZD | -1,83% |
| GBPUSD | +1,78% | NZDCAD | -1,92% |
| GBPJPY | +1,71% | EURCAD | -2,29% |
| USDCAD | +1,64% | CADCHF | -3,30% |

Media delle 28: +0,58% l'anno prima delle spese, differenza -0,37%, scarto -0,07%, interessi -0,01%, margine -0,19%.

## Accanto, senza decidere
| Giorno | A | B | C |
|---|---|---|---|
| 15 gennaio 2015 | fuori dal periodo | | |
| 7 ottobre 2016 | -1,89% | +0,24% | -1,49% |
| 3 gennaio 2019 | 0,00% | -2,07% | 0,00% |
| 5 agosto 2024 | +0,56% | -0,95% | +0,37% |

Differenza fra i prezzi doppia: A +0,43% l'anno (t 0,28), B -5,31% (t -0,64), C +0,52% (t 0,33); C va in perdita anche nel 2024.

## Sensibilità alle versioni vicine
Tenere 20 giorni invece di 5 rovescia il segno del risultato; il margine, che cresce con il tempo aperto, passa da 0,79% a 2,99% l'anno e il guadagno prima delle spese scende da 4,06% a 1,28% l'anno. La scelta delle sole sorprese concordi (C) dà circa lo stesso Sharpe di A con anni in perdita diversi.

## Anomalie e possibili errori
* Uscite oltre le 16:00 di New York per buchi nei prezzi: 8 in A (somma netta -1,9% del conto), 5 in B (-4,0%), 2 in C (-0,9%). Non cambiano l'esito.
* Una posizione in A e tre in B sono chiuse il 31 dicembre 2024 (ultimo giorno dei dati; il conteggio comprende anche chi usciva comunque quel giorno).
* Nessun errore trovato negli strumenti comuni.
* Cercando le date di uscita sui siti di statistica giapponese e svizzero sono comparsi a schermo titoli sull'inflazione del 2025-2026 (nessun cambio, nessun risultato di strategie); non usati.
* Tre programmi di appoggio (conteggi e lettura delle pagine) sono stati scritti nella cartella temporanea della sessione, fuori dalle due cartelle della prova. Il blocco non ha fermato nessun comando.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Versione C e yen: Tokyo e Nazionale escono in giorni diversi, quindi alla lettera lo yen entra in C solo 6 volte. Se l'intenzione era trattare lo yen come franco e neozelandese (una voce per giorno), sarebbe una versione diversa da C; non è stata calcolata. La fissata A non cambia.

## Non verificato
Giorno e valore delle uscite americane, australiane, giapponesi e neozelandesi contro l'ente; che il previsto della copia del calendario sia quello noto prima dell'uscita; prezzi contro una seconda fonte; differenza doppia sulle coppie da sole; 2025-2026 (non aperto).

## Fatti per la scheda
1. Calendario Forex Factory, inflazione di Canada, area euro, Regno Unito e Svizzera: giorno e valore uguali all'ente ufficiale in 20 casi su 20; nessuna voce di inflazione cade nel fine settimana.
2. Le date di uscita si leggono da qui su Statistics Canada, Eurostat, ufficio britannico e (con ora esatta) nel catalogo dell'ufficio svizzero, `dam-api.bfs.admin.ch`; i siti americano e australiano rifiutano.
3. In Giappone l'inflazione di Tokyo e quella nazionale escono in giorni diversi: contare due voci nello stesso giorno non funziona per lo yen.

## Letture delle regole scelte
Sono le 15 di `AMBIGUITA.md`. Quelle che toccano di più i numeri: la differenza si compensa fra ordini opposti dello stesso minuto, lo scarto, gli interessi e il margine no (7, 8); C alla lettera (10); coppie da sole solo con la regola A (11).
