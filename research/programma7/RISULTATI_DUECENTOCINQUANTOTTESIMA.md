# Prova 258: le soglie dentro la giornata cercate sui dati: risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente, per tutte e 8 le serie in avanti (4 strategie x 2 griglie).** Nessuna serie passa il punto 1 (Sharpe di almeno 0,10 sopra la strategia senza regola e guadagno composto piu alto); l'unica che supera la base in guadagno e Sharpe e F5 con stop e presa (+4,88 contro +4,67; Sharpe 1,86 contro 1,83), ma di poco e senza il passo di 0,10, e ha anche la discesa piu corta (-37,0% contro -43,0%).
* Il «numero esatto» non esiste: le regole scelte cambiano da un anno all'altro, e la regola migliore sul 2021-2024 intero non batte la base in quasi nessun caso (sotto).
* Periodo: 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni). La prova in avanti e il 2022-2024 (1094 giorni, 156 settimane intere dal lunedi 3 gennaio 2022); il 2021 gira senza regola. Il periodo chiuso non e stato aperto.

## La prova come e scritta e scala di tempo
Vedi `DUECENTOCINQUANTOTTESIMA.md` (133120c). Scala giornaliera con candele a 1 ora; F5 settimanale (168 ore) con la regola applicata a ogni giorno.

## Implementazione
`research/programma7/duecentocinquantottesima.py` (importa il motore della 257, che e tornato alla versione committata). Non committato. Seme 258, nessuna parte casuale (il seme serve solo a scegliere le 9 regole del controllo del motore veloce).
* `simula2`: copia di `simula` della 257 con la regola come funzione del giorno. **Controllo: senza regola e con le regole A, B, C, D della 257 ridà byte per byte le 15 serie della 257 (base e 12 varianti)**: 15 su 15.
* `veloce`: il motore che precalcola i valori orari di ogni periodo e fa girare le 1.757 regole di una strategia insieme. Non ha lo stop del conto vero (scatta 1-2 volte in 4 anni) e serve solo a cercare. **Controllo contro `simula2` con lo stop spento su 10 regole per strategia: differenza relativa massima 6e-15 sul conto e 2e-15 sulla discesa.** La prova in avanti usa invece `simula2` intero con lo stop del conto vero.
* **G1 neutra (G1N)**: pesi di `ventiseiesima.py` (`scala_neutra`), al 100% coincidono con il file salvato di quella prova a 2e-15 su lordo, funding e giro nelle settimane prima del 27 febbraio 2023 (dopo di allora differiscono, P45). Le spese a limite del file salvato (7 dicembre) sono piu alte delle mie del 6,3% in media: stessa famiglia di P45, non decide il controllo, ma e scritto.

## Varianti provate
7.028 regole sul 2021-2024 (1.757 per strategia: 1.472 coppie stop-presa e 285 coppie del picco) e 24 scelte anno per anno, piu le 8 serie in avanti e i riferimenti: tutte nel registro `research/trials/duecentocinquantottesima.csv`. **Le righe delle 7.028 regole compaiono due volte** perche una prima esecuzione le ha scritte e poi si e fermata per un errore del mio codice (nessuna riga cancellata): hanno gli stessi numeri.

