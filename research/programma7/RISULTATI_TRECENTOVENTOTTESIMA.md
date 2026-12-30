# Risultati della prova 328: acquisti a scatto sulle monete che F5 vende

Calcolata il 30 dicembre 2026, solo sul periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024). Il periodo chiuso non è stato letto.

## Riepilogo
**No.** Tutte e tre le versioni perdono in tutti e quattro gli anni. Nessuna passa l'esame da sola, nessuna passa come compagna con nessuna delle tre basi.
Nelle 21 settimane in cui F5 perde più del 5% nessuna delle tre guadagna in media: per le regole è un no anche da sola.
Il controllo sulle monete comprate perde meno della A (-400,7 contro -711,8 USDT): come scritto al punto 10, **il motivo non regge** e la prova non va avanti verso il periodo chiuso senza chiedere al proprietario.
Cancello sui conteggi veri: passato (tutti i sedici numeri uguali).

| Versione | Netto in USDT su 1.000 (2021, 2022, 2023, 2024) | Netto totale | Sharpe | t robusto | Probabilità che non sia fortuna | Media a settimana con F5 sotto -5% | Criteri di compagna passati (F5 / F5 con la tendenza / G1) |
|---|---|---|---|---|---|---|---|
| A | -195,1 / -199,4 / -114,4 / -202,9 | -711,8 | -1,77 | -3,65 | 0,001 | -0,25% | 2 / 2 / 2 su 5 |
| B | -337,8 / -551,5 / -229,8 / -142,8 | -1.261,9 | -1,93 | -3,61 | 0,002 | -0,19% | 3 / 2 / 2 su 5 |
| C | -622,2 / -263,9 / -248,2 / -582,8 | -1.717,2 | -2,74 | -5,25 | 0,000 | -0,40% | 2 / 2 / 2 su 5 |

Il capitale è fisso a 1.000 e la taglia a 50: B e C perdono più di 1.000 USDT, cioè un conto vero si sarebbe azzerato prima della fine (la discesa è quindi in percentuale dei 1.000 iniziali e può superare il 100%).

## La prova come è scritta, e scala di tempo
Regole: `research/programma7/TRECENTOVENTOTTESIMA.md` (b93dc98, punti chiusi in e383ed0). Citazione: «**Acquisto a scatto** su ogni moneta della lista venduta: livello `P × (1 + m × k)`, valido dal lunedì 01:00 [...] **Stop**: `livello × (1 − k)` [...] **Uscita a tempo**: apertura delle 00:00 del lunedì dopo.»
A: m=3 sulle vendute. B: m=2 sulle vendute. C: A più vendite a scatto sulle comprate (`P × (1 − 3k)`, stop `livello × (1 + k)`). Scala: candele di un'ora, conto a settimane.

## Implementazione
`research/programma7/trecentoventottesima.py` (non committato; commit di partenza 375ec9f). Comando: `python3 -W ignore -m research.programma7.trecentoventottesima`, circa 5 minuti, nessuna estrazione a caso propria (quelle della compagna hanno il seme del modulo della prova 305).
Uscite in `research/programma7/risultati_trecentoventottesima/`: `misure.json`, `settimane_<versione>.csv.gz` (208 righe) e `operazioni_<versione>.csv.gz` per A, B, C, riferimento e ritardo.
Controllo a parte: le operazioni salvate sono state ricontrollate sulle candele con un secondo programma (prezzo di entrata raggiunto, nessuno stop saltato, uscite, conto di ogni riga): 0 errori su 4.595 operazioni. `tests/test_vault.py`: 4 passati.

## Varianti provate
Tre (A, B, C), più i controlli scritti (riferimento e ritardo), che non sono versioni. Registro: `research/trials/trecentoventottesima.csv`, tre righe.

## Risultati
Importi in USDT sul conto da 1.000. Funding: positivo = incassato. Discesa: dal massimo precedente, divisa per i 1.000 iniziali; ora per ora, minimo per le comprate e massimo per le vendite, tutte insieme.

