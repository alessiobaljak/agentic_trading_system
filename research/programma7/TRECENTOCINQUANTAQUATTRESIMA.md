# Prova 354 — la falsa rottura del minimo e del massimo di 20 giorni (idea 411)

## Fonte e perché
Linda Bradford Raschke e Laurence Connors, «Street Smarts: High Probability Short-Term Trading Strategies», 1995, figure «Turtle Soup» e «Turtle Soup Plus One»: quando il prezzo buca il minimo di 20 giorni e subito torna sopra, si compra; allo specchio sul massimo. Qui la regola è **adattata**: il ritorno si guarda sulla chiusura del giorno e si entra a mercato il giorno dopo (il libro entra con un ordine sul vecchio estremo).
Il meccanismo: gli ordini di stop si ammassano oltre gli estremi che tutti vedono e, quando scattano, spingono il prezzo in una scia (C. Osler, «Stop-loss orders and price cascades in currency markets», Federal Reserve Bank of New York, rapporto 150, 2002; rivista 2005, https://www.newyorkfed.org/research/staff_reports/sr150).
Chi paga: chi è stato buttato fuori dallo stop, e chi è entrato inseguendo la rottura ed è rimasto dentro. Nelle crypto la leva rende gli stop obbligati (liquidazioni). Lo studio è sulle valute e il libro su mercati vecchi: la prova serve a vedere se regge qui.
Video sullo stesso schema (solo per le regole, i guadagni dichiarati non contano): «Turtle Soup: The Failed-Breakout Reversal Pros Love», https://www.youtube.com/watch?v=gIjHzAcokvw (autore e data non letti); «Turtle Soup Masterclass: The Original Failed Breakout Trade, Rules and Limits», https://www.youtube.com/watch?v=w0uDOIAFsLE (autore e data non letti).

## Parenti (solo nomi) e domanda diversa
PU (prova 343), «Un ordine al fondo dello spillo del giorno prima» (idea 395), PD (prova 325), RE (prova 310). Quelle comprano mentre il prezzo tocca un livello o seguono la rottura; questa **aspetta che la rottura fallisca** (chiusura di nuovo dentro l'intervallo), entra a mercato il giorno dopo, con lo stop sull'estremo appena fatto, e ha anche il lato venduto.

## Dati e disponibilità
Solo `lettori.giornaliere()` (apertura, massimo, minimo, chiusura, volume, funding) e `funding()`; in casa. Il segnale del giorno d si conosce alle 00:00 di d+1.

## Universo
Come da metodo, punto 1, per un fatto del giorno: le 100 più scambiate con i 30 giorni fino a d−1. Il giorno d la moneta deve avere scambi e tutti i 20 giorni d−20…d−1.

## Segnale
* **Comprato**: sia m il minimo più basso dei giorni d−20…d−1, e l'ultimo giorno in cui è stato fatto non dopo d−4. Il giorno d: minimo < m e chiusura > m.
* **Venduto**: sia M il massimo più alto di d−20…d−1, fatto l'ultima volta non dopo d−4. Il giorno d: massimo > M e chiusura < M.
* Se nello stesso giorno valgono tutti e due, nessun ordine.

## Ordini: entrata, uscita, tipo di ordine, spese
* Entrata: a mercato all'apertura di d+1. Se l'apertura è già oltre lo stop (comprato: apertura ≤ minimo di d; venduto: apertura ≥ massimo di d) si salta e si conta.
* Stop: minimo di d (comprato), massimo di d (venduto), dalla candela d'entrata (metodo, punto 33).
* Uscita a tempo: all'apertura di d+6 (cinque giorni dopo l'entrata). Il libro parla di operazioni da poche ore a pochi giorni: cinque giorni, una settimana di borsa.
* Spese e funding come da metodo.

## Quote, posti, copertura
5% del conto per posizione, al massimo 20 posizioni, somma al massimo 100%. Più ordini che posti: prima il volume mediano più alto. Nessuna copertura. Prove a eventi, metodo punto 36.

## Versioni (al massimo tre, fisse; una è la principale)
* **A (principale)**: tutti e due i lati.
* **B**: solo comprato.
* **C**: solo venduto (il pezzo che guadagna quando il mercato scende).

## Casi contati (solo conteggi, 2021-2024)
Operazioni senza sovrapposizioni per moneta, prima del limite dei posti.

| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| lato comprato (B) | 603 | 700 | 604 | 641 |
| lato venduto (C) | 612 | 437 | 660 | 509 |

A è la somma dei due. I posti presi si contano nel calcolo.

## Esame
Come da metodo. Anni 2018-2020: senza (servono massimo e minimo).

## Controlli scritti prima (informano, non bloccano)
1. Ritardo di un giorno nell'entrata (metodo, punto 46 con una candela di un giorno; stop invariato).
2. Controllo a caso: 200 estrazioni, seme 354: stessi giorni, stesso numero di posizioni per lato, monete a caso dell'universo, stessa tenuta di 5 giorni e stop sull'estremo del giorno prima.
3. Senza i cinque giorni migliori; conto severo; risultato per lato.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, punto 12.

## Che cosa la farebbe fallire
Lo stop stretto colpito quasi sempre lo stesso giorno o il successivo; il guadagno lordo più piccolo delle spese su circa 1.200 operazioni l'anno; la rottura fallita che poi riparte nel verso della rottura.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
