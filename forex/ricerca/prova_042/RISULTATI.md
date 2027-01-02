# Prova 042: non confermata (2 gennaio 2027)

## Riepilogo
**Non confermata.** Con la differenza vera di quegli anni le condizioni 2 e 3 passano, la 1 e la 4 no: 16 anni in perdita su 16. Con la lettura che non decide (differenza di oggi raddoppiata) passano ancora la 2 e la 3, ma la 1 no (conto finale 0,999 volte quello iniziale) e la 4 no (8 anni in perdita). Periodo: 30 maggio 2000 - 31 dicembre 2015.

## La prova come è scritta
`REGOLE.md`, con l'aggiunta delle 06:55 salvata prima di ogni rendimento. Letture in `AMBIGUITA.md` (1-19).

## Implementazione
`forex/ricerca/prova_042/`: `differenze.py`, `controlli.py`, `prova.py`, `diagnosi_differenze.py`. Regole e strumento corretto al salvataggio 4ffb5985; i programmi della prova non sono ancora in git. Seme 1. Calcolo intero eseguito una volta sola. Testo intero dell'uscita in `forex/ricerca/dati/p042/uscita_calcolo.txt`.

Fermata alle 06:53 (prima di ogni rendimento): gli archivi degli scambi fino all'inizio di aprile 2009 hanno le colonne invertite. Corretto nello strumento comune dalla sessione principale; le 16 tabelle rifatte coincidono con quelle della diagnosi (scarto zero).

## Controlli
* **Orologio: passa.** Picco dell'ampiezza alle 9:54 o 9:55 in tutte le otto caselle; anno per anno 15 su 16 (nel 2001 alle 9:59). Scambi e minuti hanno la stessa ora nei cinque mesi controllati.
* **Tre operazioni a mano** (una compra, due vendi, due delle tre a fine mese): coincidono con il programma (`controllo_a_mano.md`).
* Ordini entro 5 minuti dalle ore con spesa per 3: 0. Fra le 16:55 e le 17:00 di New York: 0. Notti: 0.

## Versioni provate
Due: A (sola compra) e B (compra e vendi, quella giudicata), ognuna con la lettura che decide e quattro letture di spesa accanto. Registro `varianti.csv` (anche le due righe «non calcolata» della fermata).

## Le quattro condizioni (versione B)
| Condizione | Spese di allora (decide) | Spese di oggi raddoppiate (non decide) |
|---|---|---|
| 1. guadagno netto positivo | **no**: somma -315,0%, conto finale 0,039 volte | **no**: somma +9,1% ma conto composto 0,999 volte (-0,1%) |
| 2. prima delle spese almeno 2,0 punti base per tratto | passa: compra 2,546, vendi 2,794 | uguale |
| 3. scadenze contro altri giorni, t almeno 2 | passa: 5,340 contro 1,686 punti base al giorno (1.045 e 2.573 giorni), t 3,99 | uguale |
| 4. al massimo 3 anni in perdita su 16 | **no**: 16 | **no**: 8 (2001, 2002, 2003, 2007, 2009, 2012, 2014, 2015) |

Condizione 3 sui soli giorni con i due tratti: 5,340 contro 1,675, t 4,00. Negli altri giorni: compra 0,946, vendi 0,741.

## Risultati per versione
| Versione e spese | Rendimento l'anno | Sharpe | Discesa | Mesi in guadagno su 100 | Anni in perdita |
|---|---|---|---|---|---|
| B di allora | -18,86% | -1,81 | -96,1% | 25,0 | 16 |
| B oggi raddoppiate | -0,01% | 0,05 | -43,4% | 48,4 | 8 |
| B senza scarto | -16,40% | -1,56 | -93,9% | 27,7 | 16 |
| B differenza di allora doppia | -40,29% | -3,99 | -100,0% | 5,9 | 16 |
| B vecchia spesa | -21,64% | -2,09 | -97,8% | 22,9 | 16 |
| A di allora | -10,31% | -1,33 | -82,0% | 28,2 | 15 |
| A oggi raddoppiate | -1,08% | -0,10 | -29,3% | 46,8 | 7 |
| A senza scarto | -8,96% | -1,15 | -77,4% | 31,9 | 15 |
| A differenza doppia | -23,06% | -3,03 | -98,3% | 13,3 | 16 |
| A vecchia spesa | -11,86% | -1,54 | -86,1% | 26,6 | 15 |

2.090 operazioni (1.045 compra, 1.045 vendi). Una coppia sola (dollaro-yen): tutto il risultato viene da lei. Interessi della notte pagati 0, incassati 0.

