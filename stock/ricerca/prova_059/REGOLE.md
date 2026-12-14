# Prova 59: l'eccesso dei fondi dei paesi asiatici di giorno, che la notte rientra (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché
I fondi per paese quotati a New York (Giappone, Corea, Taiwan, Hong Kong, Australia, Singapore) si scambiano mentre le borse di casa sono **chiuse**: di giorno seguono lo SPY più del dovuto, per mancanza di notizie locali; quando la borsa di casa apre
(la notte di New York) il prezzo si corregge e il fondo rientra verso il suo valore. Chi perde: chi compra o vende il fondo di giorno inseguendo l'indice americano. Studi, **non letti per intero**: Levy e Lieberman 2013 (Journal of Financial Markets 16, «Overreaction of country ETFs to US market returns: intra-day vs. daily horizons and the role of synchronous trading», da ricontrollare gli estremi);
Lin, Engle e Ito 1994 (RFS 7); Hamao, Masulis e Ng 1990 (RFS 3). Cercato nel registro (`Asia`, `Giappone`, `paese`): la prova 28 usa i fondi per paese **solo a mese e a settimana**, mai la parte giorno contro notte. È una strategia in pari (lunghi e corti con copertura SPY): guadagna anche quando lo SPY scende.
**Avvertenza scritta**: ogni fondo va comprato alla chiusura e venduto all'apertura (due scambi al giorno, 0,05% a lato): per guadagnare serve un rientro lordo sopra circa 0,07% al giorno sul rischio impiegato. La prova dice se c'è; la probabilità la stimiamo bassa.

## Dato (verificato il 14 dicembre 2026, una richiesta per fondo, nessun rendimento calcolato)
Yahoo, giornaliero, 4 gennaio 2016 - 31 dicembre 2024 (2.264 giorni ciascuno, nessuna apertura vuota, risposta 200): `EWJ` (Giappone), `EWY` (Corea), `EWT` (Taiwan), `EWH` (Hong Kong), `EWA` (Australia), `EWS` (Singapore). SPY da `dati/SPY.csv`. Prezzi `Open` e `Close` aggiustati
(dividendi: controllare che nessun giorno di stacco crei un salto falso fra `Close` e `Open` successivo; elenco in `risultati/controllo_dati.md`). Nessun dato dal 2025.

## Segnale e tempi
Per il fondo `i` e il giorno `t`: `s_i(t) = Close_i(t)/Open_i(t) − 1` (seduta americana), `m(t) = Close_SPY(t)/Open_SPY(t) − 1`. `β_i(t)` = pendenza dei minimi quadrati di `s_i` su `m` sulle **60 sedute prima di t** (t escluso); `e_i(t) = s_i(t) − β_i(t)·m(t)`; `z_i(t) = e_i(t)/deviazione standard dei residui delle 60 sedute`. Si decide con i dati fino alla chiusura di t.
Ordine alla **chiusura di t** (asta), uscita all'**apertura di t+1** (asta); posizione sul fondo `p_i` e copertura sullo SPY `−Σ β_i p_i` (stessi istanti). Costi: **0,05% per lato** sui fondi, 0,01% per lato sullo SPY più tassa SEC sulle vendite; prestito 0,3% l'anno sul venduto; mai somma dei pesi lordi sopra 1; si parte dopo 60 sedute.

## Varianti (4, tutte e sole queste)
1. `p_i = −clip(z_i, −2, +2)/12` per ognuno dei 6 fondi, ogni giorno (rientro dell'eccesso; peso lordo massimo 1).
2. Come la 1 ma solo nei giorni con `|m(t)| ≥ 1%` (grande mossa americana).
3. Un solo fondo, quello con `|z|` massimo, solo se `|z| ≥ 2`: `p = −sign(z)·0,5`.
4. Contrario della 1: `p_i = +clip(z_i, −2, +2)/12` (controllo del segno: se il rientro non c'è, qui può esserci il proseguimento; si giudica come variante a sé).
Perché 4: forma continua (1), la stessa nei soli giorni forti (2), la forma estrema che costa poco (3), il segno opposto (4). Nessun'altra variante, nessuna soglia ritoccata.

## L'esame (2016-2024)
`ricerca/prova_001/esame.py`; Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto **N = 4 più il numero delle varianti della prova 28 sui fondi per paese** (stessi fondi, orizzonte diverso; lo conta la sessione principale con `asticella`), ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY.
Accanto, senza giudicare: lordo e netto per anno, costo medio al giorno, beta sullo SPY (atteso ~0 per costruzione), risultato per fondo, 2016-2019 contro 2020-2024, rendimento nei giorni in cui lo SPY perde più del 2%, correlazione con la prova 1 (la notte dello SPY).

## Cosa si consegna
`scarica.py` (Yahoo, 6 fondi, cartella `dati` a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (4 righe), `risultati/controllo_dati.md`, test (β e deviazione calcolate senza il giorno t; uscita all'`Open` di t+1; la copertura SPY ha segno opposto alla somma β·p; pesi lordi mai sopra 1).
