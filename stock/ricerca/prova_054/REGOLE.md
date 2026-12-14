# Prova 54: il Bitcoin del fine settimana annuncia il lunedì dello SPY (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato mai usato)
La borsa americana è chiusa dal venerdì alle 16:00 al lunedì alle 9:30 (New York); il Bitcoin si scambia 24 ore su 24, anche sabato e domenica. Le notizie del fine settimana (politica, banche,
guerre, regolamenti) toccano subito il prezzo del Bitcoin e solo il lunedì lo SPY. Se una parte di quel segnale passa nel prezzo di apertura del lunedì lentamente, il Bitcoin del
fine settimana anticipa lo SPY del lunedì. Cercato nel registro (`Bitcoin`, `BTC`, `fine settimana`): nessuna prova ha usato prezzi di Bitcoin per decidere azioni (la 20 e la 17 usano
feste e Fed, la 28 fondi di paesi). Idea mia, con il ragionamento economico: chi perde dall'altra parte è chi tiene le azioni senza poter vendere nel fine settimana e deve
attendere l'apertura. Studi vicini, **non letti per intero**: Hamao, Masulis e Ng 1990 (Review of Financial Studies 3, «Correlations in Price Changes and Volatility across International
Stock Markets»: la notizia passa da un mercato al successivo); Cornell 1985 (Journal of Finance 40, «Weekend effect»); Corbet, Meegan, Larkin, Lucey e Yarovaya 2018 (Economics
Letters 165, «Exploring the dynamic relationships between cryptocurrencies and other financial assets»). **Avvertenza scritta**: il Bitcoin fra 2016 e 2024 è diventato un'attività con
molti partecipanti dal 2020; prima il legame con lo SPY era quasi nullo; i lunedì sono circa 470, con t da 3 servono circa 15 punti base di guadagno medio per lunedì.
**Guadagna anche quando la borsa scende**: varianti con il corto (lunedì dopo un fine settimana di calo del Bitcoin).

## Dato (scarico di prova riuscito il 14 dicembre 2026, senza calcolare nulla)
Yahoo, `BTC-USD`, giornaliero: `https://query1.finance.yahoo.com/v8/finance/chart/BTC-USD?period1=1451606400&period2=1735689600&interval=1d` (risposta 200, 3.289 giorni, 1° gennaio
2016 - 31 dicembre 2024, tutti i giorni compresi sabato e domenica). Il «Close» del giorno D è il prezzo alle 00:00 UTC del giorno D+1 (domenica sera 19:00 New York = chiusura della
domenica, prima dell'apertura del lunedì). SPY: `stock/ricerca/dati/SPY.csv` (`Open` aggiustato, `Close`). Nessun dato dal 2025 (`vault.taglia`).

## Segnale e tempi
Per ogni lunedì aperto M (lunedì festa: si salta; venerdì precedente festa: la base resta il Close di Bitcoin del venerdì di calendario):
`R(M) = Close_BTC(domenica prima di M) / Close_BTC(venerdì prima di M) − 1` (dalle 19:00 di venerdì alle 19:00 di domenica a New York; il Close del venerdì è dopo la chiusura dello SPY,
quindi nessuna informazione futura). `RD(M) = Close_BTC(domenica) / Close_BTC(sabato) − 1` (solo le ultime 24 ore). `z(M) = R(M) / deviazione standard degli ultimi 52 valori di R` (solo
fine settimana già noti; fino a 52 non si decide).
Ordine all'**asta d'apertura del lunedì** (prezzo `Open`), uscita all'asta di chiusura del lunedì (varianti 1-5, 7-8) oppure all'apertura del martedì (variante 6). Ogni lunedì un ingresso e
un'uscita; costi 0,01% per lato più tassa SEC sulle vendite (SPY); prestito 0 (SPY); mai leva sopra 1.

## Varianti (8, tutte e sole queste)
1. `p = +1` se `R > 0`, altrimenti `0` (comprato o fuori), lunedì apertura → chiusura.
2. `p = +1` se `R > 0`, altrimenti `−1` (con corto).
3. `p = +1` se `z > +1`, `−1` se `z < −1`, altrimenti `0` (solo i fine settimana forti).
4. Contrario della 2: `p = −1` se `R > 0`, altrimenti `+1` (controllo: dice quanto vale il segno opposto; si giudica come variante a sé).
5. `p = clip(z / 2, −1, +1)`.
6. Come la 2, ma tenuta fino all'apertura del martedì (apertura lunedì → apertura martedì).
7. `p = +1` se `R > 0` e `RD > 0`, `−1` se `R < 0` e `RD < 0`, altrimenti `0` (accordo fra fine settimana e ultime 24 ore).
8. `p = +1` se `RD > 0`, altrimenti `−1` (solo le ultime 24 ore).
Perché 8: forma comprato-o-fuori, con corto, con soglia, a rango, il contrario di controllo, una tenuta più lunga, due finestre. Nessun'altra variante, nessuna soglia ritoccata.

## L'esame (2016-2024)
`ricerca/prova_001/esame.py` sui rendimenti giornalieri della posizione (zero i giorni senza posizione). Sharpe netto, t robusto da 3, probabilità che non sia fortuna almeno 0,80 con sconto
**N = 8** (famiglia nuova), ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure (per le varianti con corto o fuori) guadagno per unità di rischio sopra lo SPY
(`VAULT.md`). Accanto, senza giudicare: lordo e netto per anno, risultato 2016-2019 contro 2020-2024 (il Bitcoin cambia dopo il 2020), beta sullo SPY, rendimento medio dei lunedì dopo un
fine settimana di Bitcoin in calo di oltre il 5%, correlazione con la prova 1 (la notte) e con la 36.

## Cosa si consegna
`scarica.py` (Yahoo, cartella `dati` a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (8 righe), test (base del venerdì, lunedì festa, il Close della domenica è prima dell'Open del lunedì).
