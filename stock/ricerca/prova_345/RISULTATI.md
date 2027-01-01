# Prova 345: risultati (2016-2024, calcolati il 1° gennaio 2027)

## Riepilogo
**Esame intero: no.** La versione fissata fa -0,8% l'anno contro il +14,4% dello SPY degli stessi giorni; 7 anni su 9 in perdita oltre gli interessi (2016, 2019, 2020, 2021, 2022, 2023, 2024). Nessuna delle tre versioni passa. Il periodo dal 2025 non è stato guardato. Nessun costo messo accanto cambia l'esito.

| Condizione scritta prima (versione fissata) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -0,8% contro +14,4% l'anno; discesa 24,3% contro 33,7% | no |
| 2. Probabilità di battere lo SPY almeno 0,80 (due) | Sharpe oltre i contanti -0,34 contro 0,73 (non più alto); probabilità 0,001 | no |
| 3. Nessun anno in perdita / t almeno 3 / probabilità almeno 0,80 | 7 anni / t -1,00 / 0,16 (0,07 con lo sconto per 3 versioni) | no |
| 4. Segnale rimescolato passa il punto 1 al massimo 5 volte su 100 | 0 su 200 | sì (ma il punto 1 non lo passa neanche il segnale vero) |

## La prova come è scritta
`REGOLE.md` (non toccata). Tono dei dirigenti = (parole negative - positive) / parole; cambio rispetto alla telefonata prima; decimo più migliorato si compra, decimo più peggiorato si vende, soglie sui 90 giorni precedenti; entrata alla chiusura della seduta dopo, uscita 60 sedute dopo; 20 + 20 posti da 5%; differenza coperta con lo SPY.

## Implementazione
`scarica.py` (conteggi delle parole e composizione dell'indice), `prova.py` (universo, aste, conto, esame, rimescolato), letture in `AMBIGUITA.md`. File prodotti: `risultati.json`, `rimescolato.json`, `rimescolato.csv`, `serie_giornaliere.csv.gz`, `varianti.csv`. Dati in `stock/ricerca/dati/p345/` (conteggi, universo, aste). Nessun commit (la sessione principale salva). Seme 345.

Controlli dei dati:
* 21.977 telefonate lette (2014-2024), 21.247 valide. Nell'indice e con prezzo: 2016 1.649, 2017 1.721, 2018 1.772, 2019 1.822, 2020 1.853, 2021 1.857, 2022 1.891, 2023 1.922, 2024 1.913.
* Società dell'indice (a metà anno) senza nessuna telefonata sotto quel simbolo: 2016 83 su 509, 2017 68, 2018 53, 2019 40, 2020 29, 2021 29, 2022 22, 2023 17, 2024 18.
* Aste di chiusura vere in quasi tutti gli scambi (15 mancanti su 4.022 nella fissata, usata la chiusura della barra).
* Le mosse di un giorno oltre il 45% fra i titoli tenuti sono tre e vere (APA e OXY il 9 marzo 2020, SIVB il 9 marzo 2023).

## Versioni provate
Tre, quelle scritte, registrate in `varianti.csv`: 1 tutto il parlato (fissata), 2 solo le risposte, 3 solo l'introduzione. Nessun'altra.

## Risultati per versione (conto da 10.000 $, spese accese)
| | Operazioni | Rendimento l'anno | Discesa | Sharpe (252) | Sharpe oltre contanti | Mesi in guadagno su 100 | Spese ($, di cui prestito) | Finale ($) |
|---|---|---|---|---|---|---|---|---|
| 1 tutto | 1.397 | -0,76% | -24,3% | -0,07 | -0,34 | 51 | 2.492 (2.363) | 9.342 |
| 2 risposte | 1.412 | +0,01% | -19,2% | 0,04 | -0,25 | 49 | 2.721 (2.584) | 10.012 |
| 3 introduzione | 1.403 | -2,77% | -23,9% | -0,36 | -0,63 | 48 | 2.278 (2.163) | 7.771 |
| SPY stessi giorni | - | +14,41% | -33,7% | 0,84 | 0,73 | 71 | - | 33.525 |

| | t | Giorni efficaci (veri 2.264) | Probabilità | Con lo sconto | Di battere lo SPY | Anni in perdita (somma e composto uguali) |
|---|---|---|---|---|---|---|
| 1 | -1,00 | 2.255 | 0,16 | 0,07 | 0,001 | 2016, 2019-2024 (7) |
| 2 | -0,73 | 2.070 | 0,23 | 0,11 | 0,002 | 2019, 2022, 2023, 2024 (4) |
| 3 | -2,20 (-1,88 coi giorni veri) | 3.094 | 0,01 (0,03) | 0,01 | 0,000 | 2016-2019, 2022-2024 (7) |

## Per anno (conto, in %; fra parentesi oltre gli interessi, somma dei giorni)
| Anno | SPY | 1 tutto | 2 risposte | 3 introduzione |
|---|---|---|---|---|
| 2016 | 12,0 | -3,5 (-3,6) | 2,8 (2,6) | -2,4 (-2,5) |
| 2017 | 21,7 | 7,2 (6,2) | 2,7 (1,8) | -3,1 (-3,9) |
| 2018 | -4,6 | 7,2 (5,3) | 7,0 (5,0) | -3,0 (-4,8) |
| 2019 | 31,2 | -4,8 (-6,8) | -2,4 (-4,4) | -3,4 (-5,4) |
| 2020 | 18,3 | -5,8 (-5,5) | 3,2 (3,4) | 0,6 (0,8) |
| 2021 | 28,7 | -0,7 (-0,6) | 0,7 (0,8) | 4,8 (4,9) |
| 2022 | -18,2 | -1,1 (-2,7) | -4,6 (-6,4) | -6,5 (-8,4) |
| 2023 | 26,2 | -7,1 (-12,3) | -0,5 (-5,4) | -6,7 (-11,8) |
| 2024 | 24,9 | 2,8 (-2,0) | -7,8 (-13,0) | -4,7 (-9,6) |

## Quanto è davvero investito (versione fissata)
Comprato medio 83% del conto, venduto 81% (18,4 e 18,3 posizioni su 20). Segnali con entrata possibile 3.448: aperte 1.397; saltate per posti pieni 1.876, società già in portafoglio 65, vendita vietata dopo un calo del 10% 62, un'azione costa più del posto 51 (il resto: senza prezzo il giorno dell'entrata). Comprato più venduto più SPY al massimo 201% (arrotondamento della copertura in SPY). Nessuna chiusura per margine.

