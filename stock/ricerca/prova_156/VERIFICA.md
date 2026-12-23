# Prova 156: controlli (23 dicembre 2026)

## Dati, controllati prima di ogni rendimento (`verifica_dati.py`, `risultati/dati_*.csv`)
* 23 fondi su 23 scaricati dallo State Street; 89.947 valori della quota, nessun doppione, 1 vuoto o zero, 1 seduta senza valore (nessuna nel 2016-2024). Storia dal 2007 al 2013 secondo il fondo (SRLN dal 4/2013).
* 42 simboli di prezzo su Yahoo (23 fondi, 18 coppie, SPY): nessuna seduta mancante, nessun prezzo vuoto.
* Alpaca 2016-2024 contro Yahoo: 94.151 giorni comuni, differenza di chiusura oltre 0,5% in 28, oltre 2% in 6, massima 5,9% (un giorno di SPLB).
* Frazionamenti: 10 fra i fondi, tutti fino al 2024; in nessuno lo scarto salta (resta entro 0,4% prima e dopo). Nessun frazionamento dopo il 2024.
* Scarti oltre il 30%: nessuno. Oltre 8%: 22 giorni (2008-2009, marzo 2020, FLRN 17/1/2012). Salti oltre 5 punti in un giorno: 30, nessuno in un frazionamento (2008-2009, marzo 2020, FLRN 2012).
* Giorni con scambi zero su Yahoo (prezzo fermo): TIPX 236, ICVT 116, SPMB 65, FLRN 53, SPTL 46 e altri; nessuna entrata di V1 cade in uno di questi.
* Prestito oggi (Alpaca, letto il 23/12/2026): **non** facili da prestare BKLN, IGOV, MUB, PFF, SUB, VCIT fra le coppie; le prove li vendono lo stesso (le regole chiedono solo il controllo). Il passato non è noto. IGOV fa da coppia a BWX, BWZ, IBND (145 entrate di V1), EBND usa EMLC, WIP usa TIP.
* Limite: il file del valore della quota è quello di oggi; non si sa se il fornitore ha corretto valori passati, né a che ora uscivano allora.

## Verifiche automatiche (`verifiche_prova156.py`, tutte passate)
* 108 file senza date oltre il 31/12/2024.
* Nessuno sguardo avanti: stravolti prezzi e valori dopo 5 date diverse, segnali, entrate e uscite prima non cambiano (tutte le varianti).
* Posti, tenuta massima, soglia e una sola posizione per fondo rispettati.
* Il motore senza operazioni rende come lo SPY.
* Un'operazione rifatta da capo dai file (WIP contro TIP, 17-19/6/2019): segnale e conto giornaliero identici al programma entro 1e-12, con e senza costi.

## Cose successe durante il lavoro
* Il primo scarico è stato interrotto dal limite di tempo e aveva lasciato vuoto `yahoo_SPY.csv`: cancellato e riscaricato. Nessun calcolo su quel file.
* Il controllo con `git log` che le regole siano salvate non si è potuto fare (storia chiusa per l'area): ci si affida al salvataggio 74de0c5 indicato dal brief.
* Un solo giro di calcolo (giro 1): nessuna regola o programma cambiato dopo aver visto i numeri. `scarto_medio.json` (quanto scarto resta all'entrata) è una descrizione aggiunta dopo i risultati, non entra nella lettura.
