# Prova 58 — chi è in ritardo con i conti: vendute allo scoperto le aziende dell'S&P 500 che non hanno ancora pubblicato i risultati alla data dell'anno prima, coperte con lo SPY

Regole scritte il 30 novembre 2026 **prima di qualsiasi calcolo** (idea I65 di `REGISTRO.md`, dall'audit del 27 novembre). Si
conoscevano le prove 1-57: in particolare la 30 (il premio del comunicato, con le stesse date) e la 34 (la deriva dopo i risultati), la
53 e la 56 (la notizia della propria azienda è nel prezzo prima che si possa entrare), e la 55 (troppi scambi cancellano tutto). Contano
come **2 prove** (la strategia da sola, e la miscela con lei).

## Perché dovrebbe funzionare

Johnson e So, «Time Will Tell: Information in the Timing of Scheduled Earnings News», Journal of Financial and Quantitative Analysis 53
(2018): le aziende che pubblicano i risultati **più tardi** della data che ci si aspetta (quella dell'anno prima) danno poi notizie
peggiori, e oltre il 60% della differenza di rendimento arriva solo al comunicato; chi li rimanda prende tempo per presentare meglio una
cattiva notizia. Qui non si usa l'avviso della data (che nel nostro archivio non c'è in modo affidabile): si usa il solo fatto che **la
data dell'anno prima è passata senza il comunicato**, che si sa dal giorno dopo senza guardare il futuro, e si tiene fino al comunicato,
dove arriva la parte grande dell'effetto. Il dato è già nostro (le date dei moduli 8-K con la voce 2.02 della SEC, prova 30). La famiglia
«comunicato» (prove 30 e 34) non ha mai aperto il periodo chiuso.

**Sospetti scritti prima.**
* Il mercato sa la data nuova settimane prima (l'avviso è pubblico): quando la data dell'anno prima passa, una parte dell'effetto può
  essere già nel prezzo.
* Una data «in ritardo» può essere solo il calendario (un anno di 53 settimane, una festa, il trimestre che cambia): rumore, non notizia.
* Le aziende in ritardo nello stesso giorno possono essere pochissime o nessuna per settimane, e tante tutte insieme a fine stagione: la
  strategia sta spesso in contanti.
* Vendere allo scoperto attorno al comunicato è caro se lo scarto si allarga; il prestito dei titoli dell'S&P 500 è facile.

## I dati

* **Le date dei comunicati:** `stock/prove/dati/P030_comunicati.csv.gz` (simbolo di allora e data del deposito del modulo 8-K con la voce
  2.02, come la prova 30).
* **I membri dell'S&P 500** e i giorni di borsa: `dati/P028_membri.csv.gz` (per una decisione a metà mese vale l'ultimo fine mese prima,
  come la prova 30).
* **Prezzi** al giorno di Alpaca con il simbolo di allora, come le prove 30 e 31-57; sul lavoro di GitHub della ricerca
  (`azioni_ricerca.yml`), che committa solo i risultati.

## La regola

* **La data attesa:** per ogni deposito di un'azienda, la data attesa del comunicato dello stesso trimestre dell'anno dopo è il deposito
  **più 364 giorni** (come la prova 30).
* **In ritardo:** alla chiusura di ogni giorno di borsa, un membro dell'indice è in ritardo se una sua data attesa è **prima** di quel
  giorno (passata da almeno un giorno di borsa) e dopo il deposito di partenza l'azienda non ha depositato un altro comunicato in quei
  364 giorni meno 60 (cioè nessun comunicato da 304 giorni dopo il deposito di partenza fino a oggi). Solo date passate.
* **L'ingresso:** il primo giorno di borsa in cui è in ritardo, alla chiusura si vende allo scoperto il titolo per il **5% del conto** e
  si compra lo SPY per lo stesso valore (coperto), eseguito all'apertura del giorno dopo; al massimo **20 titoli** insieme (se ne arrivano
  di più, si prendono quelli con la data attesa più lontana nel passato, a parità in ordine alfabetico; gli altri aspettano un posto il
  giorno dopo, se sono ancora in ritardo).
* **L'uscita:** alla chiusura del giorno di borsa **dopo** quello del deposito del comunicato (il comunicato spesso esce dopo la chiusura),
  eseguita all'apertura del giorno dopo; oppure, se il comunicato non arriva, dopo **30 giorni di calendario** dalla data attesa; oppure
  se il titolo esce dall'indice.
* **Periodo:** decisioni dal 2 gennaio 2017 (serve un anno di depositi alle spalle) al 31 dicembre 2024. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: i 364 giorni sono quelli della prova 30; il 5% e i 20 sono quelli della prova 53; i 60 giorni (per non
  scambiare il comunicato del trimestre prima per quello atteso) e i 30 giorni di uscita sono fissati qui, prima.

## I costi (come le prove 30 e 31-57)

Metà dello scarto misurato di ogni titolo (`dati/ESITO_CONTROLLI_UNIVERSO.md`), slittamento come nelle prove 28-57, commissioni di
Interactive Brokers «fisso», prestito dei venduti allo scoperto 0,5% l'anno. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-57, con la soglia di 0,80 dalla prova 54)

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** per ogni operazione il titolo meno lo SPY dall'ingresso all'uscita e nei soli giorni del
comunicato (il giorno del deposito e quello dopo), media e t; quanti giorni di ritardo (mediana); le operazioni per anno e quante uscite
per i 30 giorni o per l'uscita dall'indice; quanti giorni in contanti; i costi pagati; l'anno per anno.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) **una volta**: la
famiglia «comunicato» (prove 30 e 34) non l'ha mai usato; per il periodo chiuso servono le date dei comunicati 2024-2026 dalla SEC.