## Accanto, solo come informazione (rendimento l'anno; nessuna passa il punto 1)
| | 1 | 2 | 3 |
|---|---|---|---|
| Prestito zero | +2,15% (4 anni persi) | +3,25% (4) | +0,56% (6) |
| Prestito cinque volte più caro | -8,95% | -9,59% | -10,77% |
| Senza i titoli oggi non facili da prestare | -0,01% | +0,39% | -1,68% |
| Debito compensato dal ricavato dei corti | -0,75% | +0,01% | -2,77% |
| Senza interessi sui contanti | -1,35% | -0,32% | -2,88% |
| Chiusure delle barre invece delle aste | -0,76% | +0,02% | -2,78% |

## Sensibilità alle versioni vicine
Le tre parti del testo danno tutte rendimenti intorno a zero o sotto: il risultato non dipende dalla parte scelta.

## Segnale rimescolato (200 giri, chiusure delle barre)
Rendimento l'anno mediano dei giri -3,3%, il 95° su 100 -0,4%; il segnale vero -0,8%, superato dall'8% dei giri. Il segnale vero fa meglio della maggior parte dei giri a caso, ma resta in perdita. Non è un criterio di passaggio.

## Anomalie e possibili errori
* **Il conteggio dei casi scritto nelle regole (2016: 1.326) contava solo le società che sono nell'indice oggi**: la copia dei cambi dell'indice era vuota. Rifatta dalla pagina di Wikipedia dove la tabella è stata spostata: 1.649 nel 2016. Questa prova usa la composizione alla data.
* **Il file delle telefonate non ha tutte le società di allora** (83 su 509 senza telefonata sotto il simbolo del 2016, 18 su 504 nel 2024): in parte cambi di simbolo, in parte società sparite. Il campione pende verso chi è rimasto.
* La ricostruzione dell'indice dà 504-509 società invece di circa 505; cinque cambi di simbolo successivi (fra cui CDAY, FLT, RE, UA.C) lasciano nell'indice, per gli anni prima dell'entrata, il simbolo di oggi. Effetto piccolo, non corretto.
* Il fuso dell'ora delle telefonate non è documentato (si entra comunque la seduta dopo).

## Non verificato
Il testo delle telefonate e le etichette di ruolo e sezione del file (nessuna lettura a mano); i conti non sono stati rifatti da un secondo programma; la prestabilità dei titoli sul passato; il divieto di vendita dopo un calo del 10% è misurato sulle chiusure, non sul minimo della seduta.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-14 e tabella dei costi).

## Fatti per la scheda
* La tabella dei cambi dell'S&P 500 su Wikipedia non è più nella pagina dell'elenco: sta nella pagina «Historical components of the S&P 500» (418 cambi dal 1976, letta il 1° gennaio 2027).
* Il file pubblico di telefonate `zcyeee/sp500-earnings-call-turns` non ha sotto il simbolo di allora 83 delle 509 società dell'indice di metà 2016 e 18 delle 504 di metà 2024.
