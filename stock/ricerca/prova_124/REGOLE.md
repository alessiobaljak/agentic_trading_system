# Prova 124: «Stocks in Play», la rottura dei primi 5 minuti sui titoli con volume anomalo, a leva 4 in giornata (regole scritte prima del calcolo, 21 dicembre 2026, scout)

**Dichiarazione.** Segnali già in parte visti: la 37 (rottura del primo quarto d'ora, stop e obiettivo 2R, 100 titoli per scambi), la 89 (area di rumore sullo SPY e QQQ), la 100 (dopo i conti). **Nuovo**: la scelta dei 20 titoli col volume dei primi 5 minuti più alto rispetto ai 14 giorni prima (il filtro che la 37 aveva solo come variante, soglia 1,5, non come classifica), la direzione dalla prima barra, lo stop a 10% dell'ATR, nessun obiettivo, uscita alla chiusura, dimensione dal rischio, leva fino a 4. Il periodo chiuso non è stato visto per questa regola.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: serve un rendimento sopra lo SPY, anche con leva; e «dove hanno fallito le altre»: le prove in giornata sono fallite quasi tutte per i costi o per la mancanza di un motivo (37: −4,8% l'anno); qui il motivo è esplicito.
* **Fonte principale**: Zarattini, Barbon e Aziz 2024, «A Profitable Day Trading Strategy For The U.S. Equity Market», SSRN (2016-2023, oltre 7.000 titoli): rendimento netto oltre 1.600%, Sharpe 2,81, alfa annuo 36%; riprodotto da QuantConnect (Sharpe 2,40, beta −0,04; `https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/`) con commenti su anni peggiori, titoli piccoli e slittamento sugli ordini stop. Chi opera davvero lo dice: forum QuantConnect, discussione 18444 (slittamento all'apertura «lo rende molto meno interessante»). Video trovati il 21 dicembre su youtube.com con ricerca limitata al dominio: «A Professor's Day Trading Strategy Made +1,637%. I Have Bad News.» (`https://www.youtube.com/watch?v=TgTNbT3VYuE`), «Does the Opening-Range Breakout Survive Trading Costs?» (`https://www.youtube.com/watch?v=hWT7_RI5aXo`), «PyBroker [2/2]: Backtesting the "Stocks in Play" ORB Strategy» (`https://www.youtube.com/watch?v=W2xW7HnTOzE`); autori e date non letti, trascrizioni non lette: i titoli dicono che i costi sono il punto; i risultati dei video non contano, si prova sui nostri dati. Basi teoriche: Gervais, Kaniel e Mingelgrin 2001, *Journal of Finance* (volume alto → rendimento dopo); Chan 2003 (notizie e continuazione).
* **Chi perde dall'altra parte**: chi ha ordini grandi da eseguire all'apertura nei titoli con notizia e li spezza nella giornata (impatto sul prezzo), e chi vende il titolo dopo il primo balzo senza sapere cosa lo muove.
* **Stima del guadagno (non misura)**: se il netto regge, 25-60% l'anno a leva 4 con Sharpe 1,5; probabilità circa **10%** (costi veri all'apertura: prova 122 ha misurato 0,2% per lato alle 9:31 e 0,05% alle 15:58 con ordini normali sulle 500 azioni; alle 9:35 è atteso fra i due); guadagno atteso circa **3 punti l'anno**. È l'idea con il guadagno atteso più alto del giro, ed è quella con il costo più incerto.
* **Eseguibile su Alpaca**: leva 4 in giornata solo con almeno 25.000 $ (regola del conto, da verificare); sotto, leva 2 (V5). Venduto allo scoperto: titoli prestabili solo (prova 7: i piccoli no; l'universo è il più scambiato). Niente forex.
* Cercato nel registro (Zarattini, Barbon, Aziz, Stocks in Play, volume relativo, rottura): 37, 38, 89, 100, 19.

## Dati
Barre da 5 minuti di Alpaca, 500 titoli più scambiati del mese prima (`dati_comuni.universo_mensile(500)`), 2016-2024, da scaricare con lo stesso codice della 97 (`prova_097/scarica.py`, qui con barre da 5 minuti; la 122 ha già barre al minuto per parte dei titoli). Barre giornaliere (`dati_comuni.giornalieri_universo`) per ATR a 14 giorni e volume medio a 14 giorni. Nessun dato dal 2025.

## Regola (V1 = l'originale dello studio)
* **Universo del giorno**: prezzo di apertura sopra 5 $; volume medio dei 14 giorni prima almeno 1.000.000; ATR a 14 giorni (giornaliero) sopra 0,50 $.
* **Volume relativo** = volume della barra 9:30-9:35 diviso la media della stessa barra nei 14 giorni prima; **titoli in gioco** = i 20 col volume relativo più alto e almeno 1,0.
* **Direzione**: prima barra al rialzo (chiusura > apertura) → solo lungo; al ribasso → solo corto; uguale → niente.
* **Entrata**: ordine stop al massimo (lungo) o al minimo (corto) della prima barra, valido dalla barra 9:35 alla barra 15:30; riempito se il prezzo lo tocca (prezzo = livello + scarto). **Stop**: 10% dell'ATR dal prezzo d'entrata, tenuto per tutta la giornata; se in una barra lo stop e il livello d'entrata sono toccati insieme, conta la perdita. **Uscita**: alla barra 15:55-16:00 (prezzo = chiusura della barra delle 15:55, ultimo prezzo prima della chiusura; scarto come sotto) o allo stop.
* **Dimensione**: ogni titolo rischia 1% del conto diviso 20 sul movimento dello stop (distanza fra entrata e stop); esposizione totale limitata a leva 4 (V5: 2); azioni intere come nella 122 (il conto è quello ipotizzato di 40.000 $ per tutte le varianti).
* **Costi**: nessuna commissione (Alpaca, `stock/README.md`). Scarto per lato: **primo passo del calcolo, prima di ogni rendimento**: misurare con le barre al minuto lo scarto di un ordine a mercato entrato alle 9:35-9:36 e di uno alle 15:55-15:56 sulla mediana dei titoli del giorno, come ha fatto la 122 per le 9:31 e le 15:58; la misura (mediana, per anno e per fascia 100 più scambiati / altri) è il costo di tutte le varianti. Se la misura non c'è: 0,02% per i 100 più scambiati e 0,05% per gli altri (README), e il risultato si riporta con il costo raddoppiato. Corti: margine come in README; prestito dei titoli non pagato (limite dichiarato).

## Le varianti (6, tutte e sole queste)
| V | Cosa cambia rispetto a V1 |
|---|---|
| V1 | l'originale: i 20 titoli, barra di 5 minuti, stop 10% ATR, uscita 15:55, leva 4 |
| V2 | solo lungo |
| V3 | 50 titoli al posto di 20 |
| V4 | barra di 15 minuti (entrata dopo le 9:45) |
| V5 | leva massima 2 (conto sotto 25.000 $) |
| V6 | entrata **a mercato alle 9:35 nella direzione della prima barra**, senza aspettare la rottura (separa «direzione» da «rottura») |
Accanto (non varianti, controlli): (a) il contrario della direzione per V1; (b) 20 titoli a caso fra quelli con volume relativo sotto 1,0 stessa regola; (c) 20 titoli a caso dell'universo; (d) V1 con costo raddoppiato.

## Misure, esame
2016-2024: annuo sul conto, discesa, Sharpe oltre i contanti, t robusto, anni non positivi, numero di operazioni l'anno, quota che raggiunge lo stop, rendimento medio per operazione contro il costo (punti base), correlazione con lo SPY. **Criterio del proprietario**: annuo sopra lo SPY (14,4%) con discesa non oltre −34%. **Esame** (`prova_001/esame.py` con `contanti=`): Sharpe, t robusto da 3, ogni anno positivo, probabilità da 0,80. Il controllo (b) e (c): V1 vale solo se batte il suo 95° percentile (200 estrazioni a caso, seme 124).
**Versione per il periodo chiuso** (fissata ora): la variante con annuo più alto che passa il criterio e il controllo (b); se nessuna, il periodo chiuso non si apre. Una volta sola.
Famiglia **«rottura dell'apertura sui titoli con volume anomalo»** (vicine 37, 38, 89, 100).

## Cosa NON prova
L'ordine stop sul demo (riempie sul prezzo medio? slittamento oltre il livello); i titoli piccoli (fuori dall'universo, dove lo studio dice il guadagno più alto e il costo più alto); i giorni di sospensione; la dimensione del conto oltre 40.000 $. Il 2025-2026 resta chiuso.

## Consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv`, `prova.py`, `scarica.py`, `VERIFICA.md` (misura dello scarto alle 9:35 e 15:55, quadratura contro un calcolo a mano di 3 giorni), serie giornaliere.

## Chiarimenti del 21 dicembre (sessione principale, prima di ogni calcolo; le domande sono in `AMBIGUITA.md`)
1. **Scarto**: «9:35-9:36» è un minuto, quindi vale una barra sola (M1 della prova 122): mezza ampiezza della barra al minuto delle 9:35 (massimo meno minimo, diviso chiusura, diviso 2), mediana per anno e per fascia di scambi, senza sottrazioni (lettura (a) della 122); lo stesso per la barra delle 15:55. Le due barre unite (M2) si scrivono accanto, solo come informazione, fuori dall'esame. Il controllo (d) raddoppia lo scarto M1. Lo scarto delle 9:35 vale per ogni entrata e per le uscite con lo stop.
2. **Tetto di leva**: le posizioni si riempiono in ordine di tempo; ogni posizione nuova prende al massimo lo spazio che resta sotto 4 × 40.000 $ (V5: 2 ×), a quote intere; l'esposizione di una posizione chiusa dallo stop non si libera nella giornata.
3. **Rischio per titolo**: 1% del conto diviso il numero dei titoli della variante (20, o 50 nella V3): il rischio totale resta 1% in tutte le varianti.
4. **Prezzo d'uscita delle 15:55**: l'ordine parte alle 15:55, quindi il prezzo è l'apertura della barra delle 15:55 (non la chiusura delle 16:00, che si avrebbe solo con l'asta), più lo scarto delle 15:55.
5. Le scelte minori di `AMBIGUITA.md` (punti 5-12) valgono come proposte.
