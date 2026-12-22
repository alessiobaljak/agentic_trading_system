# Prova 137: l'oro di notte, regole scritte prima, 22 dicembre 2026

## Perché
Blose, Gondhalekar e Kort 2018, «Overnight versus day returns in gold and gold related assets», Journal of Economics and Finance 42: rendimenti di notte positivi e di giorno negativi su oro, fondi e minerarie (Blose e Gondhalekar 2014, Applied Economics Letters). Domanda asiatica di notte, vendite di chi copre produzione e riserve attorno al fissaggio di Londra di giorno. L'oro spesso regge quando la borsa scende. Mai provata (la 1, la 59 e la 84 sono di notte sulle azioni); era in coda dal 19 dicembre. Dichiarato: ogni notte sono due ordini, i costi possono mangiare tutto (come la 1).

## Primo passo: controllo dei dati
GLD (e IAU come controllo) da Yahoo, apertura e chiusura dal 2004; confronto delle aperture 2016-2024 con Alpaca (differenze oltre 0,2% contate). Distribuzioni nulle, frazionamenti controllati.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | GLD dalla chiusura all'apertura al 100%, contanti di giorno |
| V2 | come V1 al 200% |
| V3 | GLD lungo di notte e corto di giorno, 100% |
| V4 | SPY 100% sempre, più GLD 100% solo di notte (debito di notte al 6,75%) |
| V5 | SPY 100% sempre, più GLD 100% di notte solo se lo SPY ha chiuso sotto la media a 200 giorni |
| V6 | confronto senza orari: SPY 100% più GLD 50% sempre tenuto, ribilancio al mese |

Controllo: la sola gamba di giorno. Costo base 0,02% per lato; accanto 0 (aste, che sul demo oggi scadono) e 0,005%; si scrive il costo di pareggio. Giudizio 2016-2024; 2005-2015 solo informazione. Versione **fissata ora** per il periodo chiuso: **V4**.

## Periodo, esame, costi, consegne (uguali per le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
