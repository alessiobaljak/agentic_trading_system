# Prova 66 — le obbligazioni del Tesoro negli ultimi giorni del mese: IEF comprato alla chiusura del quart'ultimo giorno di borsa e venduto all'ultima chiusura

Regole scritte il 5 dicembre 2026 **prima di qualsiasi calcolo** (idea I91 di `REGISTRO.md`, trovata da tre dei quattro cercatori del 5
dicembre e tenuta dal revisore), committate prima del programma. Contano come **2 prove** (la strategia da sola, e la miscela con lei).
Valgono le regole di `METODO.md`: contanti al tasso dei buoni del Tesoro, Sharpe oltre i contanti, le tre letture accanto all'esame.
Nessun dato del 2016-2024 né del periodo chiuso guardato prima di scrivere (il revisore dell'idea ha calcolato IEF nel 2002-2015, che è
dentro il campione dello studio: vedi sotto).

## Perché dovrebbe funzionare

Un flusso obbligato. A fine mese gli indici delle obbligazioni del Tesoro (Bloomberg, ICE) aggiungono i titoli appena emessi e allungano
la loro durata: i fondi che li copiano e le assicurazioni comprano tutti nello stesso giorno, all'ora dell'indice. Prima, chi deve pagare
a fine mese (pensioni, dividendi) vende obbligazioni fino a due giorni prima della fine, poi la pressione finisce.

