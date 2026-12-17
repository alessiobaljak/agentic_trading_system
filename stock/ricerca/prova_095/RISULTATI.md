# Prova 95: parità di rischio fra classi (17 dicembre 2026)
**Cosa può sbagliare:** (1) GLD e TIP partono dal 4/1/2016 (non dal 2015): serie da febbraio 2017 (1.992 giorni, 2017 di 11 mesi), 2016 mancante per tutte; (2) 2017-2024 è un periodo da azioni: lo SPY oltre i contanti fa Sharpe 0,71, +12,1% l'anno, discesa -34%; (3) lo spread sulla leva sotto 1 non rende (prudente) e non c'è la tassa SEC (non nelle regole); (4) leva misurata su 63 giorni anche per la V2.
Esito secondo l'esame scritto prima: **non promettente** (nessuna variante passa). Letture scelte: `VERIFICA.md`. Codice: `prova.py` (commit della verifica a2892de, codice non ancora committato). Registro: `varianti.csv` (6 righe, copia in `risultati/`). Test: 4 passati.

| Variante | giorni | annuo oltre i contanti (conto) | Sharpe oltre | discesa | t robusto | prob. sconto N=9 (N=6 / N=92) | batte SPY senza / con sconto | anni negativi |
|---|---|---|---|---|---|---|---|---|
| 1 SPY TLT GLD DBC, leva alla vol SPY | 1.992 | +10,0% (+12,4%) | 0,60 | -40% | 1,71 | 0,88 (0,89 / 0,80) | 0,38 / 0,21 | 2018, 2022 |
| 2 parità di rischio vera | 1.992 | +9,2% (+11,6%) | 0,56 | -38% | 1,60 | 0,85 (0,87 / 0,77) | 0,34 / 0,18 | 2018, 2022 |
| 3 IEF al posto di TLT | 1.992 | +6,1% (+8,5%) | 0,43 | -40% | 1,26 | 0,76 (0,78 / 0,64) | 0,21 / 0,10 | 2018, 2022 |
| 4 IEF e TIP (5 classi) | 1.992 | +4,1% (+6,4%) | 0,33 | -40% | 0,94 | 0,66 (0,68 / 0,53) | 0,13 / 0,06 | 2018, 2022 |
| 5 senza leva | 1.992 | +5,1% (+7,5%) | 0,59 | -21% | 1,70 | 0,87 (0,89 / 0,79) | 0,36 / 0,19 | 2018, 2022 |
| 6 a caso (1.000, seme 7) | | | mediana 0,62 | | | | | p5 0,52, p95 0,71, min 0,43, max 0,81 |

SPY tenuto sullo stesso periodo: Sharpe 0,71, +12,1% l'anno oltre i contanti, discesa -34%. Soglia di sconto N=9: Sharpe 0,18.
Controllo: la V1 (0,60) sta sotto il 95° percentile (0,71) e sotto la mediana dei casi (rango 0,40): i pesi dal rischio non aggiungono nulla ai pesi a caso.
Accanto (senza giudicare): 60/40 Sharpe 0,66, +6,9%, discesa -21%; SPY alla stessa volatilità = SPY (la leva porta la V1 alla volatilità dello SPY, fattore circa 1). 2018 / 2020 / 2022 oltre i contanti, V1: -7,5% / +40,0% / -24,4% (SPY -6,4% / +17,9% / -19,8%). Correlazione SPY-TLT per anno: negativa fino al 2021 (da -0,14 a -0,48), positiva dal 2022 (+0,08, +0,13, +0,06).
Costi: ordini circa 0,2% l'anno, leva 2,0% l'anno (V1, leva media 1,84, 5 mesi al tetto 3,0). Anomalie dei dati: nessuna (nessun giorno mancante). Dettagli: `risultati/varianti.json`, `rendimenti_giornalieri.csv`, `controllo_a_caso.csv`, `controllo_dati.md`.
