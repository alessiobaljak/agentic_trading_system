# Prova 35: il ritorno alla media con le regole dei libri e dei video (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Idea da **video, libri e studio**. Video trovati il 13 dicembre 2026 (`stock/fonti/video_youtube.md`): «I Backtested Every SPY Mean-Reversion Strategy. Here's What Survived.»
(`youtube.com/watch?v=7G8HOUttqIw`), «3 RSI Trading Strategies (Backtested with 30 Years of Data)» (`watch?v=s4xx_9L_uEY`), «Trading System Backtest: 30 Mean Reversion Exits»
(`watch?v=wwaXyR1NaQU`): regole pubbliche, risultati dichiarati da chi parla (non contano). Libri e studi: Connors e Alvarez 2009, «Short Term Trading Strategies That Work»
(RSI a 2 giorni sopra la media di 200 giorni); Pagonidis 2013-2014, «The IBS Effect: Mean Reversion in Equity ETFs» (NAAIM; da ricontrollare l'anno e l'editore); Nagel 2012, «Evaporating
Liquidity», Review of Financial Studies 25(7) (chi offre liquidità dopo i ribassi è pagato, più forte quando la paura è alta); Lehmann 1990 e Jegadeesh 1990 (ritorno dei rendimenti a breve).
Chi perde dall'altra parte: chi vende per paura o per obbligo alla chiusura; chi compra il giorno dopo è pagato per la liquidità.
**Cosa c'è già nel registro**: la prova 18 ha il rimbalzo a 1-10 giorni **fra azioni** (rendimento) e la prova 4 il rimbalzo della settimana; la prova 28 il rimbalzo **fra paesi**; la
prova 19 le rotture e le falsi rotture in giornata. **Non** c'è: la posizione della chiusura dentro la barra (IBS), né l'RSI a 2 giorni con il filtro della media di 200 giorni, né
l'esame sui fondi grandi con l'entrata all'**apertura** del giorno dopo. Il motivo per riprovare: i video dicono che sul 2000-2024 ci sono risultati dichiarati diversi; i dati sono nostri (1999-2024 per i fondi), 
i costi sono nostri. Probabilità bassa: il guadagno pubblicato su SPY è molto più basso dopo il 2013.

## Dati
Fondi: Yahoo giornaliere (apertura, massimo, minimo, chiusura) dal 2000 (SPY da `dati/SPY.csv`, QQQ da `dati/QQQ.csv`, IWM da scaricare, **1 chiamata**). Azioni (famiglia C):
`dati/giornalieri_universo_500.csv.gz` (barre Alpaca 2016-2024, già in casa). Prezzi per i segnali e per le operazioni: i prezzi di apertura e di chiusura aggiustati con lo stesso fattore
(rapporto Adj Close / Close del giorno).

## Segnali e operatività
Segnale con le barre fino alla chiusura del giorno t; **ordine all'apertura di t+1** (primo prezzo del giorno dopo; mai alla chiusura di t, che non si conosce prima di chiudere).
* **A IBS sui fondi**: IBS(t) = (chiusura − minimo) / (massimo − minimo) (se massimo = minimo il giorno non conta). Se IBS(t) < soglia (0,10 o 0,20): comprato all'apertura di t+1;
  venduto alla chiusura di t+U, U ∈ {1, 2}. Fondi SPY, QQQ, IWM, ognuno da solo, capitale intero. 12 varianti.
* **B RSI a 2 giorni sui fondi**: RSI(2) di Wilder (media mobile esponenziale con alfa = 1/2 dei rialzi e dei ribassi, partenza con 10 giorni). Se RSI2(t) < soglia (5 o 10) **e** chiusura(t) >
  media semplice di 200 giorni: comprato all'apertura di t+1; venduto alla chiusura del primo giorno in cui la chiusura supera la media di 5 giorni (fra t+1 e t+10, altrimenti alla chiusura di t+10). Nessuna
  nuova entrata mentre si è in posizione. 6 varianti.
* **C IBS fra azioni** (500 dell'universo del mese; prezzo non aggiustato almeno 5 $): ogni giorno t, il 10% con IBS più basso (almeno 50 titoli), pesi uguali, comprati all'apertura di t+1 e venduti
  alla chiusura di t+1; coperti con lo SPY venduto per lo stesso importo (in pari). Filtro: solo titoli con chiusura sopra la media di 200 giorni, oppure nessun filtro. 2 varianti.
Totale **20 varianti** in 3 famiglie (`griglia.py`). Nessun'altra scelta (né altre soglie né altre uscite).

## Costi
Fondi: 0,01% per lato (come la prova 28) **più** lo scarto dell'asta d'apertura: 0,01% per lato (stima; se `prova_030/risultati/costi_per_fascia.csv` esiste prima del calcolo, **seconda lettura**
con i costi misurati per il momento «apertura»). Azioni (C): come la prova 18 (0,02% e 0,05%) più 0,05% di scarto d'apertura per lato; tassa SEC sulle vendite; prestito del 3% sulla gamba venduta. Il costo è
alto perché si opera ogni giorno: si scrive il costo medio per giorno e per operazione accanto allo Sharpe senza costi.

## Periodo
Fondi (A e B): dal 3 gennaio 2000 al 31 dicembre 2024 (IWM dal 2000, QQQ dal 1999). Azioni (C): dal 2 maggio 2016 al 31 dicembre 2024 (come le prove 18-31, con 63 giorni di storia per la media). Il 2025-2026 non si guarda.

## L'esame
Come la prova 18: `prova_001/esame.py` (battere lo SPY a probabilità 0,80) con lo sconto **N = 20** in 3 famiglie, ogni anno positivo, t robusto almeno 3. Per A e B (lunghe, in posizione solo per pochi giorni
l'anno) non si chiede il beta fra −0,3 e +0,3 (beta sempre sopra zero e piccolo per costruzione); per C sì. **Condizione in più per A e B**: la variante deve avere almeno 200 operazioni nei 25 anni (sotto, poco
materiale, non candidata). Accanto: numero di operazioni, giorni in posizione, rendimento medio per operazione contro il costo, Sharpe senza costi, e **il rendimento nei soli anni 2013-2024** (per vedere se
il vantaggio pubblicato è sparito dopo la pubblicazione). Candidate → backtest-auditor → periodo chiuso (`stock/VAULT.md`), una volta sola.

## Cosa si consegna
`griglia.py`, `scarica.py` (IWM), `prova.py` (con un test: nessun segnale usa la barra di t+1), `RISULTATI.md` con la tabella delle 20 varianti per Sharpe netto, le candidate, la distribuzione degli Sharpe.
