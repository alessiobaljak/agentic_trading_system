# Prova 310 — la rottura dell'escursione di ieri, in giornata, solo in acquisto (idea 340)

Regole scritte il 29 dicembre 2026 da strategy-scout (giro delle 20:17), rilette e adottate dalla sessione principale **prima di ogni calcolo**. La esegue strategy-researcher, il
giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Fonte e perché
* Larry Williams, «Long-Term Secrets to Short-Term Trading» (1999), rottura della volatilità; Toby Crabel (1990), rottura dall'apertura.
  Molto usata dai trader coreani su Upbit («변동성 돌파 전략»: apertura + 0,5 × escursione di ieri, uscita all'apertura dopo, spesso con
  la media a 5 giorni): https://algolab.co.kr/blog/upbit-trading-bot-python-30min ,
  https://tvextbot.github.io/posts/strategies/indicator_vbi/ ; video (visto solo il titolo, non le regole):
  https://www.youtube.com/watch?v=JbmD7sFqRXI
* Meccanismo da provare: una salita insolita nella giornata costringe chi è venduto a ricomprare e richiama chi compra in ritardo,
  quindi continua fino a sera. Guadagna quando il mercato sale; nei mesi di discesa compra poco e perde le spese sulle false rotture.
* **Vista esterna, da dichiarare**: nella ricerca web è comparso il riassunto di un risultato di un privato sul Bitcoin in won, 2018-2026
  (rende meno del tenere la moneta, spese molto alte): https://github.com/ldhbenecia/orbit/pull/6 . I numeri delle regole (0,5 e 5
  giorni) sono quelli standard e non sono stati scelti guardandolo. Abbassa la stima di riuscita.

## Parenti (solo nomi) e domanda diversa
Prova 306 (ordini d'acquisto a scatto molto sopra il prezzo), prova 34 (rottura di Donchian), prova 102 (momento in giornata),
prova 108 (scalping con indicatori), prova 184 (tendenza a più orizzonti). Qui la domanda è: una rottura **piccola, misurata sull'escursione
di ieri**, sulle monete più scambiate, tenuta solo fino a fine giornata, continua abbastanza da pagare le spese?

## Dati e universo
`research/src/vault.py`, `pannello_sviluppo()` (candele giornaliere dei perpetui di Binance, ora UTC, e funding). Ogni giorno t:
le 20 monete con il volume medio in USDT più alto nei 30 giorni fino a t−1 (servono tutti i 30), tolti `non_monete`, stablecoin,
`BTCDOMUSDT` e `DEFIUSDT`.

## Segnale ed esecuzione
* All'apertura del giorno t (00:00 UTC) si conosce la soglia `apertura[t] + 0,5 × (massimo[t−1] − minimo[t−1])`: è un ordine d'acquisto
  a scatto messo allora. Se `massimo[t] ≥ soglia` si compra **alla soglia**, a mercato. Una sola entrata per moneta al giorno.
* Uscita all'apertura del giorno t+1, a mercato. Se la moneta non ha il giorno dopo, alla chiusura di t. Nessuno stop.
* Costi: 0,05% a mercato per lato; scarto 0,01% per lato su BTC, ETH e SOL, 0,02% sulle altre.
* Funding: tutto quello del giorno t del pannello (approssimazione dichiarata: parte può cadere prima dell'entrata). Il ricercatore
  controlla che cosa contiene la colonna prima del calcolo.
* Colonna severa, non ufficiale: scarto d'entrata di 0,10% (lo scatto si riempie peggio della soglia) e solo il funding che si paga.

## Varianti (tre, fisse)
* **A**: le 20 monete, ciascuna 1/20 del capitale (leva al massimo 1; i posti senza rottura restano fermi).
* **B**: come A, ma l'ordine si mette solo se `chiusura[t−1]` è sopra la media delle 5 chiusure fino a t−1.
* **C**: solo BTC ed ETH, metà capitale ciascuno, con il filtro di B (le monete dove le spese e il riempimento pesano meno).

## Casi contati (solo conteggi, 2021-2024)
Entrate sulle 20 monete: A 2.972 / 2.691 / 2.955 / 2.959; B 1.598 / 1.226 / 1.517 / 1.499. BTC ed ETH con filtro: 171 / 135 / 162 / 171.
Sono circa 145 entrate l'anno per posto in A: le spese valgono circa 20 punti l'anno sul capitale, da superare prima di guadagnare.

## Esame
Sviluppo 1° gennaio 2021 - 31 dicembre 2024, serie giornaliera netta, `controlla_serie`. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno
positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie della strategia. La regola di prima accanto, come
numero non ufficiale. Si riportano tutte e tre.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame passato e PASS del revisore, con lo stesso codice. Passa se, per la variante che ha passato (se più di una,
quella con il t più alto nello sviluppo, scritta prima di aprire): netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei
due insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentodecima.py`, `RISULTATI_TRECENTODECIMA.md` (per variante e per anno: netto, lordo, spese, funding, t, probabilità, numero di
entrate, peggiore discesa, colonna severa), registrazione delle tre varianti in `research/trials/`.
