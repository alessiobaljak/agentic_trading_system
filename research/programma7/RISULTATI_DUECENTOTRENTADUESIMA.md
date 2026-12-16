# Risultati della prova 232 (GR: la parte del funding di Gate che Binance non spiega)

## Riepilogo
**Fermata dal cancello 0 per tutte e tre le varianti, prima di ogni rendimento.** Nessun dato dopo il 31 dicembre 2024.

## La prova come è scritta
`DUECENTOTRENTADUESIMA.md` (commit 423cd81): e = g − (α + β b), retta fra le monete giorno per giorno, long il quinto con e più alto; tutto il resto come la 231.

## Implementazione
`duecentotrentaduesima.py` (importa `duecentotrentunesima.py` senza modificarlo). Il codice dei rendimenti, dei controlli, dell'esame e delle compagne è scritto ma non eseguito. Nessun file `settimane_*.csv.gz` (nessuna serie calcolata).

## Varianti provate
Nessuna calcolata. Registro: `research/trials/duecentotrentaduesima.csv` (cancello e «non_calcolata» per A, B, C).

## Risultati: cancello 0 (`risultati_duecentotrentaduesima/cancello0.json`)
| | A | B | C |
|---|---|---|---|
| quota long stesso lato G1 / F5 (limite 35%) | 56,7% / 50,7% | 55,9% / 54,3% | 49,5% / 49,9% |
| quota short G1 / F5 | 34,1% / 28,8% | 33,4% / 30,8% | 30,3% / 28,1% |
| correlazione per rango con il punteggio di F5 (limite +0,30) | +0,35 | +0,35 | +0,25 |
| con rendimento 7 / 28 giorni | −0,05 / −0,04 | −0,05 / −0,04 | −0,02 / −0,05 |
| correlazione per rango e–b | −0,35 | −0,35 | −0,32 |
| esito | si ferma (quota e F5) | si ferma (quota e F5) | si ferma (quota) |

## Anomalie
La correlazione per rango fra e e b è −0,35, non «vicina a 0»: la retta toglie la parte lineare, non quella per rango (le code di b sono molto più larghe del centro). Per questo il residuo resta legato al punteggio di F5.

## Chiuso prima del calcolo
Le letture del punto 3 della 231 valgono qui. Retta stimata sulle monete con il segnale della 231 nel giorno (almeno 3, con b non costante); e arrotondato a 12 decimali; poi si restringe l'insieme alle monete con e finito. Cancello come nella 231 (quota sulla media dei giorni).

## Domande aperte
Vedi il rapporto alla sessione principale.
