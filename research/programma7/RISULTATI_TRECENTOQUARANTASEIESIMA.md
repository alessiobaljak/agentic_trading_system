# Prova 346: ordine lontano sulle coppie a pronti in Bitcoin o Ether, risultati (2021-2024)

## Riepilogo

Nessuna delle tre versioni passa l'esame: netto negativo, tutti e quattro gli anni in perdita, t robusto negativo. Il periodo chiuso non si apre. Percentuali sul conto di 1.000 USDT, somma senza composto (salvo dove scritto).

|  | A (2%, uscita subito) | B (1%, subito) | C (2%, in attesa) |
|---|---|---|---|
| netto 2021-2024 | -23,01 | -207,00 | -34,61 |
| netto l'anno | -5,75 | -51,75 | -8,65 |
| conto composto | -20,72 | -87,46 | -29,52 |
| netto 2021 | -2,76 | -88,94 | -6,23 |
| netto 2022 | -1,38 | -51,42 | -0,20 |
| netto 2023 | -11,15 | -33,94 | -13,94 |
| netto 2024 | -7,73 | -32,70 | -14,24 |
| discesa peggiore | -25,40 | -207,19 | -35,23 |
| Sharpe su 365 giorni | -1,82 | -10,55 | -2,02 |
| t robusto | -3,98 | -7,97 | -3,96 |
| probabilità che non sia fortuna | 0,00000 | 0,00000 | 0,00000 |
| operazioni | 6261 | 37497 | 6261 |
| esito | NON PROMETTENTE | NON PROMETTENTE | NON PROMETTENTE |

Condizioni dell'esame, per tutte e tre: netto positivo NO; ogni anno positivo NO (2021, 2022, 2023, 2024); t robusto da 3 NO; probabilità da 0,80 NO. Settimane intere dal 4 gennaio 2021 al 29 dicembre 2024.

## La prova come è scritta

`research/programma7/TRECENTOQUARANTASEIESIMA.md`, con i 13 punti chiusi prima del calcolo in fondo al file (commit 7f048a22).

## Implementazione

`research/programma7/trecentoquarantaseiesima.py` (non ancora in un commit: il commit scritto nel registro è quello delle regole chiuse). Passi: `classifica`, `scarico`, `conta`, `contratti`, `inventati`, `calcola`. Dati di data.binance.vision in `research/data/p346` (2,0 GB); impronte, universo e conteggi in `research/programma7/risultati_trecentoquarantaseiesima/`. Nessun numero casuale (seme 0).

## Versioni provate

Tre (A, B, C), ciascuna con i due conti severi, eseguite una volta sola. Registro: `research/trials/trecentoquarantaseiesima.csv`.

## Dove va il risultato

| voce, % del conto | A | B | C |
|---|---|---|---|
| lordo degli ordini | 31,56 | 105,38 | 17,97 |
| spese degli ordini | 51,67 | 309,47 | 49,67 |
| netto degli ordini (con funding delle coperture) | -20,11 | -204,10 | -31,71 |
| spese della scorta | 0,52 | 0,52 | 0,52 |
| funding pagato (scorta e coperture) | 2,38 | 2,38 | 2,42 |
| scorta, netto (spese più funding pagato) | -2,90 | -2,90 | -2,90 |
| funding incassato dalla scorta (NON contato) | 75,35 | 75,35 | 75,35 |
| funding incassato dalle coperture C (contato) | 0,00 | 0,00 | 0,02 |

L'apertura della scorta del 1° gennaio 2021 cade fuori dalle settimane dell'esame (punto 10).

## Per versione e per anno

### Versione A

| anno | netto | lordo | spese ordini | scorta | funding pagato | funding incassato (non contato) | operazioni | vinte % | vincita media USDT | perdita media USDT | netto ordini Ether |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -2,76 | 22,55 | 24,14 | -1,17 | 1,04 | 46,96 | 2921 | 48,9 | 0,197 | -0,199 | 0,08 |
| 2022 | -1,38 | 11,50 | 11,94 | -0,93 | 0,80 | 2,70 | 1445 | 44,7 | 0,252 | -0,209 | 0,25 |
| 2023 | -11,15 | -2,82 | 7,94 | -0,39 | 0,31 | 11,12 | 965 | 37,4 | 0,187 | -0,290 | -0,65 |
| 2024 | -7,73 | 0,33 | 7,64 | -0,42 | 0,24 | 14,58 | 930 | 43,7 | 0,182 | -0,280 | -0,32 |

