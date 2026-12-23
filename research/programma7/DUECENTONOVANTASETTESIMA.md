# Prova 297 (TV): la tendenza e il tetto al 50% aiutano anche sulle regole vicine a F5?

Regole della sessione principale del 23 dicembre 2026, **scritte prima di ogni calcolo**. Idea 307.

## 1. Il perché
La prova 296 ha detto che F5 è la prima fra 32 regole vicine sul 2021-2024, ma staccata dalle altre (Sharpe 2,15; le vicine più prossime 1,18-1,75): in parte è fortuna. La candidata per i soldi veri del
4 gennaio è F5 **con la tendenza e il tetto al 50%** (prova 282 B). La domanda che conta per la scelta: il miglioramento della tendenza è una proprietà generale, che si vede su quasi tutte le regole
vicine, o dipende da quel picco?

## 2. Cosa si calcola (solo 2021-2024)
Le stesse 32 regole del lunedì della 296 (finestra del funding 3, 7, 14, 30 giorni; banda 20/20, 20/40, 10/30, 30/50; pesi inversi alla volatilità o uguali), ognuna:
* **senza** niente (già calcolata nella 296, si rilegge);
* **con** la tendenza T1_s della 278 (via le monete contro la media dei 20 giorni, almeno 5 d'accordo per lato) e il tetto del 50% per moneta della 282 B.
Stesso motore, 300%, stop, spese e funding della 296. Con i pesi uguali il filtro redistribuisce il lato in parti uguali fra le monete rimaste.
In più, solo per la regola usata, la tendenza con la media a 10, 15, 25, 30 e 40 giorni (la 20 è quella usata).

## 3. Lettura scritta prima
* **Generale** se la versione con la tendenza ha lo Sharpe più alto **e** il composto più alto in almeno 24 regole su 32, e la differenza mediana di Sharpe è positiva sul 2021-2022 e sul 2023-2024;
* **dipende dal picco** se succede in meno di 16 su 32;
* altrimenti **incerta**.
* Le medie: la tendenza **non dipende dai 20 giorni** se almeno 4 delle altre 5 battono F5 senza tendenza per Sharpe e composto.
Si scrivono anche discesa, numero di stop, monete per lato, e la posizione della candidata fra le 32 con la tendenza.

## 4. Cosa non è
Un controllo di robustezza: nessuna regola si adotta da qui, 0 varianti nel conto, il periodo chiuso non si apre.

## 5. Consegna
`research/programma7/duecentonovantasettesima.py`, `RISULTATI_DUECENTONOVANTASETTESIMA.md`, `risultati_duecentonovantasettesima/tabella.csv`, `research/trials/duecentonovantasettesima.csv` (tutte le righe).
Nessuna serie con i prefissi letti dall'esame. A schermo al massimo 20 righe.
