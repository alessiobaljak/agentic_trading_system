# Prova 078. Letture delle regole

## Chiuse il 2 gennaio 2027 fra le 11:23 e le 11:40 UTC, prima di ogni conteggio con i prezzi e di ogni rendimento

### Casi e date
1. Giorno D: primi 19 caratteri di `DateTime` più 1 ora, solo la data. Giorno feriale = da lunedì a venerdì; se D cade di sabato o domenica si conta all'indietro dal lunedì dopo.
2. Controllo 2, «in almeno il 95% dei casi di A»: sui casi di A delle sei valute **tutti insieme**; i numeri valuta per valuta si scrivono nei risultati. Coincidere = stessa data. «Entro 2 giorni» = giorni di calendario. La correzione della data vale per tutte e tre le versioni.
3. Versione C: «riunione precedente» = la riga precedente della stessa banca nel calendario (una per giorno), con o senza previsto. Se le manca pubblicato o precedente non si entra. Le riunioni straordinarie restano nel calendario come le altre; quante sono si scrive nei risultati.
4. Un caso la cui entrata cadrebbe prima del 1° gennaio 2016 si salta (mancano spese e interessi) e si conta.

### Operazioni e quote
5. Nello stesso istante le uscite liberano lo spazio prima delle entrate. Più casi nello stesso giorno: ognuno prende il minore fra 2 volte il conto e (spazio rimasto diviso il numero dei casi). Il conto usato per misurare è quello delle 17:00 del giorno di scambio prima.
6. Una coppia saltata per prezzo mancante non passa la sua quota alle altre 6.
7. Coppia da sola: 1 volta il conto per caso, stesso tetto di 5.
8. Gruppo dei 7 principali e dei 21 incroci: le stesse operazioni e le stesse quote di A, tenendo solo quelle coppie. Ogni banca da sola: solo i suoi casi, 2 volte il conto.
9. Senza il 2022-2023: si tolgono quei giorni dalla serie.
10. Prezzo d'entrata: apertura del primo minuto dalle 11:00 alle 11:05. Uscita: apertura del primo minuto dalle 11:00 in poi; «slittata» se oltre le 11:05. Conto della sera: ultimo prezzo prima delle 17:00; cambio della seconda valuta nello stesso momento.
11. Spese doppie: differenza (commissione compresa) e scarto per 2; gli interessi restano.

### Esito dei due controlli sulle date (2 gennaio 2027, circa 11:24 UTC, prima di ogni rendimento)
* Casi di A per anno: identici a quelli scritti nelle regole (124, scarto 0). Casi di C: identici (136, scarto 0).
* Coincidenza con `banche_centrali.csv`, A: 98,8 su 100 (USD 25/25, EUR 13/13, GBP 19/20, JPY 1/1, AUD 19/19, CHF 7/7). Nessuna data spostata.
* Casi dove non coincide (resta la data del calendario, perché l'elenco non ne ha una entro 2 giorni): Banca d'Inghilterra, 22 settembre 2022, in A e in C (l'elenco comune ha il 15 settembre: da correggere, non l'ho toccato); solo in C: Stati Uniti 16 marzo 2020, Inghilterra 19 marzo 2020, Australia 19 marzo 2020.
* In C le riunioni straordinarie di marzo 2020 (Canada 13 e 27, Stati Uniti 16, Inghilterra 19, Australia 19) restano, come dice la lettura 3 (i casi di C scritti nelle regole le comprendono). Non si potevano conoscere 10 giorni prima: il loro peso è scritto nei risultati.

### Dove sta ogni spesa di `forex/README.md` (file `forex/ricerca/prova_078/motore.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | `spese.differenza` all'istante in cui si compra (entrata se si compra, uscita se si è venduto); contiene la commissione e l'allargamento fra le 16:55 e le 17:00 |
| Commissione 0,007% a giro | dentro `spese.differenza`, mai moltiplicata |
| Scarto di ogni ordine | `spese.scarto`, all'entrata e all'uscita |
| Notizie forti e riunioni: per 3 | differenza se l'entrata **o** l'uscita è entro 5 minuti; scarto per 3 solo per l'ordine vicino. Istanti: ore fisse del README (8:30, 10:00, 14:00 di New York; 7:00 di Londra dal 2020 e 9:30 prima; 12:00 di Londra; 13:45 o 14:15 di Francoforte), tutte le riunioni di `banche_centrali.csv`, e le righe ad alto impatto del calendario con ora presente, per le valute della coppia |
| Interessi della notte e margine 0,75% in tutti e due i versi | `spese.notte`, per ogni giorno di scambio passato alle 17:00 di New York, tripla del mercoledì (giovedì per USDCAD); niente notti il 25 dicembre e il 1° gennaio |
| Lira turca, Singapore | non servono: nessuna delle 28 coppie le ha |
| Guadagno in dollari | cambio della seconda valuta all'uscita (o la sera) su quello dell'entrata |
| Interessi sui contanti fermi | non contati |
| Leva al massimo 5 | in `simula` |
