# Prova 127: «Stocks in Play» con entrata e stop sulle barre al minuto (la 124 con lo stop risolto) (regole scritte prima del calcolo, 21 dicembre 2026, scout)

**Dichiarazione.** **Prova nuova, non un ritocco della 124**: la 124 ha perso già prima dei costi (−13 punti base lordi per operazione) con il 97% delle operazioni chiuse dallo stop; il ricercatore ha scritto che la causa probabile è la regola prudente «stop ed entrata nella stessa barra da 5 minuti = perdita» (nel campione di 12 giorni l'80% dei riempimenti tocca lo stop nella barra d'entrata). Qui l'ordine dentro la barra si risolve con le barre al minuto, che **non sono già scaricate** (in `prova_124/dati/` ci sono le barre da 5 minuti, `b_*`, e solo 4 minuti per titolo, `c_*`: 9:35, 9:36, 15:55, 15:56; da controllare). Famiglia **«rottura dell'apertura sui titoli con volume anomalo»** (stessa della 124; non alza N). Le regole di scelta dei titoli, la direzione, la dimensione e l'universo sono **quelle della 124 con i suoi Chiarimenti del 21 dicembre**, fuori dove scritto sotto: nessun parametro nuovo oltre a quelli delle varianti.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre** (rendimento sopra lo SPY, anche con leva, dove le prove hanno fallito) e richiesta della sessione principale di ripresa della 124 con lo stop al minuto. È la sola idea del giro dove il guadagno possibile è molto sopra lo SPY (leva 4, lato corto naturale: guadagna anche quando la borsa scende, correlazione con lo SPY della 124 da −0,06 a +0,06).
* **Il perché della ripresa**: il risultato della 124 non separa «la regola non ha vantaggio» da «la regola di calcolo dentro la barra uccide ogni operazione». Con lo stop a 10% ATR (circa 0,2-0,3% del prezzo) e barre da 5 minuti, ogni operazione che tocca lo stop nella barra d'entrata è contata persa anche se il prezzo poi sale. Controlli già nella 124: volume anomalo scelto a caso fa uguale (−90%), quindi la scelta dei titoli non ha avuto occasione di mostrare nulla.
* **Fonte**: Zarattini, Barbon e Aziz 2024, «A Profitable Day Trading Strategy For The U.S. Equity Market», SSRN 4729284 (2016-2023, oltre 7.000 titoli, Sharpe 2,81 dichiarato); riproduzione di QuantConnect (`https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/`, Sharpe 2,4, con commenti sullo slittamento degli ordini stop); i video sui costi trovati il 21 dicembre («Does the Opening-Range Breakout Survive Trading Costs?» e «A Professor's Day Trading Strategy Made +1,637%. I Have Bad News.»: nessuna regola nuova, solo il dubbio sui costi).
* **Chi perde dall'altra parte**: chi deve eseguire grandi ordini all'apertura nei titoli con notizia e li spezza nella giornata; chi vende dopo il primo balzo.
* **Stima del guadagno (non misura)**: probabilità circa **5%** (la 124 era sotto zero lordo; il minuto può ridare al massimo la parte persa per la lettura); se regge, 25-50% l'anno a leva 4; guadagno atteso circa **1,0 punti l'anno** sopra lo SPY (circa 20 punti × 0,05). Sopra la soglia 0,3 solo grazie al guadagno possibile; se la 126 (un solo fondo, costo minimo) è negativa, la 127 si può fare senza fretta.
* Cercato nel registro (Zarattini, Stocks in Play, volume relativo, rottura, stop, barre al minuto): 37, 38, 89, 100, 124.

## Dati e primo passo (prima di ogni rendimento)
1. **Scelta dei titoli**: dalle barre da 5 minuti già salvate (`prova_124/dati/b_*`), stessa regola della 124 (20 titoli a volume relativo più alto, almeno 1,0; barre giornaliere grezze per prezzo, volume e ATR). Si riusano `operazioni.pkl` e la scelta della 124 solo se il ricercatore controlla che coincide con la regola (scrivere in `VERIFICA.md`).
2. **Scarico delle barre al minuto 9:30-16:00 solo dei titoli scelti** (V1: circa 45.000 titoli-giorno 2016-2024, circa 18 milioni di righe) e, per i controlli (b) e (c), di un campione di 250 giorni a caso (seme 127) × 20 estrazioni × 20 titoli (circa 100.000 titoli-giorno). Feed sip, `adjustment=all`, codice della 122/124. Il ricercatore stima il tempo di scarico (limiti di Alpaca) e lo scrive prima di partire; se oltre 6 ore, i controlli si fanno su 100 giorni.
3. **Scarto**: la misura M1 della 124 (`prova_124/risultati/costi_minuto.csv`: 0,113% entrata, 0,049% uscita, mediana) resta; per le uscite con lo stop si usa la mezza ampiezza della barra al minuto in cui scatta.

## Regola e varianti (6, tutte e sole queste)
Entrata: l'ordine stop (massimo della prima barra per il lungo, minimo per il corto) scatta al **primo minuto dalle 9:35** il cui massimo (lungo) o minimo (corto) tocca il livello; prezzo = max(livello, apertura del minuto) + scarto (corto: min). Stop: 10% ATR dal prezzo d'entrata (V1), controllato dal minuto d'entrata in poi con le **tre letture della 126** (prudente, medio, ottimista; **vale la media**; il minuto d'entrata conta lo stop medio solo se la chiusura del minuto è oltre lo stop). Uscita: apertura del minuto 15:55 ± scarto. Dimensione, leva, margine dei corti (README), un'operazione al giorno per titolo, uscita con salto: come la 124.
| V | Cosa cambia |
|---|---|
| V1 | l'originale con lo stop al minuto: 20 titoli, stop 10% ATR, leva 4 |
| V2 | stop 25% ATR (dimensione dal rischio 1%: posizioni più piccole) |
| V3 | stop 50% ATR |
| V4 | solo lungo |
| V5 | leva 2 (conto sotto 25.000 $) |
| V6 | entrata a mercato all'apertura del minuto 9:35 nella direzione della prima barra, senza aspettare la rottura |
Controlli (come la 124, sullo stesso campione): (a) direzione contraria di V1; (b) 20 titoli a caso fra quelli con volume relativo sotto 1,0; (c) 20 titoli a caso dell'universo; (d) scarto doppio; (e) V1 nelle tre letture (intervallo). V1 vale solo se batte il 95° percentile di (b) e di (c) (annuo e Sharpe), sul campione di giorni.

