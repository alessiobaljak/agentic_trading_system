# Risultati della prova 245: F5 senza le monete a rischio di grande mossa

Solo sviluppo, 2 gennaio 2023 - 29 dicembre 2024 (104 settimane). Regole: `DUECENTOQUARANTACINQUESIMA.md` (16df908). Codice: `duecentoquarantacinquesima.py` (non committato); probabilità della 242 A importate dal codice della 242 senza cambiarlo. Registro: `research/trials/duecentoquarantacinquesima.csv`. Serie: `risultati_duecentoquarantacinquesima/settimane_A/B/C.csv.gz`, `esame.json`.

### Riepilogo
Nessuna variante passa: tutte e tre peggiorano F5 (Sharpe -0,45, -0,17, -0,11) e stanno sotto il 95° percentile del caso (circa 2,0). Togliere le monete a rischio non toglie perdite dalle 10 settimane peggiori di F5.

### Risultati (F5 ricalcolata con lo stesso motore sulle stesse settimane: +150,3%, discesa -26,7%, Sharpe 1,79)
| | composto | discesa | Sharpe | guadagno Sharpe | 10 peggiori di F5: somma (F5 -0,63) | caso p95 | esame |
|---|---|---|---|---|---|---|---|
| A | +96,1% | -25,0% | 1,33 | -0,45 | -0,63 (tolto 0,00) | 2,05 | non promettente (t 1,59, prob. 0,39) |
| B | +129,0% | -25,0% | 1,61 | -0,17 | -0,62 (+0,00) | 2,03 | non promettente (t 1,88, prob. 0,52) |
| C | +125,0% | -21,6% | 1,67 | -0,11 | -0,57 (+0,05) | 1,99 | non promettente (t 1,92, prob. 0,54) |
Criterio 1 (Sharpe +0,10 e discesa non più profonda): nessuna. Criterio 2 (sopra il caso): nessuna. Monete a rischio: circa il 10% delle monete di F5 con la probabilità (valore medio nel file `esame.json`).

### Anomalie
La F5 ricalcolata non coincide con la serie salvata `risultati_ventiquattresima/settimane_F5.csv.gz` (differenza massima per settimana 0,079; Sharpe 1,79 contro 1,75, discesa -26,7% contro -31,0%): uso la ricalcolata per confronto coerente; non ho indagato la causa (banda partita dal primo lunedì del pannello e ordini a limite del motore 231, probabili).

### Letture scelte
1. Universo = monete di F5 del lunedì con la probabilità; 10% arrotondato al più vicino, almeno 1.
2. Le monete a rischio si tolgono dai pesi di F5 già calcolati (la banda non si rifà); poi ogni lato riportato alla somma di prima (A e B); C moltiplica per 0,5 senza riportare.
3. Settimane peggiori = le 10 più negative di F5; «quanto ne toglie» = somma della variante meno somma di F5 su quelle settimane.
4. Caso: stesso numero di monete a rischio scelte a caso fra l'universo di F5 del lunedì, 200 giri (semi 245+i), per ogni variante, Sharpe.
