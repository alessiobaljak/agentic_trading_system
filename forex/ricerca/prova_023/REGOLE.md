# Prova 023: le posizioni dei grandi operatori sui contratti a termine, a settimana

Scritta il 1° gennaio 2027 (giro delle 13:35 UTC), prima di ogni calcolo. Nessun rendimento guardato. Dove qui non si dice altro valgono le «Scelte fisse» di `forex/README.md`.
Parenti in un'altra area (nome soltanto): azioni 49 e 80, crypto 139. Domanda diversa: le posizioni sulle valute usate sulle coppie del cambio.

## Perché dovrebbe funzionare
- Dato mai usato nel forex: ogni settimana l'ente americano dei contratti a termine (CFTC) dice quanto gli speculatori sono comprati o venduti su ogni valuta.
- Quando sono tutti dalla stessa parte e cominciano a uscire, chi esce per ultimo vende a chi aspetta: paga l'affollato costretto a chiudere.
- Fonte: Aaron Tornell e Chunming Yuan, «Speculation and hedging in the currency futures markets: are they informative to the spot exchange rates», Journal of Futures Markets 32(2), 2012, pagine 122-151: cime e fondi delle posizioni nette aiutano a prevedere il cambio, le altre misure meno. La versione di lavoro (2009) dice che le posizioni degli speculatori in genere anticipano una continuazione.
- Contro, detto prima: Banca centrale della Nuova Zelanda, nota analitica 2018/03 (Mulligan e Steenkamp): utilità limitata per prevedere. Probabilità stimata di passare l'esame: 0,07.

## Dati
- `https://publicreporting.cftc.gov/resource/6dca-aqww.json` (rapporto di sempre, solo contratti a termine), gratis, senza chiave; campi `noncomm_positions_long_all`, `noncomm_positions_short_all`, `open_interest_all`. Controllato il 1° gennaio 2027: codici 099741 euro, 096742 sterlina, 097741 yen, 092741 franco, 090741 dollaro canadese, 232741 australiano, 112741 neozelandese, 095741 peso messicano, 470 settimane ciascuno nel 2016-2024. Servono i rapporti dal 2013.
- La domanda si fa sempre con la data del rapporto fino al 31 dicembre 2024.
- Per ogni valuta: n = (comprati meno venduti) diviso per i contratti aperti. Per il dollaro: meno la media delle n di euro, sterlina, yen, franco, canadese, australiano, neozelandese.
- Posto = quota dei 155 rapporti precedenti con n più bassa di quella di oggi (finestra di 156).

## Quando si sa, quando si entra
La fotografia è del martedì ed esce il venerdì alle 15:30 di New York. Si entra il **martedì dopo alle 8:00 di Londra** (un giorno di margine per le feste americane) e si tiene fino al martedì successivo. Quando la pubblicazione è arrivata più tardi non si ha posizione: per i rapporti mancati si sta fuori **dal 25 dicembre 2018 all'8 marzo 2019** (chiusura del governo americano) e **dal 31 gennaio al 17 marzo 2023** (guasto di un fornitore). Chi calcola controlla queste date sul calendario dell'ente e le allunga se serve, mai le accorcia.

## Gruppo
Le **28 coppie principali e incroci** (`PRINCIPALI + INCROCI`: le otto valute con dollaro). A parte, solo riportate: USDMXN ed EURMXN se ci sono i prezzi (EURMXN non è fra le 48: si riporta solo USDMXN). Ogni coppia da sola si riporta; per passare da sola conta tutte le coppie provate.

## Segnale (ogni valuta vale +1, 0 o -1; la coppia vale prima valuta meno seconda)
- **A (fissata), la cima che cede**: -1 se in uno degli ultimi 6 rapporti il posto è stato almeno 0,90, oggi è sopra 0,50 e n è scesa rispetto al rapporto prima; +1 al contrario (posto fino a 0,10, oggi sotto 0,50, n salita).
- **B, contro la folla**: -1 se il posto è almeno 0,90, +1 se è fino a 0,10.
- **C, seguire il cambiamento**: sulle otto valute, +1 alle tre con l'aumento di n più grande nell'ultima settimana, -1 alle tre con il calo più grande.
Coppia con punteggio diverso da zero: si compra se positivo, si vende se negativo, con peso 1 o 2 (il valore assoluto).

## Entrata, uscita, quote, spese
- Esposizione totale 3 volte il conto, divisa fra le coppie in segnale in proporzione al peso; mai più di 1 volta il conto su una coppia. Nessun segnale, conto fermo. Si scrive l'esposizione netta massima su ogni valuta.
- Si scambia solo la differenza rispetto alle posizioni già aperte. Nessuna protezione né obiettivo. Posizioni valutate ogni giorno alle 17:00 di New York.
- Spese: `spese.differenza` all'ora in cui si compra, `spese.scarto`, `spese.notte` per ogni notte. Prezzo mancante entro 5 minuti alle 8:00: si resta come si è fino al martedì dopo.

## Il conto a mente
Con la soglia 0,90 in media 2,3 valute su 8 sono agli estremi in una settimana, e in 9 settimane su 10 almeno una (contato sulle sole posizioni, dollaro escluso, 2016-2024). Le aperture della versione A restano da contare. Con esposizione 3 e una ventina di rifacimenti interi l'anno la differenza costa circa 3 × 20 × 0,025% = 1,5% l'anno, il margine sugli interessi fino a 2%. Lo studio non dà un guadagno medio che abbiamo potuto verificare: se ogni settimana attiva rende 0,1% per unità di esposizione, in circa 40 settimane fa 3 × 40 × 0,1% = 12%, meno le spese circa 8%.
Come può chiudere ogni anno in guadagno: molte coppie insieme e valute diverse in estremo in momenti diversi; il punto debole è una tendenza lunga che la folla ha ragione a seguire.

## Esame (2016-2024)
Guadagno netto dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla serie della strategia, contando le 3 versioni; `esame.esame`. Si riporta: mesi in guadagno su 100, quota di guadagno per valuta, differenza doppia, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa)
Stesso codice; guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte. Nelle settimane del 2025 senza pubblicazione in tempo (chiusura del governo) si sta fuori: le date si prendono dal calendario dell'ente.

## Cosa la fa fallire
Un anno in perdita; guadagno tutto in una valuta; risultato che c'è solo entrando il venerdì (non è una versione ammessa); un rapporto usato prima di essere pubblico.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. Accanto all'esame, `mesi_in_guadagno`. I rendimenti delle coppie da sole si scrivono **all'anno**, non sui nove anni.
* **Coppia da sola**: versione A, posizione 1 volta il conto, `sharpe_versioni` = gli Sharpe di tutte le coppie calcolate nelle tre versioni; `per_coppia.csv`.
* Il calendario delle pubblicazioni arrivate in ritardo si scrive in `forex/ricerca/prova_023/calendario.csv` con l'indirizzo della pagina.
* I rapporti del 2025-2026 non si chiedono: la domanda porta sempre la data massima.
