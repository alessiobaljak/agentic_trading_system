# Prova 38: gli schemi giornalieri dello scanner della skill, così come sono (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Il proprietario: «continua con le prove della skill». La prova 37 rifà la rottura del primo quarto d'ora; questa rifà gli altri cinque
schemi dello scanner (`.claude/skills/trader-scanner/SKILL.md` e `scan.py`, «pre-market scan»), con la catena della skill dopo: entrata con
`trader-entry` sul livello dello schema, uscita con `trader-exit`, grandezza con `trader-budget`, limiti con `trader-risk` (valori di serie,
come la prova 37).

## Gli schemi (definizioni dello scanner, sulle chiusure giornaliere)
* `breakout_20d`: l'ultima chiusura è sopra tutte le chiusure delle 20 sedute prima.
* `bull_flag`: su più del 10% nelle 10 sedute prima delle ultime 5, poi le ultime 5 chiusure dentro un intervallo del 5%.
* `reclaim_ma20`: la chiusura di ieri era sotto la sua media di 20 giorni, l'ultima è sopra.
* `oversold`: RSI a 14 giorni (Wilder) sotto 30.
* `oversold_bounce`: RSI 14 sotto 30 ieri e oggi chiusura in salita.
Filtri dello scanner: prezzo almeno 5 $; elenco ordinato per dollari scambiati (prezzo × volume), il più scambiato prima.

## Dati
Titoli: le 500 azioni dell'universo `dati_comuni.universo_mensile(500)` (lo scanner ne guarda circa 6.000 da Nasdaq Trader: limite
dichiarato). Giornalieri: `giornalieri_universo(500)`; minuti: Alpaca (come la prova 37; quelli già scaricati si riusano), solo per i titoli
e i giorni con un segnale. 2016-2024, `vault.py`.

## La catena (come la prova 37)
Lo scanner gira sulla chiusura del giorno t; il giorno t+1 si guardano, in ordine di dollari scambiati, i titoli segnalati. **Entrata**
(`trader-entry` con il livello): per `breakout_20d` e `bull_flag` il livello è la chiusura più alta delle 20 sedute fino a t (per la
bandiera: il massimo delle 5 chiusure della bandiera); per `reclaim_ma20` la media di 20 giorni di t; per `oversold` e `oversold_bounce` il
massimo dell'intervallo dei primi 15 minuti di t+1 (la skill non dà un livello per questi: si usa la sua entrata di serie). Entrata alla
prima barra da 5 minuti chiusa sopra il livello fra le 09:45 e le 15:30, al prezzo d'apertura del minuto dopo. **Uscita** (`trader-exit`):
stop di serie per una rottura = metà dell'intervallo d'apertura, arrotondata per difetto; se lo stop è uguale o sopra l'entrata, niente
trade (rifiuto della skill); obiettivo 2R; chiusura alle 15:55. **Grandezza e limiti**: conto 5.000 $, rischio 50 $ a trade, ordine
massimo 4.000 $, posizione massima 75%, riserva 10%, al massimo 3 trade al giorno (i primi segnali in ordine di tempo), perdita massima
del giorno 150 $. Costi: 0,02% per lato, tasse SEC e FINRA.

## Le varianti (tutte e sole queste, 5): una per schema. Una sesta riga, «tutti gli schemi insieme» (stessi limiti del giorno), solo
per capire, contata come variante (N = 6).

## L'esame
Come la prova 37: `esame.py` con lo SPY a 0,80, sconto N = 6 (accanto N = 6 + 4 + 48). Accanto: trade, quota vinti, R medio, quota di
giorni in guadagno.

## Il periodo chiuso
Regola di base di `stock/VAULT.md`.
