# Verifica della prova 302 (SQ), prima di ogni calcolo — 26 dicembre 2026

Regole: `TRECENTODUESIMA.md`, commit 39e9294. Nessun rendimento, costo o giro calcolato né guardato: solo pesi, segnali del lunedì e conteggi.

## Esito
Eseguibile, con le scelte qui sotto da confermare. Parità rispettata, cancello 0 passato da tutte e tre le varianti.

## Ambiguità e scelte proposte

1. **Filtro su un lato solo.** `filtro_tendenza` (bot) e `pesi_sm` (ricerca) lavorano sui due lati, ma ogni lato è indipendente. Scelta: `pesi_sm` non modificato, poi SQ-V = righe vendute del risultato e comprate di F5; SQ-C il contrario. La banda resta quella di F5.
2. **Minimo di 5 monete.** È già lato per lato: se nel lato filtrato restano meno di 5 monete d'accordo, quel lato quel lunedì resta com'è. Vale anche per SQ-F.
3. **Tetto del 50%.** Sul peso di capitale (peso × 1,5), dopo il filtro, su tutti e due i lati anche se uno non è filtrato (`d282.tetto`). L'eccedenza non ridistribuibile resta in contanti.
4. **Peso tolto.** Si ridistribuisce dentro lo stesso lato, con l'inverso della volatilità dei 30 giorni e somma 1 per lato (poi il tetto). Nessun passaggio da un lato all'altro.
5. **SQ-F, la salita forte.** z = (chiusura i−1 / chiusura i−21 − 1) / (deviazione dei 30 giorni × radice di 20), con i = lunedì; la deviazione è quella dei pesi (`ottava.sigma_30`). Esce la vendita con z ≥ 1; se z non è calcolabile la moneta resta. Non coincide con nessuna grandezza già calcolata: `tendenza_20` e T1 sono il segno di chiusura meno media di 20 giorni.
6. **SQ-F sostituisce la media dei 20 giorni o si aggiunge.** «Esce la moneta il cui rendimento … è almeno +1»: scelta = **sostituisce** (conta solo z ≥ 1). L'altra lettura (z ≥ 1 e anche sopra la media) dà pesi diversi in 19 lunedì su 208 (645 monete-settimana tolte contro 656).
7. **Riferimento «F5».** Scelta = F5 **senza** tetto, come nelle prove 282 B (riferimento) e 297. Il tetto da solo cambia F5 in 3 lunedì su 208.
8. **Scomposizione.** Le varianti hanno il tetto e F5 no: V−F5 più C−F5 conta il tetto due volte. Scelta: la scomposizione si fa contro **F5 col solo tetto** (serie di servizio, registrata come riferimento, non è una variante); accanto il numero contro F5 senza tetto. Guadagno della settimana = rendimento lunedì-lunedì; interazione = (TB−F) − (V−F) − (C−F), media, somma annua e massimo.
9. **«Composto» (punto 1 dell'esame).** Rendimento composto (capitale finale − 1) dal 4 gennaio 2021 al 29 dicembre 2024; «almeno il 90% del suo» = 0,9 × quello di F5TB.
10. **«Giri del conto».** Le regole non li definiscono. Scelta: colonna `giro` di `terza.conto` (somma di |peso nuovo − peso lasciato correre col prezzo|, pesi al 300% dopo il tetto), sulle sole settimane in mercato; alla riapertura dopo uno stop vale l'intero Σ|peso|; alla chiusura da stop si aggiunge Σ|peso| di inizio settimana (approssimazione). Somma sulle 208 settimane diviso 4.
11. **Sharpe e discesa.** Sharpe giornaliero su 365 (`sharpe_365` del motore). Discesa = `discesa_con_chiusure_orarie`; passa se ≥ quella di F5TB − 0,03.
12. **Anni (punto 4).** `per_anno_composto`; «batte» = strettamente maggiore di F5 in almeno 3 anni; tutti e quattro gli anni della variante > 0.
13. **5 settimane migliori (punto 5).** Formula della 284: somma dei logaritmi (1 + rendimento) delle 5 settimane migliori della serie **da sola** diviso la somma di tutte le 208 settimane lunedì-lunedì. Non è la misura della revisione 282 e della prova 285 (differenza contro F5); quella non decide.
14. **Stop e serie da confrontare.** Stop orario, motore di 296-297 (`d257.periodi_F5` + `d275.simula`, ripartenza «giusto»). Tutte le serie (F5, F5 col tetto, F5TB, V, C, F) dallo stesso motore nello stesso programma; mai contro serie salvate al minuto. F5 si ricontrolla contro `base_F5_278.csv.gz` e F5TB contro la 282 B con lo stop orario (come i cancelli di 296 e 297, soglia 0,001).
15. **Bitcoin.** Settimana = `ps["R"]` di BTCUSDT: chiusura della domenica / chiusura della domenica precedente − 1 (lunedì 00:00 - domenica 24:00 UTC). Classi: > +5%; da 0 compreso a +5%; da −5% compreso a 0; < −5%.
16. **Tabelle.** Guadagno per lato = colonne `long` e `short` di `terza.conto` (senza stop, spese a mercato: dichiarato); monete per lato = media dei pesi diversi da zero; «giorni sotto −4,5%» = rendimento giornaliero ≤ −0,045; le 10 settimane = le maggiori |V − F5TB|.
17. **Esame in vigore.** `asticella.esame(nuove, candidate)`: nuove = le 3 serie settimanali; misure da `terza.numeri_settimana`, `annuo` e `per_anno` dal motore; passa con `in_vigore.esito == PROMETTENTE`.

## Parità (208 lunedì, scarto massimo sui pesi)
| controllo | scarto |
|---|---|
| V + C − F5 contro filtro sui due lati (prima del tetto) | 5,6e-17 |
| V, C, F, F5TB: ricerca contro `filtro_tendenza` + `tetto_per_moneta` del bot (filtro dato a un lato solo) | 8,3e-17 |
| F5 col solo tetto: ricerca contro bot | 0 |
| `tendenza_20` del bot diversa da T1 (monete tenute da F5) | 0 su 10.236 |

## Cancello 0
| variante | lunedì diversi da F5TB (soglia 100) | lunedì diversi da F5 col tetto | monete-settimana tolte | settimane con tolte | monete contro | lati spenti dai 5 |
|---|---|---|---|---|---|---|
| SQ-V | 135 | 122 | 1.121 | 122 | 2.288 | 58 |
| SQ-C | 122 | 135 | 1.395 | 135 | 2.636 | 52 |
| SQ-F | 180 | 114 | **656** (soglia 60) | **114** (soglia 40) | 859 | 13 |

* SQ-F: 295 monete-settimana tolte anche da SQ-V, 361 solo da SQ-F; 32 vendite forti ma sotto la media; 12 vendite con z non calcolabile. Vendite totali 5.113, acquisti 5.123.
* F5TB differisce da F5 col tetto in 168 lunedì su 208.

## Da fare al via
Controllo dei buchi dei dati del periodo, cancelli di F5 e F5TB, poi le 3 varianti; registro in `research/trials/trecentoduesima.csv`. Tempo previsto: 15-25 minuti.

Script dei conteggi (temporaneo): `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/v302/pesi302.py`.
