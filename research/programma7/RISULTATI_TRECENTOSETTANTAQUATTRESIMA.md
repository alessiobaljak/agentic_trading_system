# Risultati della prova 374 — le monete con il volume che si sveglia, come compagna

## Riepilogo
**Non passa l'esame.** Nessuna delle tre basi ha `passa` vero (ne servono due, F5 compresa). La seconda condizione (guadagno medio quando F5 perde più del 5%) è soddisfatta.
Solo 2021-2024, 208 settimane. Periodo chiuso non aperto.

## La prova come è scritta
Regole `TRECENTOSETTANTAQUATTRESIMA.md` (salvate, commit 9ce9a4fc al momento del calcolo). Una versione, A: 80% base e 20% serie settimanale A della 370, rifatte ogni lunedì.
Basi F5, F5 con la tendenza (F5T), G1. Giudice `compagna` della 305 con seme 374, 200 rimescolamenti.

## Implementazione
`research/programma7/trecentosettantaquattresima.py` (non ancora salvato in git). Uso: `python3 -W ignore -m research.programma7.trecentosettantaquattresima`.
File in `risultati_trecentosettantaquattresima/`: `misure.json` (tutto, anche ogni anno e ogni controllo), `miscele_settimane.csv`.

## Versioni provate
Una (A). Registro `research/trials/trecentosettantaquattresima.csv`: quattro righe (tre basi e l'esame complessivo). Nessuna esecuzione interrotta.

## Risultati
Criteri: (a) Sharpe +0,10; (b) discesa non più grande; (c) non più anni negativi; (d) meglio della base con il 20% di Bitcoin; (e) oltre il 95° percentile del caso.

| Base | Conto | Sharpe | Discesa | Composto |
|---|---|---|---|---|
| F5 | base / con Bitcoin / miscela 80-20 / 70-30 | 2,04 / 2,20 / 2,18 / 2,25 | -40,5% / -26,1% / -34,4% / -31,6% | 2821% / 1939% / 2007% / 1656% |
| F5T | idem | 2,19 / 2,32 / 2,30 / 2,35 | -33,7% / -21,8% / -25,2% / -20,7% | 9056% / 5182% / 5342% / 3991% |
| G1 | idem | 1,79 / 1,93 / 1,91 / 1,96 | -43,8% / -28,4% / -38,2% / -35,3% | 1610% / 1200% / 1247% / 1077% |

| Base | Guadagno di Sharpe | 95° percentile del caso | Percentile | (a) (b) (c) (d) (e) | Correlazione |
|---|---|---|---|---|---|
| F5 | 0,144 | 0,211 | 23,5 | sì sì sì no no | 0,04 |
| F5T | 0,112 | 0,161 | 20,5 | sì sì sì no no | 0,06 |
| G1 | 0,119 | 0,207 | 1,0 | sì sì sì no no | 0,15 |

(d) cade perché Sharpe e discesa della miscela 80-20 sono entrambi peggiori di quelli della base con il 20% di Bitcoin, su tutte e tre le basi.

### Per anno (conto composto, base -> miscela 80-20)
| Anno | F5 | F5T | G1 | Compagna da sola |
|---|---|---|---|---|
| 2021 | 416% -> 382% | 261% -> 266% | 334% -> 314% | 197% |
| 2022 | 57% -> 51% | 140% -> 113% | 51% -> 47% | 22% |
| 2023 | 51% -> 38% | 192% -> 135% | 7% -> 4% | -13% |
| 2024 | 139% -> 110% | 262% -> 197% | 144% -> 113% | 10% |

Compagna da sola nel periodo: composto 246%, Sharpe 1,11, discesa -36,8%; 27 settimane su 208 a zero.

### I tre gruppi di settimane (F5)
| F5 nella settimana | Settimane | Media della compagna |
|---|---|---|
| sotto -5% | 21 | +1,71% |
| da -5% a sotto 0 | 57 | +0,21% |
| da 0 in su | 130 | +0,74% |

Nel primo gruppo: F5 in media -9,2%; mediana della compagna 0,00%, quota di settimane positive 48%. Media per anno (settimane): 2021 +3,07% (6), 2022 +2,62% (5), 2023 +0,65% (3), 2024 +0,35% (7).

## Controlli scritti prima (informano)
Settimana migliore: 19 luglio 2021 (+25,7%). Moneta che ha reso di più: UNFIUSDT (414 USDT su 2456).

| Miscela 80-20, Sharpe (guadagno / 95° percentile) | F5 | F5T | G1 |
|---|---|---|---|
| senza la settimana migliore | 2,16 (0,121 / 0,175) | 2,28 (0,092 / 0,137) | 1,89 (0,092 / 0,171) |
| senza la moneta migliore | 2,16 (0,122 / 0,189) | 2,29 (0,105 / 0,146) | 1,90 (0,105 / 0,187) |
| senza tutte e due | 2,14 (0,099 / 0,151) | 2,27 (0,085 / 0,122) | 1,87 (0,078 / 0,152) |
| solo dal 2022 (base -> miscela) | 1,71 -> 1,76 | 2,28 -> 2,29 | 1,35 -> 1,38 |

Nessun controllo cambia l'esito: `passa` è falso in tutti i casi. Dal 2022 il guadagno di Sharpe è 0,057, 0,017 e 0,028.
La miscela 70/30 batte la base con il 20% di Bitcoin in Sharpe ma non in discesa su F5; non è la versione della prova.

## Sensibilità alle versioni vicine
Solo la miscela 70/30 e i controlli qui sopra.

## Anomalie e possibili errori
* Su G1 il guadagno osservato sta al 1° percentile dei rimescolamenti: a pari distribuzione, l'ordine vero delle settimane dà meno di quasi ogni ordine a caso (correlazione 0,15).
* La somma dei netti in `operazioni_A.csv` coincide con il conto ricostruito dalle settimane (scarto 0,000 USDT).
* Nessun errore trovato nei motori o nei dati.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
La serie della 370 è presa com'è salvata (non rifatta, non ricontrollata). Nessun revisore. Periodo chiuso non aperto.

## Letture delle regole che ho dovuto scegliere
Nessuna tocca il verdetto.
1. Seme 374: impostato sulla funzione della 305 (che ha 305 scritto dentro) senza modificarne il file.
2. Settimana migliore: il suo netto è posto a zero. I due "senza" sono riportati separati e insieme.
3. Moneta migliore: la somma più alta di `netto_usdt` (la copertura in Bitcoin è già ripartita sulle operazioni).
4. Giorni di un'operazione: dall'entrata, per `durata` giorni (il giorno d'uscita escluso; almeno uno). Conto a inizio settimana ricostruito da 1.000 USDT con le settimane salvate.
5. Solo dal 2022: dal lunedì 3 gennaio 2022, con la stessa funzione.

## Fatti per la scheda
Nessuno.
