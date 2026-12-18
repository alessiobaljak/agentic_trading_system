# Prova 257: chiudere tutto quando il guadagno del giorno arriva a una soglia: risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente, per tutte le 12 varianti.** Nessuna variante passa i 4 punti. La migliore, F5 con +5% (F5_A), passa discesa, anni ed esame in vigore (probabilita 0,82, t 3,67) ma **non il punto 1**: Sharpe 2,10 contro 2,15 senza la regola e guadagno composto +24,1 contro +28,2.
* Chiudere dentro la giornata toglie guadagno quasi sempre: la differenza settimana per settimana contro la strategia senza la regola e negativa per tutte le 12 (t efficaci tra -0,67 e -2,73).
* Periodo: 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni, 208 settimane), solo sviluppo; il periodo chiuso non e stato aperto.

## La prova come e scritta e scala di tempo
Vedi `DUECENTOCINQUANTASETTESIMA.md` (23bd3df, f90cc84, 6e5a51f, ba43fbd). Scala: giornaliera con candele a 1 ora (G1, G11 giorno di 24 ore; F5 settimana di 168 ore, giorno di 24 ore per la regola). G1, G11 e F5 al 300%, stop del conto vero.

## Implementazione (file, commit)
`research/programma7/duecentocinquantasettesima.py` (motore orario unico copiato dai motori delle prove 158 e 174, che non sono stati toccati). Codice non ancora committato al momento della scrittura (il commit del registro e quello di HEAD sono scritti nelle righe di `research/trials/duecentocinquantasettesima.csv`). Seme 257 (nessuna parte casuale).

## Varianti provate
12 varianti (G1, G11, F5 per A +5%, B +3%, C +7%, D al picco) piu 3 riferimenti senza la regola e 3 calcoli del tetto impossibile (non varianti). Registro: `research/trials/duecentocinquantasettesima.csv`. Il file contiene anche le righe di due esecuzioni precedenti: la prima si e fermata al controllo (righe «NON regge»); una esecuzione completa ha scritto costi non normalizzati (somma in unita di capitale), poi rifatta con i costi come frazione del capitale: **valgono le ultime righe** (nessuna riga cancellata).

## Controlli del motore
* G1 con la ripartenza della prova 158: finale x18.09 contro x18.25 del file della 158 tagliato al 29 dicembre 2024 (differenza 0.84%, soglia 2%); stop nello stesso giorno e ora (16 gennaio 2024, ora 3). Passa con il criterio del punto 15.
* F5 contro la prova 174 variante A tagliata: x29.21 contro x29.19 (differenza 0.08%, soglia 0,5%); i due stop cadono negli stessi giorni e ore. Passa.
* **Differenza con le prove 158 e 174 (backlog P45, stessa data, 27 febbraio 2023):** il pannello tagliato e il pannello usato dalle prove 158 e 174 danno un universo diverso dal 27 febbraio 2023 (51 monete invece di 50); le spese a limite differiscono in 549 giorni su 1456. Il riferimento senza la regola di ogni strategia e quindi questo motore con i dati di oggi.
* **G1 senza la regola, due numeri:** con la ripartenza della 158 (venerdi 19 gennaio 2024) x18.09, Sharpe 1.89; **con la ripartenza giusta (primo lunedi >= stop + 3, lunedi 22 gennaio) x17.10, Sharpe 1.86: questo e il riferimento.** L'errore della 158 e nel backlog (P46).

## Risultati (periodo di sviluppo, 1456 giorni; Sharpe sui giorni su 365; discesa con le chiusure orarie; costo = spese di apertura e chiusura, punti l'anno)
| strategia | senza la regola: composto, Sharpe, discesa, costo | stop |
|---|---|---|
| G1 | +16.10, 1.86, -45.9%, 9.6% | 1 |
| G11 | +30.34, 2.22, -42.1%, 14.6% | 1 |
| F5 | +28.21, 2.15, -43.0%, 4.9% | 2 |

