# Il registro delle prove delle azioni

Ogni prova ha una riga, numerata da 1, scritta **prima** del calcolo insieme al file delle sue regole. Ogni variante si registra, anche
fallita. Questo file non si tronca, non si archivia e non si riassume.

| N. | Data | Idea | Tipo | Famiglia | Regole | Stato | Esito |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-11 | La notte su SPY e QQQ: comprati all'asta di chiusura, venduti all'asta d'apertura | ogni giorno | notte | `ricerca/prova_001/REGOLE.md` | eseguita il 12 dicembre (Yahoo, 1993-2024) | **non passa**: con i costi Sharpe 0,43 / 0,59 / 0,45, t robusto 2,66 / 3,17 / 2,45, 6 anni negativi in ogni variante; senza costi Sharpe 0,90-0,97: i costi (0,022% a notte) mangiano più di metà del guadagno medio (0,04-0,055%). `ricerca/prova_001/RISULTATI.md` |
| 2 | 2026-12-12 | Il giro del mese su SPY: comprati dall'ultimo giorno del mese al terzo del mese dopo | a eventi | giro del mese | `ricerca/prova_002/REGOLE.md` | eseguita il 12 dicembre (Yahoo, 1993-2024, 382 giri) | **non passa**: Sharpe con costi 0,42 / 0,32 / 0,68, t robusto 2,53 / 1,84 / 4,30, anni non positivi 13 / 11 / 5; la variante 3 (7 giorni) ha t sopra 3 ma 5 anni negativi (1998, 2002, 2007, 2021, 2024). `ricerca/prova_002/RISULTATI.md` |
| 3 | 2026-12-12 | Deriva dopo la reazione agli utili (data dal volume), coperta con SPY | a eventi | deriva dopo gli utili | `ricerca/prova_003/REGOLE.md` | in attesa dell'universo delle azioni singole | — |
| 4 | 2026-12-12 | Rimbalzo della settimana fra le azioni dell'S&P 500, comprate le perdenti e vendute le vincenti | a settimana | rimbalzo a breve | `ricerca/prova_004/REGOLE.md` | in attesa dell'universo delle azioni singole | — |
| 5 | 2026-12-12 | Settimana degli utili (data prevista dall'anno prima), coperta con SPY | a eventi | settimana degli utili | `ricerca/prova_005/REGOLE.md` | in attesa dell'universo delle azioni singole | — |
| 6 | 2026-12-12 | La notte fra azioni: comprate quelle che di notte rendono di più, vendute le altre | ogni giorno | notte fra azioni | `ricerca/prova_006/REGOLE.md` | in attesa dell'universo delle azioni singole | — |
| 7 | 2026-12-12 | Quotazioni nuove vendute allo scoperto, coperte con SPY | quotazioni nuove | quotazioni nuove | `ricerca/prova_007/REGOLE.md` | in attesa dell'elenco dei titoli di Alpaca | — |
| 8 | 2026-12-12 | La mezz'ora finale dello SPY segue la prima mezz'ora | in giornata | intraday SPY | `ricerca/prova_008/REGOLE.md` | regole scritte; pronta | — |
| 9 | 2026-12-12 | Entrata e uscita dall'S&P 500 | a eventi | indice S&P 500 | `ricerca/prova_009/REGOLE.md` | senza dato: manca l'elenco storico dei cambi (fonte a pagamento o a mano) | — |
| 10 | 2026-12-12 | Rimbalzo della settimana fra 12 fondi | a settimana | rimbalzo a breve | `ricerca/prova_010/REGOLE.md` | eseguita il 12 dicembre (Yahoo 2000-2024, confronto Alpaca 2016-2024) | **non passa**: rendimento annuo −0,38% / +0,58% / −1,39%, Sharpe 0,00 / 0,12 / −0,07, t robusto 0,00 / 0,68 / −0,41, 10-13 anni non positivi. `ricerca/prova_010/RISULTATI.md` |
| 11 | 2026-12-12 | Tendenza fra settori: comprati i 3 settori più forti, venduti i 3 più deboli, ogni mese | a eventi (mese) | tendenza fra settori | `ricerca/prova_011/REGOLE.md` | eseguita il 12 dicembre (Yahoo 1999-2024; confronti Yahoo e Alpaca 2016-2024) | **non passa**: rendimento annuo −2,6% / −1,0% / −1,6%, Sharpe −0,26 / −0,07 / −0,14, 14-17 anni non positivi su 25; perde anche senza costi. `ricerca/prova_011/RISULTATI.md` |
