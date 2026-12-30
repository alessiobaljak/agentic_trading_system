# Prova 338 (CB): risultati — non migliora, nessuna versione passa

Regole in `TRECENTOTRENTOTTESIMA.md` (con «Chiuso prima del calcolo»). Solo 2021-2024 (208 settimane); il 2025-2026 è rimasto chiuso. Programma `trecentotrentottesima.py`, numeri completi in
`risultati_trecentotrentottesima/riepilogo.json`, variante per variante in `research/trials/trecentotrentottesima.csv`. 300%, stop di conto orario, spese e funding del motore della 302.

## Controlli prima dei rendimenti
Pesi contro le funzioni del bot: scarto 8e-17. Serie salvate della 302 (pannello non riempito): capitale finale identico per F5TB e F5TL. Lato venduto delle varianti: somma 1 (scarto 4e-16). A nei lunedì non toccati = F5TB.
Cancello 0 passato: A 59 lunedì (20, 11, 14, 14), B e C 182. Tetto del 90% di Bitcoin ed Ether: mai scattato; nessun contante dai tetti.

## Serie principale (composto per anno)
| | 2021 | 2022 | 2023 | 2024 | Sharpe | discesa oraria | stop |
|---|---|---|---|---|---|---|---|
| F5 (solo da mostrare) | +415% | +55% | +50% | +139% | 2,13 | -43,0% | 2 |
| **F5TB** | +260% | +129% | +191% | +245% | 2,29 | -37,8% | 3 |
| **F5TL** | +417% | +107% | +200% | +215% | 2,46 | -37,5% | 1 |
| A | +636% | +114% | +164% | +145% | 2,21 | -41,3% | 2 |
| B | +416% | +70% | +184% | +89% | 1,94 | -39,4% | 1 |
| C | +469% | +98% | +189% | +135% | 2,15 | -39,9% | 1 |

## Settimane, secondo l'originale (media)
| | sotto -5% | da -5% a 0 | da 0 a +5% | sopra +5% |
|---|---|---|---|---|
| F5TB (29, 58, 60, 61 settimane) | -8,61% | -2,11% | +2,49% | +12,07% |
| A | -4,35% | -2,09% | +1,69% | +11,50% |
| B | -2,36% | -2,01% | +0,88% | +9,83% |
| C | -2,54% | -2,20% | +1,09% | +10,72% |
| F5TL (25, 57, 66, 60 settimane) | -9,23% | -2,01% | +2,38% | +12,02% |
| A / B / C sulle stesse | -1,93 / -2,24 / -1,87% | -2,15 / -2,48 / -2,61% | +1,15 / +1,12 / +1,12% | +10,83 / +9,85 / +10,66% |

Attenzione: le classi sono scelte sull'originale, quindi le sue settimane peggiori sono favorite per chiunque sia diverso. Secondo il Bitcoin (fatto noto allo stesso modo per tutti): con il Bitcoin sopra +5% (52 settimane) F5TB +0,70%, F5TL +0,95%, A +2,01%, B +2,02%, C +1,96%; con il Bitcoin sotto -5% (40) F5TB +5,57%, F5TL +5,71%, A +4,53%, B +3,35%, C +4,38%.

## Gli otto punti della sezione 9
| punto | A vs F5TB | B vs F5TB | B vs F5TL | C vs F5TB | C vs F5TL |
|---|---|---|---|---|---|
| 1 settimane brutte migliori di 1 punto | sì (+4,3) | sì (+6,3) | sì (+7,0) | sì (+6,1) | sì (+7,4) |
| 2 composto 90% e più, o discesa | sì | no | no | no | no |
| 3 Sharpe e discesa non peggiori | no | no | no | no | no |
| 4 tre anni su quattro | no | no | no | no | sì |
| 5 meglio del caso | no (percentile 56) | no (8) | no (8) | no (42) | no (42) |
| 6 un giorno di ritardo | no (discesa) | no | no | no | no |
| 7 conto da 1.000 USDT | no | no | no | no | no |
| 8 esame in vigore | sì (t 3,56) | sì (3,07) | sì | sì (3,43) | sì |

R-leva non serve: tutte le varianti scendono più del loro originale.

## Riferimenti (100 estrazioni ciascuno)
* R-settimane (per A): Sharpe mediano 2,20, al 90° 2,47 (A 2,21); composto mediano 75 volte, 90° 141 (A 101). Il «meno di 5» non conta.
* R-monete (per B e C): Sharpe mediano 2,17, 90° 2,27 (B 1,94, C 2,15). Spostare monete **a caso** fa meglio che spostare quelle che salgono.
* R-contanti: A Sharpe 1,69 e discesa -62,7%; B 1,59 e -67,4%; C 1,90 e -48,7%. La vendita di Bitcoin ed Ether serve a tenere il conto bilanciato.
* Parte di Bitcoin ed Ether aggiunti (prezzo meno funding, somme annue, conto senza stop), 2021-2024: A -0,35 / +0,66 / -0,17 / 0,00; B -0,65 / +0,62 / -0,49 / -0,46; C -0,51 / +0,53 / -0,39 / -0,31.

## Un giorno di ritardo e conto da 1.000 USDT
* Ritardo (composto in volte, Sharpe, discesa): F5TB 25,6 / 1,80 / -43,9%; F5TL 23,5 / 1,80 / -53,9%; A 97,7 / 2,23 / -49,9%; B 31,2 / 1,79 / -54,9%; C 26,6 / 1,76 / -46,1%.
* Da 1.000 USDT a fine 2024 (con reinvestimento; numeri da serie del passato, non una promessa): F5TB 86.208, F5TL 103.579, A 104.314, B 48.503, C 78.649. Ordini sotto il minimo saltati: 209, 236, 97, 166, 141 (circa 0,02% del valore); nessuna posizione nuova persa.

## Cose strane da sapere
* Con un giorno di ritardo i due originali passano da 82 e 100 volte a circa 25: il filtro della tendenza rende molto meno se letto un giorno prima. A invece resta quasi uguale (101 → 98).
* A finisce con più soldi di F5TB ma scende di più e ha Sharpe più basso; il vantaggio è quasi tutto nel 2021.
* La settimana dell'8 febbraio 2021 (Bitcoin +25%) da sola dà +70 punti a tutte e tre rispetto a F5TB.
* 77 monete senza filtri di Binance nel file (quasi tutte uscite dal listino): per loro minimo 5 USDT e nessun passo.
* Conto da 1.000: per F5TB e A l'ultimo giro di calcolo del capitale si ferma a 0,11-0,17% di scarto (soglia 0,1%, al massimo 8 giri).
* In `operazioni_*.csv.gz`, nelle settimane chiuse dallo stop rendimento e funding della singola moneta sono vuoti.
* Il programma è partito tre volte: la prima si è fermata subito (riga di controllo sbagliata nel ritardo), la seconda l'ho fermata per correggere il punto 5 quando R-leva non serve. Nessuna regola dei pesi è cambiata. Nel registro delle prove la riga di parità compare due volte.
