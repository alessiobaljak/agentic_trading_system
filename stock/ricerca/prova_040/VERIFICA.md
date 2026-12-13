# Prova 40: verifica delle regole prima del calcolo (13 dicembre 2026)

Regole lette: `REGOLE.md` (4 varianti). Non ho potuto controllare con `git log` che siano committate (il blocco dell'area sulla storia di git lo vieta); `git status` non mostra
modifiche al file, e mi fido del commit ced95b7 scritto nel brief. Codice riusato senza modifiche: `prova_036/prova.py` (voti, peso V1, posizione), `prova_001/esame.py`,
`prova_018/conto.py`, `vault.py`. Nessuna lettura cambia varianti, parametri, periodo o soglie: sono scelte di realizzazione. Scritte prima di calcolare un rendimento.

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | Peso SPY | Esattamente la V1 della 36 (`voti`, `peso_segnale(...,"continuo")`, `posizione` = shift(2)); il resto 1−w va nel fondo X nello stesso giorno. Rendimento giorno = w·r_SPY + (1−w)·r_X (AdjClose, interessi e dividendi dentro). |
| 2 | Variante 4 | Metà del resto in IEF e metà in GLD, ogni giorno (0,5·(1−w) ciascuno). |
| 3 | Costi | 0,02% per lato sul valore cambiato in ogni fondo, ogni giorno d: SPY cambia \|Δw\|, il fondo X (somma dei fondi) cambia \|Δw\| → costo 0,0002·2·\|Δw\| (come la 36 per il solo SPY, più il lato di X). Tassa SEC 0,00206% sul venduto in qualunque fondo: venduto = SPY se Δw<0, X se Δw>0. Convenzione della 36: Δw = w(d+1) − w(d), tolto nel giorno d. Nessun costo per la deriva dei pesi, nessun costo iniziale. |
| 4 | Sconto N = 32, da quale V | Ufficiale: dispersione di 24 Sharpe netti = i 18 della 34 + i 2 della 36 (letti da `risultati.json`) + i 4 di questa prova. Le prove 41 e 42 non esistono ancora nel mio calcolo: le loro 8 varianti contano solo in N (32). Accanto, non ufficiale: V dei soli 4; N=20 (senza le 12). Se per la migliore l'esito cambia, lo scrivo in cima. |
| 5 | Condizioni «candidata» | (a) p con sconto N=32 ≥ 0,80; (b) p di battere lo SPY ≥ 0,80 con Sharpe più alto (`esame.confronto_spy`); (c) ogni anno positivo (media annua > 0 per `esame.py`; scritto anche il composto); (d) t robusto ≥ 3; (e) discesa massima minore (in valore assoluto) di quella dello SPY (qui è condizione, nella 36 no); (f) netto positivo. Beta non è condizione. |
| 6 | Accanto: cassa con ^IRX | V1 della 36 con la cassa 1−w che guadagna ^IRX(t−1)/100/252 al giorno di borsa (Close di ^IRX = rendimento annuo in %, valore del giorno prima: noto). I giorni senza ^IRX si riempiono col valore precedente (solo per questo). Gli stessi costi della 36 (nessun costo sulla cassa). Non è una variante: non entra in N né in V. |
| 7 | Accanto: fondi tenuti da soli | IEF, TLT, GLD comprati e tenuti, stesso periodo, senza costi (misure di esame.py). |
| 8 | Accanto: giorni in cui X guadagna e lo SPY perde | Giorni con r_X > 0 e r_SPY < 0 (X = serie del fondo o miscela della variante, intero, non pesata): numero, e somma dei contributi (1−w)·r_X su quei giorni in punti percentuali. |
| 9 | Accanto: correlazione con la V1 della 36 | Sulle serie giornaliere nette delle due, stesso periodo. La V1 della 36 la ricalcolo con lo stesso codice e controllo che dia Sharpe 0,78 (come nel suo `risultati.json`): se non torna mi fermo. |
| 10 | Anni 2008, 2018, 2022 | Composto netto e media annua per variante e per la 36. «Cambi all'anno» = giorni con Δw ≠ 0 / 17 (come la 36). |
| 11 | Dati mancanti | Un fondo X senza dato su un giorno dello SPY nel periodo: errore e variante registrata FALLITA, nessun riempimento. GLD parte nel 2004, IEF e TLT nel 2002: coprono il 2008. |
| 12 | Periodo, seme, vault | 2 gennaio 2008 – 31 dicembre 2024; seme 0; tutto tagliato con `vault.taglia`, `controlla_serie` su ogni serie; il periodo chiuso non si apre. ^IRX scaricato con `giornalieri_yahoo` (che taglia al 2024) in `dati/p40_yahoo_IRX.csv`. |

Esito: nessuna ambiguità rende la prova ineseguibile.
