# Prova 57 — il rimbalzo solo senza notizie: ogni settimana i 20 titoli dell'S&P 500 scesi di più senza nessuna notizia

Regole scritte il 30 novembre 2026 **prima di qualsiasi calcolo** (idea I68 di `REGISTRO.md`, N8 di `IDEE_DA_GITHUB.md`). Si conoscevano
le prove 1-56: in particolare la 3 e la 11 (il rimbalzo dei titoli scesi di più nella settimana, bocciate: la 11 con Sharpe 0,51 con i
costi contro 0,91 dello SPY) e le 28, 29, 46, 53 e 56 (lo stesso archivio delle notizie). È la regola della prova 11 con **un solo
cambio**: fra i titoli scesi si tengono solo quelli senza notizie. Contano come **2 prove** (la strategia da sola, e la miscela con lei).

## Perché dovrebbe funzionare

Chan, «Stock price reaction to news and no-news: drift and reversal after headlines», Journal of Financial Economics 70 (2003): dopo un
grande movimento **senza notizie** il prezzo torna indietro (è stata la pressione di chi doveva vendere, non un'informazione), mentre dopo
un movimento **con notizie** continua nella stessa direzione. Le prove 3 e 11 mettevano insieme i due casi, che si cancellano a vicenda;
separarli è il cambio più semplice e con il perché più forte. Il dato è già nostro (l'archivio delle notizie di Alpaca con i simboli).

**Sospetti scritti prima.**
* È una variante di una famiglia bocciata (prove 3 e 11): conta nel gruppo «rimbalzo» e alza la sua asticella.
* Lo studio trova l'effetto soprattutto nelle aziende piccole; fra le grandi dell'S&P 500 quasi tutte hanno notizie ogni settimana: i
  titoli senza notizie possono essere pochi, soprattutto dal 2019 (l'archivio è più ricco), e quelli rimasti diversi dagli altri.
* L'archivio è magro prima del 2019 (2-3 notizie al mese per titolo): «senza notizie» lì può voler dire «notizie non raccolte».
* Ogni settimana si cambia quasi tutto: i costi della prova 11 erano circa 118'000 dollari su 100'000.
* La famiglia «rimbalzo» non ha aperto il periodo chiuso: se passa, si apre una volta.

## I dati

* **I membri dell'S&P 500** a ogni fine settimana e i giorni di borsa, come la prova 11 (composizione storica) e le prove 31-56
  (`dati/P028_membri.csv.gz`).
* **Le notizie**: l'archivio di Alpaca (`stock/dati/notizie.py`, `carica`: data di creazione e simboli di ogni notizia), dal 2016; sul
  lavoro di GitHub della ricerca (`azioni_ricerca.yml`), che committa solo i risultati.
* **Prezzi** di chiusura giornalieri rettificati, come le prove 11 e 31-56.

## La regola

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni settimana, dal primo con 6 chiusure (gennaio 2016) al 31 dicembre 2024.
* **Il rendimento della settimana:** il rendimento delle ultime 5 sedute di ogni membro (corretto per dividendi e frazionamenti), come la
  prova 11; servono 6 chiusure.
* **Senza notizie:** nessuna notizia dell'archivio con il simbolo del titolo fra i suoi simboli, creata dopo la chiusura della sesta
  seduta prima e fino alla chiusura del giorno della decisione (le stesse 5 sedute del rendimento). Notizie con qualsiasi numero di simboli.
* **La scelta:** fra i membri senza notizie, i **20 con il rendimento più basso**; se i membri senza notizie sono meno di 40, quella
  settimana niente (si resta in contanti).
* **Quanto:** a pesi uguali, un ventesimo del 98% del conto ciascuno, azioni intere, a mercato all'apertura del giorno di borsa dopo
  (prima le vendite di ciò che esce); si tiene fino alla settimana dopo. Niente vendite allo scoperto, niente leva (come la prova 11).
* **Periodo:** fino al 31 dicembre 2024. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: 5 sedute, 20 titoli e 98% sono quelli della prova 11; i 40 sono il doppio dei 20, fissati qui prima.

## I costi (come le prove 31-56)

Metà dello scarto misurato di ogni titolo (`dati/ESITO_CONTROLLI_UNIVERSO.md`), slittamento come nelle prove 28-56, commissioni di
Interactive Brokers «fisso». Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-56, con la soglia di 0,80 dalla prova 54)

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** la stessa regola **con** le notizie (i 20 scesi di più fra quelli che hanno avuto almeno
una notizia), per vedere se continuano a scendere come dice lo studio; il rendimento della settimana dopo dei 20 senza notizie e dei 20
con notizie, meno lo SPY, prima dei costi (media e t); quanti membri senza notizie ogni settimana, per anno; i costi pagati; la perdita
massima; l'anno per anno; marzo-aprile 2020 a parte.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) **una volta**: la
famiglia «rimbalzo» (prove 3 e 11) non l'ha mai usato.
