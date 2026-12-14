# Prova 48: le «migliori idee» dei gestori dai deposito 13F (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato nuovo)
Ogni gestore americano con più di 100 milioni di dollari in azioni deposita ogni trimestre alla SEC l'elenco delle sue posizioni (modulo 13F,
entro 45 giorni dalla fine del trimestre). Nessuna prova del registro lo ha usato (cercato nel registro e in `PROPOSTE_SCOUT.md`: l'ultima
riga dice «13F non proposto: manca la mappa CUSIP-simbolo»; **la mappa ora c'è**: OpenFIGI, vedi «Dato»). I 212 segnali degli studi (prove 46-47)
usano solo l'ampiezza del possesso dei fondi (Chen, Hong e Stein 2002), non le singole scelte dei gestori migliori.
Studi: Cohen, Polk e Silli 2010, «Best Ideas» (SSRN 1364827: l'idea con il peso più alto di un gestore rende più delle altre sue posizioni);
Wermers, Yao e Zhao 2012, «Forecasting Mutual Fund Alphas using Holdings Data» (Review of Financial Studies); Griffin e Xu 2009, «How Smart
Are the Smart Guys? A Unique View from Hedge Fund Stock Holdings» (Review of Financial Studies 22). **Avvertenza**: gli studi sono su dati
vecchi e il copiare i 13F rende meno dopo la pubblicazione; per questo la prova usa solo il 2016-2024 e un ritardo prudente.
Chi perde dall'altra parte: chi vende a un gestore informato e che concentra il rischio; il guadagno, se c'è, è il premio dell'informazione
lenta (ritardo di 45 giorni). **Guadagna anche quando la borsa scende**: la posizione è coperta con lo SPY venduto (rendimento in eccesso).
Pochi scambi: 4 ribilanci l'anno.

## Dato (scarico di prova riuscito il 14 dicembre 2026)
* SEC, «Form 13F Data Sets»: `https://www.sec.gov/files/structureddata/data/form-13f-data-sets/AAAAqN_form13f.zip` (provati con la sola testata:
  2016q1, 2020q2, 2023q4, risposta 206; e un file intero scaricato, 73 MB, con COVERPAGE, SUBMISSION, INFOTABLE). Serve un'intestazione
  del programma (`User-Agent`) con un recapito generico, non quello del proprietario; la SEC rifiuta a tratti: pause di 4 secondi. Trimestri 2013q2-2024q3.
  Campi: `CUSIP`, `VALUE` (dal 2023 in dollari, prima in migliaia: da normalizzare con un controllo), `SSHPRNAMT`, `PUTCALL` (si scartano opzioni),
  `FILING_DATE`, `PERIODOFREPORT`, nome del gestore.
* CUSIP → simbolo: OpenFIGI `https://api.openfigi.com/v3/mapping` (provato: 037833100 → AAPL, risposta 200, senza chiave); 25 CUSIP per chiamata,
  circa 25 chiamate al minuto. **Limite**: il simbolo è quello di oggi: le società uscite dalla borsa non si mappano (survivorship). Si misura la
  quota del valore 13F mappata ogni trimestre e si mette in tabella; se sotto l'85% in un trimestre, quel trimestre non si giudica e lo si dice.
* Prezzi non aggiustati e aggiustati dalle barre Alpaca già in `stock/ricerca/dati/` (come la prova 31); universo: le 1.000 azioni con più
  scambi in dollari nei 12 mesi prima del segnale. SPY da Yahoo/Alpaca. Fino al 31 dicembre 2024 (`vault.py`).

## Il segnale (tutto con dati noti alla data)
Un trimestre T (fine marzo, giugno, settembre, dicembre) diventa noto il **46° giorno dopo la fine** (dopo la scadenza dei 45 giorni; si usano
anche i depositi tardivi solo se la `FILING_DATE` è entro quel giorno). Ordine al **prezzo d'asta di chiusura** del primo giorno di borsa aperto
dopo il 46° giorno; tenuta fino alla stessa data del trimestre dopo.
* **Gestori ammessi**: 10-150 posizioni in azioni comuni, valore delle azioni almeno 100 milioni di dollari al trimestre, depositati in almeno
  8 dei 12 trimestri precedenti (concentrati e attivi; non si sa chi è un fondo speculativo: la concentrazione è il sostituto).
* **Idea migliore** di un gestore: le 3 posizioni con il peso maggiore **in eccesso al peso di borsa** (peso nel portafoglio meno peso della
  società nel valore totale della borsa, valore = prezzo non aggiustato × azioni dal 10-K/10-Q di EDGAR, come la prova 31).
* **Gestori bravi** (solo per le varianti 4-6): rendimento dei 4 trimestri precedenti delle sue posizioni ammesse (pesi del 13F, rendimenti
  dai nostri prezzi, **senza** guardare i trimestri dopo T), nel terzo migliore fra i gestori ammessi.

## Varianti (6, tutte e sole queste; tutte coperte con lo SPY venduto per lo stesso valore comprato; pesi uguali)
1. Comprate le 20 azioni che compaiono più volte fra le «idee migliori» di tutti i gestori ammessi nel trimestre.
2. Come la 1 con le 50 azioni.
3. Come la 1 ma solo le idee **nuove** (non erano fra le idee migliori dello stesso gestore al trimestre prima), 20 azioni.
4. Come la 1 ma contando solo i gestori bravi, 20 azioni.
5. Come la 4, 50 azioni.
6. Le 20 azioni che i gestori bravi hanno comprato di più in dollari come nuova posizione (da zero al trimestre prima).
**Conti accanto, non varianti**: la quota di valore 13F mappata; il numero di gestori ammessi per trimestre; lo stesso della 1 senza la
copertura (beta); la correlazione con le prove 46-47.

## Costi
Asta di chiusura: mezzo scarto per fascia di scambi dalla prova 30 (`ricerca/prova_030/risultati/costi_per_fascia.csv`) più la tassa SEC sul
lato venduto; **lo SPY venduto** paga 1,5 punti base per lato e il prestito è zero per lo SPY; nessuna azione venduta. Controllo accanto con
costi doppi e con un ritardo di un trimestre intero (se il segnale vive solo nei primi giorni, sparisce).

## L'esame (2016-2024, tutti i mesi del periodo)
Rendimenti mensili del portafoglio coperto, **date di fine mese allineate con quelle dello SPY** (lezione delle prove 46-47: si controlla che
restino almeno 105 mesi su 108; sotto, la prova non si giudica e si corregge il calendario). Sharpe netto, t robusto da 3 (6 ritardi mensili),
probabilità che non sia fortuna almeno 0,80 con sconto **N = 6** (famiglia nuova), ogni anno solare positivo, batte lo SPY con probabilità
almeno 0,80 (la strategia coperta si confronta con contanti e con lo SPY per unità di rischio: `VAULT.md`). Chi passa: revisore, periodo chiuso.

## Cosa si consegna
`scarica.py` (13F e OpenFIGI, con pause e cartella a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (6 righe), `mappa_quota.csv`, test.
