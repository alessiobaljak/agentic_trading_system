# Prova 031: in giornata, il giorno dopo un grande distacco fra due borse si compra la valuta del paese rimasto indietro

Scritta il 1° gennaio 2027, prima di ogni calcolo sui cambi. Nessun rendimento guardato: dagli indici di borsa si sono solo contati i casi.

## Perché dovrebbe funzionare
* I grandi investitori tengono fissa la quota di rischio in ogni valuta. Quando la borsa di un paese sale molto più di un'altra, il loro peso in quella valuta cresce e lo riducono vendendola (o coprendola) nelle ore e nei giorni dopo, soprattutto al cambio di riferimento di Londra.
* Quindi: la valuta del paese la cui borsa ieri è salita di più tende a scendere oggi prima delle 16:00 di Londra.
* **Chi paga**: fondi che ribilanciano per regola e non aspettano un prezzo migliore.
* **Fonte**: Harald Hau e Hélène Rey, «Exchange Rates, Equity Prices, and Capital Flows», Review of Financial Studies, 2006; Nelson Camanho, Harald Hau e Hélène Rey, «Global Portfolio Rebalancing and Exchange Rates», Review of Financial Studies, 2022. Gli studi misurano il legame sullo stesso giorno, mese o trimestre: **il ritardo di un giorno che si può scambiare è un'idea nostra**, non un risultato loro.
* **Parenti** (solo i nomi): prova 030 (stesso tipo di flusso, ma a fine mese e sul distacco di un mese; studio diverso). Domanda diversa: lo stesso succede ogni giorno, dopo un distacco forte di un giorno?

## Dati e coppie
* Prezzi a un minuto 2016-2024 (`dati.minuti`), spese di `spese.py`. Indici di borsa giornalieri di Yahoo, gratis: la tabella è in `INDICI.csv`, in questa cartella. Si scaricano piano (una richiesta al secondo), fine del periodo non oltre il 1° gennaio 2025, in `forex/ricerca/dati/p031/`. Data = data locale della borsa. PLN, HUF e CZK senza indice: coppie escluse.
* **Gruppo che si giudica** (9, deciso ora): EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK. Si calcolano anche le altre coppie con i due indici (42 su 48) e ognuna da sola.

## Segnale, entrata, uscita
* Per il giorno di scambio `t` si usa il giorno di `calendario()` prima, `u`. Se uno dei due indici non ha una chiusura datata `u`, niente.
* `r` = chiusura di `u` divisa per la chiusura precedente dello stesso indice, meno 1. Per la coppia X/Y: `D = r(Y) − r(X)`.
* `z` = `D` diviso lo scarto tipico dei `D` di quella coppia nei 250 casi precedenti (almeno 120; il 2015 fa da storia). Il giorno `u` non entra nello scarto.
* Se `z ≥ 1,5` si compra la coppia, se `z ≤ −1,5` si vende. Noto alle 8:00 di Londra di `t`.
* **Entrata** a mercato alle 8:00 di Londra, **uscita** a mercato alle 16:00 di Londra (ora legale di Londra). Nessuna protezione. Prezzo mancante: come nel README (entrata entro 5 minuti, uscita al primo prezzo dopo).

## Versioni (tre, la A è fissata)
* **A (fissata)**: soglia 1,5, entrata alle 8:00 di Londra.
* **B**: soglia 0,5.
* **C**: soglia 1,5, entrata alle 12:30 di Londra (vicino al cambio di riferimento), uscita alle 16:00.

## Conto, leva, spese
* 10.000 $. Ogni posizione 0,5 volte il conto, al massimo 4,5 volte (9 coppie insieme). Coppia da sola: 1 volta.
* Spese di `spese.py` (differenza all'ora dell'acquisto, scarto per ordine, 3 volte nelle ore e nei giorni scritti nel README).
* Esposizione: quando la borsa americana si stacca da tutte, le 9 posizioni sono una scommessa sola sul dollaro. Riportare il verso netto.
* Informa e non decide: i quattro giorni del README e la perdita peggiore dentro il giorno.

## Conto a mente
* Contati sugli indici, gruppo, 2016-2024: con soglia 1,5 in media 277 operazioni-coppia l'anno (minimo 126); con 0,5 in media 1.247.
* Spesa di un giro circa 0,019% più 0,004% di scarto.
* Ipotesi: 0,05% a favore per operazione prima delle spese (gli studi non danno il numero). Netto circa 0,027% × 277 × 0,5 = **circa 3,7% l'anno**. Con 0,023% lordo fa zero; con 0,01% perde circa 1,8% l'anno.
* **Come può chiudere in guadagno ogni anno**: centinaia di occasioni l'anno, in giornata, senza interessi della notte; regge solo se il guadagno lordo è almeno il doppio della spesa. Stima nostra di passare l'esame: 4 su 100.

## L'esame
Sulla serie giornaliera della A sul gruppo, 2016-2024, dopo tutte le spese (`esame.esame`, `sharpe_versioni` = A, B, C):
1. guadagno netto positivo;
2. **nessun anno dal 2016 al 2024 in perdita**;
3. t robusto almeno 3;
4. probabilità che non sia fortuna almeno 0,80.

Una coppia da sola passa solo contando nella probabilità tutte le coppie provate. Accanto: mesi in guadagno su 100, quota di una sola valuta, differenza doppia, guadagno per operazione prima e dopo le spese.

## 2025-2026 (solo se passa l'esame e il revisore)
Stesso codice, versione A, gruppo: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un criterio dell'esame non passato; guadagno lordo medio per operazione sotto la spesa.

## Aggiunta del 1° gennaio 2027, prima di ogni calcolo
La prima stesura rimandava alla prova 030 per la tabella degli indici, e chi calcola non può aprire un'altra prova: si è fermato senza scaricare né calcolare niente. La tabella ora è in `INDICI.csv`; la domanda, le versioni e l'esame non cambiano.
Controllo degli indici: si segnalano un anno con meno di 230 giorni dal 2015, un salto giornaliero oltre il 15% e un buco oltre 12 giorni. Un salto che la borsa ha avuto davvero resta. Un numero sbagliato della fonte si toglie (quel giorno manca) e si scrive. Ci si ferma solo se a una delle dieci valute del gruppo manca più di un anno.