* Hartley e Schwarz, «Predictable End-of-Month Treasury Returns», Wharton, Rodney White Center (novembre 2019; letto per intero dal
  revisore dell'idea): dati 1990-2018; i rendimenti oltre i contanti sono positivi e significativi solo negli ultimi giorni del mese;
  sul titolo a 10 anni +0,25% al mese negli ultimi 3 giorni (errore 0,05), Sharpe annuo 0,88 (1,04 sul 5 anni, 1,10 sul 2 anni), negli
  altri giorni 0,11-0,35; nel 2015-2019 ancora +0,27% (errore 0,10); la prova di Bai e Perron non trova cambi nel tempo; tolte le aste,
  l'effetto resta; sui future a 10 anni +0,17% (errore 0,02).
* Etula, Rinne, Suominen e Vaittinen, «Dash for Cash: Monthly Market Impact of Institutional Liquidity Needs», Review of Financial
  Studies 33 (2020), dati 1995-2013: i rendimenti dei titoli del Tesoro salgono fino a due giorni prima della fine del mese, poi scendono.
* Federal Reserve di New York, Liberty Street Economics (2024-2026): l'ultimo giorno del mese si scambiano molti più titoli del Tesoro
  degli altri giorni; dal 14 gennaio 2021 l'ora di riferimento degli indici Bloomberg è le 16:00; i fondi quotati sul Tesoro sono cresciuti
  più di dieci volte dal 2013: il flusso cresce invece di sparire.

**Sospetti scritti prima.**
* Nessuno studio pubblicato sui prezzi dopo il 2019 (lo studio del 2019 non risulta uscito su una rivista); McLean e Pontiff (Journal of
  Finance 71, 2016): dopo la pubblicazione un effetto perde in media più di metà.
* 12 operazioni l'anno: con 9 anni il t resta basso anche se l'effetto c'è.
* **Da sola non può battere lo SPY** (sta investita circa 3 giorni al mese, oscilla poco): la strada vera è la miscela.
* Il 2022 (il crollo delle obbligazioni) può decidere da solo.
* Gli anni 2016-2018 sono dentro il campione dello studio (1990-2018): il 2019-2024 è il vero «dopo».

## La famiglia e il periodo chiuso (deciso qui, prima)

La famiglia è nuova: **«obbligazioni del Tesoro a fine mese»**. Le prove vicine non hanno mai guardato il rendimento di IEF tenuto negli
ultimi giorni del mese nel periodo chiuso: le prove 9 e 14 (il calendario) lo hanno aperto sullo SPY e sul QQQ, la 37b sullo SPY contro IEF
con un segnale che dipende dalle azioni del mese. La regola qui è fissata dallo studio, non scelta sui dati. Quindi, se passa uno dei due
esami, il **periodo chiuso** (dal 2 gennaio 2025 al 30 settembre 2026) si apre una volta. Gli anni prima del 2016 **non** valgono come
secondo periodo chiuso: sono dentro il campione dello studio e il revisore dell'idea li ha già guardati (t 3,73 su IEF nel 2002-2015): si
leggono e basta (`METODO.md`, sezione 4).

## I dati

* **IEF, TLT e SPY** da Yahoo, chiusure rettificate per dividendi e frazionamenti, dal luglio 2002 (come la prova 63, `fondo_yahoo` con il
  simbolo); **DTB3** di FRED. Nessun prezzo nel repository.
* Il calendario delle sedute sono i giorni con la chiusura di IEF; **l'ultimo giorno di borsa del mese (T)** è l'ultimo giorno di quel mese
  nel calendario; T−3 è il quarto giorno di borsa contando all'indietro da T (T, T−1, T−2, T−3).
* La serie della miscela della prova 25 e tutte le serie del conto (`carica_serie`).

## La regola

* **L'entrata:** ogni mese, all'asta di chiusura di T−3, si compra IEF per il **98% del valore del conto**.
* **L'uscita:** all'asta di chiusura di T si vende tutto. Il conto tiene così il rendimento da chiusura a chiusura dei giorni T−2, T−1 e T.
* **Il resto del tempo** (e il 2% durante i tre giorni) i contanti rendono il tasso dei buoni del Tesoro (DTB3 del giorno prima, /360 per
  ogni giorno di calendario), come `METODO.md`, sezione 4.
* **Periodi:** decide dal 4 gennaio 2016 al 31 dicembre 2024 (il primo mese è gennaio 2016, l'ultimo dicembre 2024); da leggere con lo
  stesso esame dal primo mese pieno con IEF (agosto 2002) al 31 dicembre 2015. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: i 3 giorni sono quelli dello studio (tabella 3), il 98% quello delle prove sorelle.

## I costi (fissati prima)

A ogni compravendita, all'asta di chiusura: metà scarto di 1 punto base e slittamento di 2 punti base per lato (come le prove 54 e 63),
commissioni di Interactive Brokers «fisso» sul capitale delle prove. Niente prestito (si compra soltanto). Versione con tutti i costi
raddoppiati.

## L'esame (uguale alle prove 28 e 30-65; lo Sharpe oltre i contanti dalla prova 59)

**Da sola, sul 2016-2024:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con
tutte le serie del conto; (3) Sharpe sopra zero con i costi doppi; (4) almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i
trimestri e l'asticella oltre i contanti.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; per ogni mese il rendimento di IEF oltre i contanti
nei 3 giorni, prima dei costi (media, t, quota dei mesi in guadagno); lo stesso negli altri giorni del mese (dovrebbe essere vicino a
zero); il 2016-2018 (dentro il campione dello studio) contro il 2019-2024 (dopo); prima e dopo il 14 gennaio 2021 (l'ora dell'indice
alle 16:00); l'anno per anno e il 2022 a parte; la correlazione con lo SPY; **TLT con la stessa regola**; il 2002-2015 con lo stesso esame.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso una volta (vedi sopra).

## Ambiguità chiuse il 5 dicembre 2026, prima del calcolo (dalla revisione del programma)

* **Lo scarto**: «metà scarto di 1 punto base» vale 1 punto base per lato, come la prova 63 (la lettura più prudente).
* **Il calendario**: i giorni con la chiusura di IEF. Yahoo toglie alcune righe vuote prima che il programma le veda: per questo i giorni
  di IEF si confrontano con quelli dello SPY, e un giorno di borsa dello SPY che manca a IEF negli ultimi 4 giorni di borsa di un mese
  **ferma il programma** (sposterebbe T o T−3); gli altri si contano nei risultati. L'ultimo giorno dei dati di ogni fondo deve essere il
  31 dicembre 2024.
* **Le chiusure impreviste**: T−3 viene dal calendario dei dati. L'uragano Sandy (borsa chiusa il 29 e il 30 ottobre 2012) fa comprare il
  24 ottobre invece del 26, che allora si sarebbe scelto: è uno sguardo nel futuro di due giorni, solo negli anni che si leggono e basta;
  si lascia e si scrive. Nel 2016-2024 non succede (l'unica chiusura imprevista, il 5 dicembre 2018, è a inizio mese).
* **Il 98%** si calcola sul valore del conto alla chiusura di T−3, prima dei costi (che escono dai contanti); fra T−3 e T non si riporta
  al 98%.
* **Gli altri giorni del mese** (da leggere): dalla chiusura di T del mese prima a quella di T−3. Nei 3 giorni e negli altri giorni si
  legge IEF intero (non il 98% del conto), prima dei costi, meno i contanti composti degli stessi giorni; accanto la media al giorno.
* **L'agosto 2002-2015**: la stessa asticella (le serie del conto più le 2 della prova), i trimestri da agosto 2002; l'esame della
  miscela lì non si può fare (la miscela della prova 25 parte nel novembre 2016).
* **TLT**: le finestre vengono dal calendario di IEF; un giorno di IEF senza la chiusura di TLT prende quella prima, e si conta.
* **IEF tenuto sempre** si aggiunge alle letture accanto (non cambia l'esito): `METODO.md`, sezione 1, chiede il confronto con chi compra
  e tiene gli stessi titoli, e l'esame scritto sopra non lo prevedeva.
