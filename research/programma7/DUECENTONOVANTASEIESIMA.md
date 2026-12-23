# Prova 296 (SC): F5 e G1 si sarebbero scelte così anche guardando solo il 2021-2024?

Regole della sessione principale del 23 dicembre 2026, **scritte prima di ogni calcolo**. Idea 306 (il proprietario, 23 dicembre 2026: «voglio solo assicurarmi che tutte abbiano
seguito il passaggio di dati 2021 2024 altri anni chiusi, poi apertura 2025 e 2026 e poi paper e che questi risultati siano comparabili»).

## 1. Il perché
F5 (prova 24), G1 (57), G11 (69) e G1 neutra (88) sono state scelte fra ottobre e novembre 2026 guardando insieme tutto il 2021-2026: il periodo chiuso è nato l'11 dicembre. Il loro
2025-2026 quindi non è una conferma pulita. Non si può cancellare quello che si è visto, ma si può controllare **la scelta**: se con i soli dati del 2021-2024 si sarebbe presa la stessa regola,
il guardare il 2025-2026 non ha cambiato niente e i suoi numeri valgono quasi come quelli di un periodo chiuso. Se si sarebbe presa un'altra regola, la scelta era aiutata.

## 2. Cosa si calcola (solo 2021-2024, `research/src/vault.py`)
Il segnale resta quello (meno il funding medio dei giorni prima, fra le 100 monete della settimana). La griglia è fissata qui, attorno alla regola usata, tutte le combinazioni:
* **finestra del funding**: 3, 7 (usata), 14, 30 giorni;
* **banda** (entrata / uscita): 20/20 (nessuna banda), 20/40 (usata), 10/30, 30/50;
* **pesi in ogni lato**: secondo l'inverso della volatilità dei 30 giorni (usati), uguali.
32 regole decise il **lunedì** (F5) e le stesse 32 decise **ogni giorno** (G1). Motore orario della prova 257 al 300% con lo stop del conto vero, ordini limite, spese e funding come nelle prove 275 e
278; i pesi si costruiscono con le funzioni di quelle prove, cambiando solo finestra, banda e pesi. Dal 4 gennaio 2021 al 29 dicembre 2024.

## 3. La scelta
Il criterio di allora: ogni anno positivo, poi lo Sharpe più alto (giorni, base 365). Si scrivono anche il composto e la discesa.
**Lettura scritta prima**, separata per il lunedì e per ogni giorno:
* **la scelta regge** se la regola usata è fra le prime 8 su 32 per Sharpe **e** ha almeno il 90% dello Sharpe della prima;
* **la scelta non regge** se è nella metà bassa (dalla 17 in giù) o sotto il 75% della prima;
* altrimenti **incerta**.
Per G11 e G1 neutra, che sono G1 con una modifica, basta un confronto sulle serie già salvate: Sharpe del 2021-2024 contro quello di G1.

## 4. Controlli
* **Cancello di partenza**: la regola usata del lunedì ridà la base F5 e quella di ogni giorno la base G1 salvate (`risultati_duecentosettantottesima/base_F5_278`, `risultati_duecentosettantacinquesima/base_G1_275`).
* Quanto sono vicine fra loro le regole (minimo, mediana e massimo dello Sharpe; quante hanno ogni anno positivo): se quasi tutte guadagnano, la scelta conta poco.

## 5. Cosa non è
**Nessuna di queste regole si può adottare da qui**: non è una ricerca di una F5 migliore, è un controllo sulla scelta già fatta. Per questo non entra nel conto delle prove (0 varianti), e il periodo
chiuso **non si apre** per le altre regole della griglia. Se una vicina è molto migliore si scrive e basta; provarla sarebbe una prova nuova.

## 6. Consegna
`research/programma7/duecentonovantaseiesima.py`, `RISULTATI_DUECENTONOVANTASEIESIMA.md`, `risultati_duecentonovantaseiesima/tabella.csv` (una riga per regola) e `research/trials/duecentonovantaseiesima.csv`
(tutte le regole). Nessuna serie con i prefissi letti dall'esame. A schermo al massimo 20 righe.
