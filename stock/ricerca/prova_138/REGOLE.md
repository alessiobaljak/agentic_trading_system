# Prova 138: la fine del blocco delle vendite dopo la quotazione (180 giorni), regole scritte prima, 22 dicembre 2026

## Perché
Field e Hanka 2001, «The Expiration of IPO Share Lockups», Journal of Finance; Ofek e Richardson 2000: alla scadenza del blocco soci e fondi vendono per forza o per scelta e il prezzo scende (circa -1,5% in tre giorni, di più nelle società con fondi di rischio). In coda dal 19 dicembre; il dato c'è (data della prima barra), quindi si prova. La 114 (25° giorno) non ha trovato nulla; la 7 ha trovato il prestito difficile.

## Primo passo: controllo dei dati
Alpaca, anche uscite: quotazione nuova = prima barra dopo il 1/7/2016, società ordinaria. Escludere fondi, SPAC e unità, passaggi da altri mercati, cambi di simbolo e scissioni riconoscibili; controllare a mano 50 casi a caso e scrivere quanti sono quotazioni vere (serve almeno l'80%). La scadenza vera sta nei documenti SEC (bloccati): si assume 180 giorni di calendario, errore dichiarato. Il segno di prestabilità di oggi **non** si usa come filtro (sarebbe guardare avanti): si riporta a parte.

## Regole
Universo al giorno del segnale: prezzo almeno 5 $, controvalore mediano almeno 5 milioni di $. E = primo giorno di borsa da 180 giorni dopo il debutto. Ogni evento 5% del conto venduto allo scoperto, al massimo 20 insieme, coperto con IWM lungo per lo stesso valore. Prestito 3% base, controlli 10% e 30%.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | corto da E-5 a E+10 (giorni di borsa, alle chiusure) |
| V2 | corto da E-1 a E+3 |
| V3 | corto da E-20 a E |
| V4 | come V1, solo i titoli saliti dalla prima chiusura |
| V5 | SPY 100% più V1 |
| V6 | SPY 100% più V4 |

Controllo: stesse società, giorno a caso fra il 60° e il 400° dal debutto, fuori da E ±30 (1.000 volte). Giudizio 2017-2024. Versione **fissata ora** per il periodo chiuso: **V1**.

## Periodo, esame, costi, consegne (uguali per le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