| Versione | Anno | Entrate | Netto | Lordo | Spese | Funding | Durata (ore) | Vinte | Vincita media | Perdita media | Uscite lunedì / stop / altre | Discesa ai prezzi peggiori | Sharpe | Saltate minimo / tetto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | 138 | -195,1 | -158,9 | 9,2 | -26,9 | 38,2 | 29,7% | 6,24 | -4,65 | 64 / 74 / 0 | -35,9% | -1,71 | 2 / 0 |
| A | 2022 | 119 | -199,4 | -194,7 | 8,1 | 3,5 | 21,9 | 21,0% | 5,25 | -3,52 | 37 / 82 / 0 | -21,4% | -2,97 | 2 / 0 |
| A | 2023 | 225 | -114,4 | -93,9 | 15,5 | -5,0 | 28,6 | 29,8% | 4,48 | -2,63 | 99 / 126 / 0 | -28,3% | -0,96 | 0 / 6 |
| A | 2024 | 183 | -202,9 | -180,9 | 12,5 | -9,5 | 39,4 | 30,1% | 4,59 | -3,56 | 83 / 100 / 0 | -23,5% | -2,13 | 2 / 2 |
| A | tutto | 665 | -711,8 | -628,4 | 45,4 | -38,0 | 32,3 | 28,3% | 5,00 | -3,46 | 283 / 382 / 0 | -87,2% | -1,77 | 6 / 8 |
| B | 2021 | 296 | -337,8 | -260,8 | 19,9 | -57,1 | 47,4 | 30,4% | 6,04 | -4,28 | 152 / 144 / 0 | -55,4% | -2,11 | 7 / 0 |
| B | 2022 | 308 | -551,5 | -529,3 | 20,9 | -1,3 | 38,7 | 21,8% | 3,74 | -3,33 | 135 / 171 / 2 | -56,6% | -3,77 | 5 / 0 |
| B | 2023 | 392 | -229,8 | -202,0 | 27,1 | -0,8 | 38,9 | 32,7% | 3,84 | -2,73 | 185 / 207 / 0 | -35,5% | -1,57 | 0 / 10 |
| B | 2024 | 349 | -142,8 | -97,6 | 24,1 | -21,2 | 48,3 | 31,5% | 6,11 | -3,41 | 175 / 174 / 0 | -28,2% | -0,73 | 2 / 5 |
| B | tutto | 1345 | -1261,9 | -1089,6 | 92,0 | -80,4 | 43,2 | 29,4% | 4,96 | -3,39 | 647 / 696 / 2 | -156,2% | -1,93 | 14 / 15 |
| C | 2021 | 236 | -622,2 | -578,4 | 16,1 | -27,7 | 24,4 | 18,2% | 6,17 | -4,60 | 68 / 168 / 0 | -77,7% | -3,05 | 8 / 0 |
| C | 2022 | 271 | -263,9 | -238,3 | 18,5 | -7,1 | 26,1 | 27,7% | 4,99 | -3,26 | 108 / 162 / 1 | -41,9% | -2,27 | 6 / 6 |
| C | 2023 | 331 | -248,2 | -218,1 | 23,0 | -7,2 | 26,7 | 26,0% | 4,11 | -2,46 | 130 / 201 / 0 | -41,4% | -1,99 | 1 / 6 |
| C | 2024 | 349 | -582,8 | -546,9 | 24,2 | -11,8 | 29,0 | 24,9% | 3,72 | -3,46 | 124 / 225 / 0 | -58,4% | -3,57 | 2 / 2 |
| C | tutto | 1187 | -1717,2 | -1581,6 | 81,8 | -53,8 | 26,8 | 24,5% | 4,52 | -3,39 | 430 / 756 / 1 | -184,1% | -2,74 | 17 / 14 |
| riferimento | 2021 | 169 | -102,6 | -71,9 | 11,5 | -19,2 | 46,7 | 30,8% | 7,87 | -4,38 | 83 / 86 / 0 | -22,2% | -0,97 | 7 / 0 |
| riferimento | 2022 | 139 | -321,7 | -325,5 | 9,2 | 13,1 | 28,9 | 19,4% | 3,06 | -3,61 | 49 / 89 / 1 | -32,5% | -4,83 | 2 / 0 |
| riferimento | 2023 | 241 | -6,1 | -27,8 | 16,6 | 38,3 | 30,8 | 33,6% | 5,22 | -2,68 | 106 / 135 / 0 | -15,5% | -0,07 | 2 / 0 |
| riferimento | 2024 | 191 | 29,6 | 45,5 | 13,0 | -3,0 | 41,4 | 35,6% | 5,50 | -2,80 | 93 / 98 / 0 | -10,3% | 0,24 | 5 / 0 |
| riferimento | tutto | 740 | -400,7 | -379,6 | 50,3 | 29,2 | 36,8 | 30,8% | 5,65 | -3,30 | 331 / 408 / 1 | -62,8% | -1,01 | 16 / 0 |
| ritardo | 2021 | 137 | -95,8 | -59,8 | 9,2 | -26,8 | 39,9 | 31,4% | 6,71 | -4,09 | 67 / 70 / 0 | -25,9% | -0,82 | 2 / 0 |
| ritardo | 2022 | 117 | -105,7 | -101,4 | 8,0 | 3,7 | 25,9 | 26,5% | 5,01 | -3,03 | 44 / 73 / 0 | -12,7% | -2,18 | 2 / 0 |
| ritardo | 2023 | 222 | -36,5 | -22,8 | 15,4 | 1,7 | 32,6 | 34,7% | 4,14 | -2,45 | 108 / 114 / 0 | -22,3% | -0,28 | 0 / 8 |
| ritardo | 2024 | 182 | 36,3 | 60,1 | 12,6 | -11,1 | 42,9 | 31,9% | 7,09 | -3,02 | 89 / 93 / 0 | -9,6% | 0,24 | 2 / 3 |
| ritardo | tutto | 658 | -201,6 | -123,9 | 45,3 | -32,5 | 35,8 | 31,8% | 5,62 | -3,06 | 308 / 350 / 0 | -44,4% | -0,43 | 6 / 11 |

