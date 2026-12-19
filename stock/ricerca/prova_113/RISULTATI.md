# Prova 113: MOVE, OVX, GVZ come luce di rischio per lo SPY (2016-2024, oltre i contanti)
**Cosa può sbagliare**: (1) i vuoti del MOVE (max 2 giorni di fila, riempiti) sono pochi, ma il file Yahoo è stato scaricato qui, non da una fonte indipendente; (2) «V1 nel 2022 = 0,0%» perché lo stato è rimasto acceso tutto l'anno: è l'anno non positivo per definizione (0 non è > 0), ma è anche la prova che la luce ha funzionato; (3) ogni anno positivo e «batte lo SPY con 0,80» sono soglie dure su 9 anni: una variante vicina alla soglia (V4 t 2,90, 12,1 cambi) dipende da scelte minori elencate sotto; (4) corsa singola, nessuna verifica di terzi.
**Esito secondo l'esame scritto prima: nessuna variante promettente.** Provate 7 (6 giudicate + controllo), nessuna ricerca oltre quelle. SPY tenuto: Sharpe 0,73.

| Var | Sharpe | annuo oltre | discesa | t rob. | prob N=7 | batte SPY | anni negativi | cambi/anno | costo/anno |
|---|---|---|---|---|---|---|---|---|---|
| V1 MOVE>P80 | 0,87 | 10,0% | -19,8% | 3,14 | 0,95 | 0,69 | 2018, 2022 (0,0%), 2023 | 8,8 | 0,53% |
| V2 mediana | 0,40 | 3,3% | -20,6% | 1,22 | 0,60 | 0,16 | 2016, 2018, 2021-23 | 10,6 | 0,63% |
| V3 MOVE/VIX | 0,61 | 8,7% | -34,1% | 2,13 | 0,80 | 0,33 | 2018, 2022, 2023 | 10,6 | 0,63% |
| V4 tendenza | 0,89 | 10,1% | -20,9% | 2,90 | 0,95 | 0,69 | 2016, 2022 | 12,1 | 0,73% |
| V5 2 su 4 | 0,47 | 4,8% | -26,5% | 1,39 | 0,67 | 0,21 | 2018, 2020, 2022 | 13,0 | 0,78% |
| V6 tre luci | 0,92 | 9,6% | -15,6% | 3,07 | 0,96 | 0,72 | 2018, 2022 | 17,3 | 0,36% |
| V7 controllo | mediana 0,57, 95° perc. 0,83 | | | | | | | | |

* V1: sopra il 95° percentile del controllo (0,87 contro 0,83; rango 0,962). Non passa per: anni non positivi e non batte lo SPY (0,69). Con N=12: 0,92; N=119: 0,79.
* Fallimenti per variante (soglie scritte): V2, V3, V5 Sharpe sotto 0,73 e t sotto 3; V4 t 2,90, 12,1 cambi, 2016 e 2022 negativi; V6 troppi cambi (17,3), 2018 e 2022 negativi. Nessuna batte lo SPY con 0,80.
* Correlazione dello stato V1 con la 96-V4: 0,24 (con la sua luce di volatilità giornaliera 0,22): sotto 0,90, idea diversa. 96-V4 stessi giorni: Sharpe 0,91, 1,9 cambi/anno; unione (fuori se V1 o 96-V4): Sharpe 0,89, 8,6 cambi (solo riportata).
* Anni 2018 / 2020 / 2022 (oltre i contanti): V1 -6,3 / +30,8 / 0,0; V4 +7,4 / +56,4 / -14,9; V6 -2,6 / +14,2 / -13,5; SPY -6,4 / +17,9 / -19,8. V1 su 2008-2015: Sharpe 0,88 contro 0,38 dello SPY (solo riportata). Ritardo t+1 (sensibilità): V1 0,95, V4 0,94, V6 0,98.
* Variante migliore per Sharpe: V6 (0,92), ma fuori per cambi e anni; vicine (V1, V4) stanno tra 0,87 e 0,89: robusto rispetto alla scelta della soglia, non rispetto all'esame. Nessun dato dal 2025 usato; periodo chiuso non aperto.

Letture e scelte minori (non cambiano l'esito di V1, salvo dove detto):
1. Percentile: `rolling(1000).quantile` su valori t-1000..t-1, almeno 950 valori; interpolazione lineare come `np.percentile`. Stato con dato mancante = calmo (nessun caso rimasto: vuoti dopo il riempimento 0%).
2. Calendario = giorni di SPY; Yahoo riportato su quel calendario, riempimento 3 giorni; il controllo «più di 5 di fila» sul grezzo: max 2 (MOVE), 0 gli altri.
3. Medie V4 e media a 200 giorni della V6 includono il giorno t; volatilità a 21 giorni della V6 = giornaliera (la 96-V4 vera è mensile): confronto riportato con entrambe.
4. «Più di 12 cambi l'anno» = media sugli anni (ogni giorno con variazione di quota = 1 cambio); sensibile solo per V4 (12,1).
5. Sharpe sotto 0,73 e «anni positivi» applicati a ogni variante; il controllo V7 solo alla V1, come scritto. «N = tutte» = 119 (112 prove prima + 7).
6. Si parte a posizione zero (acquisto iniziale con costo), come la 96. Interessi sui contanti sulla quota non investita (media dei pesi del giorno prima e di oggi), come la 96.
7. File Yahoo scaricati in `dati/` (^VIX, ^MOVE, ^OVX, ^GVZ, fino al 31/12/2024); `qualita_dati.json`: la colonna «vuoti_grezzi» è calcolata sulla serie già riempita (da ignorare), contano `max_di_fila_grezzo` e `quota_vuoti_rimasti`.
Dove: `prova.py`, `test_prova113_regole.py` (6 test ok), `varianti.csv` (7 righe), `risultati/` (serie giornaliere di ogni variante, 96-V4, unione, posizioni, `risultati.json`).
