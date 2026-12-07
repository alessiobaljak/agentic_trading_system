# Scheda I143 — la puntualità nei depositi alla SEC

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I143 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le aziende che depositano i conti trimestrali presto dopo la fine del trimestre rendono di più di quelle che li depositano tardi: chi ha
notizie cattive tende a rimandare.

* Zhu, «Filing Discipline: Regulatory Disclosure Behavior and the Cross-Section of Stock Returns» (2025-2026): **non letto**, nessuna
  copia libera; dal solo riassunto del motore di ricerca: tre misure dai tempi dei depositi (ritardo del trimestrale, avvisi di ritardo
  NT, irregolarità degli 8-K), quinti su circa 2.250 azioni, 2010-2025.
* Il precedente **letto per intero**: Bannouh, Geng e Peeters, «Filing, Fast and Slow: Reporting Lag and Stock Returns», bozza del 5
  agosto 2019 (PDF di terzi, NN Investment Partners): quinti a pesi uguali a ogni fine mese sul ritardo fra la fine del periodo e il
  deposito del 10-K o del 10-Q; un deposito del mese t entra nel portafoglio del mese t+1 (sezione 3.1, tabella 2).
* **La regola qui sotto è la versione più vicina a quello che si legge:** il ritardo del trimestrale, la prima misura di Zhu e quella
  della tabella 2, pannello B, di Bannouh e altri.

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il ritardo** = giorni di calendario fra la fine del trimestre (`reportDate`) e il deposito (`filingDate`) dell'**ultimo 10-Q**
  depositato prima di D e non più di 12 mesi prima (le correzioni «10-Q/A» non contano).
* **Il verso:** si compra il 20% con il ritardo **più breve**, si vende allo scoperto il 20% con il **più lungo**; al massimo 50 per lato;
  a parità di giorni, ordine alfabetico (regola della forma A).

## 4. I dati

* Gli elenchi dei depositi della SEC (`https://data.sec.gov/submissions/CIK##########.json`), già scaricati per i membri dell'S&P 500
  da `stock/dati/bilanci.py` (in `~/stock_dati/sec`): hanno tipo, data di deposito e data di fine periodo. **Serve solo un lettore
  piccolo**, nessun dato nuovo (per i codici mancanti, lo stesso scarico di `bilanci.py`).
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«comunicato»** (prove 30, 34 e 58): lo stesso meccanismo della prova 58 (chi è in ritardo rende meno), con una regola diversa (una
classifica mensile, non un evento).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 17): t **circa 0,8-1,0** con i costi minimi, **zero o meno** con i
costi visti nelle prove 39 e 41; a 18 mesi l'effetto è zero; la prova 58 ha dato t −0,65. Bannouh e altri, 2007-2018, prima dei costi:
alfa fino a 40 punti base al mese per il 10-Q.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Una misura sola** (il ritardo del trimestrale) invece delle tre di Zhu: le altre due non hanno una definizione leggibile.
* **Il ritardo grezzo, non rispetto alla storia dell'azienda:** secondo il riassunto, la misura «rispetto alla propria storia» non rende
  fuori campione; conta il livello fra aziende.
* **Solo il 10-Q:** il 10-K ha una scadenza diversa (60 giorni contro 40 per le grandi) e mescolarli ordinerebbe le aziende per il tipo di
  bilancio; nel quarto trimestre resta il ritardo dell'ultimo 10-Q.
* **Pesi uguali e il 20%**, come lo studio letto (quinti a pesi uguali).
