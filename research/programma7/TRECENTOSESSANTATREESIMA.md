# Prova 363 — l'ordine d'acquisto sotto il numero tondo, dove si ammassano gli stop (idea 399)

Scritta il 1° gennaio 2027 (strategy-scout), prima di ogni calcolo. Si scrive solo quello che cambia rispetto a `METODO_PROVE.md`.

## Fonte e perché
C. Osler, «Currency Orders and Exchange Rate Dynamics: An Explanation for the Predictive Success of Technical Analysis», Journal of Finance 58(5), 2003, e «Stop-Loss Orders and Price Cascades in Currency Markets», 2003 (https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf): sui cambi gli ordini di presa di guadagno stanno sui numeri tondi e gli stop subito oltre; superato il numero tondo, gli stop si eseguono in fila. Chi paga: chi ha lo stop lì sotto e vende a mercato a qualunque prezzo. Noi mettiamo l'ordine d'acquisto in attesa dove quella vendita arriva. Sulle crypto il fatto non è dimostrato: lo studio è sui cambi, su dati vecchi.

## Parenti (solo nomi) e domanda diversa
Idea 112 e prova 136 (il Bitcoin che passa un numero tondo, si segue il verso); prova 343 (ordine sotto il minimo di 20 giorni); prova 354 (falsa rottura). Qui il livello è il numero tondo, su tutte le monete, e si compra contro la spinta.

## Dati e disponibilità
In casa: `lettori.giornaliere()` e le candele a 1 ora (`lettori.ore`). Il livello del giorno d è noto alle 00:00 di d (usa la chiusura di d−1).

## Universo
Le 100 più scambiate calcolate con i giorni fino a d−1.

## Segnale
* Numeri tondi: i prezzi con una sola cifra diversa da zero (…0,8, 0,9, 1, 2, 3, …, 10, 20, …), nella scala del contratto.
* Alle 00:00 del giorno d: L = il numero tondo più alto che sia al massimo chiusura(d−1) / 1,01.
* Si mette l'ordine solo se chiusura(d−1) / L − 1 sta fra 1% e 8%: il livello si può raggiungere in un giorno.

## Ordini: entrata, uscita, tipo di ordine, spese
* Entrata: limite d'acquisto a L × (1 − x), valido 24 ore; commissione 0,02% senza scarto; riempito come al punto 32 del metodo, guardando le candele a 1 ora.
* Stop: 10% sotto il prezzo d'entrata, a mercato (punto 33).
* Uscita a tempo: 24 ore dopo la candela d'entrata, a mercato. Nessun obiettivo.
* Funding vero.

## Quote, posti, copertura
Al massimo 10 posizioni, ognuna il 10% del conto. Più ordini che posti: punto 52 del metodo. Moneta già in posizione: nessun ordine nuovo. Nessuna copertura.

## Versioni (fisse)
* **A (principale)**: x = 2%.
* **B**: x = 1%.
* **C**: x = 4%.
Perché: gli stop stanno «appena sotto»; la cascata scende di qualche punto oltre.

## Casi contati (solo conteggi, 2021-2024; riempimenti contati con il minimo del giorno, prima del limite dei 10 posti)
* A: 3.523, 2.658, 2.078, 2.847.
* B: 4.193, 3.407, 2.765, 3.581.
* C: 2.485, 1.674, 1.124, 1.718.
Ordini al giorno, mediana 27. In A 411 giorni hanno più di 10 riempimenti: il limite dei posti conta.

## Esame
Come da metodo. 2018-2020: non si fanno (ordini limite).

## Controlli scritti prima (informano, non bloccano)
* **Il numero tondo conta?** 200 estrazioni, seme 363: in ogni giorno le distanze (chiusura(d−1) / L − 1) si rimescolano fra le monete che hanno un ordine, così il livello non è più tondo e la distanza dell'ordine resta la stessa; stesse uscite e stesse spese. Si riporta dove cade il vero fra i finti.
* Conto severo (punto 60); senza i cinque giorni migliori; i dieci giorni peggiori al minuto.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (punto 12).

## Che cosa la farebbe fallire
I crolli di tutto il mercato, quando si riempiono dieci ordini insieme e la discesa continua; il numero tondo che non fa meglio dei livelli finti; guadagno che sparisce con il conto severo.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Ordine che torna quando si libera un posto**: solo se l'apertura di quella candela è sopra il limite; altrimenti è perso per quel giorno e si conta.
2. **Moneta in posizione alle 00:00**: nessun ordine per tutto il giorno; chi esce alle 00:00 conta come occupata. Al massimo un riempimento al giorno per moneta.
3. **Più riempimenti che posti nella stessa ora**: il minuto non si legge; entra prima chi ha il rapporto più basso fra chiusura dell'ora e prezzo limite, poi il nome.
4. **Posto che si riusa**: l'uscita a tempo, all'apertura, lo libera nella stessa candela; lo stop dalla candela dopo.
5. **Prezzo già sotto il limite alle 00:00**: eseguito al limite con le spese a mercato.
6. **Controllo del numero tondo**: le distanze si rimescolano fra tutte le monete del giorno con distanza fra 1% e 8%, prima del filtro sulle posizioni; poi ogni estrazione applica posizioni e 10 posti come il vero. Livello finto = chiusura(d−1) / (1 + distanza), ordine a quel livello × (1 − x).
7. Tutte e tre le versioni, con le stesse 200 estrazioni (seme 363): dove cade il vero per conto composto, Sharpe settimanale e netto medio per operazione.
8. **Quota**: 10% del conto delle 00:00, senza tagli se il conto scende in giornata; si riporta l'esposizione massima.
9. Dieci giorni peggiori al minuto: solo per le versioni che passano; si possono scaricare i minuti che mancano.
10. **Bordi**: 1% e 8% compresi, tolleranza di un miliardesimo; riempito solo se il minimo è strettamente sotto; il prezzo limite non si arrotonda al passo di prezzo.
