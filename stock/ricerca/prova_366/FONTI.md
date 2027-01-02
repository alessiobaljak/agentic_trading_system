# Fonti guardate il 2 gennaio 2027 (video, forum, blog di trader) — per le prove 366 e 367 e per la coda

Come sono state guardate: **R** = solo titolo e riassunto dato dalla ricerca sul web (il video o la pagina NON sono stati aperti); **P** = pagina aperta. I guadagni dichiarati non contano.
Nota: prima di aprire le pagine segnate P non è stato controllato il `robots.txt` del sito (una pagina sola per sito, nessuno scarico).
Doppioni: solo con `python3 -m research.src.registro --doppioni`.

| # | Come | Fonte | Indirizzo | Regola in una riga | Calcolabile? Cosa manca | Doppioni | Esito |
|---|---|---|---|---|---|---|---|
| 1 | P | T. Sykes, «morning panic pattern» (blog) | https://timothysykes.com/blog/morning-panic-pattern/ | azione salita almeno del 50% che crolla in apertura: si compra nel panico, rimbalzo del 15-30% | Sì solo fissando noi il prezzo d'ingresso: lui guarda il libro degli ordini. Mancano calo minimo, stop, orario | nessuna uguale (vicine 151, 168, 282, 305) | **scelta: 366** |
| 2 | R | T. Sykes, «dip buy morning panics» e altri articoli | https://timothysykes.com/blog/dip-buy-morning-panics/ | preferisce cali del 30-35% dopo più giorni di salita | come sopra | come sopra | 366 |
| 3 | R | StocksToTrade, «panic into gains» | https://stockstotrade.com/panic-into-gains/ | salita di 4-5 giorni, stop al minimo del giorno | manca l'ingresso | come sopra | 366 |
| 4 | R | Video «Panic Dip Buy Pattern Explained» (autore e data non letti) | https://www.youtube.com/watch?v=TANprZ7Alnw | comprare il crollo della mattina | regole non lette | come sopra | appoggio 366 |
| 5 | R | Video «Morning Flush Day Trading Strategy Explained» | https://www.youtube.com/watch?v=MGDWCz1LwOs | comprare la sfuriata di vendite all'apertura sui titoli saliti | regole non lette | come sopra | appoggio 366 |
| 6 | R | L. Williams, schema «Oops», copione TradingView | https://www.tradingview.com/script/7Gqs0Sqn-Larry-Williams-Oops-Strategy | apertura sotto il minimo di ieri: ordine d'acquisto a scatto sul minimo di ieri, fuori in chiusura | sì | forse dentro 19 (solo 30 titoli e 3 fondi); vicine 151, 354 | **scelta: 367** |
| 7 | P | Oxfordstrat, «Bull Oops Pattern» | https://oxfordstrat.com/trading-strategies/bull-oops-pattern/ | stessa entrata, uscita a n giorni, su 42 contratti a termine 1980-2011 | sì; sulle azioni non provata | come sopra | appoggio 367 |
| 8 | R | Video «Larry Williams Decades Old Trading Pattern Still Works» | https://www.youtube.com/watch?v=Gg72a9uLW08 | schema Oops | regole non lette | come sopra | appoggio 367 |
| 9 | R | Video BloodHound, «Larry Williams' Oops Setup» | https://www.youtube.com/watch?v=6ktFjFd0AD8 | come si scrive il segnale Oops su barre giornaliere | sì | come sopra | appoggio 367 |
| 10 | P | Ungeracademy, prova dell'Oops | https://ungeracademy.com/?p=7737 | pagina vuota | no | | scartata |
| 11 | P | The Chartist, «Oops pattern in sample out of sample» | https://www.thechartist.com.au/the-oops-pattern-in-sample-out-of-sample/ | non letta: il sito ha risposto 403 | | | non letta |
| 12 | P | setup4alpha, «simplest gap down reversal» | https://setup4alpha.substack.com/p/the-simplest-gap-down-reversal-trading | SPY comprato se apre sotto il minimo di ieri, fuori al primo giorno verde | sì | vicina 35, 151 | scartata: su un fondo solo, poche occasioni |
| 13 | P | financialnoob, «buy on gap» (E. Chan) | https://financialnoob.substack.com/p/buy-on-gap-strategy-and-its-performance | comprare i 10 scesi di più in apertura ma sopra la media a 20, fuori in chiusura | sì | probabile in 19/151 | scartata |
| 14 | P | Stonks Capital, «parabolic short» di Kullamägi | https://stonkscapital.substack.com/p/systemizing-kullamagis-parabolic | vendere allo scoperto dopo 3 giorni di salita verticale (piccole +300%), coprire in chiusura | in parte: stop solo in figura | nessuna uguale fra le azioni (vicina 90; 355 è crypto) | scartata: titoli difficili da prestare su Alpaca |
| 15 | P | Stockbee, «good momentum burst» | https://stockbee.blogspot.com/2016/07/guidelines-to-find-good-momentum-burst.html | non letta (errore 503); da riassunti: +4% con più scambi di ieri, tenuta 3-5 giorni | manca lo stop | nessuna (vicina 298) | **in coda** |
| 16 | P | ThePatternSite (Bulkowski), «dead cat bounce setup» | https://thepatternsite.com/DCBSetup.html | non letta (403); da riassunto: dopo un crollo del 41-46% si compra il rimbalzo con uscita a tempo | mancano i tempi | vicina 90 | **in coda** (da leggere altrove) |
| 17 | P | QuantRocket, «dead cat drop» | https://www.quantrocket.com/blog/dead-cat-bounce/ | dopo -10% vendere allo scoperto all'apertura dopo, fuori in chiusura | sì; in America la regola 201 blocca la vendita | vicina 90, 321 | scartata |
| 18 | R | Takashi Kotegawa (BNF), scostamento dalla media a 25 giorni | https://www.ebc.com/forex/takashi-kotegawa-strategy-how-to-win-big-in-the-stock-market | comprare titoli molto scambiati 20-35% sotto la media a 25 giorni | soglia scelta a occhio, uscita non detta | vicine 4, 35, 112 | scartata |
| 19 | R | IBD/O'Neil, «follow-through day» e giorni di distribuzione | https://www.luxalgo.com/library/concept/follow-through-day/ | rientro in borsa dal 4° giorno di risalita con +1,25% e più volumi; uscita con 5 giorni di vendita in 25 | soglie non ufficiali | vicine 40, 96, 125, 240 | **in coda** |
| 20 | R | N. Radge, «Weekend Trend Trader» | https://thechartist.com.au/?p=4677 | rottura settimanale del massimo, stop a scorrimento, solo con indice in salita | numeri nel libro a pagamento | vicine 111, 237 | scartata |
| 21 | R | Ross Cameron, «cinque pilastri» e «gap and go» | https://www.tradingview.com/script/mbqMf3pF-Ross-Cameron-5-Pillars-Filter | piccole 1-20 $, +10% prima dell'apertura, scambi 5 volte il solito, flottante sotto 20 milioni | manca l'uscita; serve il flottante | vicine 124, 127 | scartata |
| 22 | R | A. Kacher e G. Morales, «undercut and rally» | https://thestratlab.substack.com/p/undercut-and-rally | sotto un minimo passato e poi di nuovo sopra | definizione non meccanica | vicine 343, 354 (altro mercato) | scartata |
| 23 | R | Raschke e Connors, «turtle soup» | https://www.tradingview.com/script/LME1uK6a/ | falsa rottura del minimo di 20 giorni | sì | già fatta (354) | scartata |
| 24 | R | C. Alvarez, ordini a limite sotto la chiusura (blog e intervista) | https://alvarezquanttrading.com/blog/multi-day-limits-for-mean-reversion/ | indice di forza a 2 giorni basso, sopra media 200, limite 3,5-5% sotto, uscita col rimbalzo | sì | vicine 35, 112, 168 | scartata: molto vicina alla 35 |
| 25 | R | Kris Verma / Tradezella, vendita delle piccole salite | https://www.tradezella.com/strategies/shorting-strategy | vendere le piccole dopo la fiammata | a occhio | vicina 312 | scartata: prestito |
| 26 | R | Kyle Williams, «first red day» | https://www.chartfanatics.com/strategies/first-red-day-strategy | vendere il primo giorno rosso dopo la salita | in parte a occhio | 355 è la versione crypto | scartata: prestito |
| 27 | R | DG Trading 101 (2016), «parabolic short» | http://dgtrading101.blogspot.com/2016/09/the-infamous-parabolic-short-when-to.html | lista di controlli prima di vendere | a occhio | come sopra | scartata |
| 28 | R | Video «Buy at Close, Sell at Open» | https://www.youtube.com/watch?v=66TH7GuXk-c | comprare in chiusura, vendere in apertura | sì | già fatta (1, 6, 12) | scartata |
| 29 | R | Video su «Stocks in Play» (rottura dei primi 5 minuti) | https://www.youtube.com/watch?v=TgTNbT3VYuE | rottura dei primi 5 minuti sui titoli con più scambi | sì | già fatta (124, 127) | scartata |
| 30 | R | Video «I Backtested 500 Trading Entries (+Exits)» | https://www.youtube.com/watch?v=xTsT63b_2dc | 5 entrate per 10 uscite su 5 indici | regole non lette | | **in coda** (da aprire: prova di indicatori) |
| 31 | R | Interviste ai campioni americani degli investimenti (M. Luk, O. Kell, M. Stamatoudis) | https://www.financialwisdomtv.com/post/the-winning-stock-trading-strategy-from-the-2023-us-trading-champion | salto di almeno 5% su notizia, stop al minimo del giorno («episodic pivot») | in parte a occhio | vicine 3, 298 | scartata |
| 32 | R | Vari sul «gap» (phorosoxbeta, edgelab) | https://phorosoxbeta.substack.com/p/all-gaps-get-filled | i salti si richiudono o no | misure, non una regola | 19, 151 | scartata |
| 33 | R | Tesi di Aalto sulle fiammate delle micro società | https://aaltodoc.aalto.fi/items/5b3e64f3-8b86-4808-b9ea-1e47fd21aa24 | salto d'apertura di almeno 50%: il titolo scende in giornata (3.133 casi) | solo lato vendita | vicina 312 | scartata: prestito |
| 34 | R | Baltussen, Da, Soebhag, «End-of-Day Reversal» | https://academicweb.nd.edu/~zda/EOD.pdf | chi è sceso fino a mezz'ora dalla fine risale nell'ultima | sì | vicine 14, 19, 145 | **in coda** (è uno studio, non un video) |

## In coda (idee non scritte)
1. Stockbee «momentum burst»: manca lo stop scritto dall'autore.
2. Rimbalzo dopo un crollo di oltre il 40% (Bulkowski): servono i tempi d'uscita dalla fonte.
3. «Follow-through day» e giorni di distribuzione come interruttore della borsa.
4. Video con 500 combinazioni di entrate e uscite: da aprire e trascrivere le migliori PRIMA di guardare quali sono vincenti da noi.
5. Rovesciamento dell'ultima mezz'ora (Baltussen e altri).
