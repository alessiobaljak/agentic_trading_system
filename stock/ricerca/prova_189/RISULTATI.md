# Prova 189 (misura): quanto dipende dal caso la strategia della notte (176 V2). Risultati

Regole: `REGOLE.md` (26/12/2026, prima di ogni calcolo). Codice: `misura.py`. Numeri: `risultati/misure.csv`, `serie.csv.gz`, `tempo.json`. Solo 2018-2024; 10.000 $, azioni intere,
leva 1, 0,01% di scarto per lato, interessi compresi. SPY degli stessi giorni: 13,6% l'anno, discesa −33,8%.

## Controlli: superati
Righe ricostruite identiche alla tavola (2.527.660); i modelli salvati danno le stesse previsioni (differenza 0) e lo stesso conto (30,4%, −8,6%).

## A. Altri semi
| | Annuo (minimo / mediana / massimo) | Discesa | Anno peggiore |
|---|---|---|---|
| 10 gruppi da 5 modelli | **29,0% / 29,6% / 30,6%** | −8,6% / −8,0% / −7,4% | +0,1% / +1,6% / +4,2% |
| 50 modelli da soli | 26,8% / 29,3% / 31,3% | −9,5% / −7,6% / −5,8% | −1,2% / +2,8% / +5,9% |
| 25 insieme (due gruppi) | 29,5% e 30,8% | −7,9% e −8,3% | |
| 50 insieme | 30,1% | −8,0% | +1,9% |

Tutti e 50 i modelli, anche presi da soli, stanno sopra lo SPY. Il caso del sorteggio vale circa ±1 punto.

## B. Da cosa vive (gli stessi 5 semi senza una famiglia di dati; differenza da 29,0%)
Rendimenti recenti −4,9; notti passate −3,9; calendario (giorno e ore fino alla riapertura) −3,7; ultima ora −1,2; giorni passati −1,1; prezzo −0,6; carattere del titolo +0,2.
Nessuna famiglia da sola regge la strategia: senza la più importante resta il 24,1%. I dati dell'ultima ora, i più difficili dal vivo, contano poco.

## C. Il tempo
5.000 ricampionamenti a blocchi di 20 notti sui 50 insieme: annuo fra **20,7% e 41,2%** (dal 5° al 95° percentile), vantaggio sullo SPY fra +0,9 e +33,7 punti, sopra lo SPY nel **96%** dei casi.

## Accanto (non previsto dalle regole, fatto dopo aver visto gli anni)
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| 50 insieme | +1,9 | +13,1 | **+96,7** | **+53,8** | +20,3 | +20,6 | +24,6 |
| SPY | −5,6 | +32,3 | +15,7 | +31,2 | −19,0 | +26,0 | +25,6 |

**Circa il 60% del guadagno (somma dei logaritmi) viene da due anni, il 2020 e il 2021.** Senza il 2020: 21,5% contro 13,2%; senza 2020 e 2021: 15,9% contro 9,9%. Dieci gruppi su dieci perdono dallo SPY nel 2019 e nel 2023, quattro su dieci
nel 2024: la strategia batte lo SPY soprattutto quando la borsa si agita o scende. (I giorni dello SPY sono contati da una chiusura alla successiva, come le notti: i suoi anni sono spostati di una seduta.)

## Lettura fissata
1. **Numero da usare per il 2018-2024: 29,6% (fra 29,0% e 30,6%)**, con la discesa −8,0%. Per un anno normale, senza un 2020 o un 2021, circa 16%. (Senza commissioni: con quelle vere delle aste circa 5%, misura 193.)
2. Nessun gruppo sotto lo SPY: **non è fragile** rispetto al sorteggio.
3. Gennaio: larghezza dei gruppi 1,6 punti (soglia 5) e 50 insieme +0,5 punti (soglia 1): **si resta con 5 semi**.
4. Il 2025-2026 non è stato riguardato.

## Corregge
La frase «il numero vero della 176 va letto come 25-30%» scritta dopo la 187 bis: togliere o aggiungere colonne sposta il numero di 4-5 punti, il sorteggio di 1. La stima scritta prima (24-32%) era più larga del vero.
