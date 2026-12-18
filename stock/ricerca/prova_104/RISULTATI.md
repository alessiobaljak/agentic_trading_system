# Prova 104: l'effetto Luna (SPY e IWM). Risultati, 18 dicembre 2026
**Cosa può sbagliare**: (1) costi letti nel modo prudente (0,05% + scarto per lato, come la 102) mentre le prove 83-84 usavano 0,01%: con 0,01% la V1 passa da Sharpe 0,22 a 0,32, t 1,09, comunque non promettente; (2) lune senza i 14 termini planetari di Meeus (errore sotto 1 minuto, test su 5 lune nuove e 2 piene del 2000 entro 1 ora, prime lune 2016 giuste); (3) apertura dello SPY corretta per i dividendi con AdjClose/Close, IWM da Alpaca (fonti diverse); (4) V5 letta a 100% lungo / 100% corto.
Regole: `REGOLE.md` (HEAD cb1f38f); letture in `VERIFICA.md`; codice `prova.py`; registro `varianti.csv` (6 righe, copia in `risultati/`); test `test_prova104_regole.py` (3 passati). Seme 7. Dati 2016-2024, 2.263 giorni di rendimento, nessun dato dal 2025.
**Esito: nessuna variante è promettente.** Il segnale è al contrario di quello dello studio: lo SPY rende 4,3 punti base al giorno dentro la finestra A e 7,8 fuori (oltre i contanti 3,5 contro 7,0).

| Variante | Sharpe oltre contanti | Annuo oltre contanti | Discesa | Anni negativi | t robusto | Prob. sconto N=6 (N=24 / N=104) | Prob. batte SPY | Costo per ordine |
|---|---|---|---|---|---|---|---|---|
| V1 SPY in A | 0,22 | +1,9% | -27% | 2018, 2022 | 0,74 | 0,20 (0,05 / 0,01) | 0,04 | 0,061% |
| V2 SPY in B (contrario) | **0,57** | +6,9% | -22% | 2022 | 1,92 | 0,58 (0,29 / 0,12) | 0,29 | 0,061% |
| V3 7 giorni attorno alla nuova | -0,05 | -1,0% | -30% | 2016, 2018, 2020, 2022 | -0,16 | 0,05 | 0,01 | 0,061% |
| V4 IWM in A | -0,02 | -1,5% | -37% | 2018, 2021, 2022 | -0,06 | 0,06 | 0,01 | 0,071% |
| V5 lungo-corto | -0,48 | -9,6% | -66% | 7 anni su 9 | -1,58 | 0,00 | 0,00 | 0,122% |
| SPY tenuto | 0,74 | +12,4% | -34% | nessuno | | | | |
| V6 controllo (1.000 sfasamenti) | mediana 0,38; 90° perc. 0,60; 95° perc. 0,62 | | | | | | | |

* V1 sta al 12° percentile del controllo (serve sopra il 95°): non c'è nessun effetto della fase. V2 e V1 contano tutte e due: nessuna delle due passa.
* Operazioni: 222 per variante (223 la V3), circa 25 l'anno. Prestito del corto della V5: con 0% Sharpe -0,45, con 3% -0,53 (non cambia la conclusione).
* Accanto (senza giudicare): V1 correlata 0,67 con lo SPY, 0,01 con la V1 della 88, 0,51 con la V1 della 102. Anni 2018 / 2020 / 2022 (composto oltre i contanti): V1 -15% / -2% / -10%; V2 +7% / +17% / -14%; SPY -6% / +18% / -20%. Quota a mercato: V1 e V2 50%, V3 35%.
* Famiglia «calendario lunare»: nessun caso da riaprire; la V2 è solo il rovescio della V1 e resta sotto lo SPY (Sharpe 0,57 contro 0,74).
Altri file: `risultati/varianti.json`, `rendimenti_giornalieri.csv`, `controllo_a_caso.csv`, `controllo_dati.md`.

## Letture delle regole che ho dovuto scegliere
Costi prudenti come la 102 (non quelli reali delle 83-84); giorno non di borsa = prima riga di borsa dopo; V3 dentro dall'apertura di N-3 a quella di N+4; V5 100%/100%; ΔT 69 s; N «tutte» = 104 e «vicine» = 24 (stima mia del conto); sfasamento uguale per nuove e piene; calendario di borsa dal settembre 2015 usato solo per le date (stato al 4/1/2016); rendimenti dal 5/1/2016. Il file `chiuso_fred_DTB3.csv` citato nelle regole non l'ho usato: i contanti vengono da `contanti_giornalieri`. Storia di git non apribile dall'area azioni: data del commit delle regole non letta.
