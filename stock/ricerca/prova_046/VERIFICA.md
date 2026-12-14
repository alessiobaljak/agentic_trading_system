# Prova 46: verifica delle regole prima del calcolo (14 dicembre 2026)

Scritta PRIMA di calcolare rendimenti netti, Sharpe o t. Visto finora solo: elenco dei segnali, numero di mesi, date (struttura del dato).
Commit delle regole: 7ef8c00 (dal brief; `git log` sulla storia è bloccato dall'area). Dato: pacchetto `openassetpricing` 0.1.0, release dati 2026.10
(revisione `Data-Release-2026.10`), scaricato il 14 dicembre 2026 in `stock/ricerca/dati/p46_*.csv.gz` (contengono anche il 2025: si taglia con
`vault.taglia` subito dopo la lettura, prima di ogni conto).

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | Quante serie? Le regole dicono 212 × 3. In `deciles_vw` i segnali con portafoglio LS sono 179 (non 212): 603 serie in tutto | Si calcolano le 603 che esistono. N dello sconto ufficiale = 636 (212 × 3, come scritto); accanto, non ufficiale: N = 603. Se l'esito di qualcuno cambia, lo scrivo in cima |
| 2 | Serie con meno di 100 mesi validi nel 2016-2024 (alcuni segnali sono terminati) | «Dato insufficiente»: fuori dall'esame, contata in N, **non** entra nella dispersione V (Sharpe su pochi mesi non affidabile) |
| 3 | «Dispersione V simmetrica» (prove 28 e 42) | V = dispersione degli Sharpe annui netti (×√12) delle serie sufficienti, **escluse** quelle con |t semplice| sopra 3 (come `conto.v_simmetrica`); N resta il conto di tutte. Accanto: V di tutte le serie |
| 4 | Adattamento ai dati mensili | `esame.py` e `conto.py` hanno 252 fisso: in `p46_esame.py` copio le formule con 12 periodi l'anno; `varianza_lunga`/`rapporto_robusto` di `esame.py` si importano (non dipendono dalla frequenza), ritardi 6. n efficace = mesi × rapporto robusto; t robusto = Sharpe·√(n eff/12); probabilità con n efficace, asimmetria e curtosi mensili. Un test controlla che la mia formula dia lo stesso numero di `conto.sharpe_corretto` con ingressi riscalati |
| 5 | Rendimento netto | ret OAP (percento) / 100 − 0,003 per mese; accanto −0 e −0,006 (solo Sharpe e t, non giudicano) |
| 6 | Sharpe | media/dev.std (ddof 1) × √12, senza tasso privo di rischio (come `esame.py`); anche per lo SPY |
| 7 | Anno positivo | somma dei mesi netti dell'anno solare > 0, 2016-2024 (9 anni); un anno senza mesi non c'è |
| 8 | SPY mensile | Yahoo (`dati_comuni.giornalieri_yahoo(["SPY"])`, AdjClose, già tagliato a fine 2024) → ultimo valore del mese → variazione; allineato alle date di fine mese di OAP, stessi mesi della serie. Sharpe dello SPY sui mesi comuni; probabilità di battere = `prob_non_fortuna` con soglia = Sharpe SPY, n efficace della serie (come `esame.py`) |
| 9 | Condizione 4 | probabilità ≥ 0,80 **e** Sharpe maggiore dello SPY (come `esame.py`) |
| 10 | Segno opposto | Rendimento medio netto ≤ 0: esito «segno opposto / non positivo», non si gira; non passa |
| 11 | Versione V-C | Calcolata, nello sconto, con colonna esito; mai «passa fase 1» (scritto «solo accanto») |
| 12 | Accanto 2008-2015 | Sharpe netto (0,30%) sui mesi 2008-2015 senza giudicare; stesso taglio del vault non serve (prima del 2016) |
| 13 | Periodo giudicato | mesi con data fra 2016-01-31 e 2024-12-31 (108 mesi) |
| 14 | Seme | Nessuna casualità (seme 0) |
| 15 | Famiglie | Le regole non chiedono il conto per famiglie: N conta le serie (come scritto); non faccio il conto per famiglie |

Nessuna lettura cambia varianti, soglie o periodo: sono scelte di realizzazione. Nessuna ambiguità rende la prova ineseguibile.