## Misure ed esame
Come la 124 più il **rendimento lordo medio per operazione** (separa «la regola non ha vantaggio» da «il costo la mangia») e la quota che tocca lo stop con le tre letture. **Criterio del proprietario**: annuo sopra lo SPY (14,4%) con discesa non oltre −34%. **Esame** (`prova_001/esame.py` con `contanti=`): t robusto da 3, ogni anno positivo, probabilità da 0,80 di battere lo SPY, giudizio dal 2016. Nessuno sconto per il numero delle prove.
**Regola di fermata, scritta ora**: se V1 con la lettura **ottimista** ha un rendimento lordo medio per operazione sotto zero, la regola non ha vantaggio nemmeno nel caso più favorevole: nessun'altra misura, si scrive «non promettente», il campione dei controlli non si scarica.
**Versione per il periodo chiuso** (fissata ora): la variante con annuo più alto che passa il criterio e i controlli (b) e (c); se nessuna, non si apre. Una volta sola.

## Cosa NON prova
L'ordine stop sul demo (slittamento oltre il livello); titoli piccoli e non prestabili (fuori universo); conto oltre 40.000 $; il 2025-2026 (chiuso).

## Consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv`, `prova.py`, `scarica.py`, `VERIFICA.md` (scelta dei titoli uguale alla 124, quadratura a mano di 3 giorni, tre letture), serie giornaliere.
