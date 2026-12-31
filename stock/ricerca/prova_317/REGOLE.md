# Prova 317 (azioni): vendere lo SPY solo nei giorni in cui il Tesoro incassa molto contante dal mercato

Regole scritte il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato (solo il conteggio dei giorni). Nessun risultato di altre prove letto.

## Perché dovrebbe funzionare
* Nel giorno di regolamento i compratori dei titoli di Stato devono pagare in contanti: il netto fra titoli nuovi e titoli in scadenza esce da banche, fondi monetari e operatori, che finanziano meno le posizioni in azioni e ne vendono.
  Il calendario è pubblico giorni prima, ma il pagamento è obbligato in quella data.
* Fonte: discussione fra operatori, non uno studio con revisione. Michael Kramer (Mott Capital Management), «Treasury settlement days: the liquidity asymmetry» (mottcapitalmanagement.com/treasury-settlement-days-liquidity-asymmetry/) e altri articoli simili: campioni corti, senza prove statistiche.
  Perché debole, detto prima: i numeri di quelle discussioni non valgono come prova.
* Parenti nella ricerca, solo per nome: la 53 (liquidità della Fed, a settimane) e la 115 (aste del Tesoro, sui fondi di obbligazioni). La domanda qui è diversa: il giorno esatto del pagamento e l'effetto sulle azioni.

## Dati e disponibilità (controllati il 31 dicembre 2026)
* `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query` (gratis, senza chiave): `issue_date`, `maturity_date`, `total_accepted`, `announcemt_date`, `security_type`.
  Una prima copia (emissioni 2014-2024) è in `stock/ricerca/dati/p317/aste.json`. **Il ricercatore scarica tutte le emissioni dall'inizio dell'archivio**, altrimenti le scadenze di titoli lunghi emessi prima del 2014 mancano.
* SPY: prezzi giornalieri di Alpaca (aste di chiusura) e dividendi da `dati/SPY.csv`.
* Casi contati sulla prima copia (indicativi, con le scadenze incomplete): giorni con incasso netto di almeno 20 miliardi, 421 nel 2016-2024, fra 33 e 72 l'anno; di almeno 60 miliardi, 180.

## Segnale
* Incasso netto del giorno D = somma accettata dei titoli emessi in D meno somma dei titoli in scadenza in D (per scadenza si usa la somma accettata alle loro aste; le quote della Fed non si distinguono: si scrive come limite).
* Noto prima: l'emissione è annunciata in `announcemt_date`, con `offering_amt`; il segnale usa l'importo **offerto** se il risultato dell'asta non è ancora pubblico alla chiusura della seduta prima di D, altrimenti quello accettato. Un'emissione annunciata dopo quella chiusura non conta.
* Soglia in grande: netto maggiore del 75° percentile dei netti positivi dei 252 giorni di calendario di borsa precedenti (solo passato).

## Entrata, uscita, quote
* Vendita allo scoperto di SPY nell'asta di chiusura della seduta prima di D, ricomprato nell'asta di chiusura di D. Giorni di seguito si tengono senza rientrare.
* Gli altri giorni: contanti. Conto di partenza 10.000 $; quote intere di SPY (poche centinaia di dollari l'una: si riporta quanto è venduta davvero la posizione).

## Versioni (tre, registrate in `varianti.csv`)
* **A (fissata)**: nei giorni del segnale venduto SPY per il 100% del conto; altrimenti contanti.
* B: come A, ma venduto QQQ.
* C: SPY comprato per il 100% tutti i giorni tranne quelli del segnale, in contanti in quei giorni.

## Come chiude in guadagno un anno in cui la borsa scende forte
La versione A non tiene la borsa: guadagna se i giorni di pagamento sono giorni di calo, qualunque sia l'anno.

## Spese
`stock/README.md`: commissione zero; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione venduta; 0,0043 $ per azione per lato nelle aste, senza scarto; prestito sul venduto 3% l'anno per i giorni tenuti; dividendi pagati sul venduto; interessi sui contanti come nell'esame.

## La lettura, scritta prima (versione A)
1. **Criterio del proprietario**: più dello SPY degli stessi giorni (tutto il periodo) con una discesa non peggiore.
2. **Due probabilità di battere lo SPY almeno 0,80**, `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. **Segnale rimescolato**: 1.000 giri con lo stesso numero di giorni per anno e per giorno della settimana, presi a caso; il criterio al punto 1 passa al massimo in 5 giri su 100. Accanto, solo informazione: in quanti giri il guadagno di A è superato.
4. **Esame intero** (`giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80. Accanto: t e probabilità con giorni efficaci mai sopra i veri, anni in perdita col guadagno composto.
Nessun modello stimato.

## Periodo chiuso (solo se tutto sopra passa e il revisore dà PASS)
Stesso codice, dal 1° gennaio 2025: la versione A rende più dello SPY degli stessi giorni con una discesa non peggiore.

## Cosa la farebbe fallire
I pagamenti cadono in giorni fissi (metà e fine mese, martedì e giovedì) e l'effetto è solo calendario; con molto contante nel sistema (2020-2022) non succede niente; il calo, se c'è, è più piccolo delle spese e del rialzo medio della borsa.

## Attesa, detta prima
Se riesce, qualche punto l'anno. Probabilità di passare tutto: molto bassa (a giudizio, circa 2 su 100). Costa poco: un solo dato piccolo e un fondo.
