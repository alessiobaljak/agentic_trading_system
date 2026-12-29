# Prova 216: le frazioni pagate in contanti a prezzo fisso nei raggruppamenti di chi lascia la borsa

Scritta il 29 dicembre 2026, prima di ogni calcolo. Nessun prezzo né rendimento guardato.

## Perché dovrebbe funzionare
* Una piccola società che vuole lasciare la borsa fa un raggruppamento (per esempio 1 azione nuova ogni 500, a volte seguito da un frazionamento
  inverso) e paga in contanti, a un prezzo fisso scritto nei documenti, chi ha meno di 500 azioni. Il prezzo ha di solito un premio sul mercato.
* La parte opposta è la società, che paga per togliere i piccoli soci. I grandi non possono approfittarne: il limite è di poche centinaia o
  migliaia di azioni per conto. Per questo il premio può restare.
* Fonti: regola 13e-3 della SEC (sec.gov, «Going Private Transactions, Rule 13e-3 and Schedule 13E-3»); investor.gov, «reverse stock splits»;
  video «The Hidden Opportunity in Reverse Stock Split Arbitrage», youtube.com/watch?v=vWpGtj-5pCg (autore e data non verificati; i guadagni
  dichiarati non contano come prova).
* Parenti: 147 (arrotondamento delle frazioni all'intero) e 143 (offerte di riacquisto con precedenza ai pacchetti piccoli). Domanda diversa: qui
  le frazioni non si arrotondano e non c'è un'offerta a cui aderire, c'è un pagamento obbligatorio in contanti a prezzo fisso.

## Dati
* Ricerca nel testo della SEC (`efts.sec.gov/LATEST/search-index`), moduli SC 13E3, DEF 14A, PRE 14A e 8-K, 2016-2024, con «reverse stock split»
  insieme a «fractional», «cash», «odd lot», «reverse/forward». Controllo fatto: 41 società con un SC 13E3 su un raggruppamento, di cui 10 nel
  cui documento principale compare una borsa principale. La ricerca a volte risponde con errore 500: si riprova.
* Prezzi: barre giornaliere non corrette di Alpaca, dal 2016, con `asof` per le società uscite dalla borsa. SPY con i dividendi.
* Solo dati fino al 31 dicembre 2024.

## Universo
Ogni caso in cui tutte queste cose sono scritte nei documenti: titolo quotato a NYSE, Nasdaq o NYSE American quando esce il documento;
prezzo in contanti per azione fisso (no medie di mercato future); soglia di azioni. Si escludono i casi in cui il documento dice che chi tiene le
azioni presso un intermediario non viene pagato. Entrano anche i casi annullati o non approvati. L'elenco completo, con gli esclusi e il motivo,
si salva **prima** di scaricare i prezzi.

## Segnale
Il primo documento depositato con prezzo e soglia definitivi (di norma DEF 14A o 8-K). Noto all'ora di accettazione della SEC.

## Entrata, uscita, quote
* Entrata all'asta di chiusura della prima seduta che segue l'accettazione di almeno un'ora, se il prezzo in contanti supera il prezzo di chiusura
  almeno della soglia della versione. Se il premio compare dopo, si entra alla prima chiusura in cui c'è, fino a 2 sedute prima dell'efficacia.
* Azioni: soglia del documento meno 1 (se è un intervallo, il minimo meno 1), al massimo il 10% del conto. Conto fisso di **10.000 $**.
* I soldi vengono dallo SPY. Uscita: all'efficacia si incassa il prezzo fisso; i contanti restano fermi a zero per 10 sedute, poi tornano in SPY.
* Operazione annullata o non approvata: si vende alla chiusura della seduta dopo l'annuncio.
* **V1 (fissata)**: premio almeno 3%. **V2**: premio almeno 8%.

## Spese
0,0043 $ per azione per lato nelle aste; per i titoli che non hanno asta leggibile 0,10% per lato; tasse SEC e FINRA sulle vendite. Accanto,
come informazione, la stessa V1 con 38 $ di spesa dell'intermediario per operazione societaria (cifra ipotetica, non presa da un listino) e la stessa V1 con un conto di 100.000 $.

## Lettura, scritta prima (periodo: 2016 - 31 dicembre 2024)
La versione fissata V1 passa solo se:
1. rende più dello SPY degli stessi giorni e la discesa peggiore non è superiore;
2. le due probabilità di battere lo SPY sono tutte e due almeno 0,80 (`stock/README.md`; `ricerca/prova_001/esame.py` con `contanti=`,
   `sharpe_versioni=`, `n_versioni=2`);
3. segnale rimescolato: in 100 giri ogni evento si sposta su un titolo a caso di pari fascia di prezzo e scambio, stessi giorni e stessa spesa,
   uscita al prezzo di mercato; il punto 1 passa al massimo in 5 giri.
Accanto: esame intero con anni e t, V2, numero di casi per anno, guadagno per caso in dollari. Con meno di 10 casi si scrive che la prova non
può dire se è fortuna.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice. Passa se rende più dello SPY con discesa non superiore e almeno i due terzi dei casi guadagnano più dello SPY degli stessi giorni.

## Cosa la farebbe fallire
Troppo pochi casi; operazioni annullate dopo un premio largo; prezzo di mercato già al livello del contante; **rischio non provabile sul
passato**: l'intermediario (Alpaca) potrebbe sommare i conti dei clienti e non pagare le frazioni. Prima di ogni soldo va chiesto a lui.

## Si consegna
`casi.csv`, `prova.py`, `varianti.csv`, `RISULTATI.md`, `AMBIGUITA.md` con l'ora.

## Stima (non è un risultato)
Se riesce: da 1 a 3 punti l'anno su un conto di 10.000 $, quasi niente su 100.000 $. Probabilità di passare la lettura: circa 0,20.
