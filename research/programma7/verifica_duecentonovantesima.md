# Verifica della prova 290 (smettere di aspettare il prezzo quando scappa)

Modalità verifica, 22 dicembre 2026. Regole: `research/programma7/DUECENTONOVANTESIMA.md`, commit a76e015, senza modifiche non
committate. Nessuna spesa di nessuna variante calcolata, nessuna riga nel registro delle varianti, nessun motore toccato.

## Esito
**Eseguibile: sì, dopo aver scritto le scelte qui sotto** (la prima è una contraddizione vera fra regole e programma).

## Conteggi (ordini = variazioni di peso del lunedì al 300%, dal 4 gennaio 2021 al 30 dicembre 2024)

| | F5 | F5 con tendenza e tetto 50% |
|---|---|---|
| ordini | 12.757 | 10.905 |
| 2021 / 2022 / 2023 / 2024 | 2.476 / 3.477 / 3.420 / 3.384 | 2.197 / 3.064 / 2.825 / 2.819 |
| senza candele da 1 ora | 126 | 108 |
| file di un giorno per le attese più corte (ogni ordine) | 12.757 | 10.905 |
| file di un giorno per le soglie (prezzo contro di almeno 0,25% nell'ora) | 10.179 | 8.768 |
| già sul disco | 0 | 0 |

* Monete: 254. Le coppie moneta e lunedì della versione con tendenza stanno tutte dentro quelle di F5: **in tutto 12.757 file**.
* Le soglie delle due famiglie insieme: 10.621 file (il verso dell'ordine non è sempre lo stesso), più al massimo 126 senza candele da 1 ora.
* Con i file di un mese: 4.069 (attese, tutte e due le famiglie), 3.890 (soglie).
* «Già sul disco»: le candele da 1 minuto lette con il caricatore `research.programma6.dati.minuti_tutti` cominciano il 1° giugno 2025
  (controllato su BTC, ETH, SOL, LINK; nessuna coppia del 2021-2024 presente). L'elenco diretto della cartella dei dati è bloccato da
  una regola di divieto e non l'ho aggirato: altre raccolte sparse non le ho cercate. I minuti della prova 282 sono del prezzo mark,
  con la sola apertura e le chiusure: non servono.

## Scaricamento, misurato su pochi file (tutti riusciti, con il controllo CHECKSUM)

| prova | file | peso medio | tempo |
|---|---|---|---|
| un giorno, 1 minuto, uno alla volta | 10 | 48,5 KB | 0,72 s a file |
| un giorno, 1 minuto, 8 insieme | 20 | 50 KB | 0,09 s a file |
| un mese, 1 minuto | 3 | 1,48 MB | circa 0,8 s a file |
| un mese, 5 minuti | 3 | 0,33 MB | circa 1 s a file |

Stime per tutti i 12.757 file di un giorno: circa **0,6 GB scaricati**, **circa 20 minuti** con 8 insieme (due ore e mezza uno alla
volta; la stima a 8 insieme viene da 20 file, prendere 20-40 minuti). Sul disco restano solo le 61 righe: circa 13 MB di contenuto
(circa 50 MB se si fa un file per ordine; meglio uno per moneta). Con i file di un mese: circa 6 GB scaricati, 4.069 file, 10-20
minuti. Spazio libero sufficiente. I file scaricati per la misura (cartella nuova `research/data/p290_prova_scarico/`) sono stati
cancellati.

## C'è un modo più leggero?
* **File di un mese**: stesso risultato, meno richieste ma dieci volte più dati. Non conviene; servono solo quando il file del giorno
  non esiste (si tengono le sole righe del lunedì).
* **Candele da 5 minuti**: per la regola di oggi e per le attese di 15 e 30 minuti danno lo stesso identico risultato (minimo e massimo
  di un gruppo di minuti, e apertura al minuto 15, 30 e 60). Per le soglie **no**: servono la chiusura di ogni minuto e l'apertura del
  minuto dopo, quindi cambierebbero le regole. Dato che le soglie chiedono già il minuto per 10.621 ordini su 12.757, il risparmio è
  trascurabile: **si scaricano tutti i 12.757 file di un giorno a 1 minuto, senza cambiare le regole**.

## Programma di scarico
Non ne esiste uno adatto. `research/programma5/strumenti/scarico.py klines` prende la storia intera delle monete nella cartella del
programma 5: non va usato. Va scritto in `research/programma7/duecentonovantesima.py` un passo `scarica`
(comando proposto: `python3 -m research.programma7.duecentonovantesima scarica`), sul modello della classe `Mark` di
`duecentottantaduesima.py`:
* indirizzo `https://data.binance.vision/data/futures/um/daily/klines/<S>/1m/<S>-1m-<AAAA-MM-GG>.zip` con il suo `.CHECKSUM`;
* 8 richieste insieme, ripresa da dove si è fermato, guardia sul giorno (mai dopo il 30 dicembre 2024);
* tiene apertura, massimo, minimo e chiusura dei 61 minuti, lo zip non va su disco;
* le monete rilanciate usano il nome di base (`seconda.simbolo_base`).

## Punti ambigui, con la scelta proposta (una per punto)

1. **L'ultimo lunedì.** Le regole dicono fino al 30 dicembre 2024 e 157 lunedì nel 2022-2024; con `vault.pannello_sviluppo` il
   programma si ferma al 23 dicembre (156), perché vuole la settimana intera. **Scelta**: includere il 30, aggiungendo al pannello
   tagliato 7 righe vuote. *Perché*: è il testo delle regole, gli ordini delle 00:00-01:00 del 30 sono nel periodo di sviluppo e non si
   legge nessun dato chiuso (controllato: ultimo lunedì 30 dicembre, 157, pesi delle settimane comuni identici).
2. **Lo stop.** Non detto se gli ordini di un conto fermato dallo stop contano. **Scelta**: nessuno stop, pesi della regola ogni lunedì,
   per tutte e due le famiglie. *Perché*: è la «stessa funzione della misura sopra», che le regole citano.
3. **Con la tendenza e il tetto.** **Scelta**: `tendenze278(...)["T1"]`, `pesi_sm(..., "s")`, `tetto(..., 0.50)` della prova 282, poi per
   1,5. *Perché*: è la serie B già rivista.
4. **Prezzo p0 e prezzo a mercato.** **Scelta**: p0 = apertura del minuto 00:00; a mercato = apertura del minuto in cui si esegue
   (00:15, 00:30, 01:00, o il minuto dopo la soglia); costo = costo della moneta (`seconda.costi_moneta`) più il movimento contro.
   *Perché*: è il conto di `costo_limite`, con una sola fonte di prezzi.
5. **«Andato oltre p0» e «contro di almeno».** **Scelta**: eseguito se minimo < p0 (compra) o massimo > p0 (vende), stretto, nei minuti
   0-14, 0-29 o 0-59; la soglia scatta se chiusura/p0 − 1 (cambiato di segno per chi vende) è maggiore o uguale alla soglia, e la stessa
   condizione vale nel minuto in cui si toccano tutti e due. *Perché*: è `esito_limite` e le parole «di almeno».
6. **Candele che mancano.** **Scelta**: si usa il file da 1 minuto se ha il minuto 00:00 e il minuto di esecuzione, anche quando mancano
   le candele da 1 ora; un minuto mancante in mezzo si salta (a mercato: la prima apertura dopo); se il file non c'è né di un giorno né
   di un mese, l'ordine va a mercato a p0 per la base e per tutte le varianti, e si conta. *Perché*: stessa regola della misura già fatta,
   e la differenza resta zero dove il dato non esiste. Per le soglie vanno quindi scaricati anche gli ordini senza candele da 1 ora.
7. **La scelta sul 2021.** **Scelta**: fra le cinque varianti (non la base né «subito»), la spesa totale più bassa di F5 nel 2021, anche
   se è più alta della base; F5 con la tendenza si guarda solo al punto 6. *Perché*: è il testo («la variante si sceglie»).
8. **I sei punti dell'esame.** **Scelta**: sempre sul 2022-2024; spesa = somma di |variazione| per costo; il punto 1 è
   1 − variante/base ≥ 0,15; nel punto 3 si tolgono i 5 lunedì con il maggiore (base − variante) e basta che la somma resti più bassa;
   il t del punto 4 è quello semplice (media/deviazione per radice di 157), con quello robusto accanto. *Perché*: è il calcolo già usato
   nella misura di partenza.
9. **Scarto triplo.** **Scelta**: solo lo scarto (0,03% BTC, ETH, SOL; 0,06% le altre), commissioni ferme, in tutti gli ordini a mercato
   della base e della variante. *Perché*: confronto ad armi pari.
10. **Cancello del 5%.** **Scelta**: differenza in valore assoluto fra le somme 2021-2024 (1 minuto contro 1 ora) divisa per quella a
    1 ora, per F5; se non passa ci si ferma prima di guardare le varianti. *Perché*: le regole parlano della base, ed è F5 che decide.
11. **«Il prezzo sarebbe tornato a prendere».** **Scelta**: un ordine scattato (soglia o attesa finita prima) che la base esegue a p0
    entro l'ora. *Perché*: è il confronto diretto con la regola di oggi.

## Da sapere (non cambia le regole)
La prova usa le candele del prezzo scambiato; il bot nel paper decide l'eseguito con le candele del prezzo mark
(`bot/portafoglio/f5.py`, `esito_limite`). Se la prova passa, questa differenza va detta al revisore.
