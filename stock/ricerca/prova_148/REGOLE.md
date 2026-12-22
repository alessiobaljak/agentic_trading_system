# Prova 148: seguire gli attivisti dentro i fondi chiusi (modulo 13D), regole scritte prima, 22 dicembre 2026

## Perché
Un fondo chiuso quota sotto il valore di quello che possiede; un attivista che supera il 5% spinge per chiuderlo, aprirlo o ricomprare le quote, e lo sconto in media si dimezza (Bradley, Brav, Goldstein e Jiang 2010, Journal of Financial Economics 95, «Activist arbitrage», campione 1988-2003: pubblicato prima del nostro periodo). La 71 comprava lo sconto senza attivista; la 27 guardava i 13D sulle società, non sui fondi.

## Dati e primo passo
* Indici EDGAR (gratis, con ora di accettazione): primo `SC 13D` (non le modifiche) 2016-2024 il cui soggetto è un fondo chiuso registrato (deposita `N-2` o `N-CSR` e `N-CEN` di tipo N-2).
* Simboli, anche dei fondi spariti: i file «fails» della prova 144 (nome e CUSIP, prezzo di conferma). Copertura prima di ogni guadagno: sotto l'80% «non misurabile»; almeno 60 eventi, se no «non misurabile».
* Prezzi Alpaca rettificati e grezzi.

## Regole
Ingresso all'apertura del giorno dopo l'accettazione; una posizione per fondo ogni 252 giorni; si vende dopo 126 sedute o all'ultimo prezzo se il fondo sparisce. Peso per evento min(5%, quota della parte / numero di eventi aperti). Costi 0,05% per lato e scarto 0,10%.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SSO 50% + eventi fino al 50%; contanti per la parte libera |
| V2 | solo eventi, coperti con SPY e AGG per il peso stimato sui 252 giorni prima |
| V3 | solo eventi senza copertura |
| V4 | come V1 con tenuta 252 sedute |
| V5 | SPY 100% più eventi fino al 50% a debito |
| V6 | controllo: come V1 con ingresso 120 sedute prima |

Versione **fissata ora** per il periodo chiuso: **V1**.

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
