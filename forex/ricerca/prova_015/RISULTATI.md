# Prova 015 (forex): rottura del canale delle tartarughe su candele da 1, 2 e 4 ore

## Riepilogo
Calcolo del 1° gennaio 2027, dati 2016-2024. **Versione fissata (4 ore, 28 coppie): esame intero: no** (netto negativo; anni in perdita tutti e nove; t robusto -2,64; probabilità 0,000).
Le altre 20 insieme: esame intero: no. Nessuna delle 48 coppie da sola passa.

## La prova come è scritta
`REGOLE.md` (salvate in git prima del calcolo). Letture scelte e posto di ogni spesa: `AMBIGUITA.md`. Il 15 gennaio 2015 non è nei dati.

## Implementazione
`prepara.py` (candele, segnali, uscite, prezzi; da lanciare con moltiplicatore 1 e 2), `conti.py` (quote, limiti, interessi, esame, file), `controllo_mano.py`. Commit di partenza 6e8eebd5; nessun commit mio. Nessun numero a caso nel calcolo (seme 15 solo per scegliere le operazioni del controllo). File di passaggio in `../dati/p015/` (93 MB, non nel repository). Tutti i numeri di dettaglio (per valuta, per coppia, per anno) in `esiti.json`.

## Controllo a mano di tre operazioni (prima del calcolo intero)
Ricalcolate a parte dai minuti e dalle tabelle (candele a ciclo, media di Wilder, ricerca minuto per minuto, `differenze.csv` e `tassi.csv` letti direttamente). Ore in orario di Greenwich.
| | EURJPY, comprata | GBPNZD, venduta | EURNZD, venduta |
|---|---|---|---|
| Fine candela del segnale | 1/3/2019 02:00 | 12/12/2017 10:00 | 7/7/2016 09:00 |
| Chiusura oltre il canale delle 55 | 0,049% | 0,184% | 0,274% |
| Distanza della protezione | 0,446% | 0,885% | 0,941% |
| Entrata | 1/3/2019 02:00 | 12/12/2017 10:00 | 7/7/2016 09:00 |
| Uscita | 5/3/2019 17:19, protezione | 2/1/2018 18:00, canale | 14/7/2016 05:00, canale |
| Differenza entrata / uscita | 0,0170% / 0,0164% | 0,0327% / 0,0321% | 0,0281% / 0,0288% |
| Scarto (due ordini) | 0,004% | 0,004% | 0,004% |
| Notti / interessi | 2 / -0,0058% | 21 / +0,0292% | 7 / +0,0369% |
| Guadagno lordo sul valore | -0,429% | +0,366% | -0,517% |

Ore, motivo d'uscita e prezzi coincidono con il programma (scostamenti sotto 0,0001%).

## Versioni provate
Tre: A (1 ora), B (2 ore), C (4 ore, fissata). Nessun'altra. Registro `varianti.csv` (17 righe: le tre versioni per ogni gruppo, più le letture con differenza metà e metà, differenza doppia e lira turca). Le letture per coppia da sola sono in `per_coppia.csv` (144 righe).

## Risultati per versione

### Le tre letture dell'esame (versione fissata)
| Condizione | 28 coppie (decide) | Altre 20 | 48 da sole (la migliore per t: GBPJPY) |
|---|---|---|---|
| Guadagno netto positivo | no: -14,47% l'anno | no: -16,36% l'anno | sì per 8 coppie su 48; GBPJPY +0,47% l'anno |
| Nessun anno in perdita | no: 2016-2024, tutti | no: tutti tranne il 2023 | no: nessuna coppia ha zero anni in perdita; GBPJPY perde il 2018 |
| t robusto almeno 3 | no: -2,64 | no: -4,22 | no: massimo 0,89 |
| Probabilità almeno 0,80 | no: 0,000 | no: 0,000 | no: nessuna (praticamente zero per tutte) |
| Esito | **esame intero: no** | esame intero: no | 0 coppie passano |