| variante | composto (senza) | Sharpe (senza) | discesa (senza) | costo annuo (senza) | chiusure | stop | anni 2021/22/23/24 | punto 1 | 2 | 3 | 4 | esame: prob., t | diff. settimane media, t efficaci |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1_A | +11.53 (+16.10) | 1.76 (1.86) | -44.3% (-45.9%) | 13.5% (9.6%) | 51 | 1 | +239%/+53%/+7%/+126% | no | si | si | no | 0.59, 2.78 | -0.17 punti, -1.56 |
| G1_B | +5.30 (+16.10) | 1.40 (1.86) | -48.3% (-45.9%) | 20.3% (9.6%) | 142 | 1 | +145%/+28%/+13%/+78% | no | no | si | no | 0.34, 2.23 | -0.52 punti, -2.73 |
| G1_C | +13.70 (+16.10) | 1.82 (1.86) | -45.2% (-45.9%) | 11.1% (9.6%) | 22 | 1 | +266%/+57%/+7%/+139% | no | si | si | no | 0.61, 2.70 | -0.09 punti, -1.23 |
| G1_D | +9.58 (+16.10) | 1.66 (1.86) | -46.9% (-45.9%) | 12.9% (9.6%) | 44 | 1 | +167%/+50%/+10%/+140% | no | no | si | no | 0.48, 2.40 | -0.24 punti, -2.03 |
| G11_A | +19.75 (+30.34) | 2.08 (2.22) | -40.7% (-42.1%) | 18.7% (14.6%) | 54 | 1 | +473%/+82%/+10%/+81% | no | si | si | no | 0.71, 3.06 | -0.23 punti, -2.02 |
| G11_B | +13.90 (+30.34) | 1.98 (2.22) | -35.6% (-42.1%) | 25.9% (14.6%) | 154 | 1 | +352%/+73%/+11%/+72% | no | si | si | no | 0.62, 2.99 | -0.41 punti, -2.20 |
| G11_C | +26.59 (+30.34) | 2.19 (2.22) | -41.4% (-42.1%) | 16.3% (14.6%) | 22 | 1 | +584%/+94%/+8%/+93% | no | si | si | no | 0.75, 3.05 | -0.08 punti, -1.29 |
| G11_D | +16.73 (+30.34) | 2.01 (2.22) | -45.2% (-42.1%) | 18.2% (14.6%) | 54 | 1 | +371%/+88%/+9%/+85% | no | no | si | no | 0.64, 2.81 | -0.30 punti, -1.91 |
| F5_A | +24.13 (+28.21) | 2.10 (2.15) | -37.0% (-43.0%) | 9.8% (4.9%) | 57 | 1 | +318%/+55%/+53%/+154% | no | si | si | si | 0.82, 3.67 | -0.11 punti, -0.67 |
| F5_B | +16.52 (+28.21) | 1.97 (2.15) | -34.7% (-43.0%) | 19.8% (4.9%) | 180 | 0 | +214%/+51%/+55%/+138% | no | si | si | no | 0.77, 3.70 | -0.31 punti, -1.47 |
| F5_C | +24.19 (+28.21) | 2.08 (2.15) | -43.0% (-43.0%) | 6.7% (4.9%) | 18 | 1 | +342%/+58%/+52%/+137% | no | si | si | no | 0.78, 3.37 | -0.10 punti, -1.11 |
| F5_D | +16.82 (+28.21) | 1.97 (2.15) | -40.1% (-43.0%) | 10.5% (4.9%) | 59 | 2 | +182%/+61%/+53%/+158% | no | si | si | no | 0.70, 3.30 | -0.28 punti, -1.51 |

Punti: 1 Sharpe almeno 0,10 sopra e guadagno composto piu alto; 2 discesa non piu profonda; 3 nessun anno negativo; 4 esame in vigore (`asticella.esame`) con le 12 varianti nel conto.

## Giorno per giorno (riferimento senza la regola, ore 0-22 per i tocchi; giorni con tutte le 24 ore in conto)
| strategia | giorni | soglia | giorni che la toccano | guadagno medio fine giorno | finiscono sotto | sopra o uguale |
|---|---|---|---|---|---|---|
| G1 | 1450 | +3% | 142 | 4.07% | 44 (31%) | 98 |
| G1 | 1450 | +5% | 51 | 6.35% | 15 (29%) | 36 |
| G1 | 1450 | +7% | 22 | 8.79% | 7 (32%) | 15 |
| G11 | 1453 | +3% | 154 | 3.82% | 60 (39%) | 94 |
| G11 | 1453 | +5% | 53 | 6.42% | 17 (32%) | 36 |
| G11 | 1453 | +7% | 22 | 8.55% | 6 (27%) | 16 |
| F5 | 1444 | +3% | 175 | 3.61% | 66 (38%) | 109 |
| F5 | 1444 | +5% | 54 | 5.71% | 20 (37%) | 34 |
| F5 | 1444 | +7% | 16 | 8.63% | 2 (12%) | 14 |

