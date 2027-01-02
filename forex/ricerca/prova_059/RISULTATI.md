# Prova 059: risultati sul 2016-2024

Calcolo del 2 gennaio 2027 (08:45-09:15 UTC). Il 2025-2026 non è stato letto.

## Riepilogo
Versione fissata (A), gruppo delle 28: **esame intero: no**. Il conto di 10.000 $ finisce a 5.237 $ (−6,95% l'anno, discesa più grande −58,9%).

| Condizione dell'esame | Richiesto | Versione A |
|---|---|---|
| Netto positivo | sì | no |
| Nessun anno in perdita | 0 anni | 5: 2017, 2018, 2020, 2021, 2024 |
| t robusto | almeno 3 | −1,10 |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,044 |

Accanto, senza decidere: mesi in guadagno 40,7 su 100. Nessuna versione e nessun gruppo supera l'esame; nessuna delle 48 coppie da sola.

## La prova come è scritta
File `forex/ricerca/prova_059/REGOLE.md` (salvato in git prima del calcolo). Si compra il prezzo più basso di sette giorni sopra la media di 200, si vende il più alto sotto la media; si esce al massimo (minimo) di sette; protezione a 5 ampiezze medie di 20 giorni. Letture delle parti non scritte: `forex/ricerca/prova_059/AMBIGUITA.md` (08:45 UTC, prima di ogni rendimento).

## Implementazione
Repository al salvataggio e6ec4a2a; il codice di questa prova non è ancora salvato.
* `forex/ricerca/prova_059/calcolo.py`: segnali, operazioni, conto.
* `forex/ricerca/prova_059/controlli.py`: dati, niente futuro, tre operazioni rifatte a mano.
* `forex/ricerca/prova_059/esegui.py`: calcolo intero.
* `forex/ricerca/prova_059/conta_buchi.py`: conta dei prezzi mancanti.
* Numeri completi in `forex/ricerca/prova_059/risultati.json`.

## Controlli prima del calcolo
* Dati: tutte le 48 coppie hanno 259 prezzi del giorno nel 2015 e almeno 239 in ogni anno (`giorni_con_prezzo.csv`).
* Niente futuro: serie tagliata al 15 giugno 2020, per tutte le coppie e le tre versioni: segnali, media, massimi e minimi, prezzi e ampiezza identici.
* Tre operazioni scelte a caso (seme 59), rifatte partendo dai file dei minuti. Segnale, apertura di entrata, protezione e netto coincidono in tutte e tre.

| Operazione | Ora di New York, entrata e uscita | Differenza | Scarto (entrata + uscita) | Notti | Interessi | Cambio in dollari | Netto a mano e del programma |
|---|---|---|---|---|---|---|---|
| GBPCHF comprata, uscita di regola | 16 mag 2019 11:00, 11 giu 2019 11:00 | 0,0208% | 0,002% + 0,002% | 24 | +0,0500% | 1,0191 | −2,2866% |
| GBPCHF venduta, uscita di regola | 31 ago 2020 11:00, 8 set 2020 11:00 | 0,0202% | 0,002% + 0,002% | 8 | −0,0356% | 0,9870 | +0,8432% |
| EURCHF venduta, protezione | 14 feb 2024 11:00, 21 mar 2024 04:30 | 0,0360% | 0,002% + 0,006% (notizia) | 38 | −0,3167% | 1,0002 | −2,7134% |

## Versioni provate
Tre (A fissata, B senza media di 200, C con l'indicatore di forza a 2 giorni), su tre gruppi. Registro `forex/ricerca/prova_059/varianti.csv`: 69 righe, cioè 9 conti principali, 48 coppie da sole, 6 con la lira più cara, 2 coppie in lire da sole, 3 con differenza doppia e 1 che segna l'interruzione.

## Risultati per versione (gruppo delle 28)
| | A (fissata) | B | C |
|---|---|---|---|
| Operazioni | 3.083 | 4.908 | 2.637 |
| Rendimento l'anno | −6,95% | −3,94% | +0,94% |
| Discesa più grande (alle 17:00) | −58,9% | −53,2% | −28,8% |
| Perdita peggiore dentro un giorno | −4,99% (26 mag 2020) | −11,39% (9 mar 2020) | −3,26% (14 lug 2016) |
| Sharpe | −0,37 | −0,10 | 0,14 |
| t robusto | −1,10 | −0,30 | 0,43 |
| Probabilità | 0,044 | 0,173 | 0,409 |
| Mesi in guadagno su 100 | 40,7 | 50,9 | 47,2 |
| Durata media, giorni | 12,7 | 12,4 | 6,0 |
| Operazioni in guadagno su 100 | 61,5 | 63,5 | 62,0 |
| Uscite per protezione | 252 | 406 | 62 |
| Leva media / massima | 3,0 / 5,18 | 4,7 / 5,38 | 1,2 / 4,55 |
| Entrate saltate: leva / valuta | 185 / 514 | 3.653 / 869 | 0 / 152 |
| Guadagno medio per operazione prima delle spese | −0,017% | +0,039% | +0,057% |
| Dopo differenza e scarto | −0,043% | +0,013% | +0,032% |
| Dopo anche gli interessi | −0,070% | −0,016% | +0,019% |
| Prima delle spese, sul conto l'anno | −1,45% | +5,37% | +4,19% |
| Differenza e scarto, sul conto l'anno | 2,24% | 3,57% | 1,88% |
| Interessi pagati / incassati, l'anno | 3,30% / 0,96% | 5,36% / 1,40% | 1,32% / 0,37% |

Le voci «sul conto l'anno» sono somme semplici (quota per guadagno, divise per gli anni): non sono il rendimento composto. La leva massima supera 5 perché si misura anche dopo le perdite, senza tagliare.

Versione A per lato: 1.549 comprate (prima delle spese −0,012%, dopo −0,050%), 1.534 vendute (−0,022% e −0,091%). Quattordici chiuse alla fine del periodo.

## Rendimento per anno (%)
| Conto | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A, 28 | 5,50 | −16,73 | −23,27 | 1,26 | −0,31 | −10,85 | 3,01 | 4,02 | −19,41 |
| B, 28 | 6,45 | −5,94 | −19,09 | 11,40 | 1,10 | −5,90 | −8,73 | 17,64 | −24,44 |
| C, 28 | 9,88 | −3,55 | −14,88 | 1,28 | 3,01 | 1,00 | 19,10 | 8,66 | −11,59 |
| A, altre 20 | −0,83 | −13,44 | −17,57 | −20,18 | −21,36 | −19,00 | −2,97 | 6,62 | −20,52 |
| B, altre 20 | 15,70 | −31,36 | −19,58 | −11,56 | −36,95 | −33,31 | −19,75 | −7,18 | −9,66 |
| C, altre 20 | 2,88 | −2,05 | −6,62 | −12,47 | −8,23 | −8,96 | −2,10 | 1,06 | −12,15 |
| A, 48 | 0,09 | −23,12 | −34,04 | −14,50 | −19,92 | −24,93 | −8,15 | 11,36 | −30,73 |
| B, 48 | −2,69 | −6,03 | −28,73 | 6,08 | −18,05 | −10,94 | −9,68 | 20,14 | −16,61 |
| C, 48 | 6,25 | −2,16 | −16,00 | −9,55 | −9,06 | −6,29 | 9,52 | 6,53 | −20,01 |

## I gruppi accanto
| Conto | Rendimento l'anno | Discesa | t robusto | Probabilità | Mesi su 100 |
|---|---|---|---|---|---|
| A, altre 20 | −12,68% | −71,5% | −3,33 | 0,000 | 36,1 |
| B, altre 20 | −18,46% | −88,6% | −3,40 | 0,000 | 36,1 |
| C, altre 20 | −5,56% | −43,1% | −2,35 | 0,001 | 38,0 |
| A, 48 | −17,13% | −84,9% | −2,82 | 0,000 | 37,0 |
| B, 48 | −8,36% | −66,4% | −1,09 | 0,028 | 47,2 |
| C, 48 | −5,04% | −47,1% | −1,04 | 0,034 | 42,6 |

## Coppie da sole (versione A, posizione di 1 volta il conto)
In guadagno 7 su 48, 6 delle quali nel gruppo delle 28; nessuna supera l'esame. Tabella completa in `forex/ricerca/prova_059/per_coppia.csv`.

| Prime cinque | l'anno | Ultime cinque | l'anno |
|---|---|---|---|
| CADJPY | +2,11% | EURTRY | −9,89% |
| USDDKK | +1,70% | USDZAR | −6,29% |
| GBPNZD | +1,39% | EURPLN | −4,84% |
| EURUSD | +1,32% | USDMXN | −4,59% |
| CHFJPY | +0,89% | USDTRY | −4,23% |

## Dentro il gruppo delle 28, versione A (dollari sul conto, totale −4.763 $)
Per valuta (ogni operazione conta in tutte e due le sue valute, quindi la somma è il doppio del totale): franco −2.360, dollaro canadese −2.178, australiano −1.560, neozelandese −1.311, dollaro americano −730, euro −656, sterlina −552, yen −178. Nessuna valuta è in guadagno, quindi la «quota di guadagno da una sola valuta» non ha senso.

Per coppia: GBPNZD +474, EURUSD +298, CADJPY +220, AUDJPY +175, CHFJPY +65, GBPUSD +29, EURJPY −4, AUDUSD −23, EURGBP −88, EURCHF −117, USDJPY −130, NZDJPY −154, NZDUSD −161, EURAUD −177, NZDCHF −177, GBPAUD −183, GBPCHF −183, USDCAD −193, GBPCAD −251, EURCAD −268, EURNZD −298, AUDCAD −321, GBPJPY −349, AUDNZD −464, NZDCAD −531, USDCHF −549, AUDCHF −566, CADCHF −834.

Nella versione C: yen +1.045, dollaro americano +814, sterlina +668, australiano +441, canadese +281, franco −226, euro −460, neozelandese −809 (totale +877 $).

## I giorni scelti (rendimento del giorno, %)
| Conto | 15 gen 2015 | 7 ott 2016 | 3 gen 2019 | 5 ago 2024 |
|---|---|---|---|---|
| A, 28 | +0,13 | +1,40 | −0,30 | −0,44 |
| B, 28 | +5,87 | −0,42 | −3,14 | −3,83 |
| C, 28 | +2,02 | +1,25 | −0,25 | −1,37 |
| A, 48 | +0,09 | +1,96 | −0,62 | −1,87 |

Il 15 gennaio 2015 è un conto a parte: storia dal 2014, differenze di gennaio 2016, senza interessi.

## Differenza doppia e lira turca
* Differenza doppia, versione A: gruppo 28 −8,91% l'anno (t −1,49, probabilità 0,012, anni in perdita 2017, 2018, 2019, 2020, 2021, 2022, 2024); altre 20 −15,11%; tutte le 48 −20,63%.
* Lira turca 20 punti più cara: altre 20, A, −15,33% l'anno; tutte le 48, A, −19,62%; USDTRY da sola −9,52%; EURTRY da sola −16,38%. L'esito non cambia. Il gruppo giudicato non contiene la lira.

## Sensibilità alle versioni vicine
Togliere la media di 200 (B) alza il guadagno prima delle spese ma resta in perdita dopo. La versione C ha netto positivo sul gruppo delle 28, ma ha tre anni in perdita (2017, 2018, 2024), t 0,43 e probabilità 0,41: non passa.

## Anomalie e possibili errori
* **2023**: sulle 28 coppie, 384 coppie-giorni senza prezzo fra le 9 e le 11 di New York, e 1.678 su 6.868 con quel prezzo ma senza alcun minuto fra le 11:00 e le 11:05 (negli altri anni da 0 a 13). Per la versione A restano senza entrata 253 segnali nel 2023, 2 nel 2024, nessuno negli altri anni. Le uscite di quei giorni slittano al primo prezzo dopo. Il 2023 è quindi calcolato su molte meno entrate possibili.
* Giorni senza prezzo 9-11 sulle 28, per anno: 28, 0, 1, 4, 28, 28, 1, 384, 0.
* Il primo lancio di `esegui.py` è stato fermato dal tempo massimo del comando dopo i conti principali: differenza doppia e 15 gennaio 2015 sono stati rilanciati a parte (una riga nel registro lo segna). Nessuna regola cambiata fra i due lanci.
* Il primo lancio di `controlli.py` si è fermato nella scelta delle operazioni a caso (nessun caso adatto fra le coppie estratte): ho allargato il criterio della seconda operazione (venduta con seconda valuta diversa dal dollaro) e rifatto. Nessun rendimento della prova era coinvolto.
* Nessun blocco ha fermato comandi. Nessun errore trovato negli strumenti comuni.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Cosa non è verificato
* La perdita dentro il giorno non è confrontata con una seconda scrittura del calcolo.
* Il controllo a mano usa la stessa funzione del calcolo per riconoscere le ore delle notizie, e le tabelle di `spese.py` per differenza e tassi.
* Le ore di alcune riunioni di banca centrale non sono controllate (vedi la scheda del mercato); i buchi del 2023 possono nascondere protezioni toccate.
* Il conto del 15 gennaio 2015 poggia sui minuti di HistData di quel giorno, non confrontati con un'altra fonte.
* Nessuna revisione indipendente.

## Domande aperte
Nessuna.

## Fatti per la scheda
* Nel 2023, sulle 28 coppie principali e incroci, in 1.678 coppie-giorni su 6.868 che hanno un prezzo fra le 9 e le 11 di New York non c'è nessun minuto fra le 11:00 e le 11:05; negli altri anni 2016-2024 da 0 a 13.
