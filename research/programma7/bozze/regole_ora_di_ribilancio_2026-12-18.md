# Bozza (numero da dare) - OR: l'ora del ribilancio cercata in avanti (G1, G11, F5)

Bozza dello scout, 18 dicembre 2026 (08:17), **scritta prima di ogni calcolo**.

## Da dove viene
* Il proprietario (18 dicembre): «il numero esatto lo devi trovare tu». Le prove 257 e 258 hanno cercato il numero sul **guadagno**; qui si cerca
  un'altra cosa: **a che ora del giorno** eseguire il ribilancio. G1 e G11 oggi scambiano alle 00:00 UTC, F5 il lunedì alle 00:00, cioè proprio
  all'ora del primo regolamento del funding e del cambio candela, quando lo scarto di prezzo e le spese vere possono essere diversi.
* Fonte: la microstruttura dei perpetui (costi e volatilità hanno un orologio nelle 24 ore, Admati e Pfleiderer, RFS 1988, per il caso
  generale); nei video cercati (YouTube, 18 dicembre) solo spiegazioni del funding, nessuna regola verificabile. Perché è un'idea vera: se un'ora
  costa meno o ha un funding fresco migliore, il guadagno è senza rischio nuovo. Perché potrebbe essere vuota: l'effetto è piccolo e il segnale
  invecchia di h ore. È una prova breve e la ricerca è in avanti, per non scegliere un'ora fortunata.
* Registro: «ora del giorno» (idea 140) è solo un indicatore sul prezzo; nessuna prova sull'ora dell'esecuzione dei ribilanci.

## Dati, motore, costi
Come la prova 258: motore orario della 257, punti 1-15, G1, G11 e F5 al 300%, giorni dal 4 gennaio 2021 al 29 dicembre 2024. I pesi obiettivo sono
quelli decisi alle 00:00 con i dati fino alle 00:00; **l'unica cosa che cambia è l'ora h (0-23) alla quale si scambia**, al prezzo di apertura
dell'ora h (la candela oraria che apre a h:00). Fino all'ora h la strategia tiene i pesi di ieri; funding e spese come nel motore. F5: lo stesso ma
solo il lunedì.

## La ricerca (griglia fissa) e la prova in avanti
24 ore per 3 strategie = 72 regole per periodo. Per ogni strategia, su un gruppo di anni si sceglie l'ora con il **guadagno composto più alto**
(media del logaritmo sull'ora e le due vicine, circolare; a parità l'ora più vicina alle 00:00), purché la discesa non sia più profonda di quella
con le 00:00. Per ogni anno Y fra 2022, 2023, 2024 l'ora scelta sui giorni 2021…(Y−1) si applica a Y; le tre annate in fila sono la serie in avanti
(3 serie). Si mostra, non decide: il guadagno delle 24 ore sul 2021-2024 e l'ora scelta anno per anno (se salta da un anno all'altro, l'ora
«esatta» non esiste).

## Quando passa (contro la stessa strategia alle 00:00, stesso motore)
1. guadagno composto più alto e Sharpe almeno 0,10 sopra; 2. discesa non più profonda; 3. nessun anno negativo; 4. esame in vigore con le 3 serie in
avanti; 5. differenza settimana per settimana: t con le settimane efficaci almeno 2. Registro delle varianti: 72 righe per scelta.

## Conto e periodo chiuso
Solo sviluppo. Famiglia nuova «ora di esecuzione», 3 serie in avanti. Atteso se riesce: 1-3 punti l'anno, probabilità circa 12% (la più debole
delle tre bozze: costa poco e si scrive per completare «il numero lo trova la ricerca»).
