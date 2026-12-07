# Scheda I141 — il mercato grande che anticipa le aziende piccolissime

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I141 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Il mercato delle grandi incorpora prima le notizie; le aziende più piccole seguono il mese dopo. Se il mercato è salito, il mese dopo le
piccolissime salgono di più; se è sceso, scendono.

* Simin, «The Market's Off-Frontier Component: Predictable but Not Priced» (21 settembre 2026), copia dell'autore
  (http://timsimin.net/eta_paper.pdf), letta: sezione 2.1 (η = la parte del mercato fuori dalla frontiera dei 5 fattori di Fama e French),
  sezione 6.1 e tabella 9 (la versione con il solo rendimento del mercato del mese prima rende quasi uguale: Sharpe fuori campione 0,70
  contro 0,61, 14,8% contro 15,0% l'anno, correlazione 0,81) e 6.2,
  tabella 10: il decimo più piccolo, comprato o venduto secondo il segno di η, Sharpe lordo 0,63; «il guadagno vive nelle piccolissime e
  muore dopo i costi»; tabella 1: la forza scende con la grandezza (t 5,53 nel decimo più piccolo, 1,17 nel più grande).
* Gli altri due studi della riga (Jin, tesi di Oxford; Dou e altri) usano titoli singoli o reti di industrie: non si usano qui.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 15, e allegato C.

## 2. La forma

**D** (rotazione fra fondi) con due fondi, **k = 1**: IWC (le piccolissime, l'indice Russell Microcap) e SPY.

## 3. Il segnale esatto

* Alla chiusura dell'ultimo giorno di borsa del mese: **il rendimento dello SPY nel mese appena finito, oltre i contanti** (DTB3).
* Se è **positivo**, per il mese dopo si tiene **IWC** al 98% del conto; se è zero o negativo, si tiene lo **SPY** al 98%.
* Ordini all'apertura del primo giorno di borsa del mese; si tiene un mese.

## 4. I dati

* Chiusure rettificate di Alpaca di IWC e SPY; DTB3 di FRED. Nessun caricatore nuovo.
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«piccole contro grandi»** (prove 27, 32 e 63): la scommessa è sulle piccole rispetto alle grandi.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 15): t atteso con i costi **circa 0,7** (da 0,4 a 1,3), calcolato
per IJR o IWM; marzo 2020 cadrebbe probabilmente dalla parte vincente (febbraio in calo, piccole non tenute). Dopo il 2001 lo Sharpe lordo
dello studio è 0,53.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il rendimento dello SPY e non η:** i fattori di Fama e French di un mese escono settimane dopo la fine del mese, quindi η non si
  conosce alla chiusura; lo studio mostra che il solo mercato del mese prima rende quasi come η (sezione 6.1, tabella 9).
* **IWC e non IWM o IJR** (quelli della riga): lo studio trova l'effetto nel decimo più piccolo; IWC è il fondo esistente nel 2016 più
  vicino. Rischio scritto prima: il prezzo di un fondo si aggiorna subito anche quando le sue azioni scambiano poco, e una parte
  dell'effetto (i prezzi vecchi delle piccolissime) potrebbe non esserci nel fondo.
* **Lo SPY al posto della vendita:** lo studio vende le piccolissime quando il segnale è negativo; la forma D tiene solo fondi comprati,
  quindi nei mesi negativi si tiene il mercato grande.
* **Solo il segno**, non la taglia proporzionale al segnale dello studio.
