# Scheda I132 — le lettere di commento della SEC

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I132 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando la SEC rivede i bilanci di un'azienda e le scrive, la lettera diventa pubblica solo settimane dopo la fine della revisione; i
dirigenti lo sanno prima e il prezzo scende dopo la pubblicazione.

* Repository «Crane-lupert/sec-comment-letter-alpha» (https://github.com/Crane-lupert/sec-comment-letter-alpha), README e
  pre-registrazione letti come riassunto: segnale A, evento = la lettera della SEC (modulo UPLOAD) su EDGAR, finestra dal giorno +1 al +60
  di calendario, vendute le aziende con la lettera contro controlli abbinati.
* Ryans, «Textual classification of SEC comment letters», *Review of Accounting Studies* 26 (2021), versione accettata (LBS Research
  Online), tabelle 1 e 4: in media nessun rendimento anomalo dopo la lettera (CAR da −1 a +90: +0,5%).
* Il meccanismo: Dechow, Lawrence e Ryans (2016), solo riassunti di terzi.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 6, e allegato C.

## 2. La forma

**C**, **venduto allo scoperto** il titolo e comprato lo SPY, con N fissato in giorni di calendario: fino al **60° giorno di calendario**
dopo la pubblicazione (circa 41 giorni di borsa).

## 3. L'evento esatto

* **Cos'è:** un modulo **UPLOAD** (lettera dello staff della SEC all'azienda) pubblicato su EDGAR per un membro dell'S&P 500. Una nuova
  lettera della stessa azienda entro 60 giorni dalla precedente è la stessa conversazione: non apre un evento.
* **Quando è pubblico:** la data di deposito di EDGAR del modulo UPLOAD è il giorno in cui la lettera esce. L'ora non è sicura: si entra
  all'apertura del **primo giorno di borsa dopo** quella data (lettura prudente).
* **Il verso:** venduto allo scoperto il titolo per il 2% del conto, comprato lo SPY per lo stesso valore; chiuso all'apertura del primo
  giorno di borsa dopo il 60° giorno di calendario dalla data di pubblicazione.
* Pesi uguali (2%): la gravità della lettera non si misura (punto 7). Al massimo 40 eventi aperti.

## 4. I dati

* SEC EDGAR, i file `submissions` di ogni azienda (già letti da `dati/bilanci.py`): i moduli UPLOAD con la data. Serve una funzione in più,
  non un caricatore nuovo. Gratis, con le regole della SEC dei caricatori già nel repository.
* Prezzi di Alpaca, membri dell'S&P 500 come le prove 30 e 70. Eventi dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**Nuova: «eventi dai depositi della SEC»** (con la I142).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 6): t atteso con i costi **circa 0,6-0,9**. Ha letto nel codice del
repository che fuori campione (2022-2024) le aziende con la lettera hanno fatto **meglio** dei controlli (l'idea avrebbe perso) e che nel
2015-2021 l'effetto è nullo (t 0,74); nelle due fasce più grandi niente (t −0,78 e −0,74).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il verso:** si vende, come dice l'idea e il meccanismo dello studio. Il segno opposto letto nel codice del repository riguarda anni
  dentro il nostro periodo: girare il verso per quel risultato sarebbe scegliere guardando i dati.
* **Niente gravità e niente argomento:** il repository li estrae con modelli linguistici a consumo (una spesa da chiedere al
  proprietario); qui tutte le lettere pesano uguale.
* **Solo la lettera della SEC (segnale A)**, non la risposta dell'azienda (CORRESP, segnale B).
* **Lo SPY e non i controlli abbinati** per settore e taglia: la copertura della forma.
