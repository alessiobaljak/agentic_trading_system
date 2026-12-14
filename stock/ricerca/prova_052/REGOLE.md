# Prova 52: l'attenzione del pubblico misurata dalle visite di Wikipedia (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato nuovo)
Wikipedia pubblica le visite giornaliere di ogni pagina dal 1° luglio 2015. Quando il pubblico comincia a leggere «Recession», «Stock market crash» o «Debt»
sta cercando informazioni prima di agire: l'attenzione precede le vendite. Nessuna prova del registro lo ha usato (cercato «Wikipedia», «attenzione», «Moat», «Preis»:
nessun risultato sul dato; «attenzione» compare solo come parola in altre prove).
Studi: Moat, Curme, Avakian, Kenett, Stanley e Preis 2013, «Quantifying Wikipedia Usage Patterns Before Stock Market Moves» (Scientific Reports 3, 1801: l'aumento delle visite
di pagine di finanza precede i cali del Dow Jones); Preis, Moat e Stanley 2013, «Quantifying Trading Behavior in Financial Markets Using Google Trends» (Scientific Reports 3, 1684);
Da, Engelberg e Gao 2011, «In Search of Attention» (Journal of Finance 66). **Avvertenze scritte**: gli studi sono del 2007-2012 e scelti fra molte parole (Challet e Ben Hadj Ayed 2013,
«Predicting financial markets with Google Trends and not so random keywords», SSRN, mostrano che le parole scelte dopo fanno vedere guadagni facili): per questo qui l'elenco delle
pagine e le regole sono fissati prima e sono 8 varianti in tutto. Il periodo di Moat (2007-2012) non è nostro: la prova è fuori dal campione degli studi.
Chi perde dall'altra parte: chi tiene il rischio mentre il pubblico si allarma, e chi compra dopo il panico. **Guadagna anche quando la borsa scende**: le varianti con corto vendono
lo SPY dopo un aumento dell'attenzione; poche operazioni (al massimo 52 l'anno).

## Dato (scarico di prova riuscito il 14 dicembre 2026, senza calcolare nulla)
* API delle visite di Wikimedia, senza chiave: `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/<Titolo>/daily/AAAAMMGG/AAAAMMGG`
  (risposta JSON, campo `items[].views`, `timestamp`). Provati: `Apple_Inc.` 1-10 gennaio 2016 (200, 10 giorni) e `Stock_market_crash` 1-10 luglio 2015 (200, 1553 byte).
  **Limite trovato**: la Wikimedia risponde 429 («troppe richieste») a tratti (provate `Recession` e `Debt`: 429 dopo altre richieste ravvicinate; l'intervallo lungo
  2015-2024 per un'intera pagina non è stato ottenuto oggi). Lo scarico quindi va **piano**: una richiesta ogni 15 secondi, un anno solare alla volta per pagina, fino a 6 tentativi
  con attese di 30, 60, 120, 240, 480 secondi; intestazione del programma con un recapito generico. Se dopo i tentativi una pagina resta senza dati, si usa il piano B scritto qui:
  i file mensili `https://dumps.wikimedia.org/other/pageview_complete/monthly/` (pesanti, da filtrare riga per riga; è un'alternativa per le stesse pagine, non un'altra regola).
* Le 10 pagine (titoli inglesi, fissati ora): `Recession`, `Stock_market_crash`, `Debt`, `Inflation`, `Unemployment`, `Bankruptcy`, `Federal_Reserve`, `Financial_crisis`,
  `Stock_market`, `Interest_rate`. Una pagina con 404 o più del 5% di giorni senza dato si toglie e si scrive; servono almeno 8 pagine, sennò la prova non si giudica.
  I giorni mancanti di una pagina buona si contano come zero visite (l'API li omette quando sono zero). Solo visite di persone («user»), non programmi.
* Prezzi: SPY da `stock/ricerca/dati/SPY.csv`. Periodo: **luglio 2015 - 31 dicembre 2024** (`vault.taglia`); si negozia dal **11 luglio 2016** (52 settimane di storia).

## Segnale e tempi
Settimana t = da lunedì 00:00 a domenica 23:59 (UTC). `n_i(t)` = visite totali della pagina i nella settimana t. La settimana t è completa lunedì 00:00 UTC (domenica sera a New York):
decisione quel lunedì, ordine all'**asta di chiusura del lunedì**, posizione tenuta fino all'asta di chiusura del lunedì dopo (lunedì festa: primo giorno aperto). Un giorno di ritardo
rispetto a quando il dato è completo.
* `dN_i(t) = n_i(t) − media(n_i(t−3), n_i(t−2), n_i(t−1))` (finestra di 3 settimane, come Moat e altri).
* `dN1_i(t) = n_i(t) − n_i(t−1)`.
* `z_i(t) = (n_i(t) − media delle 52 settimane t−52..t−1) / deviazione standard delle stesse 52 settimane`; `Z(t)` = media di `z_i(t)` sulle pagine.
Posizione sullo SPY `p` (da −1 a +1, nessuna leva), costi: 1,5 punti base per lato per variazione di p (asta di chiusura, prova 30) più tassa SEC sulle vendite, prestito 0 (SPY).

## Varianti (8, tutte e sole queste)
1. `p = media sulle 10 pagine di (−segno di dN_i)`: con l'attenzione in aumento si vende, in calo si compra (da −1 a +1).
2. Come la 1, solo comprato o fuori: `p = max(p, 0)`.
3. Come la 1 con `dN1` (una sola settimana di confronto).
4. `p = clip(−Z/2, −1, +1)`.
5. Come la 4, solo comprato o fuori: `p = max(p, 0)`.
6. `p = 0` (fuori) se `Z` sopra +1, altrimenti `p = +1` (picco di attenzione = si sta fuori).
7. **Contrario** (controllo): `p = clip(+Z/2, −1, +1)` (se Moat fosse invertito: l'attenzione segue il prezzo).
8. Nucleo della paura: come la 1 ma solo sulle tre pagine `Recession`, `Stock_market_crash`, `Debt`.
Nessun'altra variante, nessuna pagina aggiunta o tolta dopo aver visto i numeri.

## L'esame (luglio 2016 - 2024)
`ricerca/prova_001/esame.py` sui rendimenti giornalieri della posizione; date di fine mese allineate con quelle dello SPY. Sharpe netto, t robusto da 3, probabilità che non sia fortuna
almeno 0,80 con sconto **N = 8** (famiglia nuova), ogni anno solare positivo (2016 da luglio), batte lo SPY con probabilità almeno 0,80 oppure, per le varianti con corto o fuori,
guadagno per unità di rischio sopra lo SPY (`VAULT.md`). Accanto, senza giudicare: beta sullo SPY, rendimento nelle settimane in cui lo SPY scende e nelle 20 peggiori, numero di
cambi, correlazione fra le varianti e con le prove 36 e 40 (premio della varianza), correlazione di `Z` con il VIX (se sopra 0,8 si dichiara «è il VIX con un altro nome»).
Chi passa: revisore, periodo chiuso (2025-2026: dati già scaricabili, non guardati).

## Cosa si consegna
`scarica.py` (Wikimedia; cartella a parte, con le attese), `prova.py`, `RISULTATI.md`, `varianti.csv` (8 righe), test (settimane lunedì-domenica, ritardo del lunedì, pagine tolte).
