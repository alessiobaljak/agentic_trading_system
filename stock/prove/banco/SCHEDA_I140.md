# Scheda I140 — i tempi degli incassi dentro l'esercizio

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I140 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le aziende che trasformano in cassa molto capitale circolante nella seconda metà dell'esercizio (incassano a fine anno) hanno un premio
legato ai vincoli finanziari: rendono di più di quelle che incassano poco a fine anno.

* Hu, Li e Zhang, «Financial Constraints, Cash Flow Timing Pattern(s), and Asset Prices», *Journal of Financial Economics* 157 (2024);
  bozza degli autori (PHBS, settembre 2022): https://english.phbs.pku.edu.cn/uploadfile/2022/0929/20220929054129737.pdf (paragrafo 2.2,
  equazione 1, tabelle 2 e 3).

## 2. La forma

**A**, passo **mensile** (il segnale cambia una volta l'anno).

## 3. Il segnale esatto

* **Il capitale circolante non in cassa** (NWC) a una data: (attivo corrente − cassa e investimenti a breve) − (passivo corrente − debito
  a breve − tasse da pagare). Debito a breve o tasse da pagare mancanti valgono zero; attivo corrente, cassa o passivo corrente mancanti:
  il titolo resta fuori.
* **YCC** dell'esercizio Y = (NWC alla fine del **secondo trimestre** dell'esercizio − NWC alla **fine dell'esercizio**) / totale dei beni
  alla fine dell'esercizio prima.
* **Quale esercizio:** alla decisione del giorno D, l'esercizio più recente **chiuso almeno 6 mesi prima di D** e con il bilancio annuale
  depositato prima di D (lo studio usa a giugno l'esercizio chiuso l'anno prima: almeno 6 mesi).
* **Chi:** esclusi i servizi di pubblica utilità (settore SEC 4900-4999) e le finanziarie (6000-6999), come lo studio.
* **Il verso:** si compra il 20% con lo YCC **più alto** (incassano di più a fine esercizio), si vende allo scoperto il 20% **più basso**;
  al massimo 50 per lato.

## 4. I dati

* **Caricatore nuovo (comune al lotto 2):** i fatti delle aziende della SEC (`companyfacts` o `companyfacts.zip`), valori di fine
  trimestre e di fine esercizio con la data di deposito; per ogni periodo il **primo valore depositato**. Voci: attivo corrente,
  cassa (con gli investimenti a breve dove ci sono), passivo corrente, debito a breve, tasse da pagare, totale dei beni. Serve
  `SEC_CONTATTO`.
* Settore dagli elenchi della SEC. Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«conti delle aziende»** (prove 31, 39 e 41).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 14): nell'S&P 500 t **circa 0,2** (da −0,1 a 0,65), circa 0,0 con
i costi doppi. Nello studio (1989-2019) il premio forte sta solo nelle aziende con vincoli finanziari (6,0% l'anno, t 3,06); fra le altre
non è significativo; fra chi paga dividendi 0,36% l'anno (t 0,26).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Tutte le aziende, non solo quelle «vincolate»:** il doppio ordinamento dello studio (prima vincolate, poi YCC) chiede un indice in più
  e nell'S&P 500 le vincolate sono poche; la versione principale delle tabelle 2 è su tutte le azioni.
* **Ogni mese con l'esercizio più recente** invece che una volta a giugno: stesso ritardo minimo di 6 mesi, niente dati del futuro.
* **Quinti, pesi di valore o uguali** → il 20% e i pesi uguali.
* **I valori di fine trimestre** dal bilancio trimestrale; quelli di fine esercizio dal bilancio annuale.
