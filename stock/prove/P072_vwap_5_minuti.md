# Prova 72 — il prezzo contro il VWAP sulle candele da 5 minuti (Zarattini e Aziz, SSRN 2023, la scala proposta dallo studio)

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo**, committate prima del programma.

È l'idea **I115** della coda, nata dalla prova 71. Conta come **4 prove**: due fondi (QQQ e SPY), ciascuno da solo e per la miscela.
Valgono le regole di `METODO.md`.

## Perché

* **La prova 71** (`prove/P071_risultati.md`) ha rifatto lo studio di Zarattini e Aziz (SSRN 4631351) quasi uguale prima dei costi
  e ha trovato, nel 2016-2024, un vantaggio vero ma piccolo: +0,65 punti base a operazione su QQQ (t 4,72) e +0,20 sullo SPY (t 2,03),
  con 15,6 e 16,9 giri al giorno. I costi veri (1,34 e 1,06 punti base per lato) lo azzerano.
* **Lo studio stesso propone la scala più lunga**: «a trader could implement the same strategy using a different timeframe, for
  example using 5-minutes candles», e avverte che commissioni più alte la rovinano. La scala non è scelta da noi sui dati.
* **Per vivere** servono molti meno giri con lo stesso guadagno per giro, o un guadagno a operazione oltre circa 2,7 punti base su
  QQQ (due lati di costi).

**Sospetti, scritti prima.**
* La misura «sopra contro sotto» della prova 71 è sul minuto dopo: è un effetto di microstruttura e può sparire su 5 minuti.
* La prova 68 (media a 9 contro il VWAP su candele da 3 minuti) non aveva vantaggio prima dei costi, nemmeno su QQQ.
* Ogni scala provata si conta: questa è la seconda della famiglia «prezzo contro VWAP» dopo la 71 (e la terza con la 68).

**La previsione, scritta prima** (stima, non misura): su QQQ circa 4-6 giri al giorno; guadagno a operazione prima dei costi fra 0 e
2 punti base; con i costi negativa. Probabilità di passare l'esame da sola: sotto il 10%.

## La regola (quella della prova 71, con le candele da 5 minuti)

**Le candele.**
* Da 5 minuti, solo la seduta regolare, fatte dalle candele da 1 minuto: la prima va dalle 9:30 alle 9:35, poi 9:35-9:40 e così via
  fino alla chiusura, compresi i giorni a chiusura anticipata (alle 13:00 l'ultima è 12:55-13:00).
* Apertura della candela da 5 minuti = apertura del suo primo minuto presente; chiusura = chiusura del suo ultimo minuto presente;
  massimo e minimo i più estremi; volume la somma.
* Un blocco di 5 minuti senza nessun minuto non fa candela.

**Il VWAP.**
* Lo stesso calcolo dello studio, sulle candele da 5 minuti: la somma di (massimo + minimo + chiusura)/3 × volume, divisa per la somma
  dei volumi, dalla prima candela della seduta fino a quella appena chiusa.
* Senza pre-mercato.

**L'ingresso.**
* Alla chiusura della prima candela (9:30-9:35) si confronta la sua chiusura con il VWAP calcolato su di lei.
* Chiusura sopra: comprati. Sotto: venduti.
* L'ordine si esegue all'apertura della candela delle 9:35.

**Il giro.**
* Quando una candela da 5 minuti chiude dall'altra parte del VWAP, si chiude e si gira all'apertura della candela dopo.
* Una chiusura uguale al VWAP non cambia niente.

**La fine.**
* All'asta di chiusura si chiude tutto: niente posizioni la notte.
* Un giro segnato dall'ultima candela prima della chiusura non si fa.

**Quanto.** Tutto il conto, senza leva (98% del valore, come le prove in giornata). La vendita allo scoperto in giornata non paga
prestito.

**I costi, come le prove 68 e 71:**
* metà dello scarto misurato di QQQ e SPY;
* slittamento di 0,5 punti base;
* commissioni di Interactive Brokers «fisso»;
* la versione con i costi doppi.

Un giro costa due volte: chiusura e apertura.

**Tutto il resto** (dati, controllo dei giorni completi, asta, tassi dei contanti, esame) come la prova 71, con le sue ambiguità
chiuse (`prove/p071.py`, `AMBIGUITA`). Il controllo dello studio (QQQ 2018 - set 2023 con i suoi costi) non si rifà: lo studio non dà
numeri per i 5 minuti.

## I periodi

* **Decide: dal 1° febbraio 2016 al 31 dicembre 2024.**
* Il periodo chiuso (2025 - settembre 2026) non si usa.

## L'esame (uguale alla prova 71)

**Da sola**, per QQQ e per lo SPY:
* Sharpe oltre i contanti con i costi più alto del tenere lo SPY;
* Sharpe corretto almeno 0,80, con tutte le serie del conto (la regola delle prove perdenti fuori dalla varianza);
* costi doppi sopra zero;
* il 60% dei trimestri positivo.

**Per la miscela:**
* Sharpe sopra zero anche con i costi doppi;
* correlazione sotto 0,3;
* la miscela nuova (tre quarti la miscela, un quarto la prova) con lo Sharpe più alto;
* t della parte almeno 1,3, anche senza marzo 2020;
* l'80% dei campionamenti.

## Da leggere accanto (non cambiano l'esito)

* **La misura dello studio sui 5 minuti:** la quota delle candele che chiudono sopra il VWAP; la somma delle variazioni della
  candela dopo, sopra e sotto, in dollari per azione e in punti base; per anno, su QQQ e SPY.
* Giri al giorno, vincenti, guadagno medio a operazione prima dei costi in punti base e il suo t, **accanto agli stessi numeri della
  prova 71** (1 minuto).
* Comprate contro vendute, per anno, il 2020 e il 2022, i costi pagati.
* La correlazione con le prove 68 e 71.

**Se passa:** revisore separato senza il risultato atteso, poi i giorni in avanti (la famiglia della prova 68 ha aperto il periodo
chiuso solo per lo SPY nel periodo del video, prova 68c; per QQQ il periodo chiuso si apre una volta).