### Le tre durate di candela
| | A: 1 ora | B: 2 ore | C: 4 ore |
|---|---|---|---|
| **28 coppie**: operazioni | 15.635 | 10.356 | 6.121 |
| rendimento l'anno | -43,38% | -26,66% | -14,47% |
| discesa più grande | -99,4% | -94,3% | -77,0% |
| Sharpe (260 giorni) | -2,68 | -1,53 | -0,88 |
| t robusto | -7,79 | -4,60 | -2,64 |
| anni in perdita | 9 su 9 | 9 su 9 | 9 su 9 |
| **Altre 20**: operazioni | 15.424 | 8.166 | 4.160 |
| rendimento l'anno | -71,34% | -38,69% | -16,36% |
| discesa più grande | -100,0% | -98,8% | -80,3% |
| Sharpe / t | -7,04 / -17,10 | -3,40 / -9,16 | -1,51 / -4,22 |
| anni in perdita | 9 su 9 | 9 su 9 | 8 su 9 |

### Guadagno medio per operazione (in % del valore della posizione)
| | 28: 1 ora | 28: 2 ore | 28: 4 ore | 20: 1 ora | 20: 2 ore | 20: 4 ore |
|---|---|---|---|---|---|---|
| Prima delle spese | -0,024 | -0,042 | -0,055 | -0,010 | -0,003 | +0,006 |
| Differenza e scarto | 0,045 | 0,041 | 0,038 | 0,129 | 0,121 | 0,109 |
| Dopo le spese, senza interessi | -0,069 | -0,083 | -0,093 | -0,139 | -0,125 | -0,103 |
| Interessi (netti) | -0,003 | -0,006 | -0,013 | -0,008 | -0,019 | -0,049 |
| Netto | -0,072 | -0,089 | -0,105 | -0,146 | -0,143 | -0,153 |
| Quota media (parte del conto) | 0,50 | 0,36 | 0,26 | 0,56 | 0,42 | 0,32 |
| Durata media, giorni di calendario | 1,7 | 3,4 | 7,0 | 1,2 | 2,9 | 6,7 |
| Uscite per protezione | 62% | 60% | 58% | 75% | 69% | 63% |

### Spese e interessi, 28 coppie (in parti del conto iniziale, somma di tutte le operazioni)
| | 1 ora | 2 ore | 4 ore |
|---|---|---|---|
| Lordo | -1,29 | -0,95 | -0,54 |
| Differenza e scarto | 3,43 | 1,48 | 0,58 |
| Interessi incassati | +0,13 | +0,13 | +0,11 |
| Interessi pagati | -0,35 | -0,34 | -0,30 |
| Netto | -0,99 | -0,94 | -0,75 |

### Per anno (%)
| Anno | 28: 1 ora | 28: 2 ore | 28: 4 ore | 20: 1 ora | 20: 2 ore | 20: 4 ore |
|---|---|---|---|---|---|---|
| 2016 | -35,0 | -18,4 | -22,8 | -66,0 | -41,3 | -22,5 |
| 2017 | -39,5 | -20,6 | -14,4 | -75,7 | -43,7 | -16,8 |
| 2018 | -40,4 | -29,7 | -6,6 | -76,8 | -35,4 | -25,5 |
| 2019 | -46,5 | -30,8 | -19,6 | -60,8 | -31,2 | -16,0 |
| 2020 | -39,0 | -27,3 | -13,3 | -83,9 | -51,7 | -13,2 |
| 2021 | -43,1 | -31,0 | -15,5 | -57,8 | -29,5 | -7,9 |
| 2022 | -50,6 | -28,4 | -8,1 | -62,0 | -25,6 | -12,5 |
| 2023 | -49,9 | -38,6 | -20,6 | -63,0 | -29,1 | +1,5 |
| 2024 | -43,9 | -11,5 | -7,5 | -81,5 | -53,4 | -30,0 |

### Coppia per coppia (da sola)
| | 1 ora | 2 ore | 4 ore |
|---|---|---|---|
| Chiudono in guadagno, su 48 (tutte fra le 28, salvo a 4 ore: 6 delle 28 e 2 delle 20) | 3 | 2 | 8 |
| Guadagno medio prima delle spese positivo | 12 | 13 | 12 |
| Guadagno medio dopo differenza e scarto positivo | 2 | 3 | 8 |

