# Misura 75 — i giorni nuovi dal 1° ottobre 2026, a tavolino: le parti della miscela del demo, e il demo contro le sue regole

Regole scritte il 6 dicembre 2026 **prima di qualsiasi calcolo** (idea I75 di `REGISTRO.md`, priorità 1, dall'audit del 27 novembre),
committate prima del programma. È una **misura**, non una prova: non cambia nessuna regola, non ha un esame da passare, non aggiunge prove
al conto e **non apre il periodo chiuso** (nessun rendimento di una strategia prima del 1° ottobre 2026 si calcola o si stampa).

## Perché

Il periodo chiuso finisce il 30 settembre 2026. I giorni dopo non li ha visti nessuna prova e crescono ogni giorno. La miscela (prova 25:
le prove 7, 15 e 16 su SPY e QQQ) gira sul demo dal 12 novembre e dal 7 dicembre riparte con la leva 1,5. Due domande, prima della
ripartenza:

1. **Le sei parti si comportano come nel passato?** Guadagno rispetto allo SPY e legame con lo SPY sui giorni nuovi, contro tutte le
   finestre della stessa lunghezza del 2016-2024.
2. **Il demo fa quello che dicono le regole?** Ogni sera del demo, dall'11 novembre al 4 dicembre (l'archivio), le quote decise dal demo
   contro quelle che le regole della ricerca danno sugli stessi giorni. Se il demo sbaglia, la sua misura in avanti non vale niente, e
   l'errore continua dopo la ripartenza (il codice è lo stesso).

**La verità scomoda, scritta prima.** Con circa 45 sedute la prima domanda ha pochissima forza: lo Sharpe di 45 giorni ha un errore di
circa 2,4. Si vedono solo le differenze grosse, come una parte che non investe più, che investe sempre o che si muove al contrario dello
SPY. Non si conferma né si boccia un vantaggio. La seconda domanda invece ha forza piena: una quota sbagliata si vede in un giorno solo.

## Cosa si misura (e cosa no)

* **Le sei parti della miscela**, ognuna con le regole e i costi della sua prova: prova 7 (`p007.py`), prova 15 (`p015.py`, interesse
  6%, leva massima 1,5) e prova 16 (`p016.py`), ciascuna su SPY e QQQ. Poi **la miscela**: la media di ogni giorno delle sei serie con i
  costi, come `p025.py`, senza leva (la leva 1,5 del demo moltiplica e basta: misura 85).
* **Non si misurano qui**:
  * le prove 31 e 37: il revisore separato le ha bocciate (FAIL), e nessuna decisione dipende dai loro giorni nuovi;
  * la prova 53: bocciata da sola e per la miscela;
  * la prova 45 e la prima candela: sono sul demo con i loro diari, e la misura 79 ha già confrontato la candela di IEX con quella di
    tutte le borse.

  Possono entrare in una rifatta solo con una regola scritta prima.

## I dati

* **Barre al giorno di Alpaca** (feed `sip`, rettificate per dividendi e frazionamenti), con gli stessi caricatori delle prove:
  * per SPY e QQQ: `p003.prepara_titolo`;
  * per i membri dell'S&P 500 della prova 16: `p011.carica_tutti`.

  Si usano tipi di archivio nuovi per i giorni nuovi, per non mischiare l'archivio della ricerca. Nessun prezzo nel repository.
* **I membri dell'S&P 500 di ogni giorno**: l'elenco della ricerca (`p011.membri_dell_indice`) se copre il giorno; altrimenti l'elenco
  del demo (`avanti/sp500_membri.csv`, la stessa fonte delle sere del demo). Nei risultati si scrive quale elenco si è usato.
* **Le date della banca centrale**: `stock/dati/fomc.py`. Nella finestra c'è il comunicato del 28 ottobre 2026; quello del 9 dicembre c'è
  solo se il calcolo arriva fin lì.
* **I contanti**: come nelle prove 7, 15 e 16, senza cambiare niente.
* **Le serie del passato**: quelle salvate dalle prove, `prove/serie/P007_SPY.csv`, `P007_QQQ`, `P015_SPY`, `P015_QQQ`, `P016_SPY`,
  `P016_QQQ` e `P025_miscela` (2016-2024, con i costi). Lo SPY rettificato sugli stessi giorni, come le prove.
