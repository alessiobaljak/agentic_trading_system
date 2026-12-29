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

## Chiuso prima del calcolo (29 dicembre 2026; verifica in `verifica_trecentodecima.md`, nessun rendimento guardato)
1. I 30 giorni sono giorni con volume sopra zero. Escursione di ieri zero o mancante: nessun ordine.
2. Buchi del pannello (26-28 febbraio e 1-2 aprile 2022, 48-49 monete; backlog P60 e P65): si calcola con il pannello com'è e si dichiara.
3. Comprato se `massimo ≥ soglia × (1 − 1e-9)`. Moneta scelta senza candela del giorno: posto fermo, nessuna sostituta.
4. Il 31 dicembre 2024 si esce alla chiusura di quel giorno: niente prezzi del periodo chiuso.
5. Esame sulle settimane composte dal 4 gennaio 2021 al 29 dicembre 2024 (208); la settimana del 30 dicembre 2024 resta fuori. I risultati anno per anno sono sull'anno intero.
6. Funding: resta tutto quello del giorno. Colonna severa: solo il funding che si paga (`max(somma del giorno, 0)`) e scarto d'entrata 0,10% al posto di 0,01% o 0,02%. **Se una variante passa l'esame ma è negativa nella colonna severa, si dice subito**: il funding incassato prima dell'entrata non è guadagno vero.
7. Spese sul nozionale vero, peso fisso 1/20 (C: 1/2), conto composto ogni giorno, uscita e nuova entrata lo stesso giorno con spese piene, volume medio = media aritmetica, la media delle 5 chiusure di B e C comprende quella di t−1.
8. Dell'esame si stampano e si salvano solo le voci della prova 310.
* **Conteggi fissati** (2021 / 2022 / 2023 / 2024): A 2.972 / 2.695 / 2.955 / 2.959; B 1.598 / 1.228 / 1.517 / 1.499; C 171 / 135 / 162 / 171. Correggono quelli dello scout per il 2022 (2.691 e 1.226, non riprodotti).
* **Cancello**: conteggi identici a questi; ogni anno almeno 2.000 acquisti in A, 900 in B, 100 in C; Bitcoin ed Ether senza buchi; niente oltre il 2024.
* **Correzione dei conteggi (29 dicembre 2026, prima di ogni rendimento)**: il cancello si è fermato perché i conteggi fissati erano stati fatti senza la tolleranza della regola 3. Vale la regola 3. Conteggi: A 2.972 / 2.695 / **2.958** / **2.960**; B 1.598 / 1.228 / **1.518** / 1.499; C identica. Il primo giro (nessun numero calcolato) resta scritto nel registro delle varianti come «non eseguita».
