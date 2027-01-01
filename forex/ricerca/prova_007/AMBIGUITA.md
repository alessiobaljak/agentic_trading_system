# Prova 007: ambiguità chiuse prima di ogni rendimento

Scritto il 2027-01-01 11:09 UTC, dopo i controlli sui dati e prima di calcolare qualunque rendimento.

## Controlli sui dati (controlla.py)
Le sei serie coprono dal 2 o 5 gennaio 2015 al 30 o 31 dicembre 2024. Nessuna data doppia o nel fine settimana. Unità: percentuale in tutte.
Buco massimo: 4-6 giorni, tranne il Giappone (11 giorni, settimana di feste di maggio 2019, un solo caso).
Salto più grande in un giorno: Svezia, -0,56 punti il 21 dicembre 2023. Gli altri salti più grandi stanno fra 0,15 e 0,57 punti.
Il salto svedese potrebbe essere un cambio del titolo di riferimento della serie: non verificato. La serie non si corregge e non si sostituisce (regole); è scritto fra le anomalie.

## Segnale
1. «Giorni di scambio» delle finestre: i giorni dal lunedì al venerdì senza 25 dicembre e 1 gennaio, uguali per tutte le valute.
2. La data di riferimento è il giovedì della settimana prima; il valore è l'ultimo datato fino a quel giorno e vecchio al massimo 7 giorni di calendario. Il valore di partenza della finestra è quello 21, 63 o 252 giorni di scambio prima, con la stessa regola.
3. Una valuta senza uno dei valori che la versione usa esce da tutte le finestre di quella settimana; media e divisione si fanno sulle altre. Se esce il dollaro, le cinque restano.
4. Per ogni finestra: variazione meno media delle sei, divisa per la somma dei valori assoluti delle sei. La versione A fa la media dei tre pesi. Poi le cinque posizioni (senza il dollaro) si scalano a somma dei valori assoluti 4 volte il conto.

## Ordini
5. Prezzo: apertura del primo minuto fra le 10:00 e le 10:14 di New York. Se manca, la coppia resta com'era (anche se la posizione andava chiusa).
6. Il conto usato per la grandezza delle posizioni è valutato alle 10:00, prima degli ordini.
7. Se con una posizione bloccata il totale supera 5 volte il conto, si riducono le altre fino a 5.
8. Il 31 dicembre 2024 si conta la spesa di chiusura di tutto quello che è aperto (prudente).
9. La posizione è una quantità della valuta diversa dal dollaro, valutata in dollari (per yen e corona: l'inverso della coppia), come dati.guadagno.
10. Le notti del 25 dicembre e del 1 gennaio (se feriali) si contano e si sommano al giorno dopo.
11. Notizie forti alle 10:00: spesa per 3 il primo giorno lavorativo del mese (regole) e, per prudenza, anche il terzo (indice dei servizi). «Lavorativo» sia contando le feste americane sia no: basta che uno dei due modi lo dica. Nessuna riunione di banca centrale cade alle 10:00 di New York di lunedì.
12. La differenza doppia è un conto di contorno, non una versione.
13. Le condizioni di contorno sulla lira e su USDCAD non si applicano (le coppie non ci sono).

## Dove sta ciascuna spesa di forex/README.md (calcola.py)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | metà di spese.differenza su ogni ordine, sul valore scambiato |
| Ricarico dell'intermediario | già dentro spese.differenza |
| Scarto di ogni ordine | spese.scarto su ogni ordine |
| Notizie forti | differenza e scarto per 3 nei giorni del punto 11 |
| Interessi della notte e margine | spese.notte per ogni giorno feriale sul valore alle 17:00, mercoledì tripla |
| Ordini in attesa, stop | non ce ne sono |
