# Prova 231: le vendite obbligate dei fondi a volatilità fissa, note due giorni prima
Scritta il 30 dicembre 2026 dallo scout, prima di ogni rendimento. Conto di partenza 10.000 $.

## Perché dovrebbe funzionare
Indici e fondi «a controllo del rischio» (polizze con rendimento legato a un indice, fondi a volatilità fissa) tengono in Borsa una quota = volatilità voluta diviso volatilità recente. Quando la
volatilità sale devono vendere, per regola e spesso con due giorni di ritardo: la vendita si conosce prima e arriva vicino alla chiusura. Chi paga: chi è obbligato a seguire la regola.
Fonti: S&P Dow Jones Indices, famiglia «S&P 500 Daily Risk Control» (quota = obiettivo / volatilità, ricalcolo ogni giorno) [il ritardo di due giorni e i due fattori 0,94 e 0,97 sono
**Probabili, non verificati**: il sito S&P risponde 403; sono comunque i parametri del nostro modello, fissati qui]; Harvey e altri, «The Impact of Volatility Targeting», 2018; NBER 33554
«The Unintended Consequences of Rebalancing» (flussi prevedibili di altri grandi fondi, parente per meccanismo).
Contro, scritto prima: dopo i salti di volatilità il mercato spesso rimbalza subito; lo SPY è molto liquido; la quantità di denaro che segue la regola non è nota.
Domanda diversa dalle parenti: azioni 60 (leva nostra secondo la volatilità), 68 e 145 (ultima mezz'ora nel verso del giorno), 146 (ribilanciamento pensioni). Qui si scambia **intorno alle vendite
già calcolabili di altri**.

## Dati
SPY giornaliero da Yahoo (`ricerca/dati/SPY.csv`, chiusura per la volatilità, rendimento totale per il conto), fino al 31/12/2024. Gratis, anche per il 2025-2026.

## Segnale (modello unico, nessun parametro da cercare)
s(t) = radice(252 × max(media pesata esponenziale dei quadrati dei rendimenti logaritmici con fattore 0,94; la stessa con 0,97)). w(t) = min(1,5; 0,10 / s(t)).
**Flusso eseguito alla chiusura del giorno d**: f(d) = w(d−2) − w(d−3). È noto alla chiusura di d−2.
«Vendita grande» nel giorno d: f(d) ≤ −0,05. «In arrivo» alla chiusura di t: f(t+1) o f(t+2) è una vendita grande (noti entrambi: usano rendimenti fino a t−1 e t).
Perché l'ordine sia possibile prima dell'asta di t, il segnale usa f(t+1) (noto dal giorno prima) e f(t+2) calcolato con il prezzo delle 15:45 di t; se le barre al minuto non bastano (prima del 2016
non servono), scriverlo in `AMBIGUITA.md`.
Conteggio, senza rendimenti (`conta.py`, 2016-2024): 96 giorni di vendita grande (fra 7 e 16 l'anno), 33 da 10 punti in su; nessun giorno di acquisto da 5 punti (si compra piano).

## Versioni (tre, tutte riportate; **fissata la A**)
Posizione decisa all'asta di chiusura di t e tenuta fino alla chiusura dopo.
* **A**: se c'è una vendita grande in arrivo: SPY 50%, resto in contanti. Altrimenti, se c'è stata una vendita grande in una delle ultime 5 chiusure (t compresa): SPY 150%. Altrimenti SPY 100%.
* **B** (solo difesa): 50% con vendita in arrivo, altrimenti 100%. Mai debito.
* **C** (solo chi compra dal venditore obbligato): 150% nelle 5 chiusure dopo l'ultima vendita grande se non ce n'è un'altra in arrivo, altrimenti 100%.

## Spese
Aste di chiusura: scarto 0, più 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; debito 6,75% l'anno su 360 giorni oltre il 100%; interessi sui contanti (`contanti=`).
Frazioni ammesse (solo lunghi). Controllo del margine al 30% di `stock/README.md`.

## Periodo
2016-2024 (l'EWMA parte dal 1993). Dal 2025 chiuso (`stock/VAULT.md`). Accanto, solo informazione, 1994-2015 (fuori da esame e criterio).

## Lettura (scritta prima; serve tutto, sulla versione A)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni, discesa più grande non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (sconto per le sole 3 versioni).
3. Segnale rimescolato: 100 giri spostando in tondo la serie f di uno scarto a caso di almeno 60 sedute. Il criterio 1 passa al massimo in 5 giri.
4. Esame intero con `prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=3`) e `ricerca/giudizio.py`: al massimo un anno 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Accanto, solo informazione: la stessa A comandata da «ieri lo SPY ha perso» con lo stesso numero di giorni accesi (serve a capire se il flusso aggiunge qualcosa al semplice calo).
**2025-2026** (una volta, dopo il PASS del revisore, stesso codice): la A rende più dello SPY con discesa non superiore.
**La farebbe fallire**: rimbalzo subito dopo il salto di volatilità mentre si sta al 50%; 150% nel mezzo di un crollo (marzo 2020) con discesa peggiore; guadagno uguale a quello del semplice calo.

## Si consegna
`AMBIGUITA.md`, `RISULTATI.md`, `varianti.csv`, serie giornaliere. Niente dati nuovi da scaricare.
