# Prova 12: la notte fra azioni con pochi cambi (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché, detto onestamente
Nasce **dopo aver visto** la prova 6: senza costi il segnale era forte (finestra 252 giorni: Sharpe 1,59, t 4,76), ma i cambi di ogni
giorno costavano più del guadagno. È quindi una seconda prova della stessa famiglia («notte fra azioni»): nel conto delle famiglie pesa
come tale, e il periodo chiuso la giudica senza sconti. Fonte dell'idea: Lou, Polk e Skouras 2019 (*Journal of Financial Economics*),
Hendershott, Livdan e Rösch 2020 (*Journal of Financial Economics*).

## Dati
Come la prova 6 e la sua sezione «Correzione prima del calcolo» (universo `dati_comuni.universo_mensile(500)`, prezzi
`giornalieri_universo(500)`, 2016-2024, `vault.py`). Le scelte di `ricerca/prova_006/VERIFICA.md` valgono anche qui dove non detto altro.

## Il segnale (uguale alla prova 6, finestra 252)
Per ogni azione, la media dei guadagni della notte (apertura(t) / chiusura(t−1) − 1) negli ultimi 252 giorni di borsa noti alla data
della decisione (almeno 200 notti valide, altrimenti fuori).

## Le varianti (tutte e sole queste)
1. **Ribilancio mensile, posizioni tenute giorno e notte.** L'ultimo giorno di borsa di ogni mese, all'asta di chiusura: comprati in
   parti uguali il 10% dell'universo del mese dopo con il segnale più alto, venduti allo scoperto in parti uguali il 10% con il segnale
   più basso; metà capitale per lato; tenuti fino al ribilancio dopo. Costo: 0,01% per lato per ogni cambio di peso (asta), tassa SEC
   sulle vendite, prestito 3% l'anno sul lato venduto.
2. **Solo la notte, ma solo le 100 azioni più scambiate del mese prima.** Come la prova 6 (comprati alla chiusura, venduti
   all'apertura, ogni giorno), con lo stesso 10% per lato ma dentro le prime 100 dell'universo; costo 0,01% per lato (asta) come la
   prova 6 con metà costi, più tassa SEC.
3. **Solo la notte, segnale aggiornato una volta al mese.** Come la prova 6 (ogni notte), ma l'elenco dei comprati e dei venduti si
   decide l'ultimo giorno del mese e resta fisso per tutto il mese dopo; costi come la prova 6 con metà costi.

## L'esame
Come `ricerca/prova_006/VERIFICA.md` e la prova 1: probabilità che non sia fortuna almeno 0,80 contando le famiglie (questa è la seconda
prova della famiglia «notte fra azioni»: si scrive anche il conto con le prove 6 e 12 insieme), ogni anno positivo, t robusto da 3, beta
fra −0,3 e +0,3, confronto con lo SPY tenuto. Accanto: il costo medio al giorno e il risultato senza costi, solo per capire.

## Il periodo chiuso
Regola di base di `stock/VAULT.md`.
