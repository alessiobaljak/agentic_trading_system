# Prova 222: il balzo del terzo venerdì (regole scritte il 30 dicembre 2026, prima di ogni rendimento)

## Perché dovrebbe funzionare
Le opzioni mensili sull'indice S&P 500 (e Nasdaq 100) smettono di scambiare il giovedì e si regolano sui prezzi d'apertura del terzo venerdì. I grandi operatori di
opzioni devono comprare per restare coperti: il prezzo d'apertura è spinto in su e poi torna indietro nella giornata. Paga chi ha venduto opzioni di acquisto
regolate a quel prezzo. Fonte: Baltussen, Terstegge e Whelan, «The Third Friday Price Spike» (già «The Derivative Payoff Bias»), SSRN 4562800, 2023-2026: circa 10 punti base
in media all'apertura, rientrati entro metà giornata. Il campione degli autori copre in parte il 2016-2024: la prova vera è il 2025-2026. Guadagna senza dipendere dal verso della borsa.

## Dati
Barre giornaliere (apertura e chiusura d'asta) e al minuto di Alpaca per SPY e QQQ dal 2016 (chiavi aggiunte dal proxy, `ricerca/dati_comuni.py`), dividendi compresi.
Contati il 30 dicembre: 108 terzi venerdì nel 2016-2024, 106 di borsa. Se il terzo venerdì è festa, il giorno è il giovedì prima (e la sera il mercoledì).

## Segnale e operazioni
Il calendario è noto da anni. Metà capitale su SPY, metà su QQQ. Conto 10.000 $.
* Gamba della notte: compro all'asta di chiusura del giorno prima (ordine «cls»), vendo all'asta d'apertura del terzo venerdì («opg»).
* Gamba del giorno: vendo allo scoperto al prezzo della barra delle 09:31 (un ordine non può rovesciare la posizione), ricompro all'asta di chiusura.
* Spese di `stock/README.md`: aste senza scarto ma 0,0043 $ per azione per lato; 0,02% all'entrata corta delle 09:31; tassa SEC e FINRA sulle vendite; debito 6,75% su 360
  per la parte oltre il 100% nella notte; dividendi (il terzo venerdì di marzo, giugno, settembre e dicembre è spesso il giorno dello stacco di SPY: chi è comprato
  la sera prima lo incassa, contarlo una volta sola); prestito 0 in giornata; margine come nel README.

## Versioni (3, fissata la A)
* **A (fissata)**: notte comprata con quota 2,0; giorno venduto con quota 1,0; contanti negli altri giorni.
* B: solo la notte, quota 2,0.
* C: SPY sempre tenuto (100%, dividendi), più: la sera prima si sale al 200% (metà SPY, metà QQQ in più), all'apertura del terzo venerdì si vende tutto, SPY compreso,
  e si ricompra lo SPY all'asta di chiusura.

## Lettura (scritta prima)
1. Criterio del proprietario: annuo composto più dello SPY degli stessi giorni (2016-2024) con discesa massima non peggiore.
2. Probabilità di battere lo SPY almeno 0,80, tutti e due i numeri (`README.md`, `prova_001/esame.py`; serie differenza con lo sconto per le 3 versioni).
3. Segnale rimescolato: 100 giri (semi 0-99) con un venerdì a caso per mese al posto del terzo (mai il terzo); il criterio 1 passa al massimo in 5, e la media per
   evento della notte più il giorno di A deve stare sopra il 95% dei giri.
4. Esame intero con `giudizio.py`, `contanti=`, `sharpe_versioni=` delle 3 versioni, `n_versioni=3`: al massimo un anno in perdita, t robusto ≥ 3, probabilità ≥ 0,80.

**2025-2026** (solo dopo PASS del revisore): stesso codice, versione A; rende più dello SPY con discesa non peggiore.
**La fa fallire**: uno dei quattro punti. Da riportare fuori dal voto: notte e giorno separati, SPY e QQQ separati, 2016-2020 contro 2021-2024 (effetto noto al pubblico dal 2023).

## Cosa si consegna
`AMBIGUITA.md`, `varianti.csv`, `RISULTATI.md`, tabella delle versioni contro lo SPY.

## Stima prima del calcolo (ipotesi)
Con 12 giorni l'anno: 3-6 punti l'anno per la A. Probabilità di passare l'esame: circa 8% (106 eventi, t atteso intorno a 2); di battere lo SPY in rendimento: quasi nulla
con la A, possibile solo con la C, che però porta i due anni in perdita dello SPY nell'esame. Serve da compagna che non dipende dalla borsa.

## Aggiunta sui dati (30 dicembre 2026, sessione principale, prima di ogni rendimento)
Il controllo dei dati ha trovato tre dividendi di SPY che Alpaca non ha (stacchi del 18/3/2016, 15/6/2018 e 20/12/2024). Si prendono dalla serie Yahoo già in casa (`stock/ricerca/dati/SPY.csv`: 1,050 $, 1,246 $ e
1,966 $). Per tutti gli altri giorni e per QQQ restano i dividendi di Alpaca. Vale per la strategia, per i giri rimescolati e per lo SPY di confronto. Versioni, lettura e soglie non cambiano.
