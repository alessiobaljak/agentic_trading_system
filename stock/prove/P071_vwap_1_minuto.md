# Prova 71 — il prezzo contro il VWAP sulle candele da 1 minuto (Zarattini e Aziz, SSRN 2023)

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo**, committate prima del programma.

Nasce dalla domanda del proprietario: «Hai mai sentito del social science research network?». Lo studio della rete SSRN più vicino alla
strategia del video (prove 68, 68b e 68c) è Zarattini e Aziz, «Volume Weighted Average Price (VWAP): The Holy Grail for Day Trading
Systems», SSRN 4631351, 13 novembre 2023. È l'idea **I114** della coda.

Conta come **4 prove**: due fondi (QQQ e SPY), ciascuno da solo e per la miscela. Valgono le regole di `METODO.md`.

## Perché

Cosa dice lo studio (letto dal testo il 7 dicembre):
* **Dati e periodo:** QQQ dal 2 gennaio 2018 al 28 settembre 2023, candele da 1 minuto, solo la seduta regolare.
* **Una misura semplice:**
  * il 56% delle candele da 1 minuto chiude sopra il VWAP;
  * sommando le variazioni da un minuto all'altro, QQQ sale di circa 320 dollari nei minuti dopo una chiusura sopra il VWAP e scende di
    circa 280 dollari in quelli dopo una chiusura sotto.
  * Chi compra sopra e vende sotto prende entrambi.
* **La regola:**
  * alle 9:31, finita la prima candela, si entra comprati se il prezzo è sopra il VWAP e venduti se è sotto;
  * si gira la posizione quando una candela da 1 minuto chiude dall'altra parte del VWAP, all'apertura della candela dopo;
  * si chiude tutto alle 16:00;
  * sempre dentro, tutto il capitale, senza leva.
* **I costi dello studio:** commissioni di 0,0005 dollari per azione, nessuno slittamento.
* **I risultati dichiarati** (QQQ, da 25'000 dollari):

  | | Guadagno totale | All'anno | Volatilità | Sharpe | Perdita massima |
  |---|---|---|---|---|---|
  | La regola | +671% | 43% | 18% | 2,1 | 9,4% |
  | Tenere QQQ | +126% | 15% | 25% | 0,7 | 35,6% |

  Alfa del 38% l'anno, t sopra 5. Con TQQQ (QQQ con leva 3) +8'242%.

**Sospetti, scritti prima.**
* **I costi.** 0,0005 dollari per azione è un decimo della tariffa «fissa» di Interactive Brokers (0,005), senza scarto e senza
  slittamento. La regola gira la posizione molte volte al giorno: i costi veri decideranno.
* **Chi ha provato a rifarlo non c'è riuscito.** Nel forum di QuantConnect («not so fast»):
  * uno scrive che la regola «gets eaten alive by covid»;
  * un altro trova risultati «very poor» e sospetta un errore nel codice dello studio;
  * un terzo scrive che «after realistic spreads it looks a lot less exciting».
* **La stessa famiglia è già morta qui.** Nella prova 68 (la media a 9 contro il VWAP su 3 minuti) il vantaggio prima dei costi era
  zero, anche su QQQ. Nella prova 2 il VWAP faceva da uscita: bocciata.
* Il periodo dello studio ha due mercati in discesa (2020 e 2022), dove chi segue la direzione in giornata guadagna.
* Gli autori vendono corsi di trading.

**Perché provarla lo stesso:**
* le regole sono scritte per intero e non hanno numeri scelti sui dati;
* la misura «sopra contro sotto» si controlla da sola sui nostri dati;
* abbiamo le candele al minuto dal 2016.

## La regola (quella dello studio, con le ambiguità chiuse qui)

**Le candele.** Da 1 minuto, solo la seduta regolare: dalle 9:30 alla chiusura, compresi i giorni a chiusura anticipata.

**Il VWAP.**
* Lo calcola lo studio: la somma di (massimo + minimo + chiusura)/3 × volume, divisa per la somma dei volumi, dalla prima candela della
  seduta fino a quella appena chiusa.
* Senza pre-mercato.

**L'ingresso.**
* Alla chiusura della prima candela (9:30-9:31) si confronta la sua chiusura con il VWAP calcolato su di lei.
* Chiusura sopra: comprati. Sotto: venduti.
* L'ordine si esegue all'apertura della candela delle 9:31.
* Lo studio scrive una volta «sopra il VWAP» e una volta «se la prima candela apre sotto il VWAP». Vale la chiusura, come per tutte le
  altre candele.

**Il giro.**
* Quando una candela chiude dall'altra parte del VWAP (dopo la sua chiusura), si chiude e si gira all'apertura della candela dopo.
* Una chiusura uguale al VWAP non cambia niente.

**La fine.**
* All'asta di chiusura si chiude tutto: niente posizioni la notte.
* Un giro segnato dall'ultima candela prima della chiusura non si fa.

**Quanto.** Tutto il conto, senza leva (98% del valore, come le prove in giornata). La vendita allo scoperto in giornata non paga
prestito.

**I costi, come la prova 68:**
* metà dello scarto misurato di QQQ e SPY;
* slittamento di 0,5 punti base;
* commissioni di Interactive Brokers «fisso»;
* la versione con i costi doppi.

Un giro costa due volte: chiusura e apertura.

## I periodi

* **Decide: dal 1° febbraio 2016 al 31 dicembre 2024.**
* Il periodo chiuso (2025 - settembre 2026) non si usa.
* **Il controllo dello studio, da leggere:** dal 2 gennaio 2018 al 28 settembre 2023 su QQQ, con i costi dello studio (0,0005 dollari per
  azione, niente scarto, niente slittamento) e con 25'000 dollari all'inizio. Serve a vedere se i nostri dati e il nostro programma
  rifanno i suoi numeri:
  * se li rifanno, il resto è una questione di costi;
  * se non li rifanno, lo diciamo.

## L'esame (uguale alle ultime prove)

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

* **La misura dello studio sui nostri dati:**
  * la quota delle candele che chiudono sopra il VWAP;
  * la somma delle variazioni del minuto dopo, sopra e sotto, in dollari per azione e in punti base;
  * per anno, su QQQ e SPY.
* Giri al giorno, vincenti, guadagno medio a operazione prima dei costi in punti base e il suo t.
* Comprate contro vendute, per anno, il 2020 e il 2022, i costi pagati.
* La correlazione con la prova 68.

**Se passa:** revisore separato senza il risultato atteso, poi il periodo chiuso una volta (la famiglia della prova 68 l'ha aperto solo
per lo SPY nel periodo del video, prova 68c: per lo SPY la conferma verrebbe solo dai giorni in avanti).
