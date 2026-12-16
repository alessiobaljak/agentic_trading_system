# Prova 83: il ciclo della Fed in settimane (SPY solo nelle settimane pari), 28/1/2016-31/12/2024, oltre i contanti
**Cosa può sbagliare**: (1) il giorno 0 e l'ordine «prima dell'annuncio» sono letture mie (VERIFICA.md 1-2); (2) il ricavato del corto rende i contanti (come la 82); (3) la prova non conta 1994-2015, dove lo studio trova l'effetto; (4) i calendari spostati sono solo 13 diversi (1.000 estrazioni); (5) codice non committato, `git log` bloccato.
**Esito: non promettente.** Nessuna variante passa. Commit regole 3c7b824; codice `prova.py`, test `test_prova083_regole.py` (7 passati), registro `risultati/varianti.csv` (6 righe, le sole 6 varianti previste).

| Variante | Sharpe oltre contanti | annuo oltre (conto) | discesa | t robusto | prob. N=7 | prob. batte SPY | anni non positivi |
|---|---|---|---|---|---|---|---|
| 1 SPY pari | 0,47 | 5,4% (7,5%) | -27% | 1,57 | 0,58 | 0,14 | 2018, 2022 |
| 2 lungo e corto | -0,12 | -3,6% (-1,7%) | -54% | -0,37 | 0,06 | 0,00 | 2018-2021 |
| 3 QQQ pari | **0,59** | 8,7% (10,8%) | -23% | 2,13 | 0,70 | 0,23 | 2018, 2022 |
| 4 IWM pari | 0,36 | 4,8% (6,9%) | -38% | 1,16 | 0,45 | 0,08 | 2018, 2022 |
| 5 contrario (controllo) | 0,58 | 6,2% (8,3%) | -26% | 1,73 | 0,69 | 0,26 | 2016, 2022, 2023 |
| SPY tenuto | 0,80 | 13,2% (15,4%) | -34% | | | | |
* **Ciclo non trovato**: SPY medio per settimana pari 0,277% (248 settimane) contro dispari 0,327% (222); Sharpe dello SPY nelle sole pari 0,70 contro 0,91 nelle dispari; pari meglio in 5 anni su 9 (2016, 2017, 2022, 2023, 2024), dispari meglio in 4 (2018: -2,35 contro 1,90). Per k, SPY oltre i contanti: 0 -0,06%, 1 0,51%, 2 0,53%, 3 0,41%, 4 0,19%.
* **Controllo a caso**: V1 (0,47) sta al 47° percentile dei 1.000 spostati (mediana 0,50, massimo 0,76); spostando di 7 giorni lo Sharpe è 0,58. Serviva più del 90°: no. V1 non è sopra la V5 (probabilità 0,38).
* **2018, 2020, 2022** (composto, conto): V1 -18,2%, +3,2%, -6,5%; V2 -30,8%, -14,1%, +3,4%; V3 -14,1%, +5,1%, -8,3%; V4 -18,8%, +3,5%, -8,6%; V5 +17,1%, +14,0%, -11,7%; SPY -5,0%, +18,5%, -18,2%.
* Quota a mercato 52,9% (V1, V3, V4), 47,1% (V5). Lettura larga (Sharpe sopra SPY con discesa 8 punti meno): falsa per tutte. Con N=6 la V3 arriva a 0,73 (sotto 0,80); N=82 e N=4.991 peggio.
* Prestito della V2 a 0% / 3%: Sharpe -0,09 / -0,17. Costi: 0,01% a lato più tassa SEC.
* Migliore: V3 (QQQ). Vicine: V1 0,47, V4 0,36, il contrario 0,58: tutte sotto lo SPY tenuto (0,80).
Anomalie dati: nessuna (3 fondi, 2.264 giorni, 0 buchi). Domande aperte: (a) vale la lettura «ordine prima dell'annuncio» o serviva comprare dopo l'annuncio? (b) estendere al 1994-2015 per capire se l'effetto è sparito? (non previsto, non eseguito).
Dettagli: `risultati/varianti.json`, `settimane.csv`, `calendari_spostati.csv`, `controllo_dati.md`.
