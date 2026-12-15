# Prova 71 risultati (15 dicembre 2026): sopravvissuti: LIMITE SUPERIORE (0 dei 229 fondi usciti o con simbolo riusato hanno il NAV su Yahoo)
Regole `REGOLE.md` (commit 8ddff89), letture in `VERIFICA.md`. Yahoo fino al 30/12/2024; 245 fondi tenuti su 1.931 candidati (1.655 senza NAV; 262 con NAV da 500 giorni). Registro `varianti.csv`: 6 varianti, 0 fallite.
Esame: Sharpe oltre i contanti, t robusto, sconto N=8 (accanto N=6 e N=75), anni positivi, confronti (copertura tenuta = variante 6; SPY; paniere non coperto per la 2). **Nessuna variante passa: non promettente.**
| var | oper. | Sharpe | annuo conto / oltre i contanti | discesa | t | p N=8 | anni negativi | p batte copertura (paniere per la 2) / SPY | Sharpe a 0,25% |
|---|---|---|---|---|---|---|---|---|---|
| 1 base | 359 | 0,09 | 2,4% / 0,4% | -26% | 0,27 | 0,30 | 2018 2022 2023 | 0,68 / 0,03 | 0,02 |
| 2 solo lungo | 359 | 0,47 | 7,3% / 5,2% | -34% | 1,42 | 0,72 | 2018 2022 | 0,49 (paniere) / 0,23 | 0,42 |
| 3 Z=-1,5 | 423 | 0,08 | 2,3% / 0,3% | -25% | 0,23 | 0,29 | 2018 2022 2023 | 0,67 / 0,03 | -0,01 |
| 4 sconto -8% | 478 | 0,09 | 2,3% / 0,4% | -25% | 0,25 | 0,30 | 2018 2022 2023 | 0,67 / 0,03 | -0,01 |
| 5 tenuta corta | 554 | 0,20 | 3,4% / 1,4% | -26% | 0,59 | 0,42 | 2018 2021 2022 | 0,78 / 0,06 | 0,09 |
| 6 controllo | 610 | -0,07 | 0,9% / -1,1% | -31% | -0,18 | 0,18 | 2018 2020 2022 2023 | non giudicata | -0,10 |
Migliore per Sharpe: la 2 (solo lungo, 0,47), che è mercato (correlazione 0,66 con lo SPY, non batte il paniere non coperto, Sharpe 0,48); la migliore coperta è la 5 (Sharpe 0,20, t 0,59). SPY tenuto oltre i contanti: Sharpe 0,74. Tenuta media 71 giorni (35 la 5), 11 fondi in media.
Marzo 2020 (20/2-31/3): V1 -11,3%, V2 -15,7%, V6 -20,3%, SPY -23,4%; aprile-giugno V1 +8,4%. 2022: V1 -6,4% (aprile -3,8%, novembre +6,5%). 2018: V1 -6,0% (dicembre -1,9%).
Scomposizione annua V1 (punti del conto): fondo +7,9 (NAV -1,0, sconto +8,9), copertura -5,0, costi -0,8, interessi +0,7. Il rientro dello sconto c'è (+4,0% lordo a operazione) ma la copertura (SPY e AGG) ne toglie gran parte; 149 fondi su 245 sono «altro» (NAV poco spiegato da SPY e AGG), 86 azioni, 10 obbligazioni.
Costi (Sharpe V1): scarto 0,05% 0,11; 0,10% 0,09; 0,20% 0,04; 0,25% 0,02; scarti raddoppiati 0,04. Il costo non decide: il segnale coperto è debole già lordo. Con 0,25% anche V3 e V4 vanno a -0,01.
Anomalie: nessuna di motore; NAV su Yahoo per sole 263 serie; 15 serie X…X non sono il NAV del fondo (sconto fuori ±60% sempre) e sono scartate; beta verso AGG spesso al limite del taglio (collinearità con SPY, come scritto).
Varianti non previste proposte (non eseguite): copertura solo con SPY; solo fondi con R² del NAV sopra 0,5; NAV con data certa a pagamento per includere i fondi usciti.
