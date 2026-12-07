# Scheda I106 — i flussi dei fondi a leva, indice per indice

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I106 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando chi scommette con i fondi a leva compra molto il fondo al rialzo di un indice (e poco quello al ribasso), l'indice tende poi a
rendere meno: è domanda senza informazione. Contro corrente, si compra l'indice su cui gli scommettitori sono più pessimisti.

* Brown, Davies e Ringgenberg, «ETF Arbitrage, Non-Fundamental Demand, and Return Predictability», *Review of Finance* 25 (2021),
  versione accettata (University of Arizona, http://hdl.handle.net/10150/661294): i fondi con i flussi più alti rendono meno di quelli con i
  flussi più bassi (1,1-2,0% al mese), di più fra i fondi a leva.
* Davies, «Speculation Sentiment», *JFQA* 57 (2022), versione di lavoro del febbraio 2020, letta: equazioni 1-4 (variazione percentuale
  mensile delle azioni in circolazione dei fondi a leva; al rialzo meno al ribasso; il segnale è la parte nuova rispetto a un modello
  AR(1)), sui sei fondi originali di ProShares.

## 2. La forma

**D** (rotazione fra fondi), **k = 2** (metà dei 4 indici).

## 3. Il segnale esatto

* **Gli indici, i loro fondi e i fondi a leva** (ProShares, 2 volte, esistenti nel 2016): SPY (SSO al rialzo, SDS al ribasso), QQQ (QLD,
  QID), DIA (DDM, DXD), IWM (UWM, TWM).
* **Le azioni in circolazione** di un fondo a fine mese: quelle del **penultimo giorno di borsa** del mese (il dato di un giorno esce la
  sera o la mattina dopo), corrette per i frazionamenti del fondo (azioni societarie di Alpaca).
* Per ogni indice: Δ = azioni del mese / azioni del mese prima − 1 per i due fondi; **netto = Δ rialzo − Δ ribasso**; poi il segnale =
  netto − (a + γ · netto del mese prima), con a e γ stimati con i minimi quadrati su tutti i mesi dall'inizio dei fondi (2006) fino a quel
  mese (mai dati dopo).
* Alla chiusura dell'ultimo giorno di borsa del mese si comprano i **2 indici con il segnale più basso** (gli scommettitori più
  pessimisti), pesi uguali, 98% del conto; si tiene un mese.

## 4. I dati

* **Le azioni in circolazione giorno per giorno** dei fondi ProShares: i file storici del sito di ProShares (data, valore netto, azioni in
  circolazione, patrimonio), gratis; scaricati una volta il 6 dicembre per gli 8 fondi qui sopra (fuori dal repository). **Caricatore
  nuovo** (`dati/proshares.py`, che li scarica nel lavoro di GitHub).
* Chiusure rettificate di Alpaca di SPY, QQQ, DIA e IWM; DTB3 di FRED. Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**Nuova: «flussi dei fondi a leva»** (con la I107 e la I105).

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 6 dicembre l'aveva scartata così: lo studio (tabella IA11) non sostiene la versione «indice contro
indice»: per indice il segnale è soprattutto rumore.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Solo i fondi a 2 volte** (come Davies), non quelli a 3 volte nati dopo: lo stesso segnale dello studio.
* **Il modello AR(1) stimato con i soli dati fino al mese della decisione**, non sul campione intero come nello studio.
* **I frazionamenti** dei fondi a leva (frequenti) cambiano le azioni in circolazione senza flussi: si correggono, altrimenti il segnale
  sarebbe falso.
* **Solo il lato comprato** (la forma D); il confronto fra i quattro indici, non contro il mercato.
