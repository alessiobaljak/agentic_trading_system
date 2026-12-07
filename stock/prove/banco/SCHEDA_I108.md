# Scheda I108 — il modello a molti segnali deboli (rete neurale sulle caratteristiche dei titoli)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I108 di
`REGISTRO.md`, lotto 6 della coda della prova sui dati (dati da procurare). Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Molti segnali deboli sui titoli (slancio, volatilità, scambi, dimensione, conti) messi insieme da un modello che impara anche le loro
combinazioni prevedono il rendimento del mese dopo meglio di ognuno da solo.

* Gu, Kelly e Xiu, «Empirical Asset Pricing via Machine Learning», *Review of Financial Studies* 33(5), 2020, copia dell'autore
  https://dachxiu.chicagobooth.edu/download/ML.pdf e appendice https://dachxiu.chicagobooth.edu/download/ML_supp.pdf (lette il 7
  dicembre): 94 caratteristiche per titolo (tabella A.6), ordinate e portate fra −1 e 1 ogni mese, i mancanti alla mediana; la rete
  migliore è **NN3** (tre strati da 32, 16 e 8 neuroni, ReLU); parametri dell'appendice (tabella A.5): penalità L1 fra 10⁻⁵ e 10⁻³,
  passo di apprendimento fra 0,001 e 0,01, lotti da 10.000, 100 epoche, arresto dopo 5 epoche senza miglioramento, Adam, media di 10
  reti con semi diversi; addestramento che si allunga di un anno ogni anno, convalida sugli ultimi 12 mesi, rifatto una volta l'anno.

## 2. La forma

**A** (un segnale per titolo, comprati e venduti), passo **mensile**; il segnale è la previsione del modello.

## 3. Il segnale esatto

* **Le caratteristiche (20):** quelle della tabella A.6 che vengono solo dai prezzi e dagli scambi giornalieri («CRSP», mensili):
  baspread, beta, betasq, chmom, dolvol, idiovol, ill, indmom, maxret, mom1m, mom6m, mom12m, mom36m, mvel1, pricedelay, retvol,
  std_dolvol, std_turn, turn, zerotrade. **Le definizioni** sono quelle del codice pubblico che rifà i dati dello studio
  (https://feng-cityuhk.github.io/EquityCharacteristics/, indicato dal sito dell'autore), con le barre giornaliere di Alpaca al posto di
  CRSP, le azioni in circolazione della SEC (`P039_azioni`) al posto di quelle di CRSP e il codice SIC della SEC (`stock/dati/sedi.py`)
  per l'industria. Una caratteristica senza la storia che chiede (per esempio mom36m prima del novembre 2018) è mancante.
* **La preparazione:** ogni fine mese, fra i membri dell'S&P 500 con la chiusura del giorno, ogni caratteristica ordinata e portata
  fra −1 e 1; i mancanti a 0 (la mediana).
* **Il bersaglio:** il rendimento del mese dopo (chiusure rettificate) meno i contanti dello stesso mese (DTB3).
* **Il modello:** NN3 come sopra, perdita quadratica, normalizzazione dei lotti, media di 10 reti; la penalità L1 scelta fra 10⁻⁵, 10⁻⁴
  e 10⁻³ e il passo fra 0,001 e 0,01 con l'errore sui mesi di convalida (6 combinazioni, scelte dal programma, non da chi guarda).
* **Le finestre:** primo addestramento con i bersagli da dicembre 2016 a dicembre 2017, convalida gennaio-dicembre 2018, previsioni per il
  2019; ogni dicembre l'addestramento si allunga di un anno e la convalida si sposta sugli ultimi 12 mesi. Previsioni dal gennaio 2019 al
  dicembre 2024; prima, contanti fuori dall'esame.
* **Il verso:** **+1**: comprato il 20% con la previsione più alta, venduto il 20% con la più bassa, al massimo 50 per lato.

## 4. I dati — la sezione che decide se la prova si fa

* **Gratis, con lavoro:** le 20 caratteristiche dei prezzi e degli scambi si calcolano dalle barre di Alpaca (già nostre), dalle azioni
  in circolazione della SEC (`prove/dati/P039_azioni.csv.gz`, già nostro) e dai codici SIC della SEC (`stock/dati/sedi.py`). **Programma
  nuovo** (le caratteristiche e la rete), con una libreria per le reti (PyTorch, solo processore) nel file dei requisiti delle prove
  delle azioni (`stock/requirements.txt`, o quello che usa il lavoro di GitHub delle azioni).
* **A pagamento, non necessari:** le 94 caratteristiche dello studio vengono da CRSP e Compustat via WRDS (**prezzo su richiesta**, per
  istituzioni). Il file dei dati sul sito dell'autore («datashare.zip», «UPDATED June 2021») è gratuito, ma è aggiornato al 2021, quindi
  senza il 2021-2024, e, per quanto si sa (non aperto, da verificare), usa i codici dei titoli di CRSP senza i simboli: non basta da solo.
* **Le 74 caratteristiche dei conti** (Compustat) si potrebbero rifare dai conti della SEC (dal 2009), con molto lavoro: non entrano in
  questa variante (punto 7).

## 5. La famiglia

**Nuova: «apprendimento automatico»**: un modello che mette insieme molti segnali; molti di loro sono di famiglie già bocciate (rimbalzo,
momento, volatilità del titolo).

## 6. La previsione scritta prima (non decide)

Revisore del 6 dicembre (`REGISTRO.md`, riga I108): dopo i costi e dopo il 2005 le strategie con l'apprendimento automatico non reggono
(Azevedo, Hoegner e Velikov, 2025); i dati delle caratteristiche non sono gratuiti (vero per le 94; le 20 dei prezzi sì).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Una sola variante: le 20 caratteristiche dei prezzi e degli scambi**, senza i conti e senza le 8 variabili dell'economia: nello studio
  le più importanti sono proprio quelle dei prezzi (slancio, liquidità, volatilità).
* **L'S&P 500** al posto di tutte le azioni americane (la riga dice «aziende medie»: la composizione storica dell'S&P 400 non l'abbiamo
  gratis): è l'universo della forma A.
* **Addestramento corto** (da un anno di dati) al posto dei 18 anni dello studio: i dati di Alpaca partono nel novembre 2015.
* **La griglia dei parametri** (3 penalità × 2 passi) dentro gli intervalli della tabella A.5: la scelta la fa la convalida.
* **Il 2019-2024 è dopo il campione dello studio** (fino al 2016): vale come prova fuori campione.
