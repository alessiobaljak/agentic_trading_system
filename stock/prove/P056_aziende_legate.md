# Prova 56 — le aziende legate dalle notizie: comprate quelle i cui collegati sono saliti di più il mese prima, vendute quelle i cui collegati sono scesi di più

Regole scritte il 29 novembre 2026 **prima di qualsiasi calcolo** (idea I63 di `REGISTRO.md`, dall'audit del 27 novembre). Si
conoscevano le prove 1-55: in particolare la 28 e la 29 (le notizie, stesso archivio), la 46 e la 53 (la notizia della propria azienda è
già nel prezzo prima che si possa entrare), la 13 (il momento dei titoli, bocciata) e le 31, 39, 41 e 55 (la stessa forma: ogni fine
mese, membri dell'S&P 500, comprati e venduti a metà conto; la 55 ha insegnato che con centinaia di titoli i costi cancellano tutto, per
questo qui 50 e 50). Contano come **2 prove** (la strategia da sola, e la miscela con lei).

## Perché dovrebbe funzionare

Ali e Hirshleifer, «Shared analyst coverage: unifying momentum spillover effects», Journal of Financial Economics 136 (2020): il
rendimento delle aziende «collegate» (seguite dagli stessi analisti) prevede quello di un'azienda il mese dopo, alfa 1,68% al mese (t
9,7), e riassume gli effetti dei collegamenti fra clienti e fornitori (Cohen e Frazzini, Journal of Finance 63, 2008), dello stesso
settore e della stessa tecnologia; Scherbina e Schlusche (2016) trovano lo stesso con le aziende **nominate insieme nelle notizie**. La
spiegazione: l'attenzione è poca, e la notizia di un collegato arriva nel prezzo con ritardo. Risponde alla lezione delle prove 46 e 53:
la notizia della propria azienda è nel prezzo prima che si possa entrare, quella dei collegati no. Il dato è già nostro: l'archivio delle
notizie di Alpaca con i simboli di ogni notizia (1,6 milioni di notizie, prova 28).

**Sospetti scritti prima.**
* Il collegamento dello studio sono gli analisti in comune; qui le notizie con più simboli, un collegamento più rumoroso (articoli che
  elencano molte aziende senza un vero legame).
* È un momento: i momenti crollano nei rimbalzi forti (marzo-aprile 2020, inizio 2023).
* Ricambio mensile alto; 100 titoli con 100'000 dollari (la lezione delle azioni intere della prova 55).
* La famiglia «notizie» ha già aperto il periodo chiuso (prova 29): se passa, la conferma viene solo dai giorni in avanti.
* L'archivio è magro prima del 2019 (2-3 notizie al mese per titolo): nei primi anni molti titoli senza collegati.

## I dati

* **I membri dell'S&P 500** a ogni fine mese e i giorni di borsa: `dati/P028_membri.csv.gz`, come le prove 31-55.
* **Le notizie**: l'archivio di Alpaca (`stock/dati/notizie.py`, `carica`), con la data di creazione e i simboli di ogni notizia, dal 2016;
  sul lavoro di GitHub della ricerca (`azioni_ricerca.yml`), che committa solo i risultati.
* **Prezzi** di chiusura giornalieri rettificati, come le prove 31-55.

## La regola

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese, da dicembre 2016 a novembre 2024 (si tiene da gennaio 2017 a
  dicembre 2024).
* **I collegamenti:** due membri dell'indice sono collegati se compaiono insieme nei simboli di almeno una notizia creata nei 12 mesi
  prima della decisione **con al massimo 5 simboli** (un articolo con più simboli è un elenco, non un legame); il peso del collegamento è
  il numero di notizie in comune. Contano solo i simboli che quel giorno sono membri dell'indice.
* **Il segnale:** per ogni membro con almeno 3 collegati, il rendimento del mese che finisce alla decisione (da chiusura a chiusura) dei
  suoi collegati, in media pesata con i pesi dei collegamenti. Il rendimento del titolo stesso non entra.
* **La scelta:** i 50 con il segnale più alto si comprano, i 50 con il segnale più basso si vendono allo scoperto (il 20% più alto e il
  20% più basso, al massimo 50 ciascuno, come le prove 31, 39 e 41); a pari valore in ordine alfabetico. Se i titoli con il segnale sono
  meno di 100, quel mese niente.
* **Quanto:** metà del conto nei comprati e metà nei venduti, a pesi uguali; si ribilancia ogni fine mese.
* **Periodo:** fino al 31 dicembre 2024. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: i 12 mesi, il mese di rendimento e i 50 sono quelli dello studio e delle prove sorelle; i 5 simboli e i 3
  collegati sono fissati qui, prima, per tenere fuori gli elenchi e i titoli quasi senza notizie.

## I costi (fissati prima, come le prove 31, 38, 39, 41 e 55)

Metà dello scarto misurato di ogni titolo (`dati/ESITO_CONTROLLI_UNIVERSO.md`), slittamento come nelle prove 28-55, commissioni di
Interactive Brokers «fisso», prestito dei venduti allo scoperto 0,5% l'anno. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-55, con la soglia di 0,80 dalla prova 54)

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** comprati meno venduti mese per mese prima dei costi (media, t, mesi positivi); lo stesso
con il rendimento del titolo stesso nel mese prima al posto di quello dei collegati (per vedere se è solo il momento del titolo); quanti
membri hanno almeno 3 collegati, per anno; il numero mediano di collegati; quanto cambia il portafoglio ogni mese; i costi pagati;
l'anno per anno; marzo-aprile 2020 a parte.

**Se passa uno dei due esami:** revisore separato, poi la misura a tavolino sui giorni in avanti dal 1° ottobre 2026 (il periodo chiuso
la famiglia «notizie» l'ha già usato, prova 29).
