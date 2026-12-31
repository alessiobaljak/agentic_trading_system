# Prova 344 — il valore «di prospettiva»: vendere le monete che a guardarle sembrano le più invitanti, comprare le meno invitanti (idea 398)

Regole scritte da strategy-scout il 31 dicembre 2026 (giro delle 20:17), **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo
dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre prove.

## Fonte e perché
* Barberis, Mukherjee e Wang, «Prospect theory and stock returns: an empirical test», Review of Financial Studies, 2016: chi sceglie guarda la storia recente dei rendimenti come
  una scommessa e la pesa come descrive Kahneman e Tversky (teme le perdite, sopravvaluta i casi rari); compra troppo ciò che così appare bello, che poi rende meno.
* Chen, Lepori, Tai e Sung, «Explaining cryptocurrency returns: a prospect theory perspective», Journal of International Financial Markets, Institutions and Money 79, 2022
  (https://eprints.soton.ac.uk/458065/): 1.573 monete 2014-2020, chi ha il valore più alto rende meno la settimana dopo; effetto più forte dove è difficile vendere allo scoperto
  e non solo sulle minuscole. Ho letto solo il riassunto: **finestra, universo e quote qui sotto sono mie**.
* Chi paga: il piccolo compratore che sceglie le monete guardando il grafico.
* Riserva: studio su dati vecchi, con molte monete piccole non scambiabili sui perpetui; l'effetto qui sarà probabilmente più debole.

## Parenti (solo nomi) e domanda diversa
Prova 317 (salienza fra le monete), idea 26 (massimo giornaliero del mese), prova 150 (asimmetria dei minuti), prova 189 (rischio al ribasso), prova 192 (inversione di una
settimana col volume). Qui il punteggio è la formula intera della teoria del prospetto sulla **distribuzione di un anno di settimane**, con i suoi parametri pubblicati.

## Dati e universo
`research/src/vault.py`, `pannello_sviluppo()`. Ogni lunedì t: le 100 monete con il volume medio in USDT più alto nei 30 giorni fino a t−1 (servono tutti i 30), tolte
`non_monete`, le stablecoin (`trentesima.STABILI`), `USTUSDT`, `BTCDOMUSDT`, `DEFIUSDT`; fra queste contano solo quelle con almeno 26 rendimenti settimanali.

## Segnale (noto alle 00:00 UTC di lunedì t)
1. Rendimenti settimanali semplici da chiusura di domenica a chiusura di domenica, le ultime 52 settimane che finiscono a t−1 (quelle che ci sono, almeno 26).
2. A ogni rendimento si toglie la media a pesi uguali, nella stessa settimana, di tutte le monete ammesse quel lunedì t che hanno il dato.
3. Gli n valori x si mettono in ordine. Valore di x: `x^0,88` se x ≥ 0, `−2,25 × (−x)^0,88` se x < 0.
4. Pesi: con `w(p; g) = p^g / (p^g + (1−p)^g)^(1/g)`, g = 0,61 per i guadagni e 0,69 per le perdite. Guadagni: peso del valore = `w(k/n) − w((k−1)/n)` dove k è il suo posto
   contando dal più grande. Perdite: lo stesso con k contato dal più negativo.
5. TK = somma di valore × peso.

## Varianti (tre, fisse, tutte riportate)
* **A** (principale, neutra): comprato il quinto con TK **più basso**, venduto il quinto con TK più alto; pesi uguali; metà capitale per lato (lordo 1); rifatta ogni lunedì.
* **B**: come A, tenuta 4 settimane con 4 gruppi sfalsati di un quarto ciascuno (meno giro).
* **C**: solo la vendita del quinto più alto (metà capitale), con acquisto di Bitcoin per lo stesso valore; ogni lunedì. Bitcoin, se è nel quinto, resta fuori da quel lato.

Con meno di 20 monete ammesse la settimana resta in contanti.

## Esecuzione e costi
Ordini all'apertura del lunedì (00:00 UTC), a mercato: 0,05% per lato più scarto 0,01% (BTC, ETH, SOL) o 0,02% (le altre), sulle sole variazioni di peso. Funding vero. Tetto 10%
per moneta, Bitcoin di copertura esente. Moneta tolta: chiusa all'ultimo prezzo. Conto da 1.000 USDT con i minimi di `METODO_PROVE.md` (posizione sotto il minimo saltata e contata).
Si può usare `pannello_pieno.sviluppo()` per i cinque giorni mancanti del 2022.

## Casi contati (solo conteggi)
Monete ammesse per lunedì (minimo / mediana / massimo): 2021 31 / 74 / 91; 2022 73 / 91 / 95; 2023 76 / 85 / 95; 2024 73 / 80 / 86. Nessuna settimana sotto 20.
**Cancello**: ogni anno almeno 45 settimane con 20 monete; niente oltre il 2024.

## Esame
Sviluppo dal 4 gennaio 2021 al 29 dicembre 2024 (208 settimane). Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`: netto positivo, ogni anno positivo,
t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie. La regola di prima accanto, non ufficiale.

## Secondo controllo, informa e non blocca: 2018-2020 a pronti
Stesso segnale e stesse quote (solo A) sulle candele giornaliere delle coppie in Bitcoin (`trecentotrentaduesima.py`), 100 più scambiate; senza funding, stessi costi; si riportano somma
e conto composto. La prima metà del 2018 serve alla finestra. Si scrive accanto e non cambia il verdetto.

## La farebbe fallire
L'effetto sta solo nelle monete piccole non scambiabili; il punteggio è un doppione dell'inversione o del «biglietto della lotteria» e nelle corse delle monete piccole il lato venduto
perde molto. Nel risultato: correlazione per rango di TK con il rendimento delle 52 settimane e con il massimo giornaliero degli ultimi 30 giorni (solo per dire che cosa è; non decide).

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame passato e PASS del revisore, stesso codice, una volta. Variante che decide: quella passata con il t più alto, scritta prima di aprire. Passa se il conto composto
è positivo nel 2025 e nel 2026 e lo Sharpe annuo dei due insieme è almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentoquarantaquattresima.py`, `RISULTATI_TRECENTOQUARANTAQUATTRESIMA.md` (per variante e anno: netto, lordo, spese, funding, t, probabilità, ricambio, peggiore discesa, lato
comprato e venduto separati, conteggi), le tre varianti in `research/trials/`.

## Adottata dalla sessione principale (31 dicembre 2026, prima di ogni calcolo)
1. **Una parente in più, che lo scout non aveva trovato**: la prova 250 (idea 245), lo stesso punteggio e lo stesso studio, calcolato su 30 giorni invece che su 52 settimane. La ricerca dei doppioni non guardava gli autori scritti nelle regole: corretta oggi. La domanda resta diversa, perché lo studio usa anni di storia, non un mese.
2. **Un cancello prima dei rendimenti**: la correlazione per rango fra TK e il rendimento delle stesse settimane (le 52, o quelle che ci sono). Se la mediana dei lunedì è oltre 0,90 in valore assoluto, il punteggio è solo quel rendimento con un altro nome: la prova si ferma lì, senza calcolare nessun guadagno.

## Chiuso prima del calcolo (sessione principale, 31 dicembre 2026, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Cancelli superati: 208 lunedì, 52 l'anno con almeno 20 monete; correlazione per rango mediana 0,755 con il rendimento delle stesse settimane (massimo di un lunedì 0,89; soglia 0,90 sulla mediana).
1. Pannello con i cinque giorni mancanti del 2022 riempiti (il minimo del 2022 sale da 73 a 88 monete solo per questo). Fuori anche i contratti che non sono monete; poi le 100 per volume medio, poi chi ha almeno 26 rendimenti.
2. «Rendimento delle stesse settimane» del cancello: composto; accanto la somma, solo per informazione.
3. Ogni lunedì si torna al peso voluto sul capitale del momento; le spese sulla differenza di quantità. Oltre il 10% per moneta si taglia senza ridistribuire.
4. B: il peso è la media degli ultimi quattro lunedì, compresi quelli di dicembre 2020, riportata al peso ogni lunedì.
5. C: tolto Bitcoin dal lato venduto, le altre restano al loro peso; si compra Bitcoin per quanto è davvero venduto.
6. Minimi di Binance: quantità al passo verso il basso; aperture e ritocchi sotto il minimo si saltano, le chiusure si fanno sempre. In A e B Bitcoin di norma si salta (minimo 50 USDT): si conta e si dichiara.
7. Il funding delle 00:00 del lunedì tocca alla posizione vecchia. La serie finisce il 29 dicembre 2024 chiudendo tutto con le spese.
8. t e probabilità solo sulla serie intera; anno per anno netto, lordo, spese e funding.
9. Controllo 2018-2020: dal primo lunedì con 20 monete ammesse al 21 dicembre 2020, costi e minimi di questa prova, senza funding.
