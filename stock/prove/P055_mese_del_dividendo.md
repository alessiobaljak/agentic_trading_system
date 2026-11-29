# Prova 55 — il mese del dividendo: comprate le aziende dell'S&P 500 che di solito staccano il dividendo questo mese, vendute le altre che lo pagano

Regole scritte il 29 novembre 2026 **prima di qualsiasi calcolo** (idea I69 di `REGISTRO.md`, N4 di `IDEE_DA_GITHUB.md`; il proprietario,
28 novembre: «stai provando anche idee con comprare e vendere singoli titoli?»). Si conoscevano le prove 1-54: in particolare la 40
(i giorni con molti dividendi, sullo SPY) e le 31, 39 e 41 (la stessa forma: ogni fine mese, membri dell'S&P 500, comprati e venduti a
metà conto). Contano come **2 prove** (la strategia da sola, e la miscela con lei), come le prove 39-53.

## Perché dovrebbe funzionare

Hartzmark e Solomon, «The Dividend Month Premium», Journal of Financial Economics 109 (2013): le azioni rendono di più nei mesi in cui ci si
aspetta che paghino il dividendo (perché l'hanno pagato nello stesso mese dell'anno prima), circa 40-50 punti base al mese contro le
altre, anche fra le grandi; la spiegazione è la domanda di chi compra per incassare il dividendo, che spinge il prezzo prima dello
stacco. La replica di Chen e Zimmermann (Open Source Asset Pricing) lo trova fra i segnali più solidi (t 16,2). Il dato serve tutto ed è
già nostro: le date di stacco dei dividendi dei membri dell'indice (archivio delle azioni societarie di Alpaca, corretto il 27 novembre).

**Sospetti scritti prima.**
* **Molti scambi per poco**: chi paga ogni trimestre entra e esce dal lato comprato ogni tre mesi; l'effetto per operazione è piccolo e i
  costi possono mangiarlo tutto (il sospetto scritto nell'idea).
* **I dividendi di Alpaca non sono completi** (sullo SPY ne mancavano 3 su 36, `METODO.md`, sezione 3): un titolo che paga può finire fra
  gli «altri»; il rinnovo del 27 novembre ne ha aggiunti 111 nel solo 2024, ma il buco può restare.
* **Dopo la pubblicazione** (2013) e fra le sole grandi l'effetto può essere più piccolo: il nostro 2017-2024 viene tutto dopo.
* Il confronto è fra aziende che pagano tutte il dividendo (stesso tipo di azienda, diverso mese): se l'effetto c'è si vede qui; ma il lato
  venduto può essere molto più numeroso del comprato (chi paga ogni trimestre è «nel mese» uno su tre).

## I dati

* **I membri dell'S&P 500** a ogni fine mese e i giorni di borsa: `dati/P028_membri.csv.gz`, come le prove 31-41.
* **Le date di stacco dei dividendi in contanti** dall'archivio delle azioni societarie di Alpaca (`stock/dati/archivio.py`, rinnovato il 27
  novembre 2026 con `rinnova_azioni`); si usa solo la data di stacco, nessun importo. I prezzi e i dividendi restano fuori dal repository:
  si calcola sul lavoro di GitHub della ricerca (`azioni_ricerca.yml`), che committa solo i risultati.
* **Prezzi** di chiusura giornalieri rettificati, come le prove 31-41.

## La regola

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese, da dicembre 2016 a novembre 2024 (si tiene da gennaio 2017 a
  dicembre 2024: serve un anno di dividendi alle spalle).
* **Chi paga:** un membro dell'indice quel giorno con almeno un dividendo in contanti staccato nei 12 mesi prima della decisione.
* **Il segnale:** fra chi paga, **nel mese** se ha staccato un dividendo nello **stesso mese di calendario dell'anno prima** del mese che
  viene (per la decisione di fine gennaio 2018: uno stacco nel febbraio 2017); gli altri che pagano sono **fuori mese**. Solo date passate.
* **La scelta:** si comprano tutti quelli «nel mese» e si vendono allo scoperto tutti quelli «fuori mese» (nessun taglio a 50: il segnale
  è sì o no). Se una delle due parti ha meno di 20 titoli, quel mese niente.
* **Quanto:** metà del conto nei comprati e metà nei venduti, a pesi uguali dentro ogni parte; si ribilancia ogni fine mese.
* **Periodo:** fino al 31 dicembre 2024. Il periodo chiuso non si usa.

## I costi (fissati prima, come le prove 31, 38, 39 e 41)

Metà dello scarto misurato di ogni titolo (`dati/ESITO_CONTROLLI_UNIVERSO.md`), slittamento come nelle prove 28-41, commissioni di
Interactive Brokers «fisso», prestito dei venduti allo scoperto 0,5% l'anno. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-54, con la soglia di 0,80 dalla prova 54)

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** comprati meno venduti mese per mese prima dei costi (media, t, mesi positivi); quanti
titoli «nel mese» e «fuori mese» ogni mese; quanto cambia il portafoglio ogni mese; i costi pagati in tutto; l'anno per anno; comprati
meno venduti prima e dopo il 2020; la parte dei membri con almeno un dividendo nell'anno (per vedere i buchi dei dati di Alpaca).

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) **una volta**: la
famiglia «dividendi» (prova 40) va controllata nel registro prima di aprirlo.
