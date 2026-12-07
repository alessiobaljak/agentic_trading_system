# Prova 68c — la strategia del video sullo S&P 500 (SPY) nel periodo vero del video, con un contratto future

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo sullo SPY nel periodo del video**, committate prima del programma.

Nascono dal proprietario (7 dicembre). Prima ha mandato altre 10 immagini del video, chiedendo: «Nel tuo calcolo hai fatto 800
operazioni contro le 174 del video? Non è che stai sbagliando gli ingressi o la configurazione». Poi, alla proposta di provare lo SPY nel
2026: «Non posso procurare lo script, rifai la prova con le tue nuove considerazioni».

**È l'apertura del periodo chiuso per lo SPY**, solo per il periodo del video, decisa dal proprietario il 7 dicembre. È un'eccezione alla
sua decisione del 24 ottobre, come la 68b. Il risultato **si legge e non decide niente**: non c'è un esame. La regola sullo SPY nel
2016-2024 è già bocciata dalla prova 68.

Conta come **3 prove**: le varianti A e B sullo SPY con un contratto, più l'apertura del periodo chiuso.

## Cosa dicono le immagini nuove (lette il 7 dicembre, ingrandite)

**Lo strumento.**
* Il controllo è sui future dell'S&P 500, non su MS. I prezzi sono intorno a 7'600-7'700 («H7,608.20 L7,600.20» in alto sul grafico).
* La scheda «Prop Firm» dice «My Funded Futures, Builder 50K, 4 minis / 40 micros» e «the simulation trades the contracts your backtest
  traded». La 68b l'aveva letto male («MS» era probabilmente «MES»).

**Il periodo.**
* Sull'asse della curva si leggono «10 Feb 2026», «29 May 2026» e un terzo segno tagliato, «24». I primi due distano 108 giorni.
* Misurando le distanze sull'asse, la curva va da circa il **10 novembre 2025** a circa l'**11 settembre 2026**. Il segno «24» cade
  intorno al 24 agosto 2026, e torna.
* La 68b aveva stimato gennaio 2025 - febbraio 2026: era sbagliato.

**I numeri del video.**

| Guadagno | Netto | Operazioni | Vincenti | Sharpe | Perdita massima | Guadagni / perdite | Guadagno medio a operazione | Vincita / perdita |
|---|---|---|---|---|---|---|---|---|
| +200,1% | +20'010 dollari | 174 | 55,8% | 1,80 | 22,2% | 2,17 | +115 dollari | 1,73 |

* Altri numeri della scheda: Calmar 4,00, al massimo 5 vincite e 4 perdite di fila, commissioni 522 dollari (3 dollari a operazione).
* La simulazione della prova per il conto finanziato dice: «takes 89,4 calendar days on average (≈23,1 trading days)», dove i «trading
  days» sono i giorni con almeno un'operazione chiusa. Quindi il video opera **in circa il 26% dei giorni di calendario**, cioè **circa il
  37% delle sedute**.
* Sul periodo stimato (circa 210 sedute) fanno **circa 0,83 operazioni a seduta** e circa 2,2 nei giorni in cui opera.
* La vincita media è 382 dollari e la perdita media 221. Con un contratto ES (50 dollari a punto) sono **7,6 e 4,4 punti dell'indice**.
  Con un MES (5 dollari a punto) sarebbero 76 e 44 punti, cioè l'1% dell'indice a operazione: non torna con operazioni di pochi minuti.
  Quindi il controllo del video usa **1 contratto ES** (o 10 MES): circa 385'000 dollari di valore su un conto di 10'000, una leva di
  circa 38 volte.
* Il guadagno medio di 115 dollari è circa **3 punti base del valore a operazione**. Il +200% è questo vantaggio moltiplicato per la leva.

**Le impostazioni.**
* I grafici di esempio del trader («Mon 14 Sep '26 02:18 PM … 03:00 PM | 15 | 08:45 AM»; «… 01:00 PM | 21 | 08:45 AM Mon 21 Sep '26»)
  passano dalle 15:00 alle 8:30 del giorno dopo senza candele in mezzo. Sono **solo la seduta regolare, nell'ora di Chicago** (8:30-15:00
  = 9:30-16:00 di New York).
* Il VWAP riparte all'apertura («Anchor Period: Session», sorgente «(O + H + L + C)/4»).
* Il disegno della regola dice: «EMA crosses ABOVE VWAP → bullish regime», «first pullback after cross», «signal candle», «closes
  through EMA». È la **variante B** della prova 68.
* Le impostazioni della prova 68 erano quindi quelle giuste. Cambiano lo strumento, il periodo, la quantità e i costi.

## Sospetti e previsione, scritti prima

* Un periodo di 10 mesi scelto da chi vende la strategia: è il caso più esposto alla fortuna.
* Con le regole mostrate la prova 68 sullo SPY fa circa 2-3 operazioni a seduta, tutti i giorni, con il 30-35% di vincenti. Il video ne fa
  0,83, solo nel 37% delle sedute, con il 55,8% di vincenti. Lo script del video ha quasi certamente filtri che non mostra: orari, giorni,
  uscite o fermate. Non li cerchiamo: cercarli nel periodo del video sarebbe adattarsi ai suoi numeri.
