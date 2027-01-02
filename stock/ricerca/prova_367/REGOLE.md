# Prova 367 — lo schema «Oops» di Larry Williams sulle azioni (regole scritte il 2 gennaio 2027, prima di ogni calcolo)

**In fondo alla fila**: le occasioni bastano, ma nessuna fonte dice quanto rende sulle azioni.

## Perché dovrebbe funzionare, e la fonte
* Un titolo apre sotto il minimo di ieri: all'apertura vendono tutti insieme chi si è spaventato nella notte e chi ha gli ordini di protezione. Se poi il prezzo risale fino al minimo di ieri, quella vendita è finita e
  chi ha venduto in apertura deve ricomprare o resta fuori. Si compra lì, con un ordine a scatto. Paga chi ha venduto a mercato in apertura.
* Fonte: Larry Williams, «Long-Term Secrets to Short-Term Trading» (1999), schema «Oops»; versioni scritte: https://oxfordstrat.com/trading-strategies/bull-oops-pattern/ (contratti a termine 1980-2011),
  https://www.tradingview.com/script/7Gqs0Sqn-Larry-Williams-Oops-Strategy, video in `FONTI.md` righe 8-9.
* Parenti (solo nomi; domanda diversa): 19 (fabbrica in giornata su SPY, QQQ, IWM e le 30 azioni più scambiate: per questo **le prime 30 sono escluse qui**), 151 (comprare all'apertura i crolli senza notizia),
  310 (rottura dell'escursione di ieri, crypto), 354 (falsa rottura del minimo di 20 giorni, crypto). Qui: si compra solo dopo che il prezzo è tornato al minimo di ieri, su 1.000 azioni, dentro il giorno.

## Dati e disponibilità
* Universo: `stock/ricerca/dati/barre_tutte.parquet`. Giornaliere con massimo e minimo: Alpaca (`feed=sip`, `adjustment=split`), provate oggi (un anno = circa 40 richieste). Barre da 1 minuto dei soli 20 titoli
  scelti di ogni giorno: una richiesta al giorno, circa 2.300 in tutto.
* Barre a volume zero buttate; fondi tolti col nome; titoli di prova CBX, IGZ, ZBZX, IBO fino al 2018 tolti.

## Universo e segnale (noto alle 9:31 di T)
* Alla chiusura di T-1: posto dal 31° al 1.030° per scambi medi delle ultime 20 sedute; prezzo grezzo almeno 5 $.
* Alle 9:31 di T: apertura sotto il minimo di T-1 e sopra il 60% della chiusura di T-1; fuori chi stacca un dividendo o un frazionamento quel giorno.
* Fra questi, i **20 con il vuoto più grande**: (minimo di T-1 − apertura) diviso chiusura di T-1. Se sono meno di 20, quelli che ci sono.

## Entrata, uscita, quote, spese
* **Entrata**: dalle 9:31, ordine d'acquisto a scatto (stop a mercato, valido il giorno) al minimo di T-1. Se alle 9:31 il prezzo è già sopra, il titolo si salta. Nel calcolo: prima barra da 1 minuto dalle 9:31 con
  massimo a quel prezzo o sopra; prezzo: il più alto fra il livello e l'apertura della barra.
* **Quote**: 10% del conto per titolo, quote intere; al massimo 20 titoli = 200% in giornata, mai di notte, nessun interesse a debito. Con 10.000 $ non si aprono i titoli sopra 1.000 $ a quota (si contano).
* **Uscita**: all'asta di chiusura di T.
* **Spese**: commissioni 0; scarto e slittamento in entrata 0,02% per i posti 31-100, 0,05% gli altri; in uscita in asta 0 di scarto più 0,0043 $ per azione; tasse SEC e FINRA di `stock/README.md`. Accanto, solo
  come informazione: scarto doppio.

## Le versioni (due; **A è la fissata**)
* **A**: come sopra, nessuno stop (è il modo scritto nelle versioni pubblicate con uscita in giornata).
* **B**: come A con lo stop a scatto al minimo fatto da T prima dell'acquisto (la protezione di Williams).

## Casi contati (2 gennaio 2027; solo apertura, minimo, massimo; nessun rendimento) — `dati/p366/tmp/conta.py`
* 2019: 249.451 titoli-giorno nell'universo; 27.736 aperture sotto il minimo di ieri; 4.729 scelte (i 20 vuoti più grandi); **2.326 tornate al minimo di ieri** in 252 giorni; mediana 9 esecuzioni al giorno; vuoto
  mediano dei scelti 1,4%. Conteggio sulle barre giornaliere: la regola sui minuti ne toglie alcune (quelle tornate su entro le 9:31); è un tetto.
* **Dieci casi letti a mano** (2019): YUMC 13/3 (minimo ieri 41,00, apre 40,59, massimo 41,28), AVY 18/4, F 23/4, TJX 6/6, ATUS 26/7, PNW 8/8, WPX 24/9, WELL 12/11, PAAS 25/11, NBIX 13/12 (113,43 → apre 109,00).
  Tutti titoli molto scambiati, con vuoti fra lo 0,2% e il 2%, senza prezzi strani.
* **Minimo di casi**: 10.000 esecuzioni della versione A nel 2016-2024 (attese circa 20.000).

## Il conto a mente
Circa 2.300 operazioni l'anno × 10% del conto = 230 volte il conto. Per fare il 14% l'anno dello SPY servono 0,06% netto a operazione, cioè circa 0,16% lordo. Ci arriva se il rientro continua fino a sera; Williams
non dà numeri sulle azioni, quindi è da vedere.

## Coerenza con l'esame
Nessuna posizione di notte: in un anno in cui la borsa scende (molto calo avviene di notte, con aperture sotto il minimo) può chiudere in guadagno se, dopo il ritorno al minimo di ieri, la seduta continua a salire.
Nei giorni di crollo generale gli ordini non scattano oppure scattano e il titolo ricade: è il rischio.

## La lettura, scritta prima
1. **Criterio del proprietario** sulla versione A, 2016-2024: più dello SPY degli stessi giorni (rendimento totale) con una discesa peggiore non superiore.
2. **Le due probabilità di battere lo SPY, tutte e due almeno 0,80** (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=2`).
3. **Segnale rimescolato** (200 giri): ogni giorno lo stesso numero di acquisti, agli stessi minuti, su titoli a caso dell'universo che quel giorno non hanno aperto sotto il minimo di ieri, uscita uguale: il criterio 1
   passa al massimo 5 volte su 100.
4. **Esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (guadagno contato oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

## Per passare il 2025-2026 (una volta sola, stesso codice)
Più dello SPY degli stessi giorni con discesa non peggiore; nessun anno in perdita oltre gli interessi; Sharpe almeno la metà di quello del 2016-2024; almeno 2.000 esecuzioni.

## Cosa la fa fallire
Un anno in perdita; un guadagno medio più piccolo delle spese; il risultato che sparisce con lo scarto doppio; giorni di crollo generale che fanno la discesa peggiore di quella dello SPY.
