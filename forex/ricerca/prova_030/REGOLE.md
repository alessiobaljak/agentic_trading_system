# Prova 030: fine mese, la valuta contro la borsa del suo paese prima del cambio di Londra delle 16:00

Scritta il 1° gennaio 2027, prima di ogni calcolo sui cambi. Nessun rendimento guardato: sono stati scaricati solo gli indici di borsa per controllare che esistano e contare i casi.

## Perché dovrebbe funzionare
* Chi possiede azioni estere e copre il cambio vende valuta a termine per il valore delle azioni. A fine mese quel valore è cambiato: la copertura va aggiustata, quasi sempre al cambio di riferimento di Londra delle 16:00.
* Se le borse americane nel mese sono salite più di quelle di un paese, chi è coperto ha troppi dollari scoperti (vende dollari) e gli americani hanno venduto troppa valuta estera (la ricomprano): la valuta di quel paese sale prima delle 16:00.
* **Chi paga**: chi deve aggiustare a quell'ora per regolamento, qualunque sia il prezzo (fondi che seguono un indice coperto).
* **Fonte**: Michael Melvin e John Prins, «Equity hedging and exchange rates at the London 4p.m. fix», Journal of Financial Markets, 2015, vol. 22, pp. 50-72 (https://ideas.repec.org/a/eee/finmar/v22y2015icp50-72.html). Letto il riassunto, non le tabelle: la grandezza dell'effetto qui sotto è un'ipotesi nostra, non un numero dello studio. Sfondo: Hau e Rey, Review of Financial Studies, 2006.
* **Parenti** (solo i nomi): forex 1 (cambio di Tokyo nei giorni delle scadenze) e forex 13 (ritorno **dopo** il cambio delle 16:00). Domanda diversa: la direzione prima del cambio di fine mese, decisa dalle borse.

## Dati
* Prezzi a un minuto 2016-2024 (`dati.minuti`), spese di `spese.py`.
* Indici di borsa giornalieri, gratis e senza registrazione: `https://query1.finance.yahoo.com/v8/finance/chart/<simbolo>?period1=..&period2=..&interval=1d` (controllato il 1° gennaio 2027). Si scaricano piano (una richiesta al secondo), `period2` non oltre il 1° gennaio 2025, in `forex/ricerca/dati/p030/`. Data = data locale della borsa.

| Valuta | Indice | Valuta | Indice |
|---|---|---|---|
| USD | ^GSPC | CAD | ^GSPTSE |
| EUR | ^STOXX50E | SEK | ^OMX |
| GBP | ^FTSE | NOK | OBX.OL |
| JPY | ^N225 | DKK | ^OMXC25 (dal 2017) |
| CHF | ^SSMI | MXN, HKD, SGD | ^MXX, ^HSI, ^STI |
| AUD | ^AXJO | TRY, ZAR | XU100.IS, ^J200.JO |
| NZD | ^NZ50 | PLN, HUF, CZK | non disponibili alla fonte: coppie escluse |

## Coppie
* **Gruppo che si giudica** (9, deciso ora): EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK.
* Si calcolano anche tutte le altre coppie con i due indici (42 su 48 in tutto), e ognuna da sola.

## Segnale, entrata, uscita
* **Giorno di fine mese `t`**: l'ultimo giorno di `calendario()` del mese.
* Per ogni valuta `r` = ultima chiusura dell'indice con data **prima** di `t`, divisa per l'ultima chiusura del mese prima, meno 1. La chiusura di un giorno mancante (festa) è l'ultima disponibile, al massimo di 5 giorni.
* Per la coppia X/Y: `S = r(Y) − r(X)`. `S > 0` si compra la coppia, `S < 0` si vende, `S = 0` niente. Esempio: la borsa americana ha fatto meglio dell'europea, si compra EURUSD.
* Il segnale è noto alle 8:00 di Londra di `t` (l'ultima chiusura usata, New York del giorno prima, è delle 21:00 di Londra).
* **Entrata**: a mercato al primo prezzo delle 8:00 di Londra (ora di Londra, con la sua ora legale). **Uscita**: a mercato al primo prezzo delle 16:00 di Londra. Nessuna protezione, nessun obiettivo.
* Prezzo mancante: si entra solo se c'è entro 5 minuti; si esce al primo prezzo dopo e, se passano le 17:00 di New York, si conta la notte. I giorni saltati si contano e si scrivono.

## Versioni (tre, la A è fissata)
* **A (fissata)**: come sopra, quota uguale per ogni coppia.
* **B**: quota proporzionale alla forza del segnale, `min(|z|, 2) / 2` della quota di A, con `z` = `S` diviso lo scarto tipico degli `S` di quella coppia nei 36 fine mese precedenti (almeno 12; gli indici del 2015 fanno da storia).
* **C**: come A, ma l'entrata è alle 8:00 di Londra del terzultimo giorno del mese (segnale con le chiusure prima di quel giorno) e si tiene fino alle 16:00 di `t`, con gli interessi delle due notti.

## Conto, leva, spese
* 10.000 $. Gruppo: ogni coppia 4/9 del conto, quindi al massimo 4 volte in tutto. Coppia da sola: 1 volta il conto.
* Spese: `differenza` all'ora in cui si compra, `scarto` per ogni ordine, `notte` dove serve; 3 volte nelle ore scritte nel README e nei giorni di banca centrale.
* Esposizione: nel gruppo tutte le coppie hanno il dollaro; in molti mesi (17 su 108 tutte nello stesso verso, contati sugli indici) è quasi una scommessa sola sul dollaro. Riportare il verso netto sul dollaro mese per mese.
* Informa e non decide: 15 gennaio 2015, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (nessuno dei quattro è un fine mese) e la perdita peggiore dentro il giorno.

## Conto a mente
* 12 giorni l'anno, fino a 9 coppie: 108 operazioni l'anno (972 in tutto, contate). Mediana del distacco fra le borse nel mese: 2%.
* Spesa di un giro sul gruppo: da 0,013% a 0,034%, mediana circa 0,019%, più 0,004% di scarto.
* Ipotesi: 0,10% a favore per operazione prima delle spese. Netto circa 0,077% × 4 volte = 0,31% del conto al mese, **circa 3,7% l'anno**. Con 0,05% lordo: circa 1,3% l'anno. Con 0,02% o meno: perde.
* **Come può chiudere in guadagno ogni anno**: 12 appuntamenti con un flusso obbligato, 9 valute ognuno. Anche se lo studio ha ragione, con 12 giorni l'anno un anno storto è molto possibile: la probabilità di nove anni su nove è bassa (stima nostra 15 su 100 se l'effetto c'è, 5 su 100 di passare l'esame in tutto).

## L'esame
Sulla serie giornaliera della A sul gruppo, 2016-2024, dopo tutte le spese (`esame.esame`, `sharpe_versioni` = A, B, C):
1. guadagno netto positivo;
2. **nessun anno dal 2016 al 2024 in perdita**;
3. t robusto almeno 3;
4. probabilità che non sia fortuna almeno 0,80.

Una coppia da sola passa solo con le stesse condizioni contando nella probabilità tutte le coppie provate. Accanto: mesi in guadagno su 100, quota di guadagno di una sola valuta, conto con differenza doppia, guadagno medio per operazione prima e dopo le spese.

## 2025-2026 (solo se passa l'esame e il revisore)
Stesso codice, versione A, gruppo: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un criterio dell'esame non passato; guadagno lordo medio per operazione sotto la spesa; guadagno che viene solo da un anno o da una valuta si scrive in cima (non cambia l'esito).
