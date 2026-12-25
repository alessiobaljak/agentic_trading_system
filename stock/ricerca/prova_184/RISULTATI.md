# Prova 184: risultati (25/12/2026). Sviluppo 2/1/2018 - 31/12/2024; il 2025-2026 non è stato letto
**Esito secondo la lettura scritta prima: la V0 NON passa** (non valgono le condizioni 3 e 4). La prova non passa. Rimescolati non eseguiti.
Elenco completo, prezzo peggiore, 10 mila $, leva 1, interessi compresi. Rendimento composto % l'anno / discesa peggiore %. Ultime due colonne a 0,01% per lato.

| Versione | 0% | **0,01%** | 0,02% | Sharpe oltre i contanti | Giorni in guadagno |
|---|---|---|---|---|---|
| V2 (176, senza dati nuovi) | 36,4 / -8,3 | **30,4 / -8,6** | 24,7 / -9,0 | 2,63 | 58,0% |
| V0 fissata (+ notizie) | 39,6 / -5,4 | **33,6 / -5,7** | 27,8 / -5,9 | 2,98 | 60,0% |
| V1 (+ settore e gemelli) | 38,8 / -7,2 | **32,8 / -8,1** | 27,0 / -10,6 | 2,64 | 57,5% |
| V2bis (+ tutte le 14) | 39,5 / -7,3 | **33,5 / -8,5** | 27,7 / -11,0 | 2,75 | 58,0% |
| C (+ «società legata») | 35,7 / -6,6 | **29,8 / -6,9** | 24,1 / -7,2 | 2,68 | 57,9% |
| SPY stessi giorni | 13,6 / -33,8 | 13,6 / -33,8 | 13,6 / -33,8 | 0,64 | 54,9% |

Elenco di partenza (accanto, 0,01%): V2 34,5 / -8,7; V0 41,3 / -6,9; V1 37,4 / -9,9; V2bis 40,6 / -8,9; C 35,2 / -8,0. A 0% e 0,02% in `risultati/versioni.csv`.

| 0,01%, elenco completo | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| V0 | 3,8 | 14,4 | 114,7 | 52,0 | 22,9 | 21,4 | 30,7 |
| V2 | 0,7 | 10,3 | 98,5 | 56,4 | 19,8 | 22,4 | 26,5 |
| SPY | -5,6 | 32,3 | 15,7 | 31,2 | -19,0 | 26,0 | 25,6 |
## Lettura voce per voce (V0, 0,01%, elenco completo; fra parentesi l'elenco di partenza, che non decide)
1. Più dello SPY con discesa non peggiore: **sì**, 33,6 contro 13,6; -5,7 contro -33,8 (sì).
2. Almeno 2 punti più della V2 e 5 anni su 7: **sì**, +3,15 composto e +2,36 media; 5 anni (+6,8 e +5,0; 6 anni).
3. t robusto della differenza almeno 2: **no, 1,45** (2,92).
4. Probabilità di battere la V2 almeno 0,80: **no**. Differenza con lo sconto 0,85, ma Sharpe della V0 sopra quello della V2 solo 0,75 (0,97 e 0,85).
5. Discesa non oltre V2 più 1 punto: **sì**, -5,7 contro -8,6 (sì).
6. Differenza positiva senza il 2020: **sì**, +1,81 composto e +1,48 media (+5,1 e +4,1).
- V1 e V2bis: non passano (t 0,55 e 0,77); non sostituiscono la V0. Esame contro lo SPY: passa per V0, V1, V2bis (t robusto 5,4 / 5,0 / 5,6), come già fa la famiglia della V2.
- **Controllo C**: -0,65 composto, -0,54 media rispetto alla V2 (partenza +0,8): sotto la soglia di 1 punto, nessun annullamento.
## Notti dei risultati (elenco completo, 0,01%)
| | Comprati con `stanotte`: quota, punti base lordi (senza) | Venduti: quota, punti base (senza) | 10 notti peggiori: quota posizioni, quota perdita |
|---|---|---|---|
| V2 | 1,5%, 29,4 (23,5) | 1,9%, -5,7 (4,7) | 0,6%, 2,2% |
| V0 | 15,3%, 22,1 (26,8) | 1,1%, 16,0 (4,3) | 4,0%, 4,0% |
- Punti base = guadagno medio per posizione (negativo = perdita). La V0 compra 10 volte più spesso chi ha i conti stanotte, ma lì guadagna meno che sulle altre.
- **Legame simbolo - società**, righe per anno 2018-2024: 500 grandi 87-91%, 501-1.500 79-82%, elenco completo 83-86%.
- **Data prevista**: fra le righe con previsione, esatta 47%, entro una seduta 62%, entro 5 sedute 93%. `stanotte` prende il 51% delle notti vere ed è giusto nel 56% dei casi.
- **Diagnostica con la data vera** (guarda nel futuro, non usabile): 33,1 / -7,1 nell'elenco completo (V0 33,6), 42,0 / -7,4 in partenza (V0 41,3): un calendario migliore non ha cambiato molto.
## Controlli fatti
- V2 rifatta: previsioni identiche a quelle salvate (differenza 0, 7 anni, due tavole); tavola completa identica a quella salvata; serie dei due conti uguali a quelle della 176.
- Ora della SEC: 20 depositi su 20 uguali al campo «Accepted» (`risultati/controllo_ora.csv`). Depositi tenuti solo fino al 31/12/2024; file da 1,6 GB cancellato. FINRA: 1.615 giorni, 0 mancanti.
## Letture delle regole
I 26 punti in `AMBIGUITA.md`, scritti prima. Quelli che pesano: la condizione 4 chiede due probabilità (con la sola «differenza con lo sconto» passerebbe, la 3 no comunque); 2 e 6 con due misure; comunicati a meno di 45 giorni uniti nel contare i trimestri.
Difetto dichiarato dalle regole: codice di settore di oggi (tocca V1 e V2bis, non V0).
File: `scarica.py`, `prova.py`, `controlli.py`, `risultati/` (`lettura.csv`, `versioni.csv`, `stanotte.csv`, `copertura.csv`, `varianti.csv`, `serie.csv.gz`); dati intermedi in `stock/ricerca/dati/p184/`.
