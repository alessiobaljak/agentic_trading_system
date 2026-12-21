# Prova 125: assicurazione di portafoglio a proporzione costante con leva (CPPI) sullo SPY e sui fondi a leva (regole scritte prima del calcolo, 21 dicembre 2026, scout)

**Dichiarazione.** Non c'è un segnale di prezzo: la quota nel rischio dipende dal **cuscino** del conto sopra un pavimento. Diversa dalla 118 (fermava tutto il conto dopo −10% dal massimo e rientrava al lunedì): qui la leva **sale con i guadagni e scende con le perdite**, in modo continuo.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: «leve, stop loss, alternative». La 118 ha mostrato che lo stop sul conto toglie guadagno; la CPPI è il modo classico di unire leva e protezione.
* **Fonti**: Black e Jones 1987, «Simplifying Portfolio Insurance», *Journal of Portfolio Management*; Black e Perold 1992, «Theory of constant proportion portfolio insurance», *Journal of Economic Dynamics and Control*; Estep e Kritzman 1988, «TIPP: insurance without complexity», *Journal of Portfolio Management*; «Portfolio insurance using leveraged ETFs», *Financial Services Review* (`https://openjournals.libs.uga.edu/fsr/article/view/3373`: meno perdita nei casi peggiori e salita mantenuta); blog con SSO (`mikelhsia.github.io/2022/11/04/2022-11-10-advanced-cppi-strategy`, ribilancio settimanale; nessun risultato preso da lì). Video: nessuno con regole precise (ricerca del 21 dicembre).
* **Chi perde dall'altra parte**: chi vende l'assicurazione (opzioni) per mestiere; la CPPI la ricostruisce con i prezzi e paga in mercati che oscillano senza direzione (compra dopo l'alzata, vende dopo il calo). Rischio dichiarato: dopo un calo grande il conto resta a quota zero e non rientra se il mercato risale (blocco).
* **Stima del guadagno (non misura)**: nel 2016-2024 con moltiplicatore 4 e pavimento −20% dall'inizio dell'anno, annuo vicino a 12-17% con discesa −15/−25%; probabilità circa **12%** che una variante faccia più dello SPY con discesa non peggiore; guadagno atteso circa **0,5 punti l'anno** (circa 4 punti sopra lo SPY × 0,12). Sopra la soglia 0,3, sotto la 123 e la 124; costo di calcolo basso (serie già in casa).
* Cercato nel registro (CPPI, assicurazione, pavimento, moltiplicatore): nessuna prova; vicine 60 (leva per volatilità), 118 (stop sul conto), 121 (stop per operazione).

## Dati
SPY (`dati/SPY.csv`), SSO (`dati/yahoo_SSO.csv`), serie 34 (`prova_034/risultati/serie_nette.csv.gz`), contanti (`contanti.py`). Fino al 31/12/2024.

## Meccanismo (uguale per tutte)
* Conto V(t) in chiusura; **pavimento** F(t); **cuscino** C = max(V − F, 0). Quota nel rischio q = min(m × C / V, Lmax); il resto in contanti. Lmax 2 sullo SPY (limite di Alpaca), 1 su SSO.
* Ordine all'apertura di t+1 (Open aggiustato). **Banda**: si ribilancia solo se q cambia di più di 0,10. Scarto 0,02% per lato; debito oltre 1 al 6,75% su 360 giorni; contanti con `contanti.py`.
* Se V ≤ F: quota zero fino al pavimento nuovo (si contano i giorni di blocco).

## Le varianti (6, tutte e sole queste)
| V | Rischio | Pavimento | m | Lmax |
|---|---|---|---|---|
| V1 | SPY | 80% del valore del primo giorno dell'anno | 4 | 2 |
| V2 | SPY | come V1 | 6 | 2 |
| V3 | SPY | **TIPP**: 80% del massimo del conto | 4 | 2 |
| V4 | SPY | 90% del valore del primo giorno dell'anno | 5 | 2 |
| V5 | serie 34 (regola sul VIX) | 80% del primo giorno dell'anno | 4 | 2 |
| V6 | SSO | 80% del primo giorno dell'anno | 3 | 1 |
Accanto (non varianti): SPY tenuto, leva fissa 1,5 e 2 sullo SPY, le misure di 118-A e 118-C.

## Misure, controllo, esame
* Annuo sul conto, discesa, Sharpe oltre i contanti, t robusto, anni non positivi, quota media, giorni a quota zero, volte che il pavimento è toccato. Criterio del proprietario ed esame come nella 123. Dichiarato: con pavimento 80% il conto perde in un anno negativo al massimo circa il 20% (più il salto fra chiusura e apertura): ogni anno positivo non si ottiene per costruzione se lo SPY scende (2018, 2022).
* **Controllo**: i rendimenti dello SPY a blocchi di 21 giorni mescolati (200 estrazioni, seme 125): la CPPI vale se batte il 95° percentile della CPPI sugli SPY mescolati (annuo e discesa), cioè se non dipende dall'ordine buono degli anni 2016-2024.
* **Versione per il periodo chiuso**: la variante con annuo più alto fra quelle che passano il criterio del proprietario; altrimenti nessuna. Una volta sola.
* Famiglia **nuova «assicurazione di portafoglio con leva»** (vicine 60, 118, 121).

## Cosa NON prova
Il salto notturno oltre il pavimento (il conto può chiudere sotto F); l'esecuzione all'apertura nei giorni di crollo; SSO dopo il 2024.

## Consegna
Come la 123 (`RISULTATI.md` al massimo 20 righe, `varianti.csv`, `prova.py`, `VERIFICA.md`).