## Risultati: i quattro punti sulle 8 serie in avanti (2022-2024; Sharpe sui giorni su 365; discesa con le chiusure orarie)
| serie | composto (senza regola) | Sharpe (senza) | discesa (senza) | punti 1-2-3-4 | esame: prob., t | diff. settimane media, t efficaci | chiusure, stop conto vero |
|---|---|---|---|---|---|---|---|
| G1_ST | +2.42 (+2.92) | 1.34 (1.46) | -45.4% (-45.9%) | 0110 | 0.31, 1.84 | -0.090 punti, -1.54 | 11, 1 |
| G1_PK | +2.87 (+2.92) | 1.45 (1.46) | -46.5% (-45.9%) | 0010 | 0.36, 1.89 | -0.008 punti, -1.01 | 1, 1 |
| G11_ST | +2.66 (+2.94) | 1.39 (1.48) | -42.9% (-42.1%) | 0010 | 0.31, 1.83 | -0.043 punti, -0.92 | 9, 1 |
| G11_PK | +2.94 (+2.94) | 1.48 (1.48) | -42.1% (-42.1%) | 0110 | 0.35, 1.97 | +0.000 punti, 0.00 | 0, 1 |
| F5_ST | +4.88 (+4.67) | 1.86 (1.83) | -37.0% (-43.0%) | 0110 | 0.61, 2.50 | +0.013 punti, 0.20 | 8, 1 |
| F5_PK | +4.68 (+4.67) | 1.83 (1.83) | -43.0% (-43.0%) | 0110 | 0.57, 2.48 | +0.002 punti, 0.42 | 2, 1 |
| G1N_ST | +2.13 (+2.54) | 1.31 (1.44) | -36.7% (-36.9%) | 0110 | 0.28, 1.56 | -0.079 punti, -1.83 | 9, 1 |
| G1N_PK | +2.54 (+2.54) | 1.44 (1.44) | -36.9% (-36.9%) | 0110 | 0.33, 1.68 | +0.000 punti, 0.00 | 0, 1 |

ST = griglia stop e presa di guadagno, PK = griglia del picco. 1 = si, 0 = no. Nessun anno e negativo in nessuna serie (punto 3 sempre si). Il punto 4 e no per tutte: la probabilita che non sia fortuna va da 0,28 a 0,61 contro la soglia 0,80 e il t da 1,56 a 2,50 contro 3. Le 12 varianti della 257 sono nel conto (famiglia di 27).

## Le regole scelte anno per anno (scelte sugli anni prima, applicate all'anno dopo)
| serie | 2022 (scelta sul 2021) | 2023 (sul 2021-22) | 2024 (sul 2021-23) |
|---|---|---|---|
| G1_ST | stop 7.75% / presa 9.75% | stop 7.75% / presa 5.75% | stop 7.75% / presa 5.75% |
| G1_PK | nessuna regola | nessuna regola | picco A 5.5% R 2.00% |
| G11_ST | stop 5.75% / presa 11.50% | stop 6.00% / presa 8.75% | stop 6.00% / presa 8.75% |
| G11_PK | picco A 4.5% R 3.50% | picco A 4.5% R 3.50% | picco A 4.5% R 3.50% |
| F5_ST | stop 5.50% / presa 8.75% | stop 5.50% / presa 8.75% | stop 7.25% / presa 8.75% |
| F5_PK | picco A 8.0% R 0.50% | picco A 8.0% R 0.50% | picco A 8.0% R 0.50% |
| G1N_ST | stop 6.25% / presa 8.00% | stop 6.50% / presa 8.00% | stop 6.50% / presa 8.00% |
| G1N_PK | picco A 8.0% R 4.75% | picco A 8.0% R 4.75% | picco A 8.0% R 4.75% |

«Nessuna regola» vuole dire che nessuna regola della griglia aveva la discesa non piu profonda della base (o la base era la migliore): si resta senza. Le soglie scelte dalla ricerca stanno quasi sempre ai bordi larghi (stop 5,5-7,8%, presa 5,8-11,5%), cioe regole che quasi non scattano; per questo le serie in avanti scattano 0-11 volte in 3 anni.

## La regola migliore su tutto il 2021-2024 (cercata sui dati, lisciata sulle vicine; mostra, non decide)
| strategia | griglia | regola | composto (base) | discesa (base) |
|---|---|---|---|---|
| G1 | ST | stop 7.75% / presa 9.75% | +14.31 (+17.07) | -42.8% (-42.8%) |
| G1 | PK | picco A 8.0% R 4.75% | +15.55 (+17.07) | -42.8% (-42.8%) |
| G11 | ST | stop 6.25% / presa 8.75% | +26.41 (+30.89) | -41.0% (-41.1%) |
| G11 | PK | picco A 8.0% R 4.00% | +29.66 (+30.89) | -41.1% (-41.1%) |
| F5 | ST | stop 7.25% / presa 8.75% | +40.33 (+29.72) | -35.0% (-41.1%) |
| F5 | PK | picco A 8.0% R 0.50% | +32.44 (+29.72) | -41.1% (-41.1%) |
| G1N | ST | stop 6.25% / presa 8.00% | +14.42 (+18.69) | -35.4% (-36.0%) |
| G1N | PK | picco A 8.0% R 4.75% | +16.71 (+18.69) | -36.0% (-36.0%) |

