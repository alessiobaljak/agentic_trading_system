# Prova 41: risultati (2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)

## Riepilogo
Esito secondo l'esame scritto prima: **nessuna variante promettente** (0 su 5). Tutte falliscono «ogni anno positivo»; la V5 manca anche il 0,80 sul battere lo SPY (0,7998).
La migliore è V1 (media dei voti, soglia 0,95): Sharpe 0,87, t robusto 3,78, probabilità con sconto N=32 0,92, probabilità di battere lo SPY 0,87, discesa massima -26,0% (SPY -51,9%),
ma anni negativi 2008 (-6,4%) e 2022 (-19,2%). Rispetto alla 36 sola (Sharpe 0,78, anni negativi 2008, 2018, 2022) corregge il 2018 e peggiora il 2022 (-19,2% contro -10,3%).
Scritto meglio: il voto della struttura a termine toglie un anno negativo e ne aggrava un altro. Voti correlati a 0,21-0,24: poco, ma vengono dallo stesso indice.

## La prova come è scritta
Vedi `REGOLE.md` (commit ced95b7, non verificabile con `git log` per il blocco dell'area): w36 = V1 della 36; voto_S = 1 se VIX/VIX3M < soglia {0,95; 1,00};
media (w36+voto_S)/2 o prodotto; tempi della 36 (deciso alla chiusura di t, vale dal rendimento di t+2); costi 0,02% per lato + SEC; 5 varianti (la 5: ordine all'apertura di t+2).
Esame come la 36 con N = 32, ogni anno positivo, t robusto ≥ 3, probabilità di battere lo SPY ≥ 0,80, discesa minore dello SPY. Scala di tempo: giorni di borsa.

## Implementazione
`prova.py` (importa senza modificare i moduli 34, 36, 001, 018, `vault.py`), `test_prova041_motore.py` (4 test, passati), `VERIFICA.md` (letture scritte prima del calcolo),
`RISULTATI_AUTO.md` (tabelle complete), `risultati/risultati.json` e `risultati/serie_nette.csv.gz`. Codice non committato (commit di base nel registro: HEAD senza modifiche del codice). Seme 0.

## Varianti provate
5 (nessuna fallita): V1 media 0,95; V2 media 1,00; V3 prodotto 0,95; V4 prodotto 1,00; V5 ordine all'apertura. Registro: `varianti.csv` (5 righe, sola aggiunta).
Conti accanto fuori dal registro e dal conto N: la 36 V1 sola, voto_S da solo (0,95 e 1,00, costi della 36), la 34 A 0,95 «lungo o fuori» col suo codice e i suoi costi.

## Risultati (netti)
| variante | Sharpe | annuo comp. | discesa max | t robusto | p sconto N=32 | p batte SPY | anni non positivi | cambi/anno | Sharpe senza costi | costo bp/giorno |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 media 0,95 | 0,87 | 10,3% | -26,0% | 3,78 | 0,92 | 0,87 | 2008, 2022 | 90 | 0,89 | 0,13 |
| V2 media 1,00 | 0,71 | 9,4% | -29,9% | 3,15 | 0,77 | 0,68 | 2008, 2011, 2018, 2022 | 86 | 0,73 | 0,10 |
| V3 prodotto 0,95 | 0,86 | 8,8% | -24,5% | 3,56 | 0,90 | 0,85 | 2008, 2015, 2022 | 68 | 0,90 | 0,20 |
| V4 prodotto 1,00 | 0,58 | 6,8% | -32,9% | 2,44 | 0,56 | 0,46 | 2008, 2011, 2014, 2015, 2018, 2022 | 76 | 0,62 | 0,18 |
| V5 ordine apertura | 0,80 | 11,4% | -31,1% | 3,77 | 0,88 | 0,7998 | 2008, 2022 | 78 | 0,82 | 0,11 |
| accanto: 36 V1 sola | 0,78 | 11,1% | -29,7% | 3,66 | 0,86 | 0,79 | 2008, 2018, 2022 | 78 | 0,80 | 0,11 |
| accanto: voto_S 0,95 solo | 0,80 | 9,0% | -33,3% | 3,26 | 0,85 | 0,78 | 2008, 2015, 2022 | 21 | 0,84 | 0,18 |
| accanto: 34 A 0,95 (suo codice) | 0,82 | 9,2% | -33,2% | 3,34 | 0,86 | 0,81 | 2008, 2015, 2022 | 21 | 0,84 | 0,09 |
SPY tenuto: Sharpe 0,60, annuo 10,6%, discesa -51,9%. La V5 è confrontata con lo SPY apertura-apertura
(discesa -52,5%, Sharpe 0,62); contro lo SPY chiusura-chiusura la sua probabilità sale a 0,82 (conto accanto, non ufficiale).
Anni 2008 / 2018 / 2022 netti: SPY -36,8 / -4,6 / -18,2%. V1 -6,4 / +0,6 / -19,2%. V3 -3,7 / +7,2 / -17,7%. V5 -10,1 / -0,8 / -12,2%. 36 sola -8,1 / -1,1 / -10,3%.

## Variante migliore e sensibilità ai vicini
V1 (0,95) è la migliore per Sharpe e per probabilità. Vicini: soglia 1,00 (V2) scende a 0,71 e 4 anni negativi; il prodotto (V3) tiene 0,86 con 2018 positivo (+7,2%) ma 2015 e 2008 negativi.
La soglia 0,95 è meglio della 1,00 in entrambe le coppie (media 0,87 contro 0,71; prodotto 0,86 contro 0,58): il risultato dipende dalla soglia, quindi non è robusto come famiglia. Il 2008 e il 2022 restano negativi in tutte le varianti.
Confronto con la 36 sola: Sharpe 0,87 contro 0,78, t 3,78 contro 3,66, discesa -26,0% contro -29,7%, ma 2022 molto peggio (-19,2% contro -10,3%). Serie nette V1 e 36 sola correlate a 0,94: poca informazione nuova.
Sull'ordine all'apertura (V5): Sharpe 0,80 contro 0,78 della 36 a chiusura, annuo 11,4%, anni negativi 2008 e 2022 (la 36 ha anche 2018): il momento dell'ordine sposta un po' ma non cambia il quadro.

## Anomalie e possibili errori
* Nessun errore di dati o di motore. Controlli: la 36 V1 ricalcolata dà Sharpe 0,781 (come registrato dalla 36); la 34 A 0,95 ricalcolata dà 0,819 (0,82 come scritto nelle regole).
* La differenza V5/36 è piccola e dipende da una lettura mia (vedi sotto): sorveglia che il confronto con lo SPY apertura-apertura sposta la probabilità da 0,82 a 0,7998 (soglia 0,80): su una lettura diversa del confronto V5 sarebbe sopra 0,80, ma fallirebbe comunque «ogni anno positivo».
* Cambi all'anno altissimi (~90) perché il peso continuo cambia ogni giorno: il costo è piccolo (0,13 bp al giorno) ma è un fatto.
* Non ho potuto verificare con `git log` che REGOLE.md sia committato (blocco dell'area sulla storia di git).

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: la combinazione non risolve il 2008 né il 2022. Se mai, una regola esplicita per la fase di tassi in rialzo del 2022 sarebbe un'idea nuova, non una variante di questa.

## Domande aperte
1. Ordine all'apertura (V5): ho letto «dall'apertura di t+2» come tratto apertura t+2 → apertura t+3, etichettato col giorno finale (shift 3 e rendimento apertura-apertura); il confronto con lo SPY è fatto con lo SPY apertura-apertura. Va bene, o si voleva il confronto con lo SPY chiusura-chiusura (0,82)?
2. Sconto N=32 con V = dispersione di 25 Sharpe (18 della 34 + 2 della 36 + 5 di questa). Con V dei soli 20 o N=100 la V1 resta ≥ 0,80 (0,91 e 0,81): l'esito non cambia.
3. Le anomalie degli anni (2008, 2022) vengono dal fatto che i voti sono lenti nelle crisi lunghe: serve una decisione del proprietario se «ogni anno positivo» resta una condizione dura anche quando il peggiore anno è sempre meno grave dello SPY?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (12 righe): in particolare la 3 e la 4 (variante 5), la 6 (V dell'sconto), la 8 (la 34 ricalcolata), la 9 (correlazioni).