* **Previsione**: nel periodo del video la regola mostrata sullo SPY fa 450-650 operazioni, con il 25-35% di vincenti e fra −0,5 e +0,5
  punti base a operazione prima dei costi; con i costi di un future perde; niente vicino al +200%.

## La regola

**Identica alla prova 68, varianti A e B**, con le ambiguità chiuse là (`P068_ema9_vwap_3_minuti.md`, `AMBIGUITA` di `p068.py` e di
`p068b.py`):
* candele da 3 minuti, solo la seduta regolare;
* la media esponenziale a 9 sulla chiusura, che continua da un giorno all'altro;
* il VWAP della seduta su ohlc4;
* ordini all'apertura del minuto dopo;
* uscita alla chiusura della prima candela dall'altra parte della media;
* tutto chiuso all'asta di chiusura.

**Lo strumento.** Lo SPY, che segue il future dell'S&P 500 (lo SPY vale circa un decimo dell'indice). Prezzi delle barre al minuto di
Alpaca, non rettificati: le posizioni non passano mai la notte, quindi i dividendi non contano.

**La quantità.**
* Ogni operazione compra o vende **500 quote SPY**, l'equivalente di 1 contratto ES (50 dollari per punto dell'indice).
* Quantità fissa, come nel video («the contracts your backtest traded»).
* Il conto parte da **10'000 dollari** e somma il netto in dollari di ogni operazione.
* Se il conto arriva a zero o sotto, si ferma lì: nessuna operazione dopo, e si scrive il giorno.

**I costi, quattro versioni da leggere una accanto all'altra:**

| Versione | Costo a operazione (andata e ritorno) |
|---|---|
| Senza costi | — |
| Quelli del video | 3 dollari (522 dollari / 174 operazioni), nessuno slittamento |
| Quelli di un future ES | 2,25 dollari per lato fra commissioni e tasse, più mezzo tick per lato (0,125 punti × 50 = 6,25 dollari): **17 dollari** |
| Quelli dello SPY (prova 68, su 500 quote) | come la prova 68: metà scarto misurato, slittamento 0,5 punti base, commissioni di Interactive Brokers «fisso» |

## I periodi

1. **Il periodo del video: dal 10 novembre 2025 all'11 settembre 2026** (sedute comprese).
   * È l'apertura del periodo chiuso, solo per lo SPY: si apre una volta.
   * La media esponenziale si scalda sulle candele dal 1° ottobre 2025.
   * Anche la parte fra le due date leggibili, **dal 10 febbraio al 29 maggio 2026**.
2. **I giorni nuovi: dal 1° ottobre 2026 all'ultima seduta chiusa prima del calcolo.**
3. **Il 2016-2024, da leggere**: è il passato già usato dalla prova 68 per lo SPY, guardato qui con un contratto.

## Cosa si calcola

**Nei periodi 1 e 2, per A e B e per ciascuna versione dei costi:**
* la stessa tabella del video, con il conto da 10'000 dollari: guadagno, netto, operazioni, vincenti, Sharpe alla maniera di TradingView
  (`sharpe_tradingview` della 68b), perdita massima, guadagni diviso perdite, guadagno medio a operazione, vincita media diviso perdita
  media, il più lungo filo di vincite e di perdite, i costi pagati;
* il giorno in cui il conto si ferma, se si ferma.

**Solo senza costi (sono letture della regola, non del conto):**
* operazioni per seduta, e quota delle sedute con almeno un'operazione (video: circa 0,83 e 37%);
* vincita media e perdita media in punti dell'indice (lo SPY per 10; video: 7,6 e 4,4);
* il guadagno medio a operazione in punti base, con il suo t;
* comprate contro vendute;
* per ora del giorno: la prima ora, la metà giornata, l'ultima ora;
* per mese.

**Accanto:**
* tenere lo SPY sugli stessi giorni;
* la leva che servirebbe per arrivare al +200,1% con il guadagno senza costi (`leva_necessaria` della 68b): è solo un conto.

**Nel periodo 3, per A e B e per ogni anno:**
* operazioni per seduta, vincenti, punti base medi a operazione prima dei costi e il loro t;
* dollari per un contratto senza costi e con i costi di un future ES.
* Senza il conto da 10'000 (in nove anni un conto fisso si sarebbe fermato presto).
* Serve a dire se il periodo del video è diverso dal passato.

## Cosa vuol dire il risultato (scritto prima)

* **Se nel periodo del video la regola mostrata guadagna prima dei costi con un t di almeno 2 a operazione**, si scrive un'idea nuova
  («la regola del video funziona nel 2026, non prima») da provare solo sui giorni in avanti. Il periodo del video, già usato, non conferma
  niente.
* **Altrimenti**, la conclusione è che i numeri del video non vengono dalle regole mostrate. Lo strumento, il periodo e le impostazioni
  ora sono quelli del video.
* In nessun caso la prova entra nella miscela o sul demo: non c'è un esame.
