# Prova 141: la tendenza sui futures messa sopra lo SPY senza debito (SSO più un fondo di tendenza), regole scritte prima, 22 dicembre 2026

## Perché
Hurst, Ooi e Pedersen 2017, «A Century of Evidence on Trend-Following Investing»; Moskowitz, Ooi e Pedersen 2012 (Journal of Financial Economics): la tendenza su azioni, titoli di Stato, valute e materie prime ha guadagnato in molte delle grandi discese delle azioni (vende quello che scende, 2022 compreso). «Return stacking» (Hoffstein, Gordillo e altri; video «Corey Hoffstein - Get Stacked! With Return Stacking», youtube.com/watch?v=rTMkyuh6Ri8, visto solo il titolo nei risultati di ricerca): si tiene il 100% di azioni e si aggiunge sopra una fonte diversa. Qui senza prestito al 6,75%: il 50% in SSO (SPY a leva 2) vale il 100% di SPY e libera metà conto. La 61, 73 e 123 costruivano la tendenza da noi su pochi fondi; un fondo di tendenza sui futures (decine di mercati) non è mai stato usato. Era in coda dal 19 dicembre perché la storia parte dal 2019: la prova 131 ha già accettato uno sviluppo 2019-2024.

## Primo passo: controllo dei dati (prima di ogni rendimento)
Prezzi giornalieri del loro giorno (chiusure di borsa: Alpaca; Yahoo per il controllo) di SPY, SSO, UPRO, DBMF (dal maggio 2019), GLD, BTAL; dividendi e frazionamenti controllati sulle due fonti (differenza annua sotto 0,5 punti, se no fermarsi). Controllo lungo, solo informazione: valore quota giornaliero dei fondi comuni di tendenza AQMIX (dal 2010) e PQTIX (dal 2014), pubblicato nel suo giorno (non si comprano su Alpaca).

## Regole comuni alle varianti
Ribilanciamento all'ultima seduta del mese, ordini eseguiti all'apertura dopo; fra due date i pesi si muovono coi prezzi. Nessun segnale, nessun parametro da scegliere. Prima del maggio 2019 non si usa nessun sostituto di DBMF (niente indici ricostruiti).

## Varianti (6)
| V | Pesi |
|---|---|
| V1 | SSO 50% + DBMF 50% |
| V2 | SSO 50% + DBMF 25% + GLD 25% |
| V3 | SSO 67% + DBMF 33% (azioni circa 134%) |
| V4 | UPRO 33% + DBMF 67% |
| V5 | SSO 50% + DBMF 25% + BTAL 25% |
| V6 | SPY 100% + DBMF 50% a debito (6,75%), per confronto |

Controlli (solo informazione): V1 con la parte DBMF in contanti (quanto viene da SSO); V1 con AQMIX dal 2010 e con PQTIX dal 2014 al posto di DBMF. Versione **fissata ora** per il periodo chiuso: **V1**. Sbilancio dichiarato: DBMF si sceglie sapendo che il 2022 è stato buono per la tendenza; il controllo lungo serve a questo. Giudizio dal 2020 (2019 solo letto).

## Periodo, esame, costi, consegne (come le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.

## Chiarimento della sessione principale (22 dicembre 2026, dopo il controllo dei dati e prima di ogni conto di portafoglio)
Il controllo dei dati ha trovato distribuzioni che mancano ad Alpaca (DBMF 27/12/2019, SPY 18/3/2016) e chiusure di marzo 2020 diverse da
Yahoo (fino a 2,7% su SPY). Il ricercatore ha visto i rendimenti annui dei singoli fondi, non quelli dei portafogli. Si decide:
1. **Fonte principale: Yahoo** (prezzi con i dividendi dentro), come per gli altri fondi dell'area. Alpaca serve solo da controllo.
2. La soglia di 0,5 punti vale per **dividendi e frazionamenti** negli **anni giudicati (2020-2024)**. Non vale per le chiusure diverse.
   Le chiusure diverse si scrivono come limite in `RISULTATI.md`. Accanto, solo come informazione, si riporta V1 calcolata sulle serie di
   Alpaca.
3. **DBMF dal suo inizio**, con la distribuzione del 2019 di Yahoo. Il giudizio parte dal 2020, il primo anno intero.
4. **AQMIX e PQTIX su Yahoo soltanto**: vanno bene, perché sono controlli che non decidono.
