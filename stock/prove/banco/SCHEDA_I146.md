# Scheda I146 — le plusvalenze latenti a forma di V (effetto disposizione)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I146 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi ha un'azione la vende più volentieri quando ci guadagna molto **o** ci perde molto (forma a V). Le azioni dove i detentori hanno, in
media, guadagni o perdite grandi subiscono vendite che ne abbassano il prezzo oggi: poi rendono di più.

* Li An, «Asset Pricing When Traders Sell Extreme Winners and Losers», *Review of Financial Studies* 29 (2016); copia dell'autore
  (bozza del 27 novembre 2014):
  http://www.columbia.edu/~la2329/Asset%20Pricing%20When%20Traders%20Sell%20Extreme%20Winners%20and%20Losers.pdf (sezione 3.2,
  equazioni 1-3, tabella 3).

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il giro giornaliero** V_g = volume del giorno g / azioni in circolazione quel giorno. Le azioni: l'ultimo numero di copertina
  depositato alla SEC prima di g (`prove/dati/P039_azioni.csv.gz`, codice SEC di allora da `P039_codici.csv.gz`), moltiplicato per i
  frazionamenti fra la sua data di riferimento e g (come la prova 39); il volume: quello di Alpaca non rettificato (tutte le borse).
* **I pesi dei giorni passati** (finestra: i 1.260 giorni di borsa, 5 anni, che finiscono a D): il giorno g pesa
  V_g × prodotto, su tutti i giorni s dopo g fino a D, di (1 − V_s): la quota comprata quel giorno e non ancora rivenduta. I pesi si
  dividono per la loro somma.
* **I prezzi:** chiusure rettificate per i frazionamenti (non per i dividendi), P_g; P_D quella di D.
* **Guadagno** = somma dei pesi × (P_D − P_g) / P_D sui giorni con P_g **sotto** P_D; **Perdita** = la stessa somma sui giorni con P_g
  **sopra** P_D (è un numero negativo). **VNSP = Guadagno − 0,17 × Perdita** (lo 0,17 è dello studio: la gamba dei guadagni pesa circa
  5,9 volte quella delle perdite).
* **Chi:** i membri con dati in almeno il **60% dei giorni della finestra** (regola dello studio) e almeno **10 giorni di scambi** nel mese.
* **Il verso:** si compra il 20% con il VNSP **più alto** (gruppo 5 dello studio), si vende allo scoperto il 20% **più basso** (gruppo 1);
  al massimo 50 per lato.

## 4. I dati

* Prezzi e volumi giornalieri di Alpaca nel lavoro di GitHub; azioni in circolazione dalla SEC già nel repository (prova 39);
  frazionamenti dall'archivio delle azioni societarie di Alpaca. Nessun caricatore nuovo.
* Il 60% di 5 anni sono 3 anni: decisioni da fine **dicembre 2018** a fine novembre 2024; prima in contanti.

## 5. La famiglia

**Nuova: «plusvalenze latenti»** (il prezzo medio a cui hanno comprato i detentori).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 20): fra le grandi, prima dei costi, t **fra −0,05 e 0,38**. Nello
studio (1970-2011) il portafoglio con il VNSP grezzo rende +0,61% al mese ma con **t 1,53** (non significativo); lo Sharpe 1,6 del
riassunto viene da una regressione, non da un portafoglio negoziabile.

## 7. I punti che la forma lascia aperti, chiusi prima

* **VNSP grezzo** (tabella 3, pannello A), non il residuo dopo sei controlli (la versione migliore dello studio, che chiede molte altre
  misure).
* **Prezzi rettificati per i frazionamenti:** il lettore riporta che la versione principale usa prezzi non corretti; senza correzione un
  frazionamento sembrerebbe una perdita enorme. Lo studio dice che con i prezzi corretti i risultati sono molto simili (tabella 8).
* **La finestra prima del 2021 è più corta di 5 anni** (ammesso dalla regola del 60%): i giorni vecchi pesano poco, perché ogni giorno è
  moltiplicato per la quota non ancora rivenduta.
* **Il volume del NASDAQ dimezzato** dello studio serve agli anni prima del 2004 (doppio conteggio): non si applica.
* **Pesi:** lo studio pesa per il rendimento lordo del mese prima (quasi pesi uguali) → pesi uguali della forma A.
