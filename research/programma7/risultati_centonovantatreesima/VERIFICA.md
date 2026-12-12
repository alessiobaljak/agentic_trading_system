# Prova 193 — verifica delle regole (12 dicembre 2026, prima dei rendimenti)

Regole: `research/programma7/CENTONOVANTATREESIMA.md`, committate in 0b19e49. Esito: eseguibili; **un punto cambia il verdetto del cancello 0 (n. 1)**, gli altri sono letture scelte.

| # | Punto | Lettura scelta | Alternativa | Effetto |
|---|---|---|---|---|
| 1 | «Quota di monete in comune con le liste di F5 e G1 sopra 60%» | lista = monete con peso diverso da zero (lunghi e corti). Si misurano due quote: «qualunque lato» (la moneta c'è nell'altra lista) e «stesso lato». La regola dice «F5 (o il suo contrario)», quindi giudico sul **qualunque lato** | solo «stesso lato» | B con F5: qualunque lato 63% (sopra 60), stesso lato 18% (sotto). **Cambia il verdetto: fermata o via libera.** |
| 2 | Inizio | 4 gennaio 2021, come F5 e la 186 (`sesta.INIZIO`); la regola dice «primo lunedì con 5 settimane di premio», che sarebbe nel 2020 | partire nel 2020 | non misurato |
| 3 | «Media delle 4 settimane prima» | funding a 7 giorni dei 4 lunedì precedenti, calcolato con la stessa funzione di F5 (`funding_7` sui 7 giorni prima di ogni lunedì) | altro | nessun effetto |
| 4 | Storia minima di B | moneta senza segnale se non ha la chiusura 35 giorni prima del lunedì (il funding di una moneta nuova è zero, non mancante) | nessun filtro | solo monete nuove |
| 5 | A | senza file del premio in `research/data/p6g/*/premio_mesi` (0 file) la A si ferma al cancello 0, come dicono le regole | — | non calcolata |
| 6 | Correlazione per rango | per lunedì sulle monete dell'universo con Δ e −S7 validi, poi media sui lunedì | — | — |

Proposta per il punto 1: tenere la fermata (lettura più vicina al testo «o il suo contrario»). Se si preferisce il «stesso lato» o una soglia diversa, la B si calcola in pochi minuti con `python3 -m research.programma7.centonovantatreesima prova`; i rendimenti non sono stati calcolati.
Nota: con liste di circa 50 monete su 100 la sovrapposizione casuale «qualunque lato» è già intorno al 50%.
