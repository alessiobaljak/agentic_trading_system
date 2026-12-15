# Prova 62: la posizione corta totale della borsa (FINRA, due volte al mese) per dosare la leva sullo SPY (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
Chi vende allo scoperto è in media meglio informato sul valore dell'insieme; quando le vendite allo scoperto totali salgono sopra il loro livello recente, i rendimenti del mercato nei mesi dopo sono più bassi. Chi perde: chi compra il mercato nel momento in cui i professionisti scommettono contro. Si resta dentro lo SPY e si cambia la quota: più di 1 quando le posizioni corte scendono, meno quando salgono. Fonte (non letta per intero, estremi da ricontrollare): Rapach, Ringgenberg e Zhou 2016 (Journal of Financial Economics 121, «Short interest and aggregate stock returns»: l'indice detto «livello delle posizioni corte meno la sua media dei 12 mesi prima» è fra i migliori previsori del rendimento del mercato nel mese successivo, anche fuori campione). **Dato mai usato nell'area**: la prova 51 usa il volume giornaliero delle vendite allo scoperto (FINRA), non le posizioni aperte del file «short interest» due volte al mese, e la prova 46 le usa solo come segnale fra azioni (cerca per titolo, non per mercato). Famiglia nuova «posizione corta totale» (sconto N = 4 + eventuale famiglia delle 51 e 46, da contare con `asticella`; l'idea era già un segnale della 46 solo fra azioni).
Guadagna anche quando la borsa scende? Solo meno: quando le posizioni corte salgono si riduce la quota. Probabilità bassa (campione corto: circa 6 anni e 12 mesi di riempimento).

## Dato (verificato il 15 dicembre 2026, una richiesta per data, nessun rendimento calcolato)
FINRA, `https://cdn.finra.org/equity/otcmarket/biweekly/shrtAAAAMMGG.csv` (separatore `|`; colonne `symbolCode`, `currentShortPositionQuantity`, `averageDailyVolumeQuantity`, `settlementDate`): risposta **200** per il 29 dicembre 2017, 31 gennaio 2018, 31 dicembre 2018, 31 gennaio 2019, 31 dicembre 2019, 31 gennaio 2020, 31 dicembre 2024 (1,5-1,9 milioni di byte); **403 per le date del 2016 e di gennaio e agosto 2017** (non esistono): il dato **comincia il 29 dicembre 2017**. Quindi il periodo giudicato è **gennaio 2019 - 31 dicembre 2024** (12 mesi di riempimento, 24 date); dalla prova 55 si sa che periodi corti non permettono un giudizio forte: lo si scrive. Date di liquidazione: il 15 e l'ultimo giorno lavorativo di ogni mese; i file si scaricano con una data alla volta, e le date che mancano si saltano (elenco in `risultati/controllo_dati.md`). SPY da `dati/SPY.csv`; FRED `DFF` e `DTB3`. Nessun dato dal 2025.
Pubblicazione: FINRA pubblica il file circa sette giorni di borsa dopo la data di liquidazione (da controllare nella cartella; non verificato qui): per prudenza **si usa il file solo dall'ordine all'apertura del giorno di borsa successivo all'ottavo giorno di borsa dopo la data di liquidazione**.

## Segnale e tempi
Per ogni data di liquidazione `k`: `S_k = Σ posizione corta / Σ volume medio giornaliero` sui titoli dell'universo di `dati/giornalieri_universo_500.csv.gz` presenti nel file (un solo elenco, quello di fine 2018, con il difetto della sopravvivenza scritto nei risultati). `x_k = ln(S_k)`; `z_k = x_k − media(x sulle 24 date prima di k)`. `z_k > 0` = posizioni corte alte rispetto al livello recente. La quota resta quella dell'ultima data pubblicata fino alla successiva.

## Varianti (4, tutte e sole queste)
Quota sullo SPY (resto in contanti a `DTB3`, la parte sopra 1 a prestito `DFF + 1,0%`):
1. `z ≤ 0 → 1,5`; `z > 0 → 0,5`.
2. `z ≤ 0 → 1,25`; `z > 0 → 0,75`.
3. `z ≤ 0 → 1,0`; `z > 0 → 0` (stile dello studio: dentro o fuori).
4. `z ≤ 0 → 1,5`; `z > 0 → 1,0` (la gamba in più solo quando le posizioni corte scendono).
Perché 4: leva piena (1), leva piccola (2), tutto o niente (3), la leva sola (4). Nessun'altra soglia. Costi: 0,01% per lato sullo SPY più tassa SEC sulle vendite, sulla quota scambiata `|ΔE|`.

## L'esame (gennaio 2019 - dicembre 2024)
`stock/ricerca/prova_001/esame.py`: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N scritto sopra, ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY. Accanto: numero di cambi di quota, quota media, anni 2020 e 2022, rendimento nei giorni con lo SPY sotto −2%, correlazione del segnale con il VIX.

## Cosa si consegna
`scarica.py` (FINRA, una data alla volta, elenco dei 403), `prova.py`, `RISULTATI.md`, `varianti.csv` (4 righe), `risultati/controllo_dati.md`, test (la media dei 12 mesi non include `k`; il file `k` non si usa prima dell'ottavo giorno di borsa dopo; quota mai fuori 0-1,5; il prestito solo sopra 1).