## Per anno
Conto in percento a 5 volte; movimenti e netti in punti base per operazione. «di allora» / «oggi raddoppiate».

| Anno | B allora % | B oggi % | A allora % | A oggi % | Compra lordo / netto / netto oggi | Vendi lordo / netto / netto oggi | Differenza pagata allora / oggi | Operazioni | Entrate mancanti |
|---|---|---|---|---|---|---|---|---|---|
| 2000 | -7,45 | 6,75 | -0,89 | 6,16 | 6,58 / -0,47 / 3,82 | 2,80 / -4,25 / 0,37 | 6,60 / 2,14 | 64 | 11 |
| 2001 | -24,14 | -8,32 | -16,33 | -8,44 | -0,54 / -6,77 / -3,32 | 2,51 / -3,71 / 0,11 | 5,78 / 2,14 | 104 | 20 |
| 2002 | -14,15 | -1,17 | -8,88 | -2,63 | 1,50 / -4,26 / -1,18 | 3,12 / -2,69 / 0,77 | 5,35 / 2,08 | 86 | 29 |
| 2003 | -23,54 | -1,56 | -10,52 | 0,73 | 3,12 / -3,23 / 0,25 | 1,78 / -4,58 / -0,64 | 5,90 / 2,19 | 136 | 3 |
| 2004 | -9,61 | 16,67 | -6,49 | 5,49 | 4,42 / -1,86 / 1,64 | 5,34 / -0,94 / 2,97 | 5,83 / 2,14 | 138 | 2 |
| 2005 | -8,30 | 15,15 | -8,08 | 2,20 | 3,56 / -2,36 / 0,66 | 5,89 / -0,03 / 3,45 | 5,47 / 2,22 | 140 | 2 |
| 2006 | -10,00 | 10,40 | -5,54 | 3,80 | 3,97 / -1,56 / 1,09 | 4,19 / -1,34 / 1,76 | 5,08 / 2,21 | 142 | 1 |
| 2007 | -25,01 | -8,73 | -17,58 | -9,69 | -0,03 / -5,35 / -2,78 | 2,70 / -2,62 / 0,33 | 4,88 / 2,12 | 142 | 1 |
| 2008 | -6,88 | 17,28 | -8,39 | 2,10 | 3,54 / -2,28 / 0,77 | 6,38 / 0,54 / 3,99 | 5,39 / 2,14 | 142 | 1 |
| 2009 | -29,07 | -13,43 | -25,88 | -18,63 | -2,82 / -8,13 / -5,55 | 4,15 / -1,16 / 1,78 | 4,87 / 2,11 | 144 | 0 |
| 2010 | -13,48 | 5,35 | -4,43 | 4,77 | 4,11 / -1,21 / 1,38 | 2,63 / -2,68 / 0,27 | 4,88 / 2,11 | 142 | 0 |
| 2011 | -13,34 | 8,45 | 6,32 | 18,06 | 7,70 / 1,95 / 4,86 | 0,56 / -5,17 / -1,87 | 5,29 / 2,18 | 144 | 0 |
| 2012 | -23,57 | -6,98 | -12,19 | -3,79 | 1,70 / -3,62 / -1,05 | 1,44 / -3,87 / -0,92 | 4,88 / 2,12 | 142 | 1 |
| 2013 | -17,81 | 0,07 | -5,69 | 3,37 | 3,77 / -1,55 / 1,03 | 1,50 / -3,82 / -0,87 | 4,88 / 2,11 | 142 | 1 |
| 2014 | -28,53 | -12,80 | -17,17 | -9,11 | 0,09 / -5,34 / -2,69 | 1,25 / -4,18 / -1,16 | 4,98 / 2,15 | 140 | 1 |
| 2015 | -32,41 | -17,67 | -13,99 | -5,68 | 1,12 / -4,20 / -1,61 | -1,41 / -6,72 / -3,77 | 4,88 / 2,11 | 142 | 1 |

## I due tratti, tutto il periodo (punti base per operazione)
| Tratto | Prima delle spese | Netto di allora | Netto oggi raddoppiate | Differenza di allora / oggi |
|---|---|---|---|---|
| Compra | 2,546 | -3,145 | -0,236 | 5,247 / 2,338 |
| Vendi | 2,794 | -2,897 | 0,404 | 5,248 / 1,946 |

Lo scarto vale circa 0,44 punti base per operazione.

