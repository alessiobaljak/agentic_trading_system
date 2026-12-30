# Prova 224: letture e costi, scritti 2026-12-30T11:29:15Z, prima di ogni rendimento delle versioni

Già visto a questo punto: la misura preliminare (`misura/`: serie delle singole, parti uguali a fette senza debito, rendimento lordo delle posizioni ricostruite). Nessun rendimento di A, B, C, U o dei confronti del motore.

## Il posto di ogni costo di `stock/README.md` nel motore (versioni, U, migliore da sola)
| Voce | Valore | Dove |
|---|---|---|
| Commissione Alpaca | 0 | niente |
| 0,0043 $ per azione (aste) | solo chi usa le aste | ETF: non si conta (ordini contati con lo scarto); 176: già nella serie p218 |
| Tassa SEC | 20,60 $ per milione venduto | su ogni vendita, anche allo scoperto |
| Tassa FINRA | 0,000166 $ per azione venduta | con il prezzo non aggiustato del giorno prima; il tetto di 8,30 $ non si applica (mai raggiunto) |
| Scarto | 0,02% SPY e QQQ; 0,05% IEF, TLT, GLD, DBC, UUP | per lato, sul solo scambio netto; 0 per le aste non si usa |
| Prestito dei corti | 3% l'anno, su 360 giorni di calendario | posizioni corte tenute di notte; 176: già nella serie |
| Dividendi | incassati o pagati | prezzi rettificati |
| Debito | 6,75% l'anno su 360 giorni di calendario | comprato di notte oltre il 100%; il ricavato dei corti non lo riduce |
| Contanti | buoni del Tesoro (`contanti.py`) | su max(0, 1 - comprato di notte) |
| Margine minimo | lunghi 25%, corti il più alto fra 30% e 5 $ a quota (i fondi sono sopra 5 $) | controllato a ogni momento; si conta quante volte non basta |

## Letture
1. Ordine del giorno: notte con le posizioni prese alla chiusura prima; interessi, debito e prestito della notte; ordine d'apertura; seduta; ordine di chiusura. Il rendimento datato t va dalla chiusura (dopo gli ordini) di t-1 a quella di t.
2. A ogni momento si riporta ogni strumento all'obiettivo (quota x valore del conto): anche le piccole derive si scambiano e pagano spese. Gli scambi sotto 1 $ non si saltano (si contano).
3. Allo scoperto azioni intere (arrotondate per difetto, sul valore del conto di quel momento, conto iniziale 10.000 $, prezzo non aggiustato del giorno prima); comprato a frazioni.
4. Moltiplicatore: decisione all'ultimo giorno di borsa del mese D, con il libro a m = 1 (quote unite, prima di spese e tetto) sui 63 giorni prima di D; vale dalle posizioni del giorno D+2. Il 2/5/2016 (prima della prima decisione valida, 29/4, che vale dal 3/5) ha m = 1.
5. In C il moltiplicatore è quello di A (calcolato senza la 176) e la 176 resta al 50% fisso, non moltiplicata. Il tetto di 1,9 si applica al resto: al massimo 1,4 nelle notti con la 176. La notte della 176 della data t (chiusura di t) entra nel rendimento di t+1; il suo comprato (25%) conta per debito e contanti.
6. Migliore da sola: peso 1, senza m e senza tetto (la sua leva), stesso motore e stesse spese. 176 da sola: serie p218 più contanti a zero (come è salvata), 2018-2024.
7. Migliore alla stessa discesa: le sue quote per un numero fisso fra 0,05 e 2 (bisezione), senza tetto, con debito.
8. Controllo del ritardo: tutte le posizioni (versione, U, migliore, m compreso) una seduta dopo; lo SPY no. La serie della 176 non si può ritardare (la scelta dei titoli è dentro la serie): in C resta com'è.
9. Spese doppie: scarto, SEC e FINRA doppi; debito e prestito no. 176: si toglie in più, ogni notte, 0,02% (lo scarto di 0,01% per lato) e la differenza fra la sua serie senza e con commissione.
10. Episodio: le 60 sedute consecutive con la somma più alta di (versione - U); per U, di (U - SPY). Tolte dalla versione, da U e dallo SPY (moltiplicatore e posizioni non si rifanno).
11. Caso (a): 165 terne a 1/3, le altre 8 a 1/8, motore intero con il suo m. Caso (b): un solo numero a caso per giro, uguale per 20, 35 e 88, fra 63 e T-63, scorrimento in tondo dentro il periodo giudicato (seme 224). B: 200 assegnazioni con grandezze 6, 2, 2, 1 (seme 224). Percentile = quota dei casi con Sharpe oltre i contanti strettamente più basso.
12. Parità: ogni strategia da sola, posizioni per prezzi con le spese, il debito e gli interessi **della sua prova** (nella 60 da apertura ad apertura), contro la serie salvata (13 e 176 non hanno posizioni ricostruite: la 176 si usa come serie).
13. Condizione 2 per C: deve valere contro la migliore delle 11 (periodo intero) e contro la 176 da sola (2018-2024).
14. Parti uguali a fette (solo informazione): `prova_217/motore.py`, serie salvate, m mensile, leva L della scheda (VIX: 1).
15. Anni e anni in perdita come in `esame.py` (media del rendimento oltre i contanti nell'anno); il 2016 è parziale.