Per versione, su tutto il periodo: composto delle settimane A -52,0%, B -73,3%, C -83,0%; discesa ai prezzi peggiori (in percentuale dei 1.000 USDT) A -87,2%, B -156,2%, C -184,1%; settimana peggiore e migliore A -8,4% / +6,7%, B -8,7% / +13,0%, C -10,8% / +7,6%; posizioni insieme al massimo 20; entrate su monete senza filtri di Binance di oggi: A 167, B 359, C 269.

### Compagna (80% base, 20% strategia)
| Versione | Base | Sharpe base | Sharpe 80/20 | Guadagno | 95 su 100 del caso | Discesa base / 80/20 | Sharpe base + Bitcoin | Correlazione | a | b | c | d | e |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | 2,04 | 1,95 | -0,093 | -0,085 | -40,5% / -34,9% | 2,20 | -0,04 | no | sì | sì | no | no |
| A | F5 con la tendenza | 2,19 | 2,12 | -0,068 | -0,066 | -33,7% / -28,2% | 2,32 | -0,09 | no | sì | sì | no | no |
| A | G1 | 1,79 | 1,69 | -0,104 | -0,090 | -43,8% / -38,4% | 1,93 | 0,03 | no | sì | sì | no | no |
| B | F5 | 2,04 | 1,89 | -0,153 | -0,158 | -40,5% / -35,3% | 2,20 | -0,13 | no | sì | sì | no | sì |
| B | F5 con la tendenza | 2,19 | 2,06 | -0,129 | -0,121 | -33,7% / -28,1% | 2,32 | -0,05 | no | sì | sì | no | no |
| B | G1 | 1,79 | 1,62 | -0,178 | -0,163 | -43,8% / -38,9% | 1,93 | -0,02 | no | sì | sì | no | no |
| C | F5 | 2,04 | 1,82 | -0,219 | -0,217 | -40,5% / -36,0% | 2,20 | -0,10 | no | sì | sì | no | no |
| C | F5 con la tendenza | 2,19 | 2,02 | -0,169 | -0,169 | -33,7% / -28,2% | 2,32 | -0,11 | no | sì | sì | no | no |
| C | G1 | 1,79 | 1,55 | -0,244 | -0,225 | -43,8% / -39,6% | 1,93 | 0,01 | no | sì | sì | no | no |

