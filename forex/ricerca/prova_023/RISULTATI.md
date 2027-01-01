# Prova 023: risultati sul 2016-2024

## Riepilogo
Versione fissata A («la cima che cede»), 28 coppie: **esame intero: no**.

| Condizione | Numero | Esito |
|---|---|---|
| Guadagno netto dopo le spese | -2,95% l'anno | no |
| Nessun anno in perdita | in perdita 2016, 2017, 2020, 2021, 2023, 2024 | no |
| t robusto da 3 | -0,28 | no |
| Probabilità che non sia fortuna da 0,80 (3 versioni) | 0,02 | no |

Nessuna delle tre versioni passa. Nessuna delle 29 coppie da sole passa. Il 2025-2026 non è stato toccato.

## La prova come è scritta
`REGOLE.md` (commit 516e847f). Segnale dalle posizioni degli speculatori sui contratti a termine (ente americano), entrata il martedì alle 8 di Londra, una settimana, esposizione 3 volte il conto.

## Implementazione
`segnali.py` (posizioni e segnali), `motore.py` (conto, spese, interessi), `controllo.py` (controllo a mano), `esegui.py` (versioni e file). Non salvati in git (nessun commit da parte mia). Posizioni in `forex/ricerca/dati/p023/posizioni.json` (dal 3 gennaio 2012 al 31 dicembre 2024, 679 rapporti per valuta, nessun doppione, buco massimo 8 giorni, 470 nel 2016-2024). Calendario dei ritardi in `calendario.csv`, letture in `AMBIGUITA.md`. Nessun numero casuale nel calcolo (seme 23 solo per scegliere i casi del controllo).

## Controllo a mano (prima del calcolo intero)
Rifatto dai file grezzi, confrontato con il motore. Tutti i confronti uguali.

