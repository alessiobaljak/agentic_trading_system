# Prova 150: le società dell'elettricità e del gas come spia del rischio, regole scritte prima, 22 dicembre 2026

## Perché
Quando nelle ultime 4 settimane i titoli difensivi (XLU) battono il mercato, chi compra sta riducendo il rischio: la settimana dopo la volatilità è più alta. Invece di uscire si passa a XLU (Bilello e Gayed 2014, «An Intermarket Approach to Beta Rotation», premio Dow 2014; blogs.cfainstitute.org/?p=9941). **Pubblicata nel 2014: tutto il 2016-2024 è fuori dal campione.** La 82 usava sei settori per la quota dello SPY, senza i servizi pubblici. Una replica di terzi (CXO Advisory) trova il vantaggio fragile: probabilità bassa.

## Dati
XLU e SPY rettificati di Alpaca o Yahoo (già in `ricerca/dati`), SSO.

## Regole
All'ultima seduta della settimana (prezzi di chiusura): R = (XLU/SPY oggi) / (XLU/SPY di 20 sedute prima) − 1. Ordine all'apertura della seduta dopo, per tutta la settimana. Costi 0,02% per lato su SPY, 0,05% su XLU e SSO.

## Varianti (6)
| V | R > 0 | R ≤ 0 |
|---|---|---|
| V1 | XLU 100% | SPY 100% |
| V2 | XLU 100% | SSO 75% |
| V3 | XLU 150% (debito) | SPY 150% |
| V4 | SPY 50% + XLU 50% | SPY 100% |
| V5 | XLU 100% | SPY 100%, con R a 13 sedute |
| V6 | controllo: V1 col segnale invertito | |

Versione **fissata ora** per il periodo chiuso: **V1**.

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