Rendimento l'anno, prime cinque e ultime cinque:
* 1 ora: USDJPY +0,80, AUDJPY +0,41, CADJPY +0,02, EURJPY -0,80, GBPJPY -0,80; ultime EURNOK -9,43, USDCZK -9,67, EURHUF -12,29, EURPLN -13,28, EURCZK -16,99.
* 2 ore: GBPJPY +0,76, USDJPY +0,35, CADJPY -0,23, AUDJPY -0,25, NZDJPY -0,38; ultime USDHKD -3,71, EURNOK -4,07, EURPLN -4,61, EURHUF -4,73, EURCZK -8,17.
* 4 ore: USDTRY +0,96, EURTRY +0,54, GBPJPY +0,47, NZDUSD +0,27, AUDJPY +0,24; ultime EURNOK -1,55, EURPLN -1,57, USDHKD -1,72, EURHUF -1,89, EURCZK -2,98.

GBPUSD (l'esempio del proprietario): -2,83% (1 ora), -1,20% (2 ore), -0,45% (4 ore) l'anno.

### Lira turca (20 punti in più a chi è comprato)
Le 20 insieme: -72,3%, -40,8%, -19,3% l'anno. A 4 ore USDTRY passa da +0,96% a -1,39% ed EURTRY da +0,54% a -0,87% l'anno: il segno delle due migliori si rovescia. L'esito dell'esame non cambia.

## Accanto, senza decidere (versione fissata)
| | 28 coppie | Altre 20 |
|---|---|---|
| 7 ottobre 2016 | +0,66% | -0,86% |
| 3 gennaio 2019 | +0,53% | +0,37% |
| 5 agosto 2024 | +3,43% | +0,96% |
| Differenza doppia, l'anno | -21,14% | -34,97% |
| Differenza metà e metà, l'anno | -14,46% | -15,36% |
| Somma dei 10 giorni migliori / somma di tutti i giorni | +0,49 / -1,29 | +0,39 / -1,55 |

* Coppie da sole ancora in guadagno con differenza doppia (4 ore): 3 (AUDJPY, GBPJPY, NZDUSD).
* Una sola valuta: il totale è negativo, quindi non c'è un guadagno concentrato. Contributo netto per valuta, 28 coppie a 4 ore (parti del conto iniziale; ogni operazione conta in due valute): CAD -0,30, CHF -0,26, NZD -0,21, EUR -0,20, AUD -0,19, USD -0,13, GBP -0,12, JPY -0,10.
* Leva (28 coppie, 4 ore): media 3,30, massimo all'apertura 5,00, massimo visto a fine giornata 5,06; 13,0 posizioni in media. Segnali saltati: 1.235 per la somma, 160 per il netto su una valuta (1 ora: 27.544 e 10.748; 2 ore: 7.969 e 2.569). Netto medio per valuta fra 0,62 e 0,68 volte il conto.

## Sensibilità alle versioni vicine
Le tre durate hanno lo stesso segno in tutti e due i gruppi; con candele più lunghe la perdita l'anno si riduce (meno operazioni). La perdita per operazione non si riduce.

## Anomalie e possibili errori
* Per le 28 coppie il guadagno medio è negativo già prima delle spese a tutte e tre le durate. Il controllo a mano su tre operazioni coincide; il conto finale coincide con la somma delle operazioni. Non ho trovato errori nel programma né negli strumenti comuni.
* Entrate mancate perché il primo prezzo arriva oltre 30 minuti dopo (48 coppie): 2.860 (1 ora), 1.671 (2 ore), 868 (4 ore), su 247, 196 e 174 giorni diversi; 2.724, 1.585 e 801 sono nel 2023 (buchi noti). Uscite di canale in ritardo di oltre 30 minuti (28 coppie, operazioni eseguite): 137, 99, 97.
* La probabilità delle coppie da sole è schiacciata a zero anche dalla soglia: gli Sharpe delle 144 versioni sono molto sparsi (le durate corte sulle coppie care sono molto negative). Non cambia l'esito: nessuna coppia ha t da 3 o zero anni in perdita.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Non verificato
* Nessuna revisione indipendente.
* Le differenze sono misurate su un mese a campione l'anno; lo scarto è una stima.
* Prezzi isolati sbagliati sotto il 2% non vengono tolti e possono far scattare protezioni: non controllati.
* Il 2025-2026 non è stato letto.

## Domande aperte
1. Nelle prossime prove, per la probabilità delle coppie da sole, contare le 144 versioni con tutte le durate insieme è quello che si vuole? La soglia diventa altissima quando una durata costa molto più delle altre. Qui non cambia niente.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-20 e aggiunta sulla differenza).
