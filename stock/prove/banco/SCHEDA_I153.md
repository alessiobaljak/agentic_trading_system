# Scheda I153 — il ritardo fra le aziende della stessa città

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I153 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le notizie sull'economia di una città entrano prima nei prezzi di alcune aziende che hanno sede lì; le altre aziende della stessa città,
ma di altri settori, seguono con un mese di ritardo (gli analisti sono organizzati per settore, non per città).

* Parsons, Sabbatucci e Titman, «Geographic Lead-Lag Effects», *Review of Financial Studies* 33 (2020); copia del convegno dell'American
  Economic Association (18 dicembre 2019): https://www.aeaweb.org/conference/2020/preliminary/paper/SfTyaRaf (sezioni 2 e 4.2, tabelle 4
  e 5).

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **La città:** la sede di ogni azienda (codice postale dell'indirizzo «business» negli elenchi della SEC) portata all'area metropolitana
  (codice postale → contea → area metropolitana, file del Census Bureau). Contano solo le **20 aree metropolitane più popolose** al
  censimento del 2010; chi ha sede altrove resta senza segnale.
* **Il settore:** il codice di settore della SEC portato ai **12 settori di Fama e French** (file gratuito della biblioteca di Kenneth
  French).
* **Il segnale** di ogni membro = media semplice dei rendimenti del mese (chiusure rettificate, dall'ultimo giorno di borsa del mese prima
  a D) degli **altri membri della stessa area e di un altro settore**; ne servono almeno **3** (come i «collegati» della prova 56),
  altrimenti nessun segnale.
* **Il verso:** si compra il 20% con il segnale **più alto** (la città degli altri settori è salita), si vende allo scoperto il 20% **più
  basso**; al massimo 50 per lato.

## 4. I dati

* **Caricatore piccolo nuovo:** la sede dagli elenchi della SEC già scaricati per i membri (`stock/dati/bilanci.py`, campo `addresses`);
  le tabelle gratuite del Census Bureau (codici postali → contee → aree metropolitane; popolazione 2010); la tabella dei 12 settori di
  French. Nessun dato a pagamento. Prezzi di Alpaca.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«notizie»** (come la prova 56, le aziende legate: informazione che passa con ritardo da un'azienda all'altra). Quella famiglia ha già
aperto il periodo chiuso (prova 29): se passa, la conferma viene solo dai giorni in avanti.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 27): t **circa −0,3** con i costi (da −1,1 a +0,1); prima dei costi
circa +0,3 (+0,6 se avessimo come colleghi tutte le aziende quotate); già nello studio lo Sharpe fra le grandi è 0,50 e l'effetto si stava
indebolendo. Nello studio, 1971-2013: 0,423% al mese fra il quinto più alto e il più basso (t 3,65), pesi per valore.

## 7. I punti che la forma lascia aperti, chiusi prima

* **I colleghi solo fra i membri dell'S&P 500:** lo studio usa tutte le aziende quotate della città; non abbiamo i loro prezzi in modo
  pulito.
* **La sede di oggi** e non quella di allora: è lo stesso difetto dello studio (che usa l'indirizzo attuale); chi ha traslocato è contato
  male, e gli autori dicono che questo spinge verso zero.
* **Aree metropolitane** del Census invece delle aree economiche del Bureau of Economic Analysis dello studio (più larghe): il passaggio
  dal codice postale all'area metropolitana è diretto e gratuito.
* **Almeno 3 colleghi:** lo studio non scrive un minimo; con i soli membri dell'S&P 500 alcune città hanno pochissimi colleghi, e la
  soglia della prova 56 evita segnali fatti da un titolo solo.
* **Quinti, pesi per valore** → il 20% e i pesi uguali.
