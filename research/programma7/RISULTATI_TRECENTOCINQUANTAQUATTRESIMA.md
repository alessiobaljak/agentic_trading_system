# Prova 354: la falsa rottura del minimo e del massimo di 20 giorni (solo 2021-2024)

## Riepilogo
**Nessuna delle tre versioni passa l'esame.** Il periodo chiuso (2025-2026) non è stato letto. Conto di partenza 1.000 USDT.

| versione | netto composto | somma settimane | 2021 | 2022 | 2023 | 2024 | t robusto | probabilità | esame |
|---|---|---|---|---|---|---|---|---|---|
| A (principale, due lati) | -48,5% | -44,9% | -41,7% | +15,6% | -44,3% | +25,6% | -0,67 | 0,26 | non passa |
| B (solo comprato) | +0,4% | +24,5% | +22,3% | -10,5% | -11,5% | +24,1% | 0,39 | 0,65 | non passa |
| C (solo venduto) | -61,5% | -83,5% | -64,8% | +13,1% | -33,6% | +1,8% | -1,52 | 0,07 | non passa |

Soglie: netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80. Gli anni qui sono quelli dell'esame (somma delle settimane). Nessun anno ha meno di 30 operazioni.
- A: falliscono tutte e quattro le condizioni.
- B: netto positivo (di pochissimo in composto); 2022 e 2023 negativi, t e probabilità sotto soglia.
- C: falliscono tutte e quattro le condizioni.

## La prova come è scritta
Regole: `research/programma7/TRECENTOCINQUANTAQUATTRESIMA.md`, con i punti «Chiuso prima del calcolo» (salvate, impronta 2f2a72d1). Comprato se il giorno d il minimo va sotto il minimo dei 20 giorni prima (fatto non dopo d−4) e la chiusura torna sopra; venduto allo specchio. Entrata a mercato all'apertura di d+1, stop sull'estremo di d, uscita a tempo all'apertura di d+6, 5% a posizione, 20 posti, 100 monete.