* **Il demo**: `avanti/archivio/2026-12-04/miscela_diario.csv` e `miscela_stato.json` (le sere dall'11 novembre al 4 dicembre).

## Il periodo e la partenza

* **I rendimenti** si contano dal 1° ottobre 2026 all'ultima seduta chiusa prima del calcolo, compresa.
* **I prezzi prima del 1° ottobre** servono solo per gli indicatori, come fa il demo ogni sera:
  * le 22 chiusure della calma;
  * le 200 sedute dell'ampiezza.
* **La partenza.** Il 1° ottobre, all'apertura, ogni parte entra nella posizione che le sue regole tenevano quel giorno, e paga i costi
  d'ingresso (a sfavore):
  * la calma: la quota decisa l'ultimo giorno di borsa della settimana prima, con le 21 sedute fino a quel giorno;
  * l'ampiezza: la quota decisa l'ultimo giorno di borsa di settembre;
  * la banca centrale: fuori, se il 1° ottobre non è la vigilia né il giorno di un comunicato.

  Poi valgono le regole di sempre, compresa la soglia del 10% sotto cui non si fanno ordini.

## Cosa si calcola

Per ciascuna delle sette serie (sei parti e miscela), sulle N sedute nuove:

* **I numeri della finestra:**
  * il guadagno totale con i costi;
  * il guadagno dello SPY sugli stessi giorni, e la differenza;
  * la quota dei giorni investiti e l'esposizione media;
  * il numero di ordini;
  * il legame con lo SPY: il beta, cioè la pendenza della regressione dei rendimenti di ogni giorno su quelli dello SPY.
* **Il confronto con il passato.** Dalle serie salvate del 2016-2024 si prendono tutte le finestre di N sedute consecutive (una per ogni
  giorno di partenza). Per ciascuna si calcolano il guadagno della serie, la differenza con lo SPY sugli stessi giorni e il beta. Sui
  giorni nuovi si scrive il **percentile** del guadagno e della differenza fra le finestre del passato. Si scrive anche l'intervallo dal
  5° al 95° percentile del beta delle finestre del passato.
* **Da leggere accanto, senza contare per la segnalazione:**
  * lo SPY e il QQQ sui giorni nuovi, e il loro percentile fra le finestre del passato;
  * gli ordini del passato per N sedute (dai risultati committati delle prove), contro quelli dei giorni nuovi.

## La segnalazione (scritta prima)

**Quando una serie è «da guardare».** Basta una di queste due cose:

1. la differenza con lo SPY sui giorni nuovi è sotto il 5° percentile delle finestre del passato;
2. il beta sui giorni nuovi è fuori dall'intervallo dal 5° al 95° percentile del passato.

**Una serie segnalata non si spegne e non si cambia.** La segnalazione va in `STATO.md`. Per le parti sul demo va anche al proprietario,
nel messaggio del lunedì. Decide lui.

**Il caso, scritto prima.** Con due condizioni a coda del 5% e del 10%, una serie che si comporta come il passato viene segnalata per
caso circa una volta su sette. Su sette serie ci si aspetta dunque circa una segnalazione per caso. Una segnalazione sola è attesa. Sono
un segnale due serie segnalate, oppure una segnalazione che si ripete nelle rifatte dei lunedì dopo.

## Il demo contro le sue regole (il confronto di ogni sera)

Per ogni sera del diario archiviato con il comando «sera», si confrontano gli stessi numeri e le stesse unità del diario, calcolati con
le regole della ricerca sugli stessi giorni:

* **la banca centrale**: dentro o fuori;
* **la calma di SPY e di QQQ**: 16% diviso la volatilità annua delle ultime 21 sedute, fra 0 e 1,5;
* **l'ampiezza**: 0,98 o 0,49, e la quota dei membri sopra la loro media di 200 sedute (nelle note del diario);
* **le sere di decisione**: le sere in cui il demo ha ricalcolato la calma (fine settimana) e l'ampiezza (fine mese).

**Tolleranze, scritte prima:**

* la banca centrale, l'ampiezza (0,98 o 0,49) e le sere di decisione devono essere **uguali**;
* la calma può differire al massimo di **0,02** in valore assoluto (il demo legge le chiusure rettificate di Alpaca la sera; una piccola
  differenza di dati è attesa);
* la quota dei membri sopra la media può differire al massimo di **2 punti percentuali**.

**Ogni differenza oltre la tolleranza** si scrive, con la causa se si trova. È un errore possibile del demo. La correzione passa dal
revisore del percorso degli ordini e dall'ok del proprietario, come ogni cambio al demo.

**Da leggere accanto:**

* il valore del conto della miscela nel diario, giorno per giorno, contro la serie a tavolino della miscela sugli stessi giorni;
* i prezzi a cui il demo ha comprato e venduto, contro i prezzi d'apertura che usa la ricerca.

## Rifare la misura

Lo stesso programma si può rifare ogni lunedì, con le stesse regole, sulla finestra che cresce. Ogni rifatta si aggiunge in cima a
`M075_risultati.md`, con la sua data. Le rifatte non decidono niente da sole: valgono la segnalazione e le tolleranze qui sopra.

Il confronto del demo con le sue regole, dopo la ripartenza del 7 dicembre, legge il diario nuovo (`avanti/miscela_diario.csv`) invece
dell'archivio, con le stesse tolleranze.

## Ambiguità chiuse il 6 dicembre 2026, prima del calcolo (dall'implementazione del programma)

Tutte scritte nella costante `AMBIGUITA` di `m075.py` e ristampate nei risultati. Le due che pesano di più:

* **La calma nel confronto con il demo.** Il diario scrive la quota **tenuta** dal demo, che cambia solo se la quota nuova si sposta di
  più del 10% del conto (|nuova − tenuta| × 0,98 > 0,10, `avanti/miscela.py`). Si confronta quindi **sera per sera, partendo dalla quota
  tenuta dal demo la sera prima**:
  * dove il demo cambia la quota, la sua quota contro quella della ricerca dello stesso giorno, entro 0,02;
  * dove il demo non la cambia in una sera di decisione, va bene se la quota della ricerca, allargata di 0,02, resta dentro la soglia;
  * le altre sere la quota non deve cambiare.

  Non si confronta con il percorso a tavolino dal 1° ottobre: il demo è partito l'11 novembre con le sue quote (deviazione scritta in
  `avanti/MISCELA.md`), e le differenze sarebbero tutte della partenza, non del codice. La prima sera del diario (11 novembre) è la
  partenza del demo e si segna come tale.