Durata media 1,0 minuti; costo medio 0,083 USDT per operazione; uscite {'subito': 6261}.
Peggiori perdite (USDT, su 25): -5,60, -3,55, -2,91, -2,87, -2,46.
Dieci giorni migliori: somma 5,39% del conto; senza di loro il netto è -28,40% (la quota sul netto non ha senso con il netto negativo). 2022-11-13 1,89, 2022-05-12 0,73, 2021-01-29 0,52, 2021-02-08 0,45, 2022-08-21 0,38, 2022-06-13 0,32, 2021-05-13 0,31, 2024-05-23 0,29, 2021-01-04 0,25, 2021-02-13 0,24.

### Versione B

| anno | netto | lordo | spese ordini | scorta | funding pagato | funding incassato (non contato) | operazioni | vinte % | vincita media USDT | perdita media USDT | netto ordini Ether |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -88,94 | 65,62 | 153,39 | -1,17 | 1,04 | 46,96 | 18579 | 31,6 | 0,086 | -0,109 | -6,69 |
| 2022 | -51,42 | 21,73 | 72,22 | -0,93 | 0,80 | 2,70 | 8748 | 30,9 | 0,096 | -0,126 | -1,27 |
| 2023 | -33,94 | 10,30 | 43,85 | -0,39 | 0,31 | 11,12 | 5316 | 34,9 | 0,084 | -0,142 | -4,99 |
| 2024 | -32,70 | 7,73 | 40,01 | -0,42 | 0,24 | 14,58 | 4854 | 28,9 | 0,095 | -0,132 | -2,80 |

Durata media 1,0 minuti; costo medio 0,083 USDT per operazione; uscite {'subito': 37497}.
Peggiori perdite (USDT, su 25): -3,76, -2,31, -2,28, -2,24, -1,91.
Dieci giorni migliori: somma 2,89% del conto; senza di loro il netto è -209,89% (la quota sul netto non ha senso con il netto negativo). 2022-11-13 1,63, 2021-07-19 0,17, 2023-12-05 0,16, 2024-12-12 0,15, 2023-11-15 0,15, 2022-12-03 0,15, 2023-12-14 0,13, 2023-12-06 0,13, 2023-12-21 0,12, 2023-10-27 0,11.

### Versione C

| anno | netto | lordo | spese ordini | scorta | funding pagato | funding incassato (non contato) | operazioni | vinte % | vincita media USDT | perdita media USDT | netto ordini Ether |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -6,23 | 18,24 | 23,30 | -1,17 | 1,06 | 46,96 | 2921 | 50,8 | 0,283 | -0,327 | -2,16 |
| 2022 | -0,20 | 10,81 | 10,08 | -0,93 | 0,80 | 2,70 | 1445 | 51,3 | 0,309 | -0,315 | -0,58 |
| 2023 | -13,94 | -5,43 | 8,12 | -0,39 | 0,31 | 11,12 | 965 | 39,7 | 0,290 | -0,424 | -1,61 |
| 2024 | -14,24 | -5,64 | 8,17 | -0,42 | 0,25 | 14,58 | 930 | 41,2 | 0,282 | -0,450 | -1,50 |

Durata media 4,8 minuti; costo medio 0,079 USDT per operazione; uscite {'limite': 6217, 'mercato dopo 60': 44}.
Peggiori perdite (USDT, su 25): -6,23, -4,06, -3,80, -3,29, -2,90.
Dieci giorni migliori: somma 7,48% del conto; senza di loro il netto è -42,09% (la quota sul netto non ha senso con il netto negativo). 2022-11-13 2,78, 2023-08-17 1,01, 2021-05-19 0,67, 2022-06-13 0,59, 2022-05-12 0,56, 2023-10-16 0,47, 2021-01-04 0,40, 2022-08-21 0,36, 2022-10-15 0,33, 2021-01-19 0,32.

