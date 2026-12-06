# Prova 68b — la strategia del video su Morgan Stanley (MS): il 2016-2024, il periodo del video e i giorni nuovi

Regole scritte il 6 dicembre 2026 **dopo il risultato della prova 68 e prima di qualsiasi calcolo su MS**, committate prima del
programma. Nascono dalla domanda del proprietario (6 dicembre, con tre immagini del video di «algo.jan»): «EMA era da configurare come
lunghezza a 9 e il campo source con close, questi sono indicatori di TradingView, li hai configurati così? Lui dal video dice di aver
provato MS come stock».

Il proprietario ha anche deciso, lo stesso giorno: **«Sì, rifai anche il periodo del video»**, cioè il periodo chiuso si apre solo per MS
e solo per controllare il video. È un'eccezione alla sua decisione del 24 ottobre, secondo cui le regole in giornata che seguono il
movimento non riusano il periodo chiuso. Il risultato si legge e **non decide niente**.

Conta come **5 prove**: due varianti, ciascuna da sola e per la miscela, più l'apertura del periodo chiuso. Valgono le regole di
`METODO.md` e quelle della prova 68.

## Perché

Il video mostra un controllo sul passato fatto su MS (seconda immagine):

| Guadagno | Netto | Operazioni | Vincenti | Sharpe | Perdita massima | Guadagni / perdite |
|---|---|---|---|---|---|---|
| +200,1% | +20'010 dollari | 174 | 55,8% | 1,80 | 22,2% | 2,17 |

* In media si vincono 382 dollari e se ne perdono 221.
* Le commissioni sono 522 dollari, comprese nel netto.
* L'asse del grafico va all'incirca dal gennaio 2025 al febbraio 2026: si leggono «28 May 2025» e «15 Oct 2025», e il terzo segno,
  tagliato, comincia con «10 F».

La prova 68 ha provato la stessa regola su quattro fondi degli indici e sulle 10 azioni più scambiate, non su MS.

**Sospetti, scritti prima.**
* Un titolo solo e circa 13 mesi scelti da chi presenta la strategia: è il caso più esposto alla fortuna. Uno Sharpe di 1,80 su poco più
  di un anno ha un t intorno a 2, prima di contare i titoli e i periodi provati e non mostrati.
* +200% in 13 mesi su un'azione salita circa del 30% non si fa senza leva o senza opzioni. Il video non dice quale.
* Il 55,8% di vincenti è molto sopra quello della prova 68 (30-35%): il video potrebbe usare filtri o uscite che non mostra.

## Le impostazioni (le stesse di TradingView, come le ha scritte il proprietario)

* **Le candele**: da 3 minuti, solo la seduta regolare (dalle 9:30 alla chiusura), come nella prova 68.
* **La media esponenziale**: lunghezza 9, sorgente la chiusura.
  * È la `ta.ema(close, 9)` di TradingView: α = 2 / (9 + 1), parte dal primo valore e continua da un giorno all'altro.
* **Il VWAP**: ancorato alla seduta, sorgente (apertura + massimo + minimo + chiusura) / 4, cioè «ohlc4».
  * Il VWAP di TradingView di serie usa (massimo + minimo + chiusura) / 3; il proprietario ha scritto ohlc4.
  * **Da leggere accanto**: la stessa prova con il VWAP su (massimo + minimo + chiusura) / 3, per vedere se cambia qualcosa. Non decide.

## La regola

Identica alla prova 68, varianti A e B, con le sue ambiguità chiuse (`P068_ema9_vwap_3_minuti.md` e la costante `AMBIGUITA` di
`p068.py`):
* gli ingressi;
* l'uscita alla chiusura della prima candela dall'altra parte della media;
* tutto chiuso all'asta di chiusura;
* gli ordini all'apertura del minuto dopo;
* i contanti al tasso dei buoni del Tesoro.

**Cosa cambia: il titolo.** Solo MS, con tutto il conto: ogni posizione vale il 98% del conto, 100'000 dollari all'inizio.

**I costi**:
* metà dello scarto di MS: dalle misure della prova 23 (`dati/ESITO_CONTROLLI_UNIVERSO.md`) se c'è, altrimenti misurato come IWM e DIA
  nella prova 68;
* lo slittamento di 0,5 punti base;
* le commissioni di Interactive Brokers «fisso»;
* la versione con i costi doppi.

## I tre periodi

1. **Decide: dal 1° febbraio 2016 al 31 dicembre 2024**, con l'esame della prova 68:
   * da sola: Sharpe oltre i contanti con i costi più alto del tenere lo SPY, Sharpe corretto ≥ 0,80, costi doppi sopra zero, 60% dei
     trimestri;
   * per la miscela: costi doppi sopra zero, correlazione sotto 0,3, miscela nuova più alta, t almeno 1,3 anche senza marzo 2020, 80%
     dei campionamenti.
2. **Il periodo del video, da leggere e basta: dal 2 gennaio 2025 al 27 febbraio 2026** (l'asse del video stimato come sopra).
   * Si calcolano gli stessi numeri del video, con un conto di **10'000 dollari** (il video ha +20'010 dollari netti per +200,1%) e
     senza leva: guadagno, netto, operazioni, vincenti, Sharpe, perdita massima, guadagni diviso perdite, vincita e perdita media,
     commissioni.
   * Accanto, il tenere MS e lo SPY sugli stessi giorni.
   * La stessa tabella anche dal 28 maggio al 15 ottobre 2025, le due date leggibili.
   * È l'apertura del periodo chiuso, solo per MS, decisa dal proprietario il 6 dicembre: si apre una volta.
3. **I giorni nuovi, da leggere: dal 1° ottobre 2026 all'ultima seduta chiusa prima del calcolo.** Gli stessi numeri del punto 2.

## Da leggere accanto (non cambiano l'esito)

Le stesse letture della prova 68:
* operazioni al giorno, vincenti e guadagno medio per operazione prima dei costi, con il suo t;
* comprate contro vendute, per anno, per ora del giorno, il 2020 e il 2022;
* i costi pagati;
* le uscite sulla media e quelle alla chiusura del giorno.

In più:
* il VWAP su (massimo + minimo + chiusura) / 3;
* **la leva che servirebbe** per fare il +200,1% del video con il guadagno senza leva che esce nel periodo del video. È solo un conto,
  non una regola.

**Se passa uno dei due esami del 2016-2024:** revisore separato. La conferma viene solo dai giorni in avanti: il periodo chiuso è già
usato qui per il controllo del video.
