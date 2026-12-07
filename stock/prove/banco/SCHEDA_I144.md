# Scheda I144 — gli acquisti dichiarati dai senatori

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I144 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Dopo che un senatore pubblica la dichiarazione di un acquisto di azioni (lo STOCK Act del 2012 la chiede entro 45 giorni), il titolo sale
per qualche settimana: non dal giorno dell'operazione, ma dal giorno in cui la dichiarazione diventa pubblica (chi copia).

* Lazzaretto, «Mind the Trade» (marzo 2024): **solo su SSRN, non letto**; il riassunto (verificato sulla pagina dell'autore e in CRA,
  https://www.crai.com/insights-events/publications/insider-trading-market-manipulation-literature-watch-q2-2024/) dice oltre 90 punti base
  nel mese dopo la pubblicazione, nella stessa direzione dell'operazione, e che la spinta «è solo temporanea».
* Belmont, Sacerdote, Sehgal e Van Hoek, NBER w26975 (https://www.nber.org/papers/w26975, letto): dal giorno dell'operazione gli acquisti
  dei senatori fanno −0,16% a un mese (t −1,45): l'operazione in sé non rende.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 18, e allegato C.

## 2. La forma

**C**, **comprato**, **N = 21** giorni di borsa (il mese dello studio).

## 3. L'evento esatto

* **Cos'è:** un acquisto («Purchase», anche parziale) di **azioni** (non opzioni, fondi od obbligazioni) di un membro dell'S&P 500 del
  giorno, in un rapporto periodico delle operazioni (PTR) di un senatore, del coniuge o dei figli a carico.
* **Quando è pubblico:** la data in cui il rapporto è registrato sul sito delle dichiarazioni del Senato (efdsearch.senate.gov, «date received»).
  L'ora non c'è: si entra all'apertura del **primo giorno di borsa dopo** quella data.
* **Il verso:** comprato il titolo per il 2% del conto e venduto lo SPY per lo stesso valore; chiuso all'apertura dopo 21 giorni di borsa.
* Un titolo con una posizione aperta non ne apre un'altra (altri acquisti dello stesso titolo, anche di altri senatori, si saltano e si
  contano). Al massimo 40 eventi aperti.

## 4. I dati

* **Le dichiarazioni:** il sito del Senato (efdsearch.senate.gov), gratis; i rapporti elettronici sono tabelle leggibili, quelli su carta
  sono immagini e non si leggono in automatico (si contano come persi). **Caricatore nuovo** (lettura del sito, una richiesta per volta).
  La raccolta gratuita «senate-stock-watcher-data» su GitHub ha gli stessi dati ma sembra ferma al 2021: utile solo come controllo.
* **A pagamento**, se il sito non basta: Quiver Quantitative (abbonamento all'API sulle operazioni del Congresso; prezzo sul loro sito,
  non verificato). Si chiede al proprietario prima di qualsiasi spesa.
* **Attenzione legale:** la legge sull'etica del governo vieta di usare quei rapporti «per uno scopo commerciale»; la riga del registro
  chiede l'ok del proprietario prima di raccoglierli. **Senza quell'ok la prova non parte.**
* Prezzi di Alpaca, membri dell'S&P 500 come le prove 30 e 70. Dichiarazioni dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**«dirigenti»** (prove 18, 19, 27 e 36): comprare dopo la pubblicazione di un'operazione dichiarata da chi sa di più, come la prova 36.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 18): t atteso **circa 1,6 nel caso migliore**, Sharpe corretto
**circa 0,05**. Belmont e altri: circa 550 acquisti l'anno di tutti i senatori, con molte ripetizioni: pochi titoli e molta varianza.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Solo gli acquisti:** le vendite (lo studio dice «nella stessa direzione») chiederebbero di vendere allo scoperto; restano fuori, una
  sola variante.
* **Il giorno dopo la registrazione:** il rapporto può uscire sul sito anche la sera; entrare il giorno dopo è la lettura prudente.
* **Le operazioni a importo in fasce** (i rapporti danno una fascia, non l'importo): tutte pesano uguale (2%).
* **L'S&P 500** e non tutte le azioni americane: i titoli piccoli comprati dai senatori restano fuori.