Coperture della moneta mancanti (senza contratto o sotto il minimo): 1431; Bitcoin o Ether non ridotti: 5570.

## Conti severi (non ufficiali)

| versione | conto | operazioni | netto | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| A | 1: minimo oltre il limite di un altro 0,10% | 5524 | -33,21 | -8,16 | -3,29 | -12,43 | -9,34 |
| A | 2: uscite a mercato ai prezzi peggiori del minuto | 6261 | -193,62 | -81,38 | -33,17 | -38,83 | -40,24 |
| B | 1: minimo oltre il limite di un altro 0,10% | 29699 | -228,01 | -99,35 | -55,14 | -38,43 | -35,09 |
| B | 2: uscite a mercato ai prezzi peggiori del minuto | 37497 | -751,95 | -358,89 | -171,72 | -113,94 | -107,40 |
| C | 1: minimo oltre il limite di un altro 0,10% | 5524 | -43,55 | -10,25 | -2,24 | -15,54 | -15,53 |
| C | 2: uscite a mercato ai prezzi peggiori del minuto | 6261 | -34,73 | -6,23 | -0,27 | -13,96 | -14,27 |

## Rialzo massimo dell'anno (garanzia della copertura)

La chiusura forzata non è simulata (punto 9). Con 250 USDT di garanzia contro 750 venduti basta circa il 33%.

| contratto e anno | rialzo massimo % | primo giorno oltre il 33% |
|---|---|---|
| BTC 2021 | 139 | 2021-01-07 |
| BTC 2022 | 4 | mai |
| BTC 2023 | 170 | 2023-01-20 |
| BTC 2024 | 156 | 2024-02-27 |
| ETH 2021 | 561 | 2021-01-03 |
| ETH 2022 | 6 | mai |
| ETH 2023 | 104 | 2023-01-14 |
| ETH 2024 | 80 | 2024-02-25 |

## Sensibilità alle versioni vicine

Con la distanza dell'1% (B) i riempimenti sono sei volte di più e la perdita molto più grande che al 2% (A). L'uscita in attesa (C) perde più dell'uscita subito (A). Non ci sono altre versioni.

## Lettura dei numeri

Nella versione A il lordo medio è circa lo 0,20% dell'ordine (31,6% del conto su 6.261 operazioni da 25 USDT), contro circa lo 0,33% di spese.

## Anomalie e possibili errori

- La versione C vende al prezzo giusto in 6.217 casi su 6.261 (99%). Il livello segue ogni minuto il prezzo in USDT, quindi si chiude in fretta anche in perdita (vinte 48%). Non controllato sulle operazioni singole dell'archivio.
- Il conto severo 2 pesa molto: su un minuto di movimento forte il minimo e il massimo sono lontani dall'apertura. È un limite inferiore, non una stima.
- Il funding di Bitcoin ed Ether del caricatore dei 5 minuti (`motore5`) copre solo dal 2025: usato l'archivio pubblico, come scritto nel punto 8. Nessun errore trovato nei motori comuni.
- Mancano 46 mesi-coppia a pronti (GXS, RNDR, XMR): lì niente ordini.

## Versioni non previste che proporrei

Nessuna.

## Domande aperte

Nessuna.

## Cosa non è verificato

- Riempimenti sulle operazioni singole (`aggTrades`): non fatto (le regole lo chiedono al revisore solo se la prova passa).
- Il programma non è stato riletto da un'altra persona né eseguito una seconda volta.
- Chiusure forzate e spostamenti di garanzia non simulati; minimi di Binance di novembre 2026 applicati al 2021-2024.
- I file del funding scaricati non hanno il controllo dell'impronta (le candele sì, dove l'archivio la pubblica).

## Letture delle regole scelte

Sono i 13 punti «Chiuso prima del calcolo» nel file delle regole. In più, senza effetto sui numeri della serie: il file delle operazioni ha il giorno d'uscita nella prima colonna; il conto delle spese della scorta cade il 1° gennaio di ogni anno.
