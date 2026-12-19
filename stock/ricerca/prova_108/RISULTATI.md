# Prova 108: rotazione con la leva (SPY sopra la media a 200 giorni), 2016-2024 (dati 2015 solo per la media)
**Cosa può sbagliare**: (1) lo SPY tenuto fa Sharpe 0,73 oltre i contanti e le regole chiedono di batterlo: la differenza è nel rumore (probabilità di batterlo ~0,5); (2) il 2018 e il 2022 sono negativi per ogni variante, il filtro entra tardi (cambi 5 l'anno, ritardo della media); (3) SSO/SPXL da Yahoo sono prezzi aggiustati: errori di aggiustamento non verificati oltre la correlazione 0,9926 SPXL~UPRO; (4) N «tutte» = 107 (lettura mia); (5) lo stato iniziale della banda (V5) parte da spento nel 1993: lettura mia; (6) il controllo a caso sposta lo stato in cerchio: l'esito dipende da dove cade il 2022.
Fonte regole: `REGOLE.md` (951b648). Codice `prova.py`, test `test_prova108_regole.py` (6 passati), registro `varianti.csv` (7 righe), numeri in `risultati/risultati.json`. Seme 108. Non committato.
SPY tenuto 2016-2024 oltre i contanti: Sharpe 0,734, annuo 12,2%, discesa -33,8%. SSO tenuto Sharpe 0,69, SPXL tenuto 0,69 (anni 2018 e 2022 negativi).
| Var | Sharpe oltre contanti | annuo oltre | discesa | t robusto | anni negativi | p (N=7 / 10 / 107) | batte SPY | cambi/anno | costo/anno | esito |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 SSO/contanti | 0,731 | 15,7% | -37% | 2,25 | 2018, 2022 | 0,97 / 0,97 / 0,96 | 0,50 | 5,2 | 0,37% | non passa |
| V2 SPXL/contanti | 0,743 | 22,2% | -51% | 2,29 | 2018, 2022 | 0,98 / 0,97 / 0,96 | 0,51 | 5,2 | 0,37% | non passa |
| V3 SSO/IEF | 0,694 | 14,9% | -44% | 2,12 | 2018, 2022 | 0,97 / 0,96 / 0,95 | 0,45 | 5,3 | 0,69% | non passa |
| V4 SPXL/IEF | 0,719 | 21,3% | -56% | 2,21 | 2018, 2022 | 0,97 / 0,97 / 0,96 | 0,48 | 5,3 | 0,69% | non passa |
| V5 SSO banda 1% | 0,630 | 13,2% | -46% | 1,80 | 2018, 2022 | 0,94 / 0,94 / 0,92 | 0,39 | 3,0 | 0,21% | non passa |
| V6 SPY/contanti | 0,769 | 8,9% | -20% | 2,37 | 2018, 2022 | 0,98 / 0,98 / 0,97 | 0,54 | 5,2 | 0,31% | non passa |
Controllo a caso (V7, 1000 sfasamenti): mediana 0,60, 95° percentile 0,81; la V1 (0,73) sta al rango 0,85: **sotto il 95°**. V6 (senza leva) ha Sharpe più alto della V1: la leva non aggiunge. Scarto raddoppiato: Sharpe quasi uguale (V1 0,73, V2 0,74, V5 0,63). Correlazione con SPY (oltre i contanti) 0,63-0,69.
Anni per la V1 (composto oltre contanti): 2018 -11% (SPY -6%), 2020 +9% (SPY +18%), 2022 -26% (SPY -20%); V2: -19%, +8%, -37%.
Seconda storia (solo riportata): V1 2007-2015 Sharpe 0,33 contro SPY 0,36, anni negativi 2007, 2008, 2010, 2011, 2015; V2 2009-2015 Sharpe 0,60 contro SPY 0,86, anni negativi 2010, 2011, 2015.
**Esito secondo le regole: non promettente (nessuna variante passa: anni negativi, t robusto sotto 3, nessuna batte lo SPY con probabilità 0,80; V1 sotto il controllo; V6 meglio della V1). Il 2025-2026 non è stato aperto.**