## Le metà e il 2014-2015
| Periodo | Compra lordo / netto / oggi | Vendi lordo / netto / oggi | B composto di allora | B composto oggi | Scadenze contro altri (t) |
|---|---|---|---|---|---|
| 2000-2007 | 2,715 / -3,265 / -0,093 | 3,666 / -2,318 / 1,265 | -74,2% (-16,39% l'anno) | +28,9% (3,41%) | 6,381 / 1,052 (4,98) |
| 2008-2015 | 2,404 / -3,044 / -0,354 | 2,065 / -3,382 / -0,316 | -85,0% (-21,13%) | -22,5% (-3,14%) | 4,469 / 2,233 (1,57) |
| 2014-2015 | 0,607 / -4,766 / -2,148 | -0,092 / -5,461 / -2,475 | -51,7% (-30,59%) | -28,2% (-15,32%) | 0,515 / 0,274 (0,15) |

## Il resto di «Accanto»
* **Dieci giorni migliori**: di allora sommano +44,8% (totale -315,0%), senza di loro il composto è -97,49%; oggi raddoppiate +48,5% (totale +9,1%), senza -37,55%.
* **Giorno di Tokyo** (punti base al giorno, prima / allora / oggi): lunedì (129 giorni) 0,59 / -11,78 / -5,13; martedì (153) 5,03 / -6,97 / -0,25; mercoledì (150) 4,00 / -8,27 / -1,40; giovedì (167) 5,87 / -6,12 / 0,60; venerdì (446) 7,07 / -3,29 / 2,21.
* **15 gennaio 2015**: compra +36,12 lordo (+31,48 netto), vendi -1,87 (-6,52); conto del giorno +1,24%.
* **Perdita peggiore dentro l'operazione** (a 5 volte): -21,39%, 31 ottobre 2011, tratto di vendita. Giorno migliore 18 marzo 2011 (+12,93%), peggiore 31 ottobre 2011 (-17,92%).
* **Entrate mancanti**: 74 (60 nel 2000-2002); vendite mancanti 0. Uscite oltre 5 minuti: 3, al massimo 11 minuti.
* **Maggio 2009** (cambio di lato del prezzo): 12 operazioni, somma netta +0,40% del conto.
* Il 7 ottobre 2016, il 3 gennaio 2019 e il 5 agosto 2024 sono fuori dal periodo.

## Sensibilità alle versioni vicine
Solo quelle scritte: sola compra e le letture di spesa qui sopra. Nessun orario o parametro spostato.

## Anomalie e possibili errori
* **La differenza «di allora» dopo il 2008 è alzata dal minimo delle regole**: la mediana dei 16 anni è dominata dagli anni larghi fino al 2008, quindi in diversi anni 2009-2015 si paga più di quanto misurato in quel marzo (esempio: 2013 misurata 2,1 punti base, 2015 0,42, applicata con la commissione circa 4,9). È la regola scritta, applicata come sta.
* I minuti del 2000-2002 sono molto bucati.
* In marzo 2002 gli archivi non hanno giovedì né venerdì (lettura 15).
* Il programma riusato metteva il per 3 dello scarto di fine mese, nel tratto di vendita, sull'ordine delle 11:00; qui è sull'ordine delle 9:55 come dicono le regole.
* 18 marzo e 31 ottobre 2011 sono, per conoscenza generale e non verificata qui, giorni di intervento ufficiale sullo yen.

## Versioni non previste che proporrei
Nessuna: le regole dicono che se manca una condizione l'idea si chiude.

## Domande aperte
Nessuna.

## Non verificato
Nessuna revisione indipendente. La differenza è misurata su un solo mese per anno, da una sola fonte. Lo scarto è una stima. La media «di oggi» viene dalla tabella comune, non rimisurata. Non calcolati t robusto e probabilità (le regole non li chiedono).

## Fatti per la scheda
* Marzo e aprile 2002 di HistData (dollaro-yen) non hanno i giovedì né i venerdì.
* Dollaro-yen, larghezza fra i due prezzi fra le 18 e le 22 di New York, un mese per anno: da 3,4 a 4,7 punti base nel 2000-2008, da 2,0 a 3,7 nel 2009-2014, 0,4 nel marzo 2015.

## Aggiunta della sessione principale (2 gennaio 2027), dopo i risultati: non decide
Rifatto il conto dalle operazioni salvate: la lettura con le spese di oggi raddoppiate torna uguale (−0,01% l'anno, 8 anni in perdita, discesa 43%). Con le spese di oggi **non** raddoppiate (differenza media 0,006%, commissione 0,007%, scarto 0,004%): +4,9% l'anno, in perdita 2001, 2007, 2009, 2012, 2014 e 2015, discesa 30%. Senza scarto: +8,1% l'anno, 5 anni in perdita. Questa lettura non era stata dichiarata prima: serve solo a dire che nemmeno le spese più basse la portano a guadagnare ogni anno.

