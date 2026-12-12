# Prova 14: La stessa mezz'ora del giorno prima (regole scritte prima del calcolo, 12 dicembre 2026)

## L'idea e il perché
Le azioni che hanno reso di più (o di meno) in una certa mezz'ora della seduta rendono di più (o di meno) nella **stessa mezz'ora** dei giorni dopo,
fino a 40 giorni (Heston, Korajczyk e Sadka 2010, *Journal of Finance* 65, «Intraday patterns in the cross-section of stock returns»). La
spiegazione degli autori: operatori che ripetono ogni giorno gli stessi ordini alla stessa ora (fondi, copertura di fine giornata). Chi perde
dall'altra parte: chi arriva a quell'ora senza la loro regola. **Ogni giorno, in giornata, lunghi e corti in pari**: guadagna anche quando la borsa
scende. Diversa dalla prova 8 (solo SPY, ultima mezz'ora contro la prima, fallita): qui è fra 500 azioni e il segnale è lo stesso slot dei giorni
prima. Il fattore è pubblicato su dati vecchi (1993-2005): spesso oggi è più debole; la prova lo dice. Non è nel registro (cercato: «mezz'ora»,
«Heston», «intraday», prova 8).

## Il calcolo esatto
* Dati: barre Alpaca da **30 minuti** (aggiustate «all»), 2016-2024, per i titoli dell'universo del mese (`universo_mensile(500)`), solo le 13 barre
  della seduta 09:30-16:00. Rendimento della mezz'ora s del titolo i nel giorno d: Close / Open − 1 della barra; barra con volume zero = mancante.
* Segnale al giorno d per lo slot s: media dei rendimenti dello slot s nei 20 giorni di borsa d−20 ... d−1 (almeno 15 presenti, altrimenti il titolo
  salta il giorno), meno la media di tutti i titoli.
* Lunghi: i 50 col segnale più alto; corti: i 50 col più basso (parità: alfabetico). Peso 0,5/50. Entrata all'Open della barra dello slot, uscita
  al Close della barra (per l'ultimo slot, l'ultimo scambio prima dell'asta: non l'asta). Un titolo entra se la chiusura del giorno prima è ≥ 5 $ e il
  volume della barra ≥ 1.000 azioni.
* Rendimento del giorno = media pesata dei rendimenti dello slot. Nessuna tenuta di notte; si toglie comunque il prestito 3%/365 sui corti, per cautela.

## Le varianti (tutte e sole queste, famiglia «mezz'ora ripetuta fra azioni»)
1. Slot 15:30-16:00, 20 giorni, 50 lunghi / 50 corti. 2. Slot 10:00-10:30, 20 giorni, 50/50. 3. Slot 15:30-16:00, 20 giorni, 25/25 (i più estremi).
**Diagnostica, non variante e non per il verdetto**: il segnale dello slot 15:30 applicato allo slot 13:00-13:30 (deve rendere zero se l'effetto è
proprio dello slot; se rende uguale è una continuazione generica).

## I costi
Per lato (entrata e uscita a mercato dentro la seduta): 0,02% sulle 100 azioni più scambiate (mediana a 60 giorni del valore scambiato, al giorno del
segnale) e 0,05% sulle altre (`stock/README.md`); tassa SEC 0,00206% sulle vendite (anche i corti all'entrata). Si scrive anche il risultato senza
costi e con costi doppi. **Lo scarto dentro la seduta è l'ipotesi debole**: la prova 13 misura solo le aste; se la prova passa, il demo misura il costo
degli ordini a mercato prima di ogni altra cosa.

## L'esame
* Rendimenti giornalieri netti, 2016-2024. Niente sconto per le prove (decisione dell'11 dicembre 2026 per le azioni; scelta 3 di
  `prova_001/VERIFICA.md`): probabilità che non sia fortuna = probabilità che lo Sharpe sia sopra 0 sui giorni efficaci (ritardi di 20 giorni, controllo
  a 65), soglia **0,80**; accanto, non per il verdetto, lo stesso contando tutte le famiglie del registro.
* Anni solari positivi **tutti**; t robusto (ritardi di 20 giorni) **almeno 3**.
* Sharpe più alto dello SPY tenuto negli stessi giorni (probabilità 0,80) **e** beta verso lo SPY fra −0,3 e +0,3. Si scrivono: rendimento annuo,
  Sharpe, discesa più grande, beta, alfa con il suo t, giorni in guadagno, 5 anni peggiori, 2020-2024 a parte, risultato senza costi e con costi doppi.
* Passa una variante solo se soddisfa tutto. Ogni variante si registra, anche fallita; il numero non cambia dopo.

## Il periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre una volta sola per la variante che passa esame e revisione di backtest-auditor, con lo stesso codice: dal 1°
gennaio 2025 rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, Sharpe sopra lo SPY, beta
fra −0,3 e +0,3; in più il guadagno lordo medio per scambio resta sopra il costo doppio dello sviluppo (se l'effetto si è esaurito, lo si scrive).

## Cosa si consegna
`RISULTATI.md` (20 righe al massimo), `varianti.csv`, `prova.py`, serie in `risultati/`, `VERIFICA.md` scritto prima. **Dati**: 13 barre da 30 minuti × 2.250
giorni × circa 900 simboli entrati nell'universo (circa 25 milioni di righe, solo Open, Close, Volume): gratuito ma pesante, a blocchi di 50 simboli come
`giornalieri_universo`; se la sessione principale lo ritiene troppo, si riduce alle 300 azioni più scambiate e lo si scrive (vale solo questa riduzione).
