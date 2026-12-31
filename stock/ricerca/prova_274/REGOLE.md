# Prova 274: comprare chi aumenta molto la spesa di ricerca

Regole scritte dallo scout il 31 dicembre 2026, prima di ogni calcolo. Visti solo conteggi di società (`../prova_273/conta_casi.py`), nessun prezzo e nessun rendimento.

## Perché dovrebbe funzionare
La spesa di ricerca si conta subito come costo, anche se rende fra anni: l'utile di oggi scende e il mercato ci mette tempo a riconoscere il valore. Paga chi giudica dall'utile dell'anno.

Fonte: Eberhart, Maxwell e Siddique, «An Examination of Long-Term Abnormal Stock Returns and Operating Performance Following R&D Increases», Journal of Finance 59(2), 2004, pagine 623-650
(8.313 aumenti fra il 1951 e il 2001, rendimenti anomali positivi nei cinque anni dopo). Cautele: effetto mensile piccolo, campione vecchio, qui le società scelte sono spesso tecnologiche e
farmaceutiche, quindi la discesa può essere peggiore di quella dello SPY.

Parenti nel registro: nessuna trovata (cercati ricerca, sviluppo, spese di ricerca, laboratorio, autori).

## Dati
Come la prova 273 (bilanci SEC al valore depositato la prima volta, dal giorno `filed`; prezzi di Alpaca con gli strumenti comuni; SPY da `ricerca/dati/SPY.csv`).
Voci annuali: `ResearchAndDevelopmentExpense` (in mancanza `ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost`), ricavi (`Revenues`, in mancanza
`RevenueFromContractWithCustomerExcludingAssessedTax`, poi `SalesRevenueNet`), `Assets`. Casi: spesa di ricerca dichiarata da 2.427 società nel 2015, 2.406 nel 2018, 2.675 nel 2023.

## Universo
Azioni comuni fra le 2.500 più scambiate (63 sedute), prezzo almeno 5 $, niente fondi quotati. Ricavi dell'anno almeno 25 milioni di dollari (senza, il rapporto spesa su ricavi non dice nulla).

## Segnale
Al deposito del bilancio annuale, la società è «in aumento» se valgono tutte e quattro (le soglie dello studio):
spesa di ricerca su attivo almeno 5%; spesa su ricavi almeno 5%; spesa in dollari cresciuta almeno del 5% sull'anno prima; spesa su attivo cresciuta almeno del 5% (in proporzione).
Il segnale è noto il giorno `filed`.

## Esecuzione
Ultima seduta di ogni mese: entrano le società con un segnale depositato **prima** di quel giorno e ancora dentro la tenuta. Acquisto e ribilancio all'asta d'apertura della seduta dopo,
pesi uguali, frazioni ammesse, conto da 10.000 $. Chi smette di scambiare esce all'ultimo prezzo vero. Dividendi incassati, contanti all'interesse dei buoni del Tesoro, resto in SPY se le
società sono meno di 30. Spese come nella prova 273.

## Versioni (due, fissate prima)
* **V1, quella che conta**: tenuta 12 mesi dal primo acquisto.
* **V2**: tenuta 36 mesi (i segnali partono dai bilanci depositati dal 2013).

## Periodo
Da circa aprile 2016 al 31 dicembre 2024.

## Lettura, scritta prima (V1)
Le stesse quattro condizioni della prova 273, scritte per esteso: più rendimento dello SPY degli stessi giorni con discesa peggiore non superiore; le due probabilità di battere lo SPY almeno
0,80 (`stock/README.md`; sconto per le 2 versioni di questa prova); segnale rimescolato (100 giri: ogni mese si prende lo stesso numero di società a caso fra quelle dell'universo che
dichiarano spesa di ricerca; il criterio passa al massimo 5 volte); esame intero con `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=2`) e `ricerca/giudizio.py`:
al massimo un anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.

**2025-2026** (solo se passa e dopo il PASS del revisore, stesso codice): più dello SPY con discesa non superiore, netto positivo, Sharpe almeno metà dello sviluppo, discesa non oltre 1,5 volte.

**La fa fallire**: una sola condizione mancata, o meno di 30 società in più di un mese su quattro.

## Cosa si consegna
`RISULTATI.md`, `varianti.csv`; numero di società per anno e per settore, quante senza prezzi o uscite dalla borsa, confronto con QQQ solo come informazione.

## Guadagno atteso (stima dello scout, non un dato)
Se vera: 2-4 punti l'anno sopra lo SPY. Probabilità che passi tutta la lettura: circa 1 su 15.