Con il motore veloce (senza stop del conto vero) la base 2021-2024 e +17,1 (G1), +30,9 (G11), +29,7 (F5), +18,7 (G1N). Sul periodo intero solo **F5 con stop 7,25% e presa 8,75% batte la base** (+40,3 contro +29,7, discesa -35,0% contro -41,1%) e G1N non la batte. Prime 10 e mappe delle griglie in `tabella_in_avanti.json` e `mappa_composto_*.csv.gz`.

## L'analisi di tutti i giorni (senza regola, 1456 giorni, senza lo stop del conto vero; ore 0-22 per i tocchi)
| strategia | livello | giorni che lo toccano | finiscono oltre (la giornata continua) | tornano indietro | fine giorno medio |
|---|---|---|---|---|---|
| G1 | -2% | 298 | 158 | 140 | -2.00% |
| G1 | +5% | 51 | 36 | 15 | +6.35% |
| G11 | -2% | 288 | 144 | 144 | -1.99% |
| G11 | +5% | 53 | 36 | 17 | +6.42% |
| F5 | -2% | 311 | 164 | 147 | -2.06% |
| F5 | +5% | 57 | 36 | 21 | +5.77% |
| G1N | -2% | 247 | 126 | 121 | -1.89% |
| G1N | +5% | 40 | 22 | 18 | +6.50% |

Letto con il numero: dei giorni che toccano −2% il 50-53% finisce ancora piu in basso (la giornata continua) e il 47-50% torna indietro; dei giorni che toccano +5% il 55-71% finisce oltre e il 29-45% torna indietro. Tutti i livelli da −8% a +12% e le tabelle per ora del primo tocco: `analisi_giorni_<strategia>.csv.gz`, `analisi_giorni_per_ora_<strategia>.csv.gz`.

## Anomalie e possibili errori di motore o dati
* P45 e P46 (vedi 257): G1N e le spese a limite del file di ventiseiesima differiscono dai file salvati.
* La ricerca usa il motore veloce senza lo stop del conto vero; in avanti si usa quello intero. Non e stata fatta nessuna verifica separata dell'effetto dello stop sulla scelta.
* Due motori (veloce e pieno) coincidono a 1e-14 con lo stop spento; con lo stop acceso il motore pieno ha 1 solo stop per serie (stesse giornate di sempre).

## Varianti non previste che proporrei (non eseguite)
Nessuna: le soglie fisse e quelle cercate non battono il tenere fino a fine giornata, tranne F5 sul periodo intero (non confermata in avanti con il punto 1).

## Letture scelte da me (piu vicine alla 257)
* Nella ricerca i vicini sono quelli dell'indice di griglia (anche «nessuno»/«nessuna» e adiacente alla prima soglia).
* Parita: tra due regole di pari punteggio (arrotondato a 12 cifre) vince la soglia piu larga; «nessuno» conta come il piu largo.
* Se nessuna regola di una griglia ha discesa non piu profonda della base, si resta senza regola (cosi per G1 e G1N picco nel 2022 e 2023).
* Il 2021 della prova in avanti gira senza regola; le serie in avanti partono dal 1 gennaio 2022 con il conto riportato a 1; le settimane dal lunedi 3 gennaio 2022.
* L'analisi dei giorni usa il giorno con le spese normali (non quelle di riapertura) e tutti i 1456 giorni.
* La scomposizione in punti della regola A (stesura precedente) non c'e: le regole sono cambiate e nella 257 non l'avevo scritta.

## Domande aperte
Nessuna nuova. Il revisore potrebbe guardare la scelta delle soglie ai bordi larghi e se la griglia ha senso con regole che quasi non scattano.
