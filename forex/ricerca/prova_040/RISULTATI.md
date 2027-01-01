# Prova 040: risultati (2016-2024)

## Riepilogo
**Esame intero: no**, per A, B e C, sul gruppo delle 28 e su quello delle 48, e per ogni coppia da sola (0 passate su 144). Il guadagno prima delle spese è quasi zero; la differenza fra i prezzi lo porta in perdita.

| Versione A (fissata), 28 coppie | Valore | Soglia |
|---|---|---|
| Guadagno netto dopo le spese | -54,9% in nove anni (-8,48% l'anno) | positivo |
| Anni in perdita | 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024 (solo il 2020 in guadagno) | nessuno |
| t robusto | -4,91 | almeno 3 |
| Probabilità che non sia fortuna | 0,00 | almeno 0,80 |
| Mesi in guadagno su 100 | 25,9 | informa |
| Discesa più grande | -56,1% | informa |
| Sharpe | -1,64 | informa |

## La prova come è scritta
`REGOLE.md` di questa cartella (salvataggio 67cf3843). Letture in `AMBIGUITA.md`, scritte alle 17:55 UTC prima di ogni guadagno.

## Implementazione
* `motore.py`: operazioni candidate, coppia per coppia; `conti.py`: limiti di esposizione, serie, esame, tabelle; `controllo_mano.py`: controllo indipendente. Nessun salvataggio fatto (niente commit).
* Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`, `coppie.py`, `banche_centrali.csv`. Nessun estratto a caso nel calcolo; il controllo a mano usa il seme 40.
* Comandi: `python3 -m forex.ricerca.prova_040.motore 1`, poi `motore 2` (differenza doppia), poi `conti`.
* Dati: minuti 2014-2024 (2014 e 2015 solo per la storia dell'ampiezza e per il 15 gennaio 2015).

## Controllo a mano (prima del calcolo intero)
Operazioni estratte a caso (seme 40), rifatte con un ciclo separato minuto per minuto: giornata di ieri, rottura, minuto d'entrata, livello della protezione, uscita, differenza, scarto, interessi. Minuti e spese coincidono in tutte.

| Operazione | Giorno | Entrata (ora di Greenwich) | Uscita | Differenza della tabella | Per 3 | Netto sulla posizione |
|---|---|---|---|---|---|---|
| NZDCHF compra | 15-07-2016 | 07:34 | protezione 10:41 | 0,0378% | no | -0,430% |
| USDCHF vende | 19-03-2024 | 08:41 | a tempo 19:55 | 0,0194% | no | +0,017% |
| AUDJPY vende, con una notte | 11-01-2024 | 08:07 | primo prezzo dopo il buco, 00:00 del 12 | 0,0199% | no | +0,460%, più interessi -0,0144% |
| USDCHF vende | 25-09-2018 | 07:50 | protezione 08:14 | 0,0194% | no | -0,192% |
| GBPCAD vende | 01-11-2017 | 08:28 | protezione 09:34 | 0,0281% | sì in uscita | -0,154% |

Scarto 0,002% per ordine in tutte. La notte di AUDJPY: differenza dei tassi più margine 0,75%, diviso 360, con il segno contro chi vende il dollaro australiano; coincide. Nell'ultima la protezione scatta alle 09:34 solo perché nella notizia delle 9:30 di Londra la differenza va per 3; senza, sarebbe scattata alle 12:12 allo stesso livello. La prima versione del controllo non aveva il per 3 sul tocco ed è stata corretta nel controllo, non nel motore.

Conteggi contro la tabella delle regole (all'anno): A 28 coppie 580 contro 577, B 28 3.560 contro 3.629, A 48 942 contro 937.

## Versioni provate
Tre (A, B, C), nessuna in più. Registro `varianti.csv`: 12 righe per i gruppi (28 e 48, anche con differenza doppia) e 144 per le coppie da sole. Probabilità con le tre versioni nei gruppi e con i 144 risultati nelle coppie da sole.

## Risultati per versione

### Gruppo delle 28 (giudicato)
| | A | B | C |
|---|---|---|---|
| Operazioni (all'anno) | 5.027 (559) | 31.973 (3.553) | 5.039 (560) |
| Rendimento l'anno | -8,48% | -26,59% | -8,72% |
| Discesa più grande | -56,1% | -94,0% | -56,9% |
| Sharpe | -1,64 | -4,15 | -1,83 |
| t robusto | -4,91 | -12,44 | -5,48 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 25,9 | 13,0 | 23,1 |
| Anni in perdita | 8 (tutti meno il 2020) | 9 | 8 (tutti meno il 2020) |
| Lordo medio per operazione | +0,0058% | +0,0036% | +0,0056% |
| Differenza media | -0,0320% | -0,0330% | -0,0327% |
| Scarto medio | -0,0049% | -0,0050% | -0,0050% |
| Netto medio per operazione | -0,0311% | -0,0344% | -0,0321% |
| Sul conto, all'anno: lordo | +1,6% | +3,2% | +1,6% |
| differenza | -8,9% | -29,4% | -9,2% |
| scarto | -1,4% | -4,5% | -1,4% |
| Interessi in nove anni: pagati / incassati | -0,06% / +0,02% | -0,15% / +0,05% | -0,06% / +0,01% |
| Uscite: protezione / a tempo / a pari | 2.856 / 2.171 / 0 | 18.388 / 13.585 / 0 | 2.463 / 1.723 / 853 |
| Differenza doppia: rendimento l'anno | -17,8% | -48,6% | -18,4% |
| Perdita peggiore dentro il giorno | -2,36% (07-01-2016) | -2,74% (09-02-2016) | -2,25% (07-01-2016) |

### Gruppo delle 48 (accanto, non decide)
| | A | B | C |
|---|---|---|---|
| Operazioni | 7.795 | 52.560 | 7.840 |
| Rendimento l'anno | -22,2% | -57,9% | -22,9% |
| Discesa | -89,8% | -100,0% | -90,6% |
| Sharpe / t robusto | -3,25 / -9,29 | -8,16 / -23,12 | -3,60 / -10,36 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 9,3 | 1,9 | 9,3 |
| Anni in perdita | 9 | 9 | 9 |
| Lordo / netto per operazione | -0,0007% / -0,057% | +0,0001% / -0,059% | -0,0019% / -0,059% |
| Differenza doppia: rendimento l'anno | -38,6% | -81,9% | -39,6% |

Con la differenza doppia il lordo per operazione cambia di poco perché cambiano i livelli di protezione di chi ha venduto.

## Risultati per anno (conto composto)
| Anno | A 28 | B 28 | C 28 | A 48 | B 48 | C 48 |
|---|---|---|---|---|---|---|
| 2016 | -10,9 | -19,1 | -10,7 | -18,1 | -45,5 | -18,1 |
| 2017 | -3,9 | -25,9 | -3,8 | -13,5 | -54,4 | -15,4 |
| 2018 | -10,8 | -28,1 | -11,3 | -26,9 | -61,3 | -25,9 |
| 2019 | -8,2 | -20,7 | -7,5 | -25,1 | -54,9 | -24,5 |
| 2020 | +4,8 | -28,0 | +3,4 | -7,1 | -55,3 | -10,5 |
| 2021 | -10,5 | -26,8 | -11,5 | -24,8 | -60,9 | -25,7 |
| 2022 | -14,7 | -32,2 | -14,6 | -29,4 | -64,9 | -29,9 |
| 2023 | -11,0 | -24,6 | -11,6 | -30,5 | -58,6 | -32,2 |
| 2024 | -9,7 | -32,4 | -9,6 | -21,0 | -62,0 | -21,3 |

### Compere e vendite separate, 28 coppie (somma dei netti sul conto, nove anni)
| | A | B | C |
|---|---|---|---|
| Compere: operazioni, somma, netto per operazione | 2.228, -33,2%, -0,030% | 15.494, -123,9%, -0,032% | 2.232, -34,4%, -0,031% |
| Vendite: operazioni, somma, netto per operazione | 2.799, -45,1%, -0,032% | 16.479, -151,3%, -0,037% | 2.807, -46,5%, -0,033% |

## Per coppia e per valuta (A)
* Dentro il gruppo delle 28 (quota 0,5), in guadagno solo GBPJPY (+1,8% in nove anni), EURAUD (+0,6%) e NZDUSD (circa zero).
* Tutte le otto valute in perdita (somma sulle operazioni che le contengono, ogni operazione conta per due valute): franco -25,6, dollaro -22,4, australiano -20,4, neozelandese -19,8, yen -19,6, canadese -19,4, sterlina -18,5, euro -10,9. Non c'è un guadagno da attribuire a una valuta.

### Ogni coppia da sola (quota 1), rendimento all'anno
| Versione | In guadagno su 48 | Passano l'esame |
|---|---|---|
| A | 3 | 0 |
| B | 0 | 0 |
| C | 1 | 0 |

* A, prime cinque: GBPJPY +0,27% (4 anni in perdita, t 0,47, probabilità 0,03), EURAUD +0,11%, USDNOK +0,07%, GBPNZD -0,22%, EURUSD -0,27%.
* A, ultime cinque: ZARJPY -4,06%, EURTRY -3,86%, USDTRY -3,04%, USDHUF -3,02%, USDPLN -2,70%.
* B, prime: EURUSD -1,05%, EURJPY -1,69%, AUDJPY -1,69%, CADJPY -1,73%, GBPJPY -2,12%. Ultime: EURTRY -21,9%, ZARJPY -19,9%, EURHUF -16,8%, USDHUF -15,0%, USDTRY -14,6%.
* C, unica in guadagno GBPJPY +0,07%. Ultime: ZARJPY -4,3%, EURTRY -4,1%, USDHUF -3,5%, USDTRY -3,1%, USDPLN -2,9%.
* Dettaglio in `per_coppia.csv`. Nessuna delle cinque prime di A è un cambio legato.

## Giorni da ricordare (gruppo, netto sul conto)
| | A 28 | B 28 | C 28 | A 48 |
|---|---|---|---|---|
| 07-10-2016 | +0,15% | -0,65% | +0,15% | -0,33% |
| 03-01-2019 | -0,73% | +0,23% | -0,73% | -0,53% |
| 05-08-2024 | -0,12% | +0,01% | -0,12% | -0,79% |
| 15-01-2015 (fuori esame) | nessuna operazione | -1,62% (19 operazioni, una col franco) | nessuna operazione | +0,19% (1 operazione) |
| Giorno peggiore | -2,29% (07-01-2016) | -2,20% (24-03-2020) | -2,19% (07-01-2016) | -5,66% (30-12-2021) |
| Giorno migliore | +5,72% (19-03-2020) | +4,51% (26-01-2016) | +5,72% (19-03-2020) | +5,29% (19-03-2020) |

## Limiti, prezzi mancanti, interessi
* Esposizione massima raggiunta: 5,0 volte il conto in totale, 1,5 per valuta. Entrate saltate (per valuta / per totale): A 28 189 / 4; B 28 57 / 10; C 28 177 / 4; A 48 662 / 24; B 48 1.378 / 365; C 48 618 / 23.
* Giornate di coppia senza nessun prezzo nella finestra: 372 su 112.298. Giornate con massimo uguale al minimo: 0.
* A 28: 14 uscite a tempo oltre 5 minuti dopo le 15:55, 16 operazioni passate oltre le 17:00. Le uscite in ritardo di B stanno quasi tutte nel 2023 (147 su 229 sulle 48).
* Lira (solo gruppo delle 48, A): 4 compere di dollaro-lira o euro-lira con 5 notti; con 20 punti in più il conto perde altro 0,14%. L'esito non cambia.

## Sensibilità alle versioni vicine
B (senza la condizione di ieri) e C (protezione spostata al pari) hanno lo stesso esito di A. Il lordo per operazione resta fra 0,004% e 0,006% in tutte e tre sulle 28, contro una spesa di circa 0,037%. Soglie diverse (80-20, 0,10 volte l'ampiezza, ore) non provate.

## Anomalie e possibili errori
1. Nessun errore trovato negli strumenti comuni.
2. La protezione di chi ha venduto può scattare per il solo allargamento della differenza nei minuti di notizia (lettura 5; un caso nel controllo a mano). È la lettura prudente; con il lordo quasi a zero non cambia l'esito.
3. I buchi del 2023 ritardano diverse uscite a tempo (esempio controllato: 20-03-2023).
4. Il 2020 è l'unico anno in guadagno di A e C sulle 28; il giorno migliore è il 19 marzo 2020 (sette operazioni).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
* Il codice non è passato dal revisore.
* Nessuna esecuzione vera: ordini a stop riempiti sul prezzo di vendita a un minuto, differenza presa dalla tabella e non dagli scambi.
* Il controllo a mano copre cinque operazioni di A; B e C usano lo stesso motore, ma lo spostamento a pari di C non è stato rifatto a mano.
* La perdita dentro il giorno è calcolata solo sulle 28, con la chiusura di ogni minuto (non con gli estremi).
* Il 2025-2026 non è stato aperto né scaricato.

## Fatti per la scheda
* Nel 2016-2024 (e il 15 gennaio 2015), sulle 48 coppie, 372 giornate di coppia su 112.298 non hanno nessun prezzo fra le 8 di Londra e le 12 di New York.

## Letture delle regole scelte
Le quindici letture e dove sta ogni spesa sono in `AMBIGUITA.md`.
