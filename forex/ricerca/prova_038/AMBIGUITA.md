# Prova 038: ambiguità

Scritto il 1° gennaio 2027 alle 17:56 UTC. Nessun rendimento è stato calcolato né guardato.

## Blocco (cambia la domanda: la decide la sessione principale)
La fonte non dà i prezzi del petrolio (WTIUSD) dopo il 1° dicembre 2023.
* Anno 2024: la pagina esiste, ma il codice per scaricare il file è vuoto (provato più volte fra le 17:50 e le 17:55 UTC, anche sui mesi 1, 2, 3, 6 e 12).
* Anno 2023: il file finisce il 1° dicembre 2023 alle 21:58 di Greenwich; di dicembre c'è un solo giorno.
* Le regole dicono 2016-2024, con l'esame su ogni anno e 7 coppie su 17 guidate dal petrolio. Non si può eseguire com'è scritta.

## Letture da adottare quando si potrà calcolare (proposte, non ancora applicate in nessun programma)
1. Candele di ore in ora di New York; giorno di scambio dalle 17 alle 17; valgono con almeno 15 minuti per ogni ora. Nella versione B la candela 17-21 delle materie prime contiene la pausa e non si controlla.
2. Candela della materia prima mancante o sotto 1 dollaro: dalle 18:00 in poi, niente segnali per il resto di quel giorno di scambio.
3. Deviazione standard sugli ultimi 60 giorni del calendario comune, oggi escluso, con almeno 40 validi.
4. Se la prima scossa buona non ha un prezzo entro il :30, per quel giorno su quella coppia non si entra più.
5. Protezione misurata dal prezzo pagato o ricevuto all'entrata; guardata sul lato giusto del prezzo, minuto per minuto, dal minuto dell'entrata.
6. Versione C: nessun controllo sulla candela della coppia, serve solo la deviazione standard per la protezione.
7. Controllo contro il caso: si sposta la scossa della materia prima al giorno dopo, stessa ora; il filtro della coppia ferma si applica sul giorno nuovo.
8. Finestre con spesa per 3: 5 minuti prima e 5 dopo l'ora (lettura più prudente); per 3 tutta la differenza (ricarico compreso) e lo scarto.

## Dove dovrà stare ciascuna spesa di `forex/README.md` (il motore non è ancora scritto)
| Spesa | Dove |
|---|---|
| Differenza fra i prezzi, con ricarico e allargamento delle 16:55 | `spese.differenza` all'ora in cui si compra |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto`, all'entrata e all'uscita |
| Notizie forti e banche centrali, per 3 | finestre fisse del README e `banche_centrali.csv` |
| Interessi della notte | `spese.notte`, solo se un buco obbliga a passare le 17:00 |
| Lira turca a 20 punti in più | non serve: nessuna lira nelle 20 coppie |
