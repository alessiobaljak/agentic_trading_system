# Prova 371 — i rendimenti di ieri delle altre monete prevedono quelli di ciascuna (idea 338)

Regole scritte da strategy-scout il 2 gennaio 2027, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre. Dove non è scritto altro vale `METODO_PROVE.md`.

## Fonte e perché
Guo, Sang, Tu e Wang, «Cross-cryptocurrency return predictability», Journal of Economic Dynamics and Control 163, 2024 (https://ideas.repec.org/a/eee/dyncon/v163y2024ics0165188924000551.html):
su dati di Binance i rendimenti passati delle altre monete aiutano a prevedere quelli di una moneta, perché l'informazione comune arriva a poco a poco (attenzione limitata). Dall'altra parte: chi guarda una moneta sola.
Letto solo il riassunto: il metodo e i numeri qui sotto sono **nostri**, più semplici dello studio.

## Parenti (solo nomi) e domanda diversa
Prova 118 (il momento dei vicini), prova 195 (il ritardo di prezzo fra le monete), prova 215 (la procedura che impara in avanti), prova 330 (le sorelle di chi esplode), scheda I-007.
Qui i pesi di **ogni altra grande moneta** sono stimati moneta per moneta, e possono essere anche negativi.

## Dati e disponibilità
In casa: `lettori.giornaliere()`. Alle 00:00 di d+1 sono note le chiusure di d.

## Universo
Le 100 del metodo; entrano quelle con 181 chiusure di fila (180 rendimenti). Giorno valido con almeno 30 monete.

## Segnale
Per ogni moneta, ogni giorno: regressione con penalità (ridge) sugli ultimi 180 giorni fino a d. Da prevedere: il rendimento del giorno. Predittori: i rendimenti del giorno prima delle 15 monete più scambiate
dell'universo di quella decisione, e il proprio (se è fra le 15, una volta sola). Predittori riportati a media 0 e scarto tipo 1 nella finestra; si minimizza la somma dei quadrati degli errori più 180 volte la somma dei quadrati dei pesi
(penalità pari al numero di osservazioni: forte, scelta per non adattare il rumore). L'intercetta non è penalizzata e **non si usa** nella classifica. Previsione = somma dei pesi per i predittori con i rendimenti di d.
Se a una delle 15 manca un dato nella finestra, si toglie quel predittore.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato all'apertura di d+1, si scambia solo la differenza. Spese e funding come da metodo.

## Quote, posti, copertura
Quinto più alto comprato, quinto più basso venduto, metà del conto per lato, pesi uguali.

## Versioni (fisse; la principale è A)
* **A**: come sopra, ogni giorno.
* **B**: come A, ma i pesi tenuti sono la media dei pesi di A degli ultimi 5 giorni (meno ricambio, meno spese).
* **C**: come A, senza il rendimento proprio fra i predittori (solo le altre; se la moneta è fra le 15, il suo predittore si toglie).

## Casi contati (solo conteggi, 2021-2024)
Monete dell'universo con la finestra intera al 1° gennaio di ogni anno: 31 / 90 / 94 / 83. Giorni con almeno 50 monete: 293 / 365 / 365 / 366. Chi calcola conferma che nessun giorno scende sotto 30.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Lordo e ricambio medio al giorno; ritardo di un'ora (punto 46); controllo a caso (punto 47).

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, regola 12.

## Che cosa la farebbe fallire
Il ricambio di ogni giorno costa decine di punti l'anno e il vantaggio lordo è più piccolo; oppure c'era nei primi anni e poi sparisce.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
