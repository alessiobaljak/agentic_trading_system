# Prova 384 — ricerca nei dati: tutti i dati del giorno insieme (idea 424)

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Tutti i dati giornalieri in casa, messi insieme: prezzi, volumi, chi compra a mercato, funding, interesse aperto, posizioni dei conti grandi e di tutti, volume a pronti, premio, saldi e tassi su Ethereum, valore al costo, annunci, contratti a tre mesi. Tenute da un giorno a quattro settimane.

## Gli anni
* **Ricerca**: 2021-2022, più il 2020 dei perpetui da quando ci sono e il 2018-2020 a pronti dove bastano apertura, chiusura e volume. I dati si leggono solo con `research/src/anni_di_ricerca.py`, che si ferma al 31 dicembre 2022.
* **Giudizio**: 2023-2024. Chi cerca non lo legge mai. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: quali dati e quante misure ricavarne, segnali messi insieme a mano o da un modello che impara, legami fra monete, il momento del mercato, comprare o vendere o tutti e due, quante monete, ogni quanto si rifà, quote, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 35% (è lo stop dei conti) e una leva fino a 3 volte il conto. Deve poter chiudere ogni anno in guadagno.

## Spese, minimi, conto
Come da metodo (`METODO_PROVE.md`, parti 2 e 5): conto da 1.000 USDT, accanto 10.000; spese, funding, margine e minimi veri sempre accesi.

## Che cosa si consegna
1. Il programma della ricerca e, nel registro delle varianti, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, con un programma che va da solo su qualunque anno: ogni scelta scritta, e per i modelli come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, pezzo per pezzo, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».
Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4, `ASTICELLA.md` sezione 8)
L'esame in vigore su tutto il 2021-2024. In più, sul 2023-2024 da solo: i due anni in guadagno e probabilità che non sia fortuna da 0,95. Ogni ricetta fa l'esame da sola; se ne passa più d'una va avanti quella con il t più alto.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Ricette congelate
Scritte dalla sessione principale il 2 gennaio 2027 alle 15:45 UTC, dopo la ricerca e **prima di leggere il 2023-2024**. Il programma è `trecentottantaquattresima.py`, salvato insieme a questo testo: il giudizio lo usa così com'è. Ogni numero è in `RICETTE`, `CONTO`, `FORMULA` e `ALBERI`; la descrizione intera è in `RISULTATI_TRECENTOTTANTAQUATTRESIMA.md`, «Le tre ricette in parole semplici».

Comune a tutte e tre: ogni giorno alle 00:00 UTC, le 100 monete più scambiate nei 30 giorni chiusi; metà valore comprato e metà venduto, senza scommettere su grandezza, mercato e volatilità; nessuna moneta oltre il 5% circa; leva fino a 3; fascia di non scambio; una venduta che sale del 40% nel giorno si ricompra; posizioni a metà se il conto è oltre il 15% sotto il suo massimo.
* **A**: formula, modello lineare e alberi a pesi uguali; i modelli si rifanno ogni 30 giorni solo col passato; volatilità voluta 45% l'anno.
* **B**: formula e modello lineare; 45%.
* **C**: sola formula di cinque misure; 35%.

**Prima del giudizio**: le settimane fino a dicembre 2022 devono essere uguali a `ricerca_settimane_*.csv`. Dove leggere fino al 2024 cambia i dati di prima la differenza si spiega prima di andare avanti; se non si spiega ci si ferma. Si guarda anche la quota di monete con il premio: se nel 2023-2024 scende sotto il 90%, lo si scrive in testa.

**Chi va avanti** (cambiato adesso, prima di leggere il 2023-2024, come nella ricerca 383): ogni ricetta che passa il suo esame va avanti da sola, con la sua revisione e il suo 2025-2026 una volta sola.

**Controlli che informano e non bloccano**, sul 2023-2024 e sui due anni separati: prezzi veri 2 e 5 minuti dopo mezzanotte con uno scatto intero di scarto; scarto 0,10%; un'ora dopo; mai oltre lo 0,5% del volume del giorno; senza i cinque giorni migliori; solo le 50 monete più scambiate; conto da 10.000. Accanto alle cifre composte si scrive sempre la somma dei giorni.
