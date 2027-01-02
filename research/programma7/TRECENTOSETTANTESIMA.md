# Prova 370 — le monete col volume che si sveglia, contro il Bitcoin (idea 363)

Regole scritte da strategy-scout il 2 gennaio 2027, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre. Dove non è scritto altro vale `METODO_PROVE.md`.

## Fonte e perché
Gervais, Kaniel e Mingelgrin, «The High-Volume Return Premium», Journal of Finance 56(3), 2001: nelle azioni, chi ha un volume insolitamente alto sale nelle settimane dopo, perché diventa visibile
e trova compratori nuovi. Nelle crypto la visibilità (classifiche per volume) è forte. Dall'altra parte: chi vende sul primo risveglio. Rischio dichiarato: l'attenzione può anche gonfiare il prezzo, che poi torna indietro.

## Parenti (solo nomi) e domanda diversa
Prova 192 (l'inversione condizionata al volume), prova 246 (la variabilità del volume), prova 316 (la tendenza pesata per il volume), prova 327 (il letargo che si rompe), prova 334 (la marea del volume), idea 287 (la tendenza confermata dal volume).
Qui il segnale è **solo il volume della moneta rispetto al suo**, senza guardare il prezzo.

## Dati e disponibilità
In casa: `lettori.giornaliere()` (volume in USDT).

## Universo
Le 100 del metodo calcolate con i 30 giorni **prima** della settimana del segnale; servono 70 giorni di scambi di fila fino alla domenica.

## Segnale (lunedì 00:00)
Volume della settimana appena chiusa (somma di 7 giorni) più alto di ognuna delle 9 settimane precedenti (come lo studio: il primo decimo di 10 periodi). Se sono più di 20, le 20 col rapporto più alto fra quella somma e la media delle 9.

## Ordini: entrata, uscita, tipo di ordine, spese
A mercato il lunedì all'apertura. Spese e funding come da metodo.

## Quote, posti, copertura
Metà del conto divisa in parti uguali fra le scelte, al massimo 10% del conto per moneta; vendita di Bitcoin per il valore delle comprate. Meno di 5 monete: contanti.
Ultima uscita all'apertura del 30 dicembre 2024.

## Versioni (fisse; la principale è A)
* **A**: si tiene una settimana.
* **B**: ogni gruppo si tiene 4 settimane (il portafoglio è la media dei 4 gruppi aperti, un quarto ciascuno; un gruppo sotto 5 monete è vuoto).
* **C**: come A, ma tolte le monete il cui rendimento della settimana del segnale è nel quinto più alto dell'universo (il risveglio senza impennata).

## Casi contati (2021 / 2022 / 2023 / 2024, versione A)
Settimane con almeno 5 monete 39 / 37 / 33 / 32; monete-settimana 691 / 382 / 541 / 516 (prima del taglio a 20). C ne ha di meno (si contano nel calcolo). Il volume è in USDT e sale con il prezzo: si dichiara.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Controllo a caso (punto 47); lato comprato e copertura separati; senza i cinque giorni migliori.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, regola 12.

## Che cosa la farebbe fallire
Il volume alto nelle crypto segna la fine di una febbre e le comprate restano dietro al Bitcoin.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