a: Sharpe della miscela almeno 0,10 sopra la base. b: discesa non peggiore. c: non più anni negativi. d: meglio di base + 20% Bitcoin. e: meglio del caso.
Il criterio «e» passato dalla B con F5 non dice niente di buono: il guadagno è negativo (-0,153) ed è solo meno negativo del limite del caso (-0,158). I criteri b e c passano perché la base pesa l'80% invece del 100%.

### I tre gruppi di settimane di F5 (media settimanale sul conto da 1.000, settimane senza entrate comprese)
| Versione | F5 sotto -5% (21 settimane) | F5 da -5% a 0 (57) | F5 da 0 in su (130) |
|---|---|---|---|
| A | -0,246% (20 con entrate) | -0,360% (46 con entrate) | -0,350% (82 con entrate) |
| B | -0,185% (20 con entrate) | -0,712% (52 con entrate) | -0,629% (107 con entrate) |
| C | -0,398% (20 con entrate) | -0,889% (51 con entrate) | -0,867% (111 con entrate) |
| riferimento | -0,216% (16 con entrate) | -0,331% (45 con entrate) | -0,128% (104 con entrate) |
| ritardo | 0,837% (20 con entrate) | -0,177% (46 con entrate) | -0,213% (82 con entrate) |

### Controlli scritti
- **Riferimento** (ordini della A sulle comprate): netto -400,7 contro -711,8 della A. Pari o sopra: **il motivo non regge**.
- **Ritardo** (A con entrata all'apertura dell'ora dopo, 4 sfondamenti senza entrata): netto -201,6, Sharpe -0,43; perde in tre anni su quattro (-95,8, -105,7, -36,5, +36,3). Nel primo gruppo di settimane segna +0,84% a settimana, ma è concentrato: somma +175,8 USDT, di cui +121,3 da una sola operazione (1000PEPE, febbraio 2024); senza le tre migliori -36,6. È un controllo, non una versione.

### Da dove viene la perdita (scomposizione degli stessi calcoli)
| Versione | Uscite del lunedì (numero, netto) | Uscite allo stop (numero, netto) | di cui stop nell'ora di entrata (numero, netto) |
|---|---|---|---|
| A | 283, +780,7 | 382, -1.492,5 | 125, -447,1 |
| B | 647, +1.528,1 | 696, -2.788,8 | 139, -517,2 |
| C | 430, +1.057,2 | 756, -2.824,0 | 372, -1.310,7 |

(B ha anche 2 uscite per ore mancanti, C una per fine dei dati.)
Lo stop nell'ora di entrata è preso per regola nel caso peggiore (con candele di un'ora non si sa se il minimo è venuto prima o dopo l'entrata). Anche togliendo del tutto quelle perdite le tre versioni resterebbero negative (A -264,7, B -744,8, C -406,5).

