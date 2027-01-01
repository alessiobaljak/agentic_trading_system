# Risultati della prova 345: ordine lontano sul pronti, coperto sul contratto

Calcolo del 1° gennaio 2027, solo 2021-2024. Conto fisso di 1.000 USDT.

## Riepilogo

**Nessuna delle tre versioni passa l'esame.** Tutte e tre hanno netto negativo e almeno due anni in perdita. La prova non va al revisore per il passaggio e il 2025-2026 resta chiuso. Il ritorno dello scarto esiste spesso (quasi tutte le uscite sono a limite, in pochi minuti), ma il guadagno lordo medio è più piccolo delle spese; dal 2023 il lordo è negativo in tutte e tre le versioni.

## La prova come è scritta
`research/programma7/TRECENTOQUARANTACINQUESIMA.md`, con la sezione «Chiuso prima del calcolo» (commit f44498cd).

## Implementazione
* `research/programma7/trecentoquarantacinquesima_scarico.py` (universo e scarico) e `trecentoquarantacinquesima.py` (prove su dati inventati, conteggio, calcolo). Non ancora in un commit al momento del calcolo: impronta del programma di calcolo `b5012399b5489855`.
* `risultati_trecentoquarantacinquesima/`: universo, casi, impronte dello scarico, operazioni e settimane per versione, `risultati.json`.
* Nessun numero casuale. Dati: 1.185 moneta-mese, 217 contratti, 3,66 GB scaricati.

## Versioni provate
Tre (A: 3%, B: 2%, C: 5%), ciascuna con i due conti severi: 9 righe in `research/trials/trecentoquarantacinquesima.csv`. Calcolo eseguito una volta sola.

Casi contati prima del calcolo (con il filtro del contratto fermo, uno ogni 2 ore per moneta): A 3.331, B 9.167, C 877. L'universo con le monete stabili aggiunte è identico a quello di prima (1.185 righe).

## Risultati per versione
| caso | netto USDT | l'anno | lordo | spese | funding | operazioni | discesa peggiore | Sharpe |
|---|---|---|---|---|---|---|---|---|
| A | -222,2 | -5,6% | 140,4 | 358,9 | -3,8 | 3564 | 45,4% | -0,76 |
| A severo 1 | -352,1 | -8,8% | -18,9 | 328,5 | -4,7 | 3264 | 51,7% | -1,17 |
| A severo 2 | -1587,1 | -39,7% | -1225,4 | 357,9 | -3,8 | 3564 | 160,3% | -3,11 |
| B | -737,2 | -18,4% | 293,6 | 1026,7 | -4,0 | 10205 | 84,6% | -2,38 |
| B severo 1 | -1104,6 | -27,6% | -195,5 | 906,0 | -3,0 | 9011 | 113,3% | -3,43 |
| B severo 2 | -3215,2 | -80,4% | -2186,2 | 1025,0 | -4,0 | 10205 | 321,5% | -5,09 |
| C | -129,5 | -3,2% | -35,0 | 93,9 | -0,7 | 929 | 25,7% | -0,58 |
| C severo 1 | -171,1 | -4,3% | -81,5 | 89,1 | -0,4 | 883 | 27,2% | -0,74 |
| C severo 2 | -754,4 | -18,9% | -660,3 | 93,4 | -0,7 | 929 | 76,6% | -1,94 |