| Caso | Coppia e data | Ora di entrata | Controllato |
|---|---|---|---|
| Acquisto | NZDJPY, 12 novembre 2019 | 8:00 di Londra = 8:00 di Greenwich | prezzo e quantità uguali; differenza 0,0232%, scarto 0,002%; cambio in dollari del giorno prima; notte di martedì +0,00097% (tassi 1,00 contro -0,10, meno 0,75 l'anno) |
| Vendita | USDJPY, 24 luglio 2018 | 8:00 di Londra = 7:00 di Greenwich (ora legale) | prezzo e quantità uguali; nessuna differenza alla vendita (si paga alla ricompera), scarto 0,002%; notte di martedì -0,00757% (chi vende paga) |
| Notte di interessi | NZDUSD, 22 marzo 2016 | 17:00 di New York | tassi 2,25 contro 0,375, meno 0,75 l'anno, diviso 360: +0,00312%, uguale |

Secondo controllo sul guadagno lordo: un calcolo semplice da martedì a martedì dà l'anno A +2,69% (motore +2,63%), B +13,47% (13,59%), C -5,86% (-5,72%).

## Versioni provate
Tre, quelle dichiarate, registrate in `varianti.csv`. Nessuna esecuzione fallita. La differenza doppia e le coppie da sole non sono versioni in più.

| | A (fissata) | B contro la folla | C seguire il cambiamento |
|---|---|---|---|
| Rendimento netto l'anno | -2,95% | +9,45% | -10,74% |
| Sharpe | -0,11 | 0,65 | -0,85 |
| t robusto | -0,28 | 1,94 | -2,50 |
| Probabilità che non sia fortuna | 0,02 | 0,51 | 0,00 |
| Discesa più grande (alle 17) | -43,1% | -21,6% | -67,9% |
| Perdita peggiore dentro il giorno | -15,7% (24/6/2016) | -15,9% (24/6/2016) | -5,4% (9/3/2020) |
| Mesi in guadagno su 100 | 38,0 | 53,7 | 40,7 |
| Anni in perdita | 2016, 2017, 2020, 2021, 2023, 2024 | 2016, 2023 | 2016, 2017, 2018, 2020, 2021, 2023, 2024 |
| Operazioni (l'anno) | 1.970 (219) | 992 (110) | 5.298 (589) |
| Guadagno medio per operazione sul conto, prima / dopo le spese | +0,013% / -0,007% | +0,119% / +0,089% | -0,010% / -0,018% |
| Operazioni vinte su 100 | 47 | 55 | 46 |
| Guadagno prima delle spese, media l'anno | +2,63% | +13,59% | -5,72% |
| Differenza fra i prezzi l'anno | -1,61% | -0,87% | -2,37% |
| Scarto l'anno | -0,26% | -0,14% | -0,38% |
| Interessi pagati l'anno | -3,03% | -2,91% | -3,10% |
| Interessi incassati l'anno | +0,56% | +0,62% | +1,00% |
| Con differenza doppia, netto l'anno | -4,50% | +8,50% | -12,84% |
| 7 ottobre 2016 | +0,97% | -4,11% | +1,62% |
| 3 gennaio 2019 (pausa) | 0 | 0 | 0 |
| 5 agosto 2024 | +2,57% | +1,30% | +1,66% |
| Leva massima raggiunta | 3,70 | 3,25 | 3,27 |

Le voci «l'anno» sono la media delle somme giornaliere; il rendimento netto è composto. Il 15 gennaio 2015 è fuori dal periodo.

## Rendimento per anno (netto composto; fra parentesi prima delle spese)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -16,9% (-12,0) | -8,1% (-1,7) | -19,9% (-16,4) |
| 2017 | -1,1% (+4,4) | +23,4% (+24,9) | -1,9% (+3,6) |
| 2018 | +1,3% (+6,6) | +13,9% (+17,3) | -14,6% (-10,2) |
| 2019 | +16,5% (+18,8) | +13,2% (+14,7) | +11,5% (+15,2) |
| 2020 | -21,7% (-19,4) | +12,2% (+14,9) | -21,7% (-17,8) |
| 2021 | -10,1% (-5,8) | +20,3% (+22,5) | -13,0% (-8,4) |
| 2022 | +28,1% (+31,5) | +16,6% (+20,7) | +2,7% (+9,0) |
| 2023 | -4,5% (+1,7) | -5,1% (+0,1) | -13,2% (-8,5) |
| 2024 | -8,5% (-2,2) | +3,1% (+8,7) | -20,6% (-18,0) |

## Per valuta (punti di conto sommati sui nove anni)
| | EUR | USD | JPY | GBP | CHF | CAD | AUD | NZD |
|---|---|---|---|---|---|---|---|---|
| A | -3,5 | +11,8 | -0,6 | -20,4 | -9,4 | +12,0 | -18,4 | +13,1 |
| B | +0,6 | +5,1 | +15,2 | +3,0 | +13,1 | +14,8 | +21,8 | +19,0 |
| C | -16,0 | -8,2 | -13,6 | -16,7 | -9,7 | -6,1 | -18,2 | -6,7 |

In B la valuta che pesa di più (australiano) è il 24% del guadagno. Esposizione netta massima su una valuta: A 3,7 volte il conto (sterlina; le altre fra 3,1 e 3,3), B 3,1, C 0,9.

## Per coppia (versione A, 1 volta il conto, rendimento l'anno)
14 coppie su 29 in guadagno (B: 21; C: 2). Tutto in `per_coppia.csv` (anche il contributo di ognuna al gruppo).

| Prime cinque | l'anno | t | anni in perdita | Ultime cinque | l'anno | t | anni in perdita |
|---|---|---|---|---|---|---|---|
| NZDUSD | +2,37% | 1,21 | 3 | GBPJPY | -2,74% | -0,80 | 7 |
| USDCHF | +2,13% | 1,46 | 2 | AUDCHF | -2,13% | -1,00 | 7 |
| NZDCAD | +1,96% | 1,33 | 3 | GBPAUD | -2,06% | -0,96 | 4 |
| CADJPY | +1,51% | 0,75 | 4 | EURGBP | -1,93% | -1,16 | 6 |
| USDJPY | +1,43% | 0,70 | 4 | EURAUD | -1,92% | -1,16 | 5 |

La probabilità più alta di una coppia da sola è 0,17 (contando tutte le 87 serie); nessuna ha meno di 2 anni in perdita.
A parte, USDMXN: -0,44% l'anno, Sharpe -0,01, t -0,04, 5 anni in perdita, discesa -26% (B Sharpe 0,14; C -0,12).

## Sensibilità alle versioni vicine
Le tre regole sulle stesse posizioni danno segni diversi (A circa zero prima degli interessi, B positiva, C negativa). Raddoppiare la differenza fra i prezzi toglie circa 1-2 punti l'anno e non cambia nessun esito.

## Anomalie e possibili errori
* Pausa del 2023 allungata dal 17 al 21 marzo: il rapporto del 14 marzo è uscito il 21 marzo (avvisi storici dell'ente).
* Fine della pausa 2019 (8 marzo) presa dalle regole: il comunicato 7864-19 con il calendario del recupero non è stato aperto. Un blocco (`prove_indipendenti.py`) ha fermato il comando che scaricava i comunicati, credo per una parola del programmino di lettura; non ho rifatto lo scaricamento.
* Le posizioni sono quelle di oggi: eventuali correzioni fatte dall'ente dopo la pubblicazione (per esempio nel 2023) non si vedono.
* Con una sola valuta in segnale tutto il 3 volte il conto sta su quella valuta: la perdita peggiore dentro il giorno è quella del 24 giugno 2016.
* Alla chiusura delle 17 il prezzo era vecchio di oltre un'ora in 408 casi coppia-giorno per A (448 B, 939 C). Entrate saltate per prezzo mancante: 1 in ogni versione (2022).

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
* Nessuna sulle regole. Da controllare, se serve alla revisione, la data di fine della pausa 2019 sul comunicato dell'ente.

## Non verificato
Calendario completo di tutte le pubblicazioni settimanali (controllati solo gli avvisi storici); valori originali delle posizioni; scarto dei prezzi (stima); nessuna revisione indipendente.

## Fatti per la scheda
* Posizioni dell'ente americano: dopo il guasto di inizio 2023 i rapporti sono usciti in ritardo fino al 21 marzo 2023 (quel giorno quello del 14 marzo).
* Nelle settimane di festa il rapporto porta la data del lunedì (3/7/2017, 24 e 31/12/2018, 21/12/2020, 3/7/2023): si sceglie per data, non cercando il martedì.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`, chiuse prima dei rendimenti.
