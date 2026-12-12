# Il registro delle prove delle azioni

Ogni prova ha una riga, numerata da 1, scritta **prima** del calcolo insieme al file delle sue regole. Ogni variante si registra, anche
fallita. Questo file non si tronca, non si archivia e non si riassume.

| N. | Data | Idea | Tipo | Famiglia | Regole | Stato | Esito |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-11 | La notte su SPY e QQQ: comprati all'asta di chiusura, venduti all'asta d'apertura | ogni giorno | notte | `ricerca/prova_001/REGOLE.md` | eseguita il 12 dicembre (Yahoo, 1993-2024) | **non passa**: con i costi Sharpe 0,43 / 0,59 / 0,45, t robusto 2,66 / 3,17 / 2,45, 6 anni negativi in ogni variante; senza costi Sharpe 0,90-0,97: i costi (0,022% a notte) mangiano più di metà del guadagno medio (0,04-0,055%). `ricerca/prova_001/RISULTATI.md` |
| 2 | 2026-12-12 | Il giro del mese su SPY: comprati dall'ultimo giorno del mese al terzo del mese dopo | a eventi | giro del mese | `ricerca/prova_002/REGOLE.md` | regole scritte | — |