Somma delle settimane (quella dell'esame), per anno:

| caso | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A | 20,6% | -1,8% | -18,4% | -22,7% |
| A severo 1 | 14,7% | -3,5% | -20,4% | -26,1% |
| A severo 2 | -30,0% | -21,7% | -50,2% | -56,8% |
| B | 1,8% | -14,8% | -29,3% | -31,4% |
| B severo 1 | -14,3% | -20,0% | -35,9% | -40,3% |
| B severo 2 | -101,9% | -59,0% | -79,7% | -80,9% |
| C | 9,0% | 0,4% | -8,6% | -13,7% |
| C severo 1 | 6,7% | -0,2% | -8,4% | -15,2% |
| C severo 2 | -10,3% | -6,4% | -23,9% | -34,9% |

Conto composto, per anno:

| caso | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A | 22,7% | -1,8% | -17,0% | -20,9% |
| A severo 1 | 15,7% | -3,5% | -18,6% | -23,6% |
| A severo 2 | -26,3% | -19,8% | -40,0% | -44,7% |
| B | 1,7% | -13,9% | -25,7% | -27,5% |
| B severo 1 | -13,4% | -18,2% | -30,5% | -33,8% |
| B severo 2 | -64,7% | -45,2% | -55,6% | -56,8% |
| C | 9,3% | 0,4% | -8,4% | -13,2% |
| C severo 1 | 6,9% | -0,2% | -8,2% | -14,5% |
| C severo 2 | -10,0% | -6,3% | -21,7% | -30,3% |

I conti severi sono sommati sul conto fisso: oltre il -100% vuol dire che il conto sarebbe finito.

## L'esame
| versione | netto positivo | ogni anno positivo | t robusto (serve 3) | probabilità (serve 0,80) | esito |
|---|---|---|---|---|---|
| A | no | no (2022, 2023, 2024 in perdita) | -1,24 | 0,065 | non promettente |
| B | no | no (2022, 2023, 2024 in perdita) | -4,28 | 0,000 | non promettente |
| C | no | no (2023, 2024 in perdita) | -1,06 | 0,089 | non promettente |

## Per anno, versione per versione

### Versione A
| anno | netto | lordo | spese | funding | entrate | durata (min) | quota vinte | vincita media | perdita media | a limite | a tempo | tre peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 206,1 | 369,4 | 162,2 | -1,18 | 1608 | 3,4 | 64,1% | 0,49 | -0,51 | 1584 | 24 | -5,3; -4,0; -3,7 |
| 2022 | -17,5 | 40,0 | 54,9 | -2,61 | 543 | 4,9 | 54,9% | 0,49 | -0,66 | 524 | 19 | -10,8; -4,1; -3,4 |
| 2023 | -183,7 | -119,3 | 64,4 | 0,00 | 638 | 2,7 | 38,1% | 0,58 | -0,82 | 633 | 5 | -4,0; -3,8; -3,8 |
| 2024 | -227,1 | -149,7 | 77,4 | 0,00 | 775 | 2,3 | 43,2% | 0,47 | -0,87 | 771 | 4 | -5,2; -4,9; -4,8 |

Le 10 giornate migliori valgono +92,1 USDT contro un netto di -222,2 (la quota sul netto non ha senso con netto negativo; senza di loro il netto è -314,3): 2023-08-17 17,9, 2021-05-19 10,9, 2021-02-23 10,5, 2021-04-23 9,4, 2021-05-21 9,2, 2024-05-23 7,3, 2022-05-11 7,2, 2021-05-12 7,0, 2021-09-07 6,8, 2023-06-10 6,0.
Posizioni aperte insieme: al massimo 25. Operazioni saltate sotto il minimo: 13. Minuti in cui l'ordine si sarebbe riempito ma il contratto era fermo: 261.

### Versione B
| anno | netto | lordo | spese | funding | entrate | durata (min) | quota vinte | vincita media | perdita media | a limite | a tempo | tre peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 18,0 | 534,6 | 515,6 | -1,05 | 5129 | 2,4 | 54,7% | 0,28 | -0,34 | 5113 | 16 | -6,1; -5,6; -4,6 |
| 2022 | -147,7 | 35,1 | 180,4 | -2,39 | 1788 | 3,4 | 46,0% | 0,29 | -0,40 | 1763 | 25 | -6,4; -4,4; -2,6 |
| 2023 | -293,2 | -136,2 | 156,4 | -0,59 | 1548 | 2,5 | 40,0% | 0,36 | -0,56 | 1540 | 8 | -4,3; -4,1; -4,1 |
| 2024 | -314,3 | -140,0 | 174,3 | 0,01 | 1740 | 2,2 | 43,2% | 0,30 | -0,54 | 1737 | 3 | -5,5; -5,3; -5,1 |

Le 10 giornate migliori valgono +96,0 USDT contro un netto di -737,2 (la quota sul netto non ha senso con netto negativo; senza di loro il netto è -833,2): 2022-05-11 17,7, 2023-08-17 12,9, 2023-08-15 11,6, 2021-05-21 9,7, 2021-10-27 8,2, 2021-05-23 7,8, 2021-05-12 7,7, 2022-06-15 7,5, 2024-07-05 6,5, 2021-04-23 6,3.
Posizioni aperte insieme: al massimo 25. Operazioni saltate sotto il minimo: 51. Minuti in cui l'ordine si sarebbe riempito ma il contratto era fermo: 555.

### Versione C
| anno | netto | lordo | spese | funding | entrate | durata (min) | quota vinte | vincita media | perdita media | a limite | a tempo | tre peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 89,7 | 124,7 | 34,4 | -0,69 | 338 | 5,3 | 66,3% | 0,90 | -0,98 | 322 | 16 | -10,9; -4,4; -4,4 |
| 2022 | 4,1 | 16,8 | 12,8 | 0,01 | 126 | 7,0 | 60,3% | 0,84 | -1,20 | 118 | 8 | -10,3; -5,1; -4,0 |
| 2023 | -86,0 | -67,9 | 18,1 | 0,00 | 179 | 4,3 | 34,1% | 0,89 | -1,19 | 173 | 6 | -3,5; -3,3; -3,3 |
| 2024 | -137,3 | -108,6 | 28,6 | 0,00 | 286 | 2,2 | 41,6% | 0,95 | -1,50 | 285 | 1 | -4,8; -4,7; -4,7 |

Le 10 giornate migliori valgono +68,5 USDT contro un netto di -129,5 (la quota sul netto non ha senso con netto negativo; senza di loro il netto è -198,0): 2024-12-09 21,4, 2023-08-17 10,7, 2021-01-29 7,3, 2021-05-19 6,6, 2021-02-04 4,8, 2023-06-10 4,3, 2021-02-22 3,6, 2021-03-12 3,4, 2021-05-12 3,3, 2022-05-12 3,2.
Posizioni aperte insieme: al massimo 24. Operazioni saltate sotto il minimo: 2. Minuti in cui l'ordine si sarebbe riempito ma il contratto era fermo: 96.

## Sensibilità alle versioni vicine
Le tre distanze (2%, 3%, 5%) danno tutte netto negativo: il risultato non dipende dalla distanza scelta. Conto severo 1 (il prezzo deve passare di un altro 0,10%): tutte peggiorano. Conto severo 2 (copertura al minimo del minuto dopo): le perdite si moltiplicano, quindi il risultato dipende molto da quanto presto e bene si vende il contratto. La versione principale è già negativa senza i conti severi.

## Anomalie e possibili errori
* Le uscite a tempo sono poche (meno del 4%) ma perdono molto di più per operazione.
* Le perdite peggiori sono in parte in giorni con scarto normale fra pronti e contratto molto grande (ANC maggio 2022, BEL maggio 2021: scarto di circa 0,3), dove la mediana dei 60 minuti insegue un mercato in crollo.
* La regola d'uscita letterale vende al livello anche quando l'apertura del pronti è già più alta: è prudente; di quanto non è misurato.
* Il funding quasi nullo nel 2023-2024 viene da posizioni di pochi minuti, che raramente passano un pagamento; non è stato controllato a mano.
* Il conto fisso non riduce l'ordine quando il conto scende e non simula la liquidazione sui contratti.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna sulle regole.

## Che cosa non è verificato
* Nessuna revisione indipendente del programma o dei risultati; nessuna operazione ricontrollata a mano sulle candele.
* Con candele a un minuto non si sa l'ordine dei prezzi dentro il minuto, né se l'ordine sarebbe stato davvero riempito (coda).
* Passo e minimo di Binance sono quelli del 2026, non quelli di allora.
* Il 2025-2026 non è stato aperto né scaricato.

## Letture delle regole
Tutte chiuse per iscritto prima del calcolo (punti 1-9 in fondo al file di regole). In più, nel programma: il contratto è «fermo» se nei 60 minuti fino a m−1 (delle candele presenti) il massimo più alto è uguale al minimo più basso; se il contratto è sparito dal listino di oggi non si arrotonda la quantità; gli anni della tabella «per anno» sono quelli del giorno di chiusura, quelli dell'esame quelli del lunedì della settimana.
