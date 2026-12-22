# Prova 149: le società di biotecnologia che valgono in borsa meno della loro cassa, regole scritte prima, 22 dicembre 2026

## Perché
Dopo una sperimentazione fallita i fondi vendono perché la società non rientra più nel loro mandato; il prezzo scende sotto la cassa al netto dei debiti, e spesso arrivano attivisti, liquidazione o fusione (idea classica di Graham sulle società sotto il capitale circolante netto; Oppenheimer 1986, Financial Analysts Journal). Mai provata (22 e 46 usano utili e fattori, non la cassa contro il valore di borsa). Evento raro prima del 2021: il giudizio si legge anche sul solo 2022-2024.

## Dati e primo passo
* `data.sec.gov` companyfacts (gratis, ogni valore con la data di deposito `filed`): cassa, investimenti a breve, passività totali, azioni in circolazione (`dei:EntityCommonStockSharesOutstanding`); codici di settore 2834, 2835, 2836, 8731.
* Simboli, anche delle uscite: file «fails» della prova 144. Copertura sotto l'80%: «non misurabile». Prezzi Alpaca grezzi e rettificati.

## Regole
All'ultima seduta del mese: valore di borsa (prezzo grezzo × azioni) sotto 0,75 volte (cassa + investimenti − passività) dell'ultimo bilancio depositato da non più di 120 giorni; prezzo almeno 1 $; volume medio di 20 giorni almeno 200.000 $. Ingresso all'apertura dopo, tenuta 252 sedute o fino all'uscita dalla borsa; una posizione per società; peso min(3%, quota della parte / n). Costi 0,05% di commissione e 0,25% di scarto per lato.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SSO 50% + paniere fino al 50% |
| V2 | paniere coperto con XBI corto per beta |
| V3 | solo paniere |
| V4 | V1 con soglia 0,5 volte |
| V5 | V1 con tenuta 126 sedute |
| V6 | controllo: stesso settore con valore di borsa fra 1 e 2 volte la cassa netta |

Versione **fissata ora** per il periodo chiuso: **V1**. Sbilancio dichiarato: si sa che nel 2022-2024 ci sono stati molti casi.

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
