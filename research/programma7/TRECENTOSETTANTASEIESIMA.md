# Prova 376 — l'altalena: dopo una grande giornata delle cinque monete principali, le monete piccole vanno al contrario (idea 419)

Regole scritte da strategy-scout il 2 gennaio 2027 (giro delle 08:20), prima di ogni calcolo di rendimento. Lo scout non ha visto risultati di altre prove.

## Fonte e perché
Jia, Wu, Yan e coautore, «A seesaw effect in the cryptocurrency market: understanding the return cross predictability of cryptocurrencies», Journal of Empirical Finance 74, 2023
(https://ideas.repec.org/a/eee/empfin/v74y2023ics0927539823000956.html; versione di lavoro SSRN 3465924): i rendimenti delle cinque monete più grandi predicono **in negativo** quelli del periodo dopo delle piccole, non il contrario.
Chi paga: chi sposta i soldi dalle monete fredde a quella calda. Quando le grandi corrono vende le piccole più del dovuto (che poi risalgono), quando le grandi cadono il denaro torna sulle piccole.
Letto solo il riassunto: la soglia, la tenuta e le quote qui sotto sono scelte mie, fisse.

## Parenti (solo nomi) e domanda diversa
Prove 127, 371, 372, 373. Domanda nuova: **il verso contrario fisso** dalle cinque grandi alle piccole, il giorno (o la settimana) dopo, senza niente di imparato dai dati.

## Dati e disponibilità
In casa: `research.src.lettori.giornaliere()`. Niente da scaricare. I rendimenti del giorno d−1 (chiusura su chiusura) sono noti alle 00:00 di d.

## Universo
Come da metodo (100 monete). **Grandi**: le prime 5 dell'universo per mediana del volume dei 30 giorni fino a d−2. **Piccole**: i posti dal 51 al 100 della stessa classifica (se l'universo ha meno di 100 monete, la metà con il volume più basso).

## Segnale
G(d−1) = media semplice dei rendimenti del giorno d−1 delle 5 grandi. S = scarto tipo di G sui 90 giorni prima di d−1 (servono tutti e 90; prima si resta fuori).
Se G(d−1) > S le piccole sono attese in calo; se G(d−1) < −S sono attese in salita; altrimenti niente.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato all'apertura di d, uscita all'apertura di d+1. Se il giorno dopo il segnale ha lo stesso verso si scambia la sola differenza. Spese e funding come da metodo.

## Quote, posti, copertura
Due lati da 50% del conto: le piccole a pesi uguali nel verso atteso, le 5 grandi a pesi uguali nel verso opposto. Nessuna leva.

## Versioni (al massimo tre, fisse; una è la principale)
* **A (principale)**: come sopra, ogni giorno, con la soglia di uno scarto tipo, nei due versi.
* **B**: solo dopo un calo (G(d−1) < −S): piccole comprate, grandi vendute.
* **C**: a settimana. Ogni lunedì G è la media dei rendimenti di 7 giorni (chiusure di domenica) delle 5 grandi; senza soglia: G > 0 piccole vendute e grandi comprate, G < 0 al contrario; tenuta una settimana.

## Casi contati (solo conteggi, 2021-2024)
Giorni con G oltre uno scarto tipo (in su / in giù): 2021 52 / 33; 2022 33 / 47; 2023 45 / 40; 2024 60 / 46. B: 33 / 47 / 40 / 46 giorni. C: tutte le 208 settimane.

## Esame
Come da metodo. La serie è settimanale (prodotto dei giorni, zero quando non c'è posizione).

## Controlli scritti prima (informano, non bloccano)
Controllo a caso per scorrimento circolare del segnale nel tempo (punto 47); ritardo di un'ora (46); conto severo (60); il lato delle piccole e quello delle grandi separati.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Che cosa la farebbe fallire
Le settimane in cui grandi e piccole crollano o salgono insieme per più giorni; le spese di entrate e uscite in un giorno.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
