# Scheda I117 — la stagionalità degli utili

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I117 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Molte aziende guadagnano sempre di più in un certo trimestre dell'anno (per esempio i negozi a Natale). Il mercato lo dimentica: quando
esce il comunicato di quel trimestre «forte», l'azione sale più delle altre; per il trimestre «debole» succede il contrario.

* Chang, Hartzmark, Solomon e Soltes, «Being Surprised by the Unsurprising: Earnings Seasonality and Stock Returns», *Review of
  Financial Studies* 30 (2017); copia del convegno NBER 2014:
  https://img.nber.org/conferences/2014/BEf14/Chang_Hartzmark_Solomon_Soltes.pdf (sezioni 3.2 e 3.3, tabella II).

## 2. La forma

**A**, passo **mensile**, solo fra i membri che si aspetta comunichino i risultati nel mese che viene.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Chi comunica nel mese che viene:** i membri con un modulo 8-K con la voce 2.02 della SEC depositato nello **stesso mese di calendario
  dell'anno prima** del mese che viene (decisione di fine gennaio 2018 → un 8-K 2.02 nel febbraio 2017). Lo studio fa così per non usare
  la data vera, che si sa solo dopo.
* **Il trimestre t:** il trimestre dell'esercizio che viene dopo l'ultimo trimestre con l'utile depositato prima di D (quello che si
  aspetta venga comunicato).
* **L'utile per azione** di ogni trimestre: diluito, dai conti della SEC; il quarto trimestre = l'utile dell'anno meno i primi tre;
  rettificato per i frazionamenti (archivio di Alpaca) alla stessa base.
* **EarnRank:** i 20 trimestri da t−23 a t−4 (servono tutti e 20) si mettono in fila dal più piccolo (rango 1) al più grande (rango 20),
  a parità rango medio; EarnRank = media dei ranghi dei trimestri **t−4, t−8, t−12, t−16, t−20** (lo stesso trimestre degli anni prima).
* **Il verso:** fra chi comunica nel mese che viene, si compra il 20% con l'EarnRank **più alto** (trimestre storicamente forte), si vende
  allo scoperto il 20% **più basso**; al massimo 50 per lato. Con meno di 100 titoli con il segnale, quel mese in contanti.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: (1) **i frazionamenti prima del 2 novembre 2015**
  (dove le barre di Alpaca non arrivano, mentre la fila dei 23 trimestri delle decisioni fino a circa metà 2021 comincia prima) vengono da
  **Yahoo** (eventi «split» dal 2009); dal 2 novembre 2015 dalle barre. Se Yahoo non dà il titolo, o i suoi frazionamenti dal 2 novembre
  2015 non sono quelli delle barre, l'azienda resta fuori quando la sua fila contiene valori depositati prima del 2 novembre 2015. (2)
  **Il quarto trimestre** si calcola solo se l'anno e i primi tre vengono dallo stesso elemento XBRL; altrimenti niente quarto (la fila si
  interrompe) e si conta. (3) **Il limite d'età**: il trimestre t−1 deve finire non più di 200 giorni prima di D; altrimenti il titolo
  resta fuori.

## 4. I dati

* **Caricatore nuovo (comune al lotto 2):** i fatti delle aziende della SEC (`companyfacts`, uno per azienda, o il pacchetto unico
  `companyfacts.zip` della SEC), con la data di deposito di ogni valore; per ogni periodo si tiene il **primo valore depositato** (un
  bilancio corretto dopo non entra prima del tempo). Serve l'indirizzo di contatto della SEC (`SEC_CONTATTO`, come
  `stock/dati/azioni_circolazione.py`): la cache di quel caricatore tiene solo le azioni in circolazione, quindi i fatti vanno scaricati di
  nuovo.
* Le date degli 8-K 2.02: `prove/dati/P030_comunicati.csv.gz` (dal 2016); per le decisioni del 2016 servono quelle del 2015, che
  `stock/dati/bilanci.py` legge dagli stessi elenchi della SEC. Se mancano, si parte da fine dicembre 2016.
* I conti della SEC in formato leggibile partono dal 2009-2011: per una decisione del 2016 i trimestri da t−23 ci sono per quasi tutte le
  grandi aziende. Decisioni da fine gennaio 2016 a fine novembre 2024.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: i frazionamenti di Yahoo (`stock/dati/yahoo.py`,
  `frazionamenti`, dati gratuiti ammessi da `BANCO.md`), scaricati una volta e tenuti fuori dal repository.

## 5. La famiglia

**«calendario dell'azienda»** (prove 30, 38 e 55).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN.md`, allegato 2): Sharpe lordo circa 0,49; **t circa 1,2** su circa 72 mesi attivi (circa 0,8 con
il calo dopo la pubblicazione); costi 30-36 punti base per mese attivo contro 17-27 di guadagno atteso; il lato comprato è in gran parte
il premio del comunicato, già bocciato (prova 30). Nello studio, 1972-2013: 34,7 punti base al mese a pesi uguali (t 3,13), 55,1 per
capitalizzazione.

## 7. I punti che la forma lascia aperti, chiusi prima

* **I mesi con pochi comunicati** (marzo, giugno, settembre, dicembre: 29-48 nell'S&P 500, `IDEE_DA_SSRN.md`) restano sotto i 100 titoli:
  contanti. Si fanno circa 8 mesi l'anno.
* **Quinti e pesi:** lo studio fa i quinti del mese con almeno 10 titoli per lato e pesi uguali o di valore → il 20%, pesi uguali, la
  soglia dei 100 della forma A.
* **L'utile:** diluito per azione, non «senza le voci straordinarie» (dopo il 2015 le voci straordinarie non esistono più nei conti
  americani); lo studio scrive che i risultati reggono anche con l'utile totale.
* **Il quarto trimestre** come differenza fra l'anno e i primi tre: approssimato, perché il numero delle azioni cambia nell'anno.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: senza i frazionamenti prima del 2015, un'azienda
  con un frazionamento fra il 2010 e l'ottobre 2015 (Apple 7:1 nel 2014, per esempio) avrebbe i trimestri vecchi nella base vecchia, e
  l'EarnRank misurerebbe la data del frazionamento invece della stagionalità (prova a mano del revisore: 18 contro 13). Per questo Yahoo,
  o fuori (sezione 3). I risultati contano i simboli senza Yahoo, i titoli lasciati fuori per questo, i quarti trimestri non calcolati e i
  titoli fuori per l'età.
