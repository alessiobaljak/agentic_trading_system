# Prova 005 (forex): i giorni di movimento anomalo si seguono fino a sera, con ordini a stop in attesa

Scritta il 1° gennaio 2027 (strategy-scout-forex, giro delle 10:55 UTC), prima di ogni calcolo. Nessun prezzo è stato guardato.

## La domanda
Quando una valuta, durante la giornata, supera un movimento raro rispetto alle sue settimane recenti, continua nello stesso verso fino a sera, abbastanza da pagare le spese?

## Perché e fonte
* Caporale e Plastun, «Daily abnormal price changes and trading strategies in the FOREX market», Journal of Economic Studies 48 n. 1, doi 10.1108/JES-11-2019-0503
  (https://pdfs.semanticscholar.org/273d/0632b6b127b03411b4d60cc4b68dfb63e4f2.pdf). Cinque cambi, 2008-2018: nei giorni anomali il prezzo continua fino a sera; circa 60-80 operazioni
  per cambio e per verso in undici anni, con 2,7-4,3% di guadagno l'anno per cambio e per verso, **senza spese**.
* Chi paga: chi ha ordini di protezione oltre la zona normale (scattano e spingono), chi deve coprirsi e aveva rimandato, chi scommette sul ritorno e deve uscire.
* **Difetto dello studio, detto prima**: il numero di operazioni e le percentuali di successo (fino al 93%) fanno pensare che abbia scelto i giorni risultati anomali **a fine giornata**.
  Qui si entra quando la soglia viene toccata, compresi i giorni che poi tornano indietro. Il risultato vero può essere molto più piccolo o nullo.
* Lo studio si sovrappone al 2016-2018 dello sviluppo.
* Parente: prova 295 delle crypto (stessi autori, comprare nella giornata di forte rialzo). Domanda diversa: valute, due versi, orari delle piazze, studio fatto sui cambi.

## Dati
Prezzi a un minuto 2016-2024 (`ricerca/dati.py`), differenze e scarto (`ricerca/spese.py`). Niente di nuovo da scaricare. Prima del 2016 non servono: i primi 50 giorni del 2016 fanno solo da riscaldamento.

## Universo (deciso prima)
Le 28 coppie fra le otto valute principali (dollaro americano, euro, yen, sterlina, franco, dollaro australiano, neozelandese, canadese): le 7 principali e i 21 incroci di `ricerca/coppie.py`.
Si giudica tutto il gruppo insieme.

## Segnale e ora
* Giorno: dalle 17:00 alle 17:00 di New York (con la sua ora legale).
* `P` = ultimo prezzo prima delle 17:00 del giorno di scambio precedente.
* Rendimenti giornalieri: chiusura su chiusura (17:00), gli ultimi **50** giorni finiti prima di oggi. `soglia = media + k × deviazione standard` per il rialzo, `media − k × deviazione standard` per il ribasso.
* Tutto è noto alle 17:00 del giorno prima.

## Entrata, uscita, quote
* Dalle **19:00** di New York (si salta l'ora in cui le differenze si allargano) alle **15:00**: un ordine a stop di acquisto a `P × (1 + soglia alta)` e uno a stop di vendita a `P × (1 + soglia bassa)`.
* Se alle 19:00 il prezzo è già oltre un livello, quel lato non si mette.
* Riempimento: al livello più lo scarto, o all'apertura del minuto se il prezzo ha saltato. Massimo un'operazione per coppia e per giorno (il primo livello toccato annulla l'altro).
* Protezione: stop a `P` (il movimento si è annullato). Uscita di tutto il resto alle **16:00** di New York, a mercato, con lo scarto. Nessuna notte, quindi nessun interesse.
* Nello stesso minuto di entrata, se si tocca anche lo stop, vale lo stop.
* Quota: ogni posizione vale **0,5 volte il conto**. Massimo **10 posizioni aperte** (5 volte) e massimo **4 sulla stessa valuta nello stesso verso** (2 volte il conto per valuta). Gli ordini in più si rifiutano nell'ordine
  di riempimento; a parità di minuto, ordine alfabetico della coppia.

## Versioni (solo queste; la fissata è la A)
* **A (fissata)**: k = 2, con lo stop a `P`.
* B: k = 1,5, con lo stop a `P`.
* C: k = 2, senza stop, uscita solo alle 16:00.

## Spese
Differenza fra acquisto e vendita intera per ogni andata e ritorno, metà all'ora di entrata e metà all'ora di uscita (`spese.differenza`), scarto su ogni ordine a stop o a mercato (`spese.scarto`).
Per prudenza, senza un calendario dei dati: ogni esecuzione fra 8:30 e 8:35 e fra 14:00 e 14:05 di New York paga differenza e scarto **per 3**.

## Prezzo mancante
Se mancano `P` o più di 10 dei 50 rendimenti, la coppia non opera quel giorno. Un'ora mancante non si riempie: gli ordini valgono sui minuti che ci sono (un salto si riempie all'apertura del minuto).
Se manca il prezzo delle 16:00 si esce al primo dopo. Si contano i giorni saltati.

## Il conto a mente (stime mie, non lette dai dati)
* Operazioni: soglia toccata circa nell'8% dei giorni per coppia; 28 × 260 × 0,08 = circa 580, dopo i tetti forse 450 l'anno, ma raggruppate (circa 150 giorni davvero diversi).
* Guadagno medio per operazione: lo studio dice circa 0,5% senza spese; tolto il difetto sopra, si ipotizza **0,08%**.
* Spese stimate: 0,02% a giro (differenza con ricarico più scarto). **Il calcolatore la controlla con `spese.differenza` e scrive il numero medio.**
* Conto: 450 × (0,08% − 0,02%) × 0,5 = circa **13% l'anno**, se lo studio ha ragione almeno per un sesto.
* Come può chiudere ogni anno in guadagno: molti giorni anomali sparsi in 28 coppie ogni anno; con quel margine medio un anno in perdita è raro (circa 1 su 20), nove anni tutti positivi circa 2 volte su 3.
* Probabilità che passi l'esame: **circa 6%**.

## Esame (2016-2024)
Guadagno netto del conto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, sulla sola serie della versione A, contando le 3 versioni
(`ricerca/esame.py`). Serie: un numero per ogni giorno di `calendario()`, 0 nei giorni senza operazioni.
Accanto, senza decidere: 15 gennaio 2015 (fuori dai dati: si dice), 7 ottobre 2016 (il salto della sterlina è fra le 19:00 e le 20:00 di New York del 6: gli ordini sono attivi), 3 gennaio 2019, 5 agosto 2024;
quota del guadagno per valuta; differenza doppia; quante operazioni finiscono allo stop.

## 2025-2026 (solo dopo «esame intero: passa» e PASS del revisore)
Passa se la versione A, con lo stesso codice, ha guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024 e discesa massima non oltre 1,5 volte.

## Cosa la fa fallire
Guadagno medio per operazione prima delle spese non distinguibile da zero (il difetto dello studio era tutto); un anno in perdita; il guadagno che viene solo dai pochi giorni dei salti grandi
(7 ottobre 2016, marzo 2020) o solo da una valuta.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* I prezzi sono di vendita. Lettura prudente: l'ordine scatta quando il prezzo di vendita tocca il livello; chi compra paga `livello × (1 + differenza) × (1 + scarto)`, chi vende riceve `livello × (1 − scarto)`; chi chiude un venduto ricompra a `prezzo × (1 + differenza)`. Così la differenza intera si paga una volta per giro: non si aggiunge di nuovo.
* Dati fuori dalle 8:30 e dalle 14:00 (10:00 di New York, 7:00 di Londra, decisioni europee): nessun calendario; accanto si riporta il conto con differenza e scarto per 3 su **tutte** le entrate.
