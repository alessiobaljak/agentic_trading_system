# Scheda I150 — il profilo di manipolazione degli utili (M-score)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I150 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Un punteggio fatto con otto rapporti di bilancio (crediti che crescono più delle vendite, margini in calo, molti ratei...) riconosce le
aziende con il profilo di chi gonfia gli utili: rendono meno nei 12 mesi dopo.

* Beneish, Lee e Nichols, «Earnings Manipulation and Expected Returns», *Financial Analysts Journal* 69(2) (2013), copia dell'università
  del Delaware: https://bpb-us-w2.wpmucdn.com/sites.udel.edu/dist/a/855/files/2020/07/Earnings-Manipulation-and-Expected-Returns.pdf
  (appendice A, tabelle 1 e 4). Il punteggio è quello di Beneish (1999), con i coefficienti fissi.

## 2. La forma

**A**, passo **mensile** (il segnale cambia una volta l'anno).

## 3. Il segnale esatto

* **Le voci** dell'esercizio t e di quello prima (t−1), dal bilancio annuale: crediti, ricavi, costo del venduto, attivo corrente,
  immobilizzazioni materiali nette, totale dei beni, ammortamenti, spese generali e di vendita, passivo corrente, debito a lungo termine,
  utile delle attività continuative, flusso di cassa operativo.
* **Gli otto rapporti:** DSRI = (crediti/ricavi)_t / (crediti/ricavi)_t−1; GMI = margine lordo_t−1 / margine lordo_t (margine = (ricavi −
  costo del venduto)/ricavi); AQI = [1 − (attivo corrente + immobilizzazioni)/beni]_t / [stesso]_t−1; SGI = ricavi_t / ricavi_t−1;
  DEPI = [ammortamenti/(ammortamenti + immobilizzazioni)]_t−1 / [stesso]_t; SGAI = (spese generali/ricavi)_t / (stesso)_t−1;
  LVGI = [(passivo corrente + debito a lungo)/beni]_t / [stesso]_t−1; TATA = (utile delle attività continuative − flusso di cassa
  operativo)_t / beni_t.
* **M = −4,84 + 0,920 DSRI + 0,528 GMI + 0,404 AQI + 0,892 SGI + 0,115 DEPI − 0,172 SGAI + 4,679 TATA − 0,327 LVGI.** Ogni anno le variabili
  si tagliano all'1% e al 99% fra i membri (come lo studio).
* **Quale esercizio:** alla decisione del giorno D, il più recente **chiuso almeno 4 mesi prima di D** e con il bilancio annuale
  depositato prima di D (lo studio entra il primo giorno del quinto mese).
* **Chi:** escluse le finanziarie (settore SEC 6000-6899, come lo studio); voci mancanti: il titolo resta fuori.
* **Il verso:** si compra il 20% con la M **più bassa**, si vende allo scoperto il 20% con la M **più alta** (il profilo da manipolatore);
  al massimo 50 per lato.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: **il limite d'età**: l'esercizio t deve finire non
  più di **495 giorni** prima di D; altrimenti il titolo resta fuori (nessun ritorno a un esercizio più vecchio).

## 4. I dati

* **Caricatore nuovo (comune al lotto 2):** i fatti delle aziende della SEC (`companyfacts` o `companyfacts.zip`), voci annuali con la
  data di deposito; per ogni esercizio il **primo valore depositato**. Serve `SEC_CONTATTO`. Settore dagli elenchi della SEC.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«conti delle aziende»** (prove 31, 39 e 41).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 24): t **circa 0,5** con i costi (da 0 a 1,4). Nello studio i
segnalati rendono 9,9 punti l'anno meno dei non segnalati nel 1993-2010, ma nel 2002-2010 la differenza scende a 2,67 punti: già sparito
nel campione degli autori.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il 20% invece della soglia** dello studio (M sopra −1,78, circa il 17% dei casi, o il decile più alto): la forma A chiede un
  ordinamento; il 20% più alto è vicino alla soglia.
* **Ogni mese con l'esercizio più recente** invece di una tenuta di 12 mesi a pesi uguali: stesso ritardo minimo di 4 mesi.
* **AQI con attivo corrente e immobilizzazioni** (la forma del 1999 letta nell'appendice), senza i titoli.
* **L'O-score** (Beneish e Nichols) non si usa: letto solo in un riassunto di terzi, chiede fusioni ed emissioni degli ultimi anni.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: senza il limite, un'azienda i cui ricavi passano a
  un elemento che non è fra quelli della voce resterebbe per anni con lo stesso esercizio vecchio (è il difetto più grave trovato nella
  revisione della prova 31).
