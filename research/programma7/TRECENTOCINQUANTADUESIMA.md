# Prova 352 — un ordine in attesa sul contratto a tre mesi, coperto sul perpetuo (idea 331)

Scritta da strategy-scout il 1° gennaio 2027, giro delle 20:20, prima di ogni calcolo di rendimento. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
Il contratto a tre mesi ha un libro più sottile del perpetuo: chi deve uscire in fretta (chiusura forzata, ordine grosso) lo vende sotto il suo valore. Chi aspetta con un ordine fermo compra a sconto, si copre vendendo il perpetuo e incassa lo sconto alla scadenza, quando i due prezzi devono tornare uguali. Paga chi ha fretta. Idea nostra; il limite all'arbitraggio è quello di Shleifer e Vishny, «The limits of arbitrage», Journal of Finance 52, 1997.

## Parenti (solo nomi) e domanda diversa
Prova 159 (differenza incassata come rendimento fisso, entrata a calendario), prove 311, 341, 342 (ordini lontani coperti su altri strumenti). Qui lo strumento è il contratto a tre mesi e l'uscita è la scadenza.

## Dati e disponibilità
`lettori.contratti_trimestrali("um")` solo `BTCUSDT_…` ed `ETHUSDT_…` (da febbraio 2021), `lettori.trimestrali(nome, "1m")`; `lettori.minuti("BTCUSDT"/"ETHUSDT", mese)` (tutti i mesi 2021-2024 ci sono); `lettori.funding`. Niente da scaricare.

## Universo
Per ogni moneta, solo il contratto a scadenza più vicina con più di 24 ore mancanti e quotato da almeno 24 ore.

## Segnale
A ogni minuto t: differenza oraria = ultima chiusura dell'ora del contratto / chiusura dello stesso minuto del perpetuo − 1; M = mediana delle 24 ore piene precedenti (almeno 20). Riferimento R = chiusura del perpetuo al minuto t−1 × (1 + min(0, M)). Livello dell'ordine L = R × (1 − k). Tutto noto prima del minuto t.

## Ordini: entrata, uscita, tipo di ordine, spese
* Acquisto con ordine limite a L, rinnovato ogni minuto: riempito solo se il minimo del minuto passa sotto L e il volume è sopra zero (se il minuto apre già sotto L: eseguito a L con le spese a mercato). Commissione 0,02%.
* Copertura: perpetuo venduto a mercato all'apertura del minuto t+1, stessa quantità in monete.
* Uscita alla scadenza (A e B): alle 08:00 il contratto alla chiusura del minuto 07:59 e il perpetuo alla chiusura dello stesso minuto; spese a mercato su tutti e due.
* Uscita anticipata (C): al primo minuto chiuso in cui (contratto / perpetuo − 1) è tornata almeno al valore M usato all'entrata, tutti e due a mercato al minuto dopo; altrimenti alla scadenza.
* Funding vero sul perpetuo. Controllo del filtro di prezzo (metodo, parte 5, punto 6): si contano i livelli fuori.

## Quote, posti, copertura
Una posizione al massimo per moneta. Ogni gamba vale il 25% del conto all'entrata (lordo massimo 100% con le due monete). Minimi e passi del metodo. Liquidazione non simulata: si dichiara e si riporta la discesa peggiore delle due gambe insieme.

## Versioni
* **A (principale)**: k = 1%, fino alla scadenza.
* **B**: k = 2%, fino alla scadenza.
* **C**: k = 1%, uscita anticipata, con rientro permesso.
Le spese di un giro sono circa 0,20% per gamba: sotto k = 0,5% non resta niente.

## Casi contati (solo conteggi, 2021-2024)
| entrate | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A: Bitcoin / Ether | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |
| B: Bitcoin / Ether | 4 / 3 | 4 / 3 | 2 / 4 | 3 / 4 |
| C: Bitcoin / Ether | 40 / 18 | 66 / 222 | 16 / 24 | 9 / 11 |

A e B: **pochi casi** in tutti gli anni. C nel 2024: pochi casi.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Riempimento solo se il prezzo passa il livello di almeno 0,10%; copertura un minuto e un'ora più tardi; netto senza funding; netto senza le cinque operazioni migliori; Bitcoin ed Ether da soli; guadagno annuo sul conto senza leva, da confrontare con il tempo in cui il capitale è fermo.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, parte 1, punto 12.

## Che cosa la farebbe fallire
Il contratto scende insieme al perpetuo e non da solo; il tocco in un minuto non è riempibile; il funding negativo pagato dalla copertura mangia lo sconto; un anno senza sconti; rende troppo poco per il capitale impegnato.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio. 
## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
