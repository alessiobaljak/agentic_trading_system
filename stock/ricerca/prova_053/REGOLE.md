# Prova 53: la liquidità della banca centrale (bilancio della Fed meno conto del Tesoro meno fondi parcheggiati) per decidere lo SPY (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato nuovo)
Ogni settimana la Fed pubblica il suo bilancio (rapporto H.4.1). Quando la Fed compra titoli o il Tesoro spende il suo conto, entra denaro nel sistema; quando la Fed vende, o il Tesoro
riempie il suo conto, o le banche parcheggiano contante alla Fed (reverse repo), il denaro esce. Nei forum di trader si chiama «liquidità netta» = bilancio della Fed − conto del Tesoro
(TGA) − fondi parcheggiati (RRP). Cercato nel registro («WALCL», «bilancio della Fed», «RRP»): nessuna prova ha usato questi dati (le prove 28 e 40 usano prezzi di obbligazioni e oro, non la quantità
di denaro).
Studi: Gagnon, Raskin, Remache e Sack 2011, «The Financial Market Effects of the Federal Reserve's Large-Scale Asset Purchases» (International Journal of Central Banking 7);
Brunnermeier e Pedersen 2009, «Market Liquidity and Funding Liquidity» (Review of Financial Studies 22: quando i finanziatori hanno meno denaro, i prezzi calano insieme);
Pástor e Stambaugh 2003, «Liquidity Risk and Expected Stock Returns» (Journal of Political Economy 111). Non letti per intero. **Avvertenze scritte**: i vantaggi vengono
soprattutto dal 2020-2022 (due fasi di cambio drastico: acquisti enormi, poi riduzione); le date di annuncio contano più del livello; il segnale è nato dopo il fatto sui forum.
Chi perde dall'altra parte: chi tiene rischio mentre il finanziamento si ritira (vendite forzate dei leveraged). **Guadagna anche quando la borsa scende** nelle varianti con corto
(2018, 2022), con 52 decisioni l'anno al massimo.

## Dato (scarico di prova riuscito il 14 dicembre 2026, senza calcolare nulla)
Tutte da FRED, senza chiave: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIE>&cosd=2009-01-01&coed=2024-12-31` (risposta 200).
* `WALCL` (totale attività della Fed, mercoledì, milioni di dollari; dal 18 dicembre 2002, ultima riga fino al 25 dicembre 2024).
* `WTREGEN` (conto generale del Tesoro presso la Fed, mercoledì, milioni; dal 18 dicembre 2002).
* `RRPONTSYD` (contante parcheggiato alla Fed, ogni giorno, **miliardi**: si moltiplica per 1.000; dal 2003, valori piccoli prima del 2013).
* `WRESBAL` (riserve delle banche, mercoledì, milioni; per la variante 7).
Liquidità netta `L(t) = WALCL − WTREGEN − 1000 × RRPONTSYD` del mercoledì t (se il RRP di quel mercoledì manca, l'ultimo giorno precedente).
**Limite dichiarato**: FRED serve il valore di oggi, non la prima pubblicazione (nel H.4.1 le revisioni sono rare e piccole, ma non c'è la verifica con ALFRED gratis senza chiave:
dichiarato, non misurato). Il rapporto del mercoledì esce il **giovedì alle 16:30 (New York)**.
Prezzi: SPY da `stock/ricerca/dati/SPY.csv`. Storia per le finestre dal 2009; **si negozia e si giudica dal 4 gennaio 2016 al 31 dicembre 2024** (`vault.taglia`).

## Segnale e tempi
Dati noti il giovedì sera: decisione il giovedì dopo la pubblicazione, ordine all'**asta di chiusura del venerdì** (un giorno di ritardo), posizione tenuta fino all'asta di chiusura del
venerdì dopo (venerdì festa: ultimo giorno aperto prima). Costi: 1,5 punti base per lato per variazione di p (prova 30), tassa SEC sulle vendite, prestito 0 (SPY); mai leva sopra 1.
* `D13(t) = L(t) − L(t−13 settimane)`; `D4(t) = L(t) − L(t−4 settimane)`; `Dw13 = WALCL(t) − WALCL(t−13)` (solo bilancio); `Dr13 = WRESBAL(t) − WRESBAL(t−13)`.
* `zD13(t) = (D13(t) − media di D13 sulle ultime 156 settimane) / deviazione standard delle stesse 156 settimane` (solo settimane già note).
* `zT4(t)` = lo stesso z per la variazione a 4 settimane del TGA (WTREGEN).

## Varianti (8, tutte e sole queste)
1. `p = +1` se `D13 > 0`, altrimenti `0` (comprato o fuori).
2. `p = +1` se `D13 > 0`, altrimenti `−1` (con corto).
3. `p = +1` se `D4 > 0`, altrimenti `0`.
4. `p = +1` se `D4 > 0`, altrimenti `−1`.
5. `p = clip(zD13 / 2, −1, +1)`.
6. Solo bilancio: `p = +1` se `Dw13 > 0`, altrimenti `0` (misura quanto aggiunge togliere TGA e RRP).
7. Riserve: `p = +1` se `Dr13 > 0`, altrimenti `0`.
8. Conto del Tesoro: `p = 0` se `zT4 > +1` (il Tesoro sta assorbendo molto denaro), altrimenti `p = +1`.
Perché 8: tre finestre/forme del segnale principale, tre controlli su quale parte del conto conta, una variante sul solo Tesoro. Nessun'altra variante, nessuna soglia ritoccata.

## L'esame (gennaio 2016 - 2024)
`ricerca/prova_001/esame.py` sui rendimenti giornalieri della posizione; date di fine mese allineate con quelle dello SPY. Sharpe netto, t robusto da 3, probabilità che non sia fortuna
almeno 0,80 con sconto **N = 8** (famiglia nuova), ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure, per le varianti con corto o fuori, guadagno per unità
di rischio sopra lo SPY (`VAULT.md`). Accanto, senza giudicare: beta sullo SPY, rendimento nei 2018, 2020 e 2022 presi uno a uno, rendimento senza gli anni 2020 e 2022 (per vedere se
il vantaggio viene da due fasi sole), numero di cambi, correlazione con le prove 36, 40 e 49. Chi passa: revisore, poi periodo chiuso (2025-2026: dati già scaricabili, non guardati).

## Cosa si consegna
`scarica.py` (FRED; cartella a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (8 righe), test (ritardo giovedì → venerdì, conversione miliardi/milioni del RRP).
