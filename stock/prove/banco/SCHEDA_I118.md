# Scheda I118 — la coasimmetria con il mercato

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md` (forma, costi,
periodo, esame). Idea I118 di `REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le azioni che vanno peggio proprio nei mesi in cui il mercato fa movimenti grandi (coasimmetria negativa) sono sgradite a chi investe e
per questo rendono di più; quelle che vanno bene in quei mesi (coasimmetria positiva) fanno da assicurazione e rendono di meno.

* Harvey e Siddique, «Conditional Skewness in Asset Pricing Tests», *Journal of Finance* 55 (2000). Copia libera: non trovata in questo
  giro (la pagina dell'autore risponde 404).
* La definizione esatta del segnale viene dalla raccolta Open Source Asset Pricing (Chen e Zimmermann, segnale «Coskewness», file
  `SignalDoc`, https://www.openassetpricing.com/): 60 mesi di rendimenti mensili, rendimenti meno la loro media, verso −1 (si compra la
  coasimmetria bassa). La raccolta scrive che così replica lo studio da vicino.

## 2. La forma

**A** (un segnale per titolo, comprati e venduti), passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D), con i soli prezzi fino a D.
* **I rendimenti:** per ogni membro dell'S&P 500 di D, i **60 rendimenti mensili** che finiscono a D (dalla chiusura dell'ultimo giorno di
  borsa di un mese a quella del mese dopo, prezzi rettificati per dividendi e frazionamenti). Il mercato è lo SPY, rettificato allo stesso
  modo. A entrambi si toglie il tasso del mese: DTB3 di FRED dell'ultimo giorno del mese prima, diviso 100 e diviso 12.
* **Servono tutti e 60 i mesi**; chi ne ha meno resta senza segnale.
* **Il calcolo:** e_i = rendimento del titolo meno la sua media dei 60 mesi; e_m = rendimento dello SPY meno la sua media dei 60 mesi.
  Coasimmetria = media(e_i × e_m²) / ( radice(media(e_i²)) × media(e_m²) ).
* **Il verso:** si compra il 20% con la coasimmetria **più bassa** (la più negativa), al massimo 50; si vende allo scoperto il 20% con la
  **più alta**, al massimo 50. Il resto come la forma A.

## 4. I dati

* Prezzi giornalieri di Alpaca nel lavoro di GitHub (dal 2016), DTB3 di FRED. Nessun caricatore nuovo.
* Con i prezzi dal 4 gennaio 2016 il primo rendimento mensile è febbraio 2016; i 60 mesi sono pieni a fine **gennaio 2021**: decisioni
  da fine gennaio 2021 a fine novembre 2024 (**47 decisioni**), prima in contanti (come la prova 13).

## 5. La famiglia

**«la volatilità del singolo titolo»** (prove 12 e 70): la forma dei rendimenti del titolo, l'asimmetria come le azioni lotteria.

## 6. La previsione scritta prima (non decide)

Dallo scettico (`IDEE_DA_SSRN.md`, allegato 3, calcolo sulla raccolta): 1994-2014 quasi zero (0,03% al mese, t 0,18); 2016-2024 0,575%
al mese (t 2,18) ma senza i 5 mesi migliori 0,24% (t 1,05), e il 75% della somma viene dal 2021-2024; correlazione 0,45 con il «value»;
Hou, Xue e Zhang non la replicano (t −0,85); probabilità che non sia fortuna 0,14-0,30 contando i 207 segnali della raccolta. Nessun t
stimato per la nostra forma con i costi.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il verso.** La riga del registro dice «comprate le azioni che scendono meno quando il mercato crolla»: è il **contrario** dello studio
  e della raccolta (si compra la coasimmetria più negativa, cioè le azioni che vanno peggio quando il mercato si muove tanto). La scheda
  segue lo studio; la riga del registro va corretta dalla sessione principale.
* **Il mercato:** lo SPY al posto dell'indice di tutta la borsa pesato per valore (non c'è gratis giorno per giorno).
* **Terzi e pesi per capitalizzazione** dello studio → il 20% e i pesi uguali della forma A.
* **La storia:** 60 mesi pieni, nessun minimo più basso (non è scritto nella raccolta e non lo sceglie la scheda): si parte nel 2021, con
  47 decisioni; il t sarà debole anche per questo.
* **Anni già visti.** Il segnale è stato scelto fra 207 proprio perché andava bene nel 2015-2024: un buon risultato qui conferma poco; la
  conferma vera è il periodo chiuso o i giorni in avanti (lo scettico proponeva solo in avanti dal gennaio 2027).