### Perdite e vincite più grandi
- A: peggiori DOGEUSDT 2021-05-04 14 -10,48; SXPUSDT 2021-02-19 07 -9,97; BZRXUSDT 2021-05-26 12 -9,74; FTMUSDT 2021-09-09 04 -9,00; KSMUSDT 2021-06-02 18 -8,19. Migliori BAKEUSDT 2023-12-20 17 63,98; DOGEUSDT 2022-10-26 10 35,91; XLMUSDT 2021-01-05 15 27,15; REEFUSDT 2024-09-02 12 25,38; IOTAUSDT 2021-02-09 06 22,81.
- B: peggiori SXPUSDT 2021-03-11 13 -11,48; UNFIUSDT 2022-06-13 20 -10,43; SXPUSDT 2021-02-18 20 -10,11; BZRXUSDT 2021-05-26 02 -9,76; SXPUSDT 2021-05-26 02 -9,73. Migliori 1000PEPEUSDT 2024-02-26 15 132,10; DOGEUSDT 2022-10-26 03 39,36; 1000BONKUSDT 2024-11-12 06 35,79; XLMUSDT 2021-01-04 22 33,89; REEFUSDT 2024-09-02 10 31,72.
- C: peggiori FTMUSDT 2021-05-23 16 -11,55; DOGEUSDT 2021-05-04 14 -10,48; SXPUSDT 2021-02-19 07 -9,97; BZRXUSDT 2021-05-26 12 -9,74; FTMUSDT 2021-09-09 04 -9,00. Migliori BAKEUSDT 2023-12-20 17 63,98; LUNAUSDT 2022-05-09 18 49,57; DOGEUSDT 2022-10-26 10 35,91; XLMUSDT 2021-01-05 15 27,15; REEFUSDT 2024-09-02 12 25,38.
- riferimento: peggiori RSRUSDT 2022-06-07 20 -10,31; ETCUSDT 2021-05-25 00 -10,05; BELUSDT 2022-06-07 20 -9,91; RLCUSDT 2021-05-10 17 -9,73; FLMUSDT 2021-05-26 06 -9,05. Migliori BCHUSDT 2023-06-21 05 34,56; TRXUSDT 2021-03-31 13 30,75; SANDUSDT 2021-10-29 01 28,94; LRCUSDT 2021-11-08 19 28,65; UNFIUSDT 2023-08-29 14 27,92.
- ritardo: peggiori GTCUSDT 2023-09-04 03 -12,44; UNFIUSDT 2022-07-29 11 -12,01; ZECUSDT 2021-05-29 01 -10,22; FTMUSDT 2021-09-09 05 -10,03; BZRXUSDT 2021-05-26 13 -9,89. Migliori 1000PEPEUSDT 2024-02-26 20 121,34; BAKEUSDT 2023-12-20 18 55,16; DOGEUSDT 2022-10-26 11 35,82; DOGEUSDT 2024-11-06 01 25,20; XLMUSDT 2021-01-05 16 23,69.

## Variante migliore e sensibilità alle vicine
La A è la meno negativa, ma è negativa in ogni anno. Le vicine non la salvano: con soglia più bassa (B) si entra il doppio delle volte e si perde di più; aggiungendo le vendite (C) si perde ancora di più.

## Anomalie e possibili errori di motore o dati
- Nessun errore di motore o caricatore trovato.
- I filtri di Binance sono quelli di oggi; 64 monete su 254 non ci sono (5 USDT di minimo, senza arrotondamento, come al punto 6).
- Buco del 2022 (backlog P72): pannello com'è. Nessuna versione passa né manca un solo criterio, quindi il rifacimento con i giorni pieni non è dovuto.
- Durante la verifica una mia ricerca di testo partita da `research/` ha attraversato `research/data` per circa due minuti; fermata, nessuna riga di quei dati nell'uscita.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole scelte
Oltre ai tredici punti chiusi prima del calcolo:
1. L'ordine di una moneta vale una volta nella settimana: se lo sfondamento è saltato per il minimo o per il tetto, non si rientra.
2. Il minimo di Binance si controlla prima del tetto (chi è sotto il minimo non occupa posto).
3. Lo stop è preso se il prezzo tocca il livello (uguale compreso); lo scatto richiede di superarlo.
4. Un posto si libera nella stessa ora per le uscite all'apertura (lunedì, ore mancanti) e dall'ora dopo per stop e fine dei dati.
5. L'operazione conta nella settimana di entrata anche se esce dopo per ore mancanti.
6. Sharpe: media diviso deviazione delle settimane per la radice di 52, settimane ferme comprese. Durata: ore fra l'ora di entrata e quella di uscita.
7. I controlli non hanno una riga propria nel registro: i loro netti sono scritti nelle tre righe delle versioni.
8. La discesa nelle tre righe del registro è divisa per il massimo precedente (formula del primo calcolo, sbagliata dove il conto va sotto zero: B e C); quella giusta è qui e in `misure.json`. Le righe non si riscrivono. Nessun criterio dipende da quel numero.
9. La funzione dell'esame carica da sé le serie di altre prove per i numeri non ufficiali: ho letto e salvato solo «in_vigore» delle tre versioni.
