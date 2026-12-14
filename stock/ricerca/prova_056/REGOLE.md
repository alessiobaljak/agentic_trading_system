# Prova 56: l'incertezza dai giornali (indice giornaliero della politica economica) per decidere lo SPY (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato mai usato)
Baker, Bloom e Davis (2016, Quarterly Journal of Economics 131, «Measuring Economic Policy Uncertainty») contano ogni giorno quanti articoli di quasi 2.000 giornali americani parlano di
economia, politica e incertezza: è un dato fatto di testo, non di prezzi, e non è nel VIX. Brogaard e Detzel (2015, Management Science 61, «The Asset-Pricing Implications of Government
Economic Policy Uncertainty») trovano che l'incertezza alta precede rendimenti **più alti** (premio per il rischio), mentre il senso comune dice di uscire quando sale: le due direzioni
sono provate entrambe. Cercato nel registro (`incertezza`, `EPU`, `Baker`, `giornali`): nessuna prova ha usato indici di notizie (la 17 e la 22 usano la parola in altro senso). Studi **non letti per intero**.
Chi perde dall'altra parte: chi vende per paura nei giorni di notizie politiche. **Guadagna anche quando la borsa scende** nelle varianti con uscita o corto.
**Avvertenze scritte**: (a) l'indice giornaliero viene ricalcolato quando si aggiungono articoli (nessuna copia della prima pubblicazione gratuita: FRED serve il valore di oggi; dichiarato, non
misurato); per questo il dato fino al giovedì si usa solo dal venerdì; (b) lo studio è del 2016: il periodo 2016-2024 è quasi tutto fuori dal suo campione; (c) gli spunti sono pochi (elezioni 2016,
2020, guerre commerciali 2018-2019, 2020).

## Dato (scarico di prova riuscito il 14 dicembre 2026, senza calcolare nulla)
FRED, senza chiave: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD&cosd=2016-01-01&coed=2024-12-31` (risposta 200, 3.288 righe, tutti i giorni del calendario). VIX (`^VIX`,
Yahoo) per la variante 8, SPY da `stock/ricerca/dati/SPY.csv`. Storia per le finestre da `cosd=2013-01-01`; **si negozia e si giudica dal 4 gennaio 2016 al 31 dicembre 2024**.

## Segnale e tempi
`E5(t)` = media dell'indice sugli ultimi 5 giorni del calendario fino al giovedì t. `z(t) = (log E5(t) − media di log E5 sulle ultime 156 settimane) / deviazione standard`, solo settimane già note. Decisione
ogni venerdì con il dato fino al **giovedì**; ordine all'**asta di chiusura del venerdì**, posizione tenuta fino alla chiusura del venerdì dopo (venerdì festa: ultimo giorno aperto prima).
Costi: 0,01% per lato sulla variazione di `p`, tassa SEC sulle vendite, prestito 0 (SPY); mai leva sopra 1. `DZ4(t) = z(t) − z(t−4 settimane)`.

## Varianti (8, tutte e sole queste)
1. `p = 0` se `z > +1`, altrimenti `+1` (via quando l'incertezza è alta).
2. `p = +1` se `z > +1`, altrimenti `0` (il premio per il rischio di Brogaard e Detzel).
3. `p = +1` se `z < 0`, altrimenti `0` (calma).
4. `p = 0` se `DZ4 > +1`, altrimenti `+1` (via dopo un salto in 4 settimane).
5. Calo dal picco: `p = +1` se `E5` è sotto il 70% del massimo degli ultimi 20 giorni di calendario e quel massimo corrispondeva a `z > +1`, altrimenti `0`.
6. `p = clip(1 − z/2, 0, 1)`.
7. `p = clip(−z/2, −1, +1)` (con corto).
8. Parte non spiegata dalla paura: `r(t)` = scarto di `log E5` da una retta su `log VIX` (media sul giovedì) stimata sulle ultime 156 settimane note; `zr` = lo stesso z; `p = 0` se `zr > +1`, altrimenti `+1`.
Perché 8: due direzioni opposte (1 e 2), una forma di calma (3), una di variazione (4), una di dopo il picco (5), due forme proporzionali (6, 7), il controllo contro il VIX (8). Nessun'altra variante, nessuna soglia ritoccata.

## L'esame (2016-2024)
`ricerca/prova_001/esame.py`; Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto **N = 8**, ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno
per unità di rischio sopra lo SPY (`VAULT.md`). Accanto, senza giudicare: beta sullo SPY, rendimento nel 2018, 2020 e 2022 uno a uno, risultato senza il 2020, numero di cambi, correlazione con le
prove 34, 36, 49 e 53 e con la posizione «via quando il VIX9D supera il VIX» della prova 50 (per vedere se è solo il VIX con un altro nome).

## Cosa si consegna
`scarica.py` (FRED e Yahoo, cartella `dati` a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (8 righe), test (dato del giovedì usato solo dal venerdì, finestre di 156 settimane senza guardare avanti).
