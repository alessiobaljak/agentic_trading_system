# Prova 369 — vendere le monete con il funding instabile (idea 407)

Regole scritte da strategy-scout il 2 gennaio 2027, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre. Dove non è scritto altro vale `METODO_PROVE.md`.

## Fonte e perché
Idea nostra, con un appoggio generale: Shleifer e Vishny, «The limits of arbitrage», Journal of Finance 1997 (un prezzo troppo alto resta tale se correggerlo è rischioso).
Dove il funding cambia molto da un giorno all'altro, chi vorrebbe correggere il prezzo del contratto non sa quanto gli costerà o renderà tenere la posizione, e si tiene piccolo;
chi compra in quelle monete di solito compra per l'attenzione del momento e non conta quel costo. Se è così, le monete col funding instabile rendono meno delle altre.
È un perché debole: nessuno studio letto misura questo segnale.

## Parenti (solo nomi) e domanda diversa
Prova 246 (la variabilità del volume), prova 210 (le monete forti senza la folla del funding), prova 294 (la pressione degli affollati), e le regole sul **livello** del funding.
Qui conta **quanto il funding cambia**, non quanto è alto.

## Dati e disponibilità
In casa: `lettori.giornaliere()`. Funding del giorno = somma dei regolamenti (quello di domenica si conosce alle 00:00 di lunedì, metodo punto 17).

## Universo
Le 100 del metodo fino alla domenica; i 30 giorni di funding sono quelli degli stessi 30 giorni con scambi.

## Segnale (lunedì 00:00)
Instabilità = scarto tipo campionario del funding giornaliero negli ultimi 30 giorni fino alla domenica. Quinto alto e quinto basso (parità come da metodo).

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato il lunedì all'apertura, si tiene una settimana, si scambia solo la differenza. Spese e funding come da metodo.

## Quote, posti, copertura
Metà del conto per lato, pesi uguali dentro il lato. Almeno 5 monete per lato. Ultima uscita all'apertura del 30 dicembre 2024.

## Versioni (fisse; la principale è A)
* **A**: vendute il quinto più instabile, comprate il quinto più stabile.
* **B**: vendute il quinto più instabile, comprato Bitcoin per lo stesso valore (dice se regge il lato venduto).
* **C**: come A, ma l'instabilità è lo scarto tipo delle **variazioni** del funding da un giorno al successivo (29 variazioni): i salti invece della deriva.

## Casi contati (solo conteggi, 2021-2024)
Lunedì 52 / 52 / 52 / 53, con circa 20 monete per lato. Monete con scarto tipo zero: meno dell'1% in ogni anno; monete alla pari con l'ultima del quinto basso: circa l'1%, quindi il quinto basso non è deciso dall'alfabeto.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Contributo separato di prezzo, funding e spese; controllo a caso (punto 47); quota di monete comuni fra il quinto instabile e il quinto con la volatilità del prezzo più alta dei 30 giorni (solo conteggio).

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, regola 12.

## Che cosa la farebbe fallire
Le monete col funding instabile sono quelle che salgono di più nei rialzi (un anno negativo); oppure il funding pagato vendendole mangia il vantaggio di prezzo.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
