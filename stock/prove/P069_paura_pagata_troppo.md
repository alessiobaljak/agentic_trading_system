# Prova 69 — la paura pagata troppo: SPY quando la volatilità attesa dalle opzioni è molto sopra quella vera, contanti altrimenti

Regole scritte il 6 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, committate prima del programma. Nasce da una domanda
del proprietario (6 dicembre: «hai mai usato la volatilità come valore per capire se un'azione sale o scende e decidere che trade
aprire? Se no provala»). È l'idea I112 di `REGISTRO.md`. Conta come **2 prove**: la strategia da sola e la miscela con lei. Valgono le
regole di `METODO.md`.

## Perché potrebbe funzionare

* **Il premio per la paura.** Il VIX è la volatilità che le opzioni sull'S&P 500 si aspettano per i prossimi 30 giorni. Di solito è
  più alta di quella che poi arriva davvero: chi compra protezione paga un premio. Quando la differenza fra le due è grande, chi vende
  protezione chiede di essere pagato molto per il rischio. Nei mesi dopo il mercato tende a salire più del solito.
* **Lo studio.** Bollerslev, Tauchen e Zhou, «Expected stock returns and variance risk premia», *Review of Financial Studies* 22
  (2009). Sul 1990-2007 la differenza fra la varianza attesa e quella vera prevede il guadagno dell'S&P 500 dei mesi dopo, meglio del
  rapporto prezzo/utili e dei tassi.
* **È la volatilità che dice la direzione**, non quanto investire. È diverso dalla prova 15, che guarda solo la volatilità passata.

## Sospetti, scritti prima

* **Il rimbalzo dopo i crolli.** Dopo un crollo la volatilità vera dell'ultimo mese può superare quella attesa: per la regola si esce
  proprio quando il mercato rimbalza. Esempio: fine marzo 2020, prima di un aprile da +12%.
* **Lo studio è vecchio.** L'effetto è trovato sul 1990-2007. Studi dopo (Bekaert e Hoerova, *Journal of Econometrics* 2014) lo trovano
  più debole, e fuori dal campione i risultati sono misti.
* **La miscela.** La regola esce quando la volatilità vera sale, come la prova 15 nella miscela: la correlazione con la miscela può
  superare 0,3.
* **Battere lo SPY.** In un decennio in salita, stare fuori metà del tempo rende difficile battere lo Sharpe dello SPY.

## La regola (un solo numero, fissato qui senza provarne altri)

* **Il giorno della decisione**: l'ultimo giorno di borsa di ogni mese.
* **La varianza attesa**: (VIX di chiusura di quel giorno / 100)², all'anno.
* **La varianza vera**: 252 per la media dei quadrati dei rendimenti giornalieri in logaritmi dello SPY delle ultime **21 sedute** fino
  a quel giorno compreso, all'anno.
* **La differenza** = varianza attesa − varianza vera.
* **Dentro o fuori:**
  * se la differenza di questo mese è maggiore o uguale alla **mediana delle differenze dei 60 mesi prima** (questo mese escluso), si
    tiene lo SPY al 98% del conto;
  * altrimenti si sta in contanti.
  * Con meno di 60 mesi prima si usano quelli che ci sono, almeno 12; con meno di 12 si sta fuori. Nel 2016-2024 i mesi prima sono
    sempre 60.
* **Quando si esegue**: alla **chiusura del giorno di borsa dopo** la decisione (il primo del mese nuovo). Il VIX chiude alle 16:15,
  un quarto d'ora dopo lo SPY: eseguire alla chiusura dello stesso giorno sarebbe guardare nel futuro.
* **Si cambia solo se serve**: se la decisione è la stessa del mese prima, nessun ordine.

## I dati

* **Il VIX di chiusura**: la storia giornaliera della CBOE, gratuita, dal 1990 (`p059.indice_cboe`, come le prove 44, 52 e 64).
* **Lo SPY rettificato** per i dividendi: da Yahoo, dal 1993 (`p054.spy`, come le prove 54-67).
* **I contanti**: il tasso dei buoni del Tesoro a tre mesi (FRED, DTB3) del giorno prima, per giorno di calendario, diviso 360
  (`p054.contanti`).
* Nessun prezzo nel repository.

## I costi (fissati prima, come la prova 54)

* **Ordini all'asta di chiusura**: slittamento di **2 punti base** per lato e commissioni di Interactive Brokers «fisso».
* Versione con **tutti i costi raddoppiati**.

## I periodi

* **Decide il 2016-2024.** Rendimenti dal primo giorno di borsa del 2016 al 31 dicembre 2024. La prima decisione è l'ultimo giorno di
  borsa del dicembre 2015, eseguita alla chiusura del 4 gennaio 2016. Prima di quell'esecuzione si sta in contanti.
* **Il 1994-2015 si legge con lo stesso esame, e non decide** (`METODO.md`, sezione 4, i due campioni). Il 1994-2007 sono gli anni in
  cui lo studio ha trovato l'effetto: lì si legge e basta. Il 2008-2015, dopo lo studio, si scrive a parte.
* **Il periodo chiuso** (dal 2 gennaio 2025 al 30 settembre 2026) si apre solo se la prova passa uno dei due esami e il revisore
  separato. La famiglia è nuova: «il prezzo della paura, volatilità attesa contro volatilità vera». Nessuna prova l'ha mai usata: la
  prova 15 guarda solo la volatilità passata, le prove 44 e 52 la curva del VIX. Se il revisore la giudica la stessa famiglia della
  prova 15, che il periodo chiuso l'ha già aperto, la conferma viene solo dai giorni in avanti.

## L'esame (uguale alle ultime prove, oltre i contanti)

**Da sola**, devono essere vere tutte:
1. Sharpe oltre i contanti, con i costi, più alto del tenere lo SPY sugli stessi giorni;
2. Sharpe corretto ≥ 0,80, con tutte le serie del conto;
3. Sharpe oltre i contanti con i costi doppi sopra zero;
4. almeno il 60% dei trimestri in guadagno oltre i contanti.

**Per entrare nella miscela**, devono essere vere tutte:
1. costi doppi sopra zero;
2. correlazione con la miscela della prova 25 sotto 0,3;
3. miscela nuova (tre quarti la miscela, un quarto lei) più alta della miscela e dello SPY;
4. t della parte almeno 1,3, anche senza marzo 2020;
5. 80% dei 2000 campionamenti.

Le funzioni sono quelle delle prove 59-67: `p059.esame_da_sola` ed `esame_miscela`.

**Da leggere accanto (non cambiano l'esito):**
* le tre letture di `confronti.righe`;
* l'alfa contro lo SPY con il suo t;
* lo Sharpe contro quello dello SPY come differenza vera;
* lo stesso senza il mese migliore;
* quanti mesi dentro e quanti fuori;
* il guadagno dello SPY nei mesi dentro e in quelli fuori;
* la previsione dello studio: la regressione del guadagno dello SPY del mese dopo oltre i contanti sulla differenza, con il t di
  Newey-West, nel 2016-2024, nel 1994-2007 e nel 2008-2015;
* il 2020 e il 2022 a parte, aprile 2020 compreso;
* la correlazione con la prova 15 sullo SPY;
* i costi pagati.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso una volta, con la regola di questa prova.