## Implementazione
- Programma: `research/programma7/trecentocinquantaquattresima.py` (`python3 -m research.programma7.trecentocinquantaquattresima`, circa 2 minuti e mezzo). Non salvato in git: nessun salvataggio fatto.
- Risultati: `research/programma7/risultati_trecentocinquantaquattresima/` (`riassunto.json`, `giorni_*`, `settimane_*`, `operazioni_*`, `caso_*`).
- Controllo contro lo sguardo nel futuro (universo e ordini rifatti con i dati tagliati a 4 giorni): 0 differenze.
- Rilettura a parte di 700 operazioni per versione (segnale, prezzo d'entrata, stop, uscita a tempo, funding): nessuna differenza. Somma dei netti delle operazioni uguale al risultato del conto.
- Monete senza candele a 1 ora o senza funding fra quelle usate: 0 e 0. Giorni con funding mancante: 0.
- Monete nell'universo: 76 il 1° gennaio 2021, 100 un anno dopo.

## Versioni provate
Tre, quelle dichiarate (A, B, C), una sola esecuzione ciascuna. Registro: `research/trials/trecentocinquantaquattresima.csv` (3 righe).

## Risultati per versione
| ver. | operazioni | conto finale | discesa | discesa ai prezzi peggiori | Sharpe 365 | Sharpe 52 | lordo USDT | spese USDT | funding USDT (positivo = pagato) | spese medie per operazione |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 4065 | 515 | -62,2% | -62,9% | -0,34 | -0,35 | -376 | 149 | -40 | +0,140% |
| B | 2196 | 1004 | -41,7% | -42,2% | 0,17 | 0,17 | 209 | 140 | 66 | +0,140% |
| C | 2084 | 385 | -66,7% | -66,8% | -0,99 | -0,93 | -611 | 72 | -68 | +0,140% |

## Risultati per anno
Giorni veri (conto composto). Vincita, perdita e medie sono in percentuale del valore della posizione, nette.

**A (principale, due lati)**

| anno | netto | lordo USDT | spese USDT | funding USDT | discesa | entrate | giorni medi | vinte | vincita media | perdita media | lordo per operazione | netto per operazione | uscite: stop 1° giorno / stop dopo / tempo / altro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -41,5% | -411 | 43 | -39 | -52,2% | 960 | 2,4 | +27,9% | +15,0% | -7,2% | -0,98% | -1,01% | 329 / 271 / 350 / 0 |
| 2022 | +10,3% | 94 | 37 | -2 | -31,8% | 998 | 2,2 | +31,1% | +10,9% | -4,3% | +0,53% | +0,40% | 418 / 211 / 369 / 0 |
| 2023 | -36,9% | -200 | 39 | -0 | -42,4% | 1137 | 2,4 | +28,7% | +8,0% | -4,4% | -0,69% | -0,83% | 409 / 308 / 413 / 1 |
| 2024 | +26,7% | 140 | 31 | 1 | -14,2% | 970 | 2,5 | +34,9% | +11,4% | -5,1% | +0,83% | +0,68% | 349 / 224 / 410 / 3 |

**B (solo comprato)**

| anno | netto | lordo USDT | spese USDT | funding USDT | discesa | entrate | giorni medi | vinte | vincita media | perdita media | lordo per operazione | netto per operazione | uscite: stop 1° giorno / stop dopo / tempo / altro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +7,1% | 122 | 29 | 22 | -29,6% | 438 | 2,9 | +34,7% | +16,0% | -7,3% | +1,06% | +0,82% | 104 / 116 / 215 / 0 |
| 2022 | -12,2% | -95 | 41 | -6 | -30,6% | 624 | 2,0 | +25,5% | +10,3% | -4,0% | -0,20% | -0,32% | 293 / 124 / 202 / 0 |
| 2023 | -12,5% | -69 | 34 | 15 | -34,3% | 570 | 2,5 | +29,5% | +7,9% | -3,8% | -0,14% | -0,34% | 186 / 165 / 222 / 0 |
| 2024 | +22,1% | 252 | 36 | 34 | -27,0% | 564 | 2,8 | +36,4% | +11,4% | -5,1% | +1,15% | +0,87% | 172 / 127 / 267 / 3 |

**C (solo venduto)**

| anno | netto | lordo USDT | spese USDT | funding USDT | discesa | entrate | giorni medi | vinte | vincita media | perdita media | lordo per operazione | netto per operazione | uscite: stop 1° giorno / stop dopo / tempo / altro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -49,6% | -522 | 26 | -53 | -53,0% | 575 | 2,1 | +23,9% | +13,3% | -7,5% | -2,63% | -2,50% | 230 / 169 / 169 / 0 |
| 2022 | +8,8% | 60 | 14 | 1 | -19,5% | 424 | 2,5 | +37,5% | +11,5% | -5,6% | +0,97% | +0,82% | 154 / 98 / 177 / 0 |
| 2023 | -29,9% | -151 | 19 | -7 | -32,9% | 622 | 2,2 | +28,1% | +8,2% | -4,9% | -1,16% | -1,25% | 240 / 159 / 212 / 1 |
| 2024 | +0,1% | 3 | 12 | -10 | -17,2% | 463 | 2,3 | +33,9% | +11,3% | -5,3% | +0,31% | +0,29% | 187 / 108 / 180 / 0 |

**Per lato dentro A** (USDT)

| lato | operazioni | lordo | spese | funding | netto | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| venduto | 2053 | -548 | 77 | -70 | -554 | -484 | 91 | -196 | 34 |
| comprato | 2012 | 172 | 72 | 30 | 69 | 41 | -10 | -51 | 90 |

**Perdite peggiori** (giorno d'uscita in giorni dal 1970, moneta, lato, USDT, valore)
- A: 18740 ONTUSDT comprato -13,8 su 35; 18630 ZENUSDT venduto -12,0 su 50; 18760 ALPHAUSDT venduto -11,9 su 37; 18646 ENJUSDT venduto -11,8 su 44; 18740 ONEUSDT comprato -11,4 su 35
- B: 18740 ONTUSDT comprato -19,0 su 48; 18740 ONEUSDT comprato -15,7 su 48; 18740 CRVUSDT comprato -14,7 su 48; 18740 FTMUSDT comprato -14,1 su 48; 18740 THETAUSDT comprato -13,9 su 47
- C: 18760 ALPHAUSDT venduto -12,6 su 39; 18630 ZENUSDT venduto -12,0 su 50; 18646 ENJUSDT venduto -11,7 su 44; 18636 RENUSDT venduto -10,7 su 48; 18685 MATICUSDT venduto -10,5 su 39

**Giorni fuori dall'esame** (USDT): A: 1-3 gennaio 2021 -20,4, 30-31 dicembre 2024 5,3; B: 1-3 gennaio 2021 -3,5, 30-31 dicembre 2024 10,3; C: 1-3 gennaio 2021 -16,9, 30-31 dicembre 2024 0,0.

**Ordini** (prima dei salti)

| ver. | ordini | senza posto | oltre lo stop | sotto il minimo | ridotti per il 100% | senza scambi | eseguiti su monete senza filtri nel file |
|---|---|---|---|---|---|---|---|
| A | 4646 | 442 | 0 | 139 | 4 | 0 | 813 |
| B | 2538 | 307 | 0 | 35 | 2 | 0 | 416 |
| C | 2208 | 20 | 0 | 104 | 0 | 0 | 445 |

Posizioni insieme (media giornaliera): A 3,9 comprate e 3,7 vendute; B 4,3; C 3,8; massimo 20; la più grande al massimo il 5% del conto. Giorni senza posizioni: A 42, B 458, C 213. Non c'è copertura.

## Controlli scritti prima (informano)

| ver. | controllo | composto | 2021 | 2022 | 2023 | 2024 | nota |
|---|---|---|---|---|---|---|---|
| A | ritardo di un giorno | -13,6% | -32,1% | +20,6% | -18,8% | +30,1% | 3364 operazioni, saltate oltre lo stop 698 |
| A | conto severo | -61,7% | -46,0% | +2,4% | -41,5% | +18,5% | spese 273 USDT |
| A | senza i 5 giorni migliori | -72,6% | -65,8% | +0,3% | -36,9% | +26,7% |  |
| B | ritardo di un giorno | +3,4% | -11,5% | -0,5% | -1,0% | +18,6% | 1789 operazioni, saltate oltre lo stop 385 |
| B | conto severo | -15,8% | +3,4% | -16,4% | -16,3% | +16,4% | spese 276 USDT |
| B | senza i 5 giorni migliori | -49,8% | -46,5% | -12,2% | -12,5% | +22,1% |  |
| C | ritardo di un giorno | -25,5% | -27,7% | +18,4% | -18,0% | +6,1% | 1733 operazioni, saltate oltre lo stop 351 |
| C | conto severo | -67,7% | -51,8% | +1,7% | -32,3% | -2,7% | spese 140 USDT |
| C | senza i 5 giorni migliori | -73,9% | -52,7% | -10,3% | -34,3% | -6,3% |  |

**Controllo a caso** (200 estrazioni, seme 354)

| ver. | versione, composto | caso, mediana | caso, 95° su 100 | estrazioni peggiori della versione (composto) | caso, Sharpe mediano | estrazioni peggiori (Sharpe) | lordo medio versione | lordo medio caso | operazioni medie a caso |
|---|---|---|---|---|---|---|---|---|---|
| A | -48,5% | -18,9% | +17,3% | +2,0% | -0,04 | +5,0% | -0,09% | +0,10% | 3988 |
| B | +0,4% | +34,5% | +82,5% | +6,5% | 0,38 | +6,5% | +0,42% | +0,68% | 2168 |
| C | -61,5% | -51,6% | -38,7% | +4,0% | -0,84 | +32,0% | -0,79% | -0,61% | 2035 |

Con le monete a caso il conto è quasi sempre andato meglio della regola: la scelta della moneta con la falsa rottura non ha aggiunto niente in questi anni.

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni dichiarate (metodo, punto 62). Il lato comprato fa meglio del venduto; nessuno dei due passa.

## Conteggi delle regole rifatti
Operazioni senza sovrapposizioni per moneta, senza limite dei posti. Anno del giorno d'entrata.

| lato | fonte | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| comprato | regole | 603 | 700 | 604 | 641 |
| comprato | ricalcolo | 602 | 700 | 603 | 633 |
| venduto | regole | 612 | 437 | 660 | 509 |
| venduto | ricalcolo | 611 | 437 | 659 | 501 |

Tornano (entro l'1%) nel 2021-2023. Il 2024 no: 633 contro 641 (−1,2%) e 501 contro 509 (−1,6%). Per il metodo, punto 51, valgono i numeri ricalcolati. Contando per giorno del segnale il 2024 resta 633 e 499. La causa dello scarto non l'ho trovata (il programma del conteggio originale non è nelle regole).

## Anomalie e possibili errori
- Nessun errore trovato in motori, lettori o dati.
- Con l'entrata un giorno dopo il risultato è meno negativo (A -13,6% contro -48,5%). Quel conto salta 698 entrate già oltre lo stop, come scritto al punto 6, quindi non prende le stesse operazioni.
- Con l'entrata all'apertura di d+1 nessun ordine è risultato oltre lo stop.
- Quando il conto scende sotto 1.000 USDT la quota del 5% non arriva a 50 USDT: gli ordini su Bitcoin saltano (sono dentro «sotto il minimo»).
- I passi delle quantità sono quelli di oggi; le monete tolte dal listino non hanno passo e hanno il minimo di 5 USDT.
- Nessuna versione passa: la rilettura al minuto dei dieci giorni peggiori non è prevista (metodo, punto 43). Nessun dato scaricato.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
- Con un conto sotto 1.000 USDT una posizione del 5% è sotto il minimo di 50 USDT di Bitcoin.

## Letture delle regole che ho dovuto scegliere
1. Stop: nell'ora d'entrata (00:00 di d+1) si esce al livello; nelle ore dopo, al peggiore fra livello e apertura di quell'ora.
2. Prezzo del regolamento del funding: apertura del giorno che lo contiene (metodo, punto 38); quello delle 00:00 usa l'apertura del giorno nuovo.
3. Anno dei conteggi: giorno d'entrata.
4. Ritardo: stessa frazione del conto dell'operazione originale, senza rifare posti né tetto del 100%.
5. Controllo a caso: senza limite dei 20 posti (il numero di entrate è quello vero), con il tetto del 100% e i minimi; fatto per tutte e tre le versioni. Nel conto a caso qualche entrata salta per minimi o tetto.
6. «Conto severo»: scarto 0,10% al posto di quello normale, commissione invariata.
7. «Ai prezzi peggiori»: chiusura del giorno corretta al minimo (comprate) o massimo (vendute) per le posizioni ancora aperte a fine giorno.
