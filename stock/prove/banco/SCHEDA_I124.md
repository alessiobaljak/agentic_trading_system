# Scheda I124 — la redditività lorda rifatta ogni mese (capire la differenza con la raccolta)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I124 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le aziende che fanno più utile lordo per ogni dollaro di beni rendono di più. Nella raccolta Open Source Asset Pricing (aziende sopra il
20° percentile di New York, pesi per valore, luglio 2016 - dicembre 2024) il segnale rende 1,16% al mese (t 3,3, calcolo nostro); la
nostra prova 31 (S&P 500, 50 per lato, pesi uguali, una volta l'anno a giugno) ha trovato +2,9% l'anno (t 1,06). L'idea nasce per
capire la differenza.

* Novy-Marx, «The Other Side of Value: The Gross Profitability Premium», *Journal of Financial Economics* 108 (2013) (copia libera non
  controllata in questo giro).
* Raccolta Open Source Asset Pricing (Chen e Zimmermann, https://www.openassetpricing.com/), segnale «GP»; numeri in `IDEE_DA_SSRN.md`,
  sezione 3, pista 1.
* Regole della prova 31: `prove/P031_redditivita_lorda.md`.

## 2. La forma

**A**, passo **mensile** (la prova 31 era annuale: è la differenza nuova).

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il segnale:** la redditività lorda = utile lordo / totale dei beni, **esattamente come la prova 31** (stesse voci della SEC, stesso
  ordine), dell'esercizio più recente **chiuso almeno 120 giorni prima di D**. Escluse le finanziarie.
* **Il verso:** si compra il 20% con la redditività **più alta**, si vende allo scoperto il 20% **più bassa**; al massimo 50 per lato.

## 4. I dati

* `prove/dati/P031_redditivita.csv.gz` (già nel repository, esercizi dal 2013) e i prezzi di Alpaca. Nessun caricatore nuovo.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«conti delle aziende»** (prove 31, 39 e 41; periodo chiuso già prenotato dalla I66).

## 6. La previsione scritta prima (non decide)

Nessuna stima di uno scettico. I due numeri di partenza: raccolta 1,16% al mese (t 3,3) sulle aziende medie e grandi a pesi per valore;
prova 31, sull'S&P 500 a pesi uguali e annuale, +2,9% l'anno prima dei costi (t 1,06), Sharpe con i costi 0,09.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Una sola variante:** la forma A mensile. Le tre spiegazioni della differenza (l'universo oltre l'S&P 500, il tetto dei 50 per lato, i
  pesi per valore) **non** si calcolano in questa scheda: ognuna sarebbe una serie in più nella famiglia. Se la sessione principale le
  vuole accanto, le scrive prima e le conta come prove; l'universo oltre l'S&P 500 non si può fare con i nostri prezzi.
* **Anni già visti:** il 2016-2024 di questo segnale l'abbiamo già guardato due volte (prova 31 e raccolta): un buon risultato qui non
  conferma niente; decide il periodo chiuso della famiglia, una volta sola.
* **I dati della prova 31** vengono dalle «cornici» della SEC, che danno l'ultimo valore depositato (un bilancio corretto dopo si vede
  corretto): si tengono uguali per poter confrontare, e il limite resta scritto.