**Il tetto impossibile** (chiudere ogni giorno alla chiusura oraria piu alta tra le ore 0-22, che si sa solo dopo; stessi costi e stop; non e una variante e non si giudica):
| strategia | composto | Sharpe | discesa | costo annuo | chiusure |
|---|---|---|---|---|---|
| G1 | x7.72e+06 | 11.3 | -11.6% | 107% | 1256 |
| G11 | x1.07e+07 | 11.5 | -14.4% | 108% | 1267 |
| F5 | x1.17e+07 | 12.9 | -10.2% | 106% | 1272 |
Serve solo a misurare quanto guadagno «si vede» dentro la giornata; nessuna regola che decide con le ore gia chiuse puo avvicinarlo.

Tabelle giorno per giorno: `risultati_duecentocinquantasettesima/analisi_giorno_per_giorno_<strategia>.csv.gz` (guadagno alle 00:00 come capitale, massimo e minimo 0-23, ora del massimo, fine giorno).

## Variante migliore e sensibilita
Nessuna variante passa. La migliore per i numeri e F5_A (+5%): Sharpe 2,10, +24,1 contro +28,2, esame in vigore PROMETTENTE, ma il punto 1 non passa. Vicine: F5_C (+7%) 2,08 e F5_B (+3%) 1,97 peggiorano; piu la soglia e bassa, piu si perde (G1: +3% -> +5,3 contro +16,1).  Per G1 e G11 l'ordine dello Sharpe è B < D < A < C < senza regola; per F5 B = D < C < A < senza regola.

## Anomalie e possibili errori di motore o dati
* Errore della 158 sulla ripartenza dopo lo stop (`lun_ok(k + 3)` sull'indice): backlog P46; qui corretto nel mio file.
* Differenza dei pesi e delle spese rispetto alle prove 158 e 174 dal 27 febbraio 2023: backlog P45, non indagata.
* Funding: pro rata lineare dei motori, non agli orari veri (punto 3 delle regole). La liquidazione per moneta non e stata calcolata (non cambia il conto dei motori; la 257 non la chiede).
* Un segmento F5 riaperto a meta settimana usa il rapporto C ribasato sulla chiusura dell'ora prima; per i soli casi senza candele (solo giorno) approssima.
* Il tetto impossibile ha costo e composto enormi per costruzione (si sa il picco dopo): non va letto come guadagno.

## Varianti non previste che proporrei (non eseguite)
Nessuna regola sul guadagno del giorno batte il tenere fino a fine giornata; se si vuole ancora cercare, una regola che decida con una misura diversa dal guadagno (per esempio la velocita della salita) e un'idea nuova, non una variante di questa.

## Letture delle regole scelte da me (oltre ai punti 1-15)
* V0 per il guadagno: il valore alle 00:00 dopo il ribilancio e le sue spese, `1 - spese del giorno` (o il valore alla chiusura dell'ora prima per un giorno che continua in F5).
* Il guadagno di fine giorno dell'analisi e quello all'ora 23 con la stessa definizione (senza funding); i tocchi si contano sulle ore 0-22; massimo e minimo mostrati sulle ore 0-23.
* Il tetto impossibile guarda le ore 0-22 e non chiude se il massimo cade all'ora 23.
* Chiusura per soglia in F5 nell'ultimo giorno della settimana: il conto e fermo fino al lunedi, che riapre con le spese di apertura piene.
* Giorni di F5: le serie hanno 1456 giorni (208 settimane); il giorno intermedio di una settimana senza chiusure e calcolato dal percorso orario e l'ultimo giorno assorbe la differenza con il conto settimanale del motore.
* Costo di una variante: spese di apertura e di chiusura come frazione del capitale, sommate per giorno e portate a 365.

## Domande aperte
Nessuna nuova. Se si volesse un giudizio sul solo F5_A, la ragione per cui non passa e il punto 1 (Sharpe 2,10 contro 2,15).