* **I diari.** L'archivio fino al 4 dicembre resta sempre, anche dopo la ripartenza; il diario nuovo si aggiunge quando ha righe «sera».

**Dopo la revisione separata (quattro revisori, nessun problema grave; 6 dicembre, ancora prima del calcolo):**

* il beta dei giorni nuovi si calcola **dal 2 ottobre**: il 1° ottobre la parte va dall'apertura e lo SPY da chiusura a chiusura. Per
  coerenza, anche il beta di ogni finestra del passato lascia fuori il suo primo giorno. Guadagno e differenza restano dal 1° ottobre;
* «beta non calcolabile» è solo un avviso: non rende una serie «da guardare»;
* nel confronto col demo, una seduta senza la riga «sera» si scrive «sera mancante». Conta come differenza solo se era una sera di
  decisione della ricerca e la sera dopo il demo non riprende la decisione «in ritardo»;
* la prima sera di ogni diario va in una sezione sua («la partenza del demo»), fuori dal conto delle differenze;
* le cause si scrivono solo se spiegano davvero la differenza; altrimenti «causa non trovata»;
* l'ampiezza è «non confrontabile» se meno del 90% dei membri ha 200 chiusure valide, come il controllo del demo;
* la soglia della calma tiene conto dell'arrotondamento a 4 decimali del diario;
* il programma si ferma se le barre non arrivano all'ultima seduta chiusa.

**Il programma non salva serie in `prove/serie/`**: lì finirebbero nel conto delle serie dell'asticella, e una misura non è una prova.
