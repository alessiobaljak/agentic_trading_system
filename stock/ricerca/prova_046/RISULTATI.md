# Prova 46, fase 1: risultati (14 dicembre 2026)
## Riepilogo
**Nessuna serie passa la fase 1.** 603 serie calcolate (V-A 198, V-B 169 [179 segnali con LS, 10 senza dato sufficiente], V-C 200; 36 «dato insufficiente»), 567 giudicabili.
Condizioni (567 serie, V-A / V-B / V-C): t robusto ≥ 3: 0 / 0 / 0; probabilità con sconto ≥ 0,80: 0 / 0 / 0; ogni anno 2016-2024 positivo: 0 / 0 / 0;
batte lo SPY (probabilità ≥ 0,80 e Sharpe più alto): 0 / 0 / 0. Rendimento medio netto non positivo: 358 su 567 (segno opposto, non girati).
Soglia dello sconto: Sharpe annuo di confronto 1,18 (N = 636, V = dispersione 0,38 annua di 547 serie senza le |t|>3); la migliore probabilità con sconto è 0,21. Sharpe dello SPY 2016-2024: 0,95.
Le letture alternative (N = 603; V di tutte le serie) non cambiano l'esito: nessuna serie arriva a 0,80 (colonne `p_sconto_N603`, `p_sconto_V_tutti` in `tabella.csv`).
## Le regole
`REGOLE.md` (commit 7ef8c00), citata non riformulata: LS di 212 segnali, tre versioni, 2016-2024 mensile, costo 0,30% al mese, esame con 4 condizioni. Scala di tempo: mesi (dato mensile OAP).
## Implementazione
`p46_esame.py` (copia a 12 periodi di `prova_001/esame.py` e `prova_018/conto.py`; `rapporto_robusto` importato, ritardi 6), `prova.py`, `test_prova046_conto.py` (3 test, passano). Dato: openassetpricing 0.1.0, release 2026.10, tagliato con `vault.taglia` subito dopo la lettura. Codice non committato (HEAD 0f555e0).
## Varianti provate
603 serie, ognuna una riga in `varianti.csv` (sola aggiunta, seme 0). Nessuna variante fuori elenco.
## Risultati
Tutte le serie in `tabella.csv` (con anche Sharpe a costo 0 e 0,60%, 2008-2015, esiti per condizione). Primi 20 per t robusto (tutte le versioni; V-C non promovibile):
| segnale | vers. | Sharpe netto | t rob. | anni neg. | p sconto | p batte SPY |
|---|---|---|---|---|---|---|
| Mom6mJunk | V-B | 0.81 | 2.79 | 2016,2019,2021 | 0.10 | 0.26 |
| Mom6m | V-B | 0.76 | 2.70 | 2016,2019 | 0.09 | 0.23 |
| FirmAgeMom | V-B | 0.78 | 2.62 | 2016,2023 | 0.07 | 0.21 |
| MomVol | V-C | 0.82 | 2.52 | 2016,2017 | 0.14 | 0.30 |
| IO_ShortInterest | V-C | 0.77 | 2.46 | 2022 | 0.02 | 0.12 |
| OScore | V-C | 0.83 | 2.43 | 2017,2020 | 0.16 | 0.32 |
| AnalystRevision | V-B | 0.68 | 2.40 | 2016,2023 | 0.04 | 0.13 |
| IO_ShortInterest | V-A | 0.76 | 2.07 | 2022 | 0.07 | 0.21 |
| XFIN | V-C | 0.84 | 2.06 | 2017,2019,2020 | 0.21 | 0.35 |
| ShortInterest | V-C | 0.53 | 1.93 | 2020,2023 | 0.01 | 0.06 |
| ShareIss1Y | V-B | 0.68 | 1.93 | 2023,2024 | 0.08 | 0.19 |
| ExchSwitch | V-A | 0.55 | 1.90 | 2018,2023 | 0.02 | 0.06 |
| roaq | V-C | 0.67 | 1.88 | 2017,2019,2020 | 0.08 | 0.19 |
| GP | V-A | 0.70 | 1.87 | 2016,2022 | 0.10 | 0.22 |
| RDIPO | V-A | 0.52 | 1.85 | 2018,2019 | 0.01 | 0.05 |
| BetaFP | V-B | 0.59 | 1.83 | 2018,2022 | 0.03 | 0.10 |
| Mom12mOffSeason | V-C | 0.48 | 1.79 | 2016,2020 | 0.01 | 0.04 |
| MomVol | V-A | 0.49 | 1.79 | 2016,2023 | 0.01 | 0.04 |
| GP | V-C | 0.51 | 1.73 | 2016 | 0.01 | 0.06 |
| OrderBacklogChg | V-C | 0.61 | 1.73 | 2016,2018,2020,2022 | 0.05 | 0.14 |
Primi 10 per probabilità con sconto:
| segnale | vers. | Sharpe netto | t rob. | anni neg. | p sconto | p batte SPY |
|---|---|---|---|---|---|---|
| XFIN | V-C | 0.84 | 2.06 | 2017,2019,2020 | 0.21 | 0.35 |
| OScore | V-C | 0.83 | 2.43 | 2017,2020 | 0.16 | 0.32 |
| MomVol | V-C | 0.82 | 2.52 | 2016,2017 | 0.14 | 0.30 |
| GP | V-A | 0.70 | 1.87 | 2016,2022 | 0.10 | 0.22 |
| Mom6mJunk | V-B | 0.81 | 2.79 | 2016,2019,2021 | 0.10 | 0.26 |
| EarningsStreak | V-C | 0.63 | 1.49 | 2016,2018,2019,2020 | 0.09 | 0.19 |
| Mom6m | V-B | 0.76 | 2.70 | 2016,2019 | 0.09 | 0.23 |
| ShareIss1Y | V-B | 0.68 | 1.93 | 2023,2024 | 0.08 | 0.19 |
| roaq | V-C | 0.67 | 1.88 | 2017,2019,2020 | 0.08 | 0.19 |
| cfp | V-C | 0.56 | 1.34 | 2017,2019,2020 | 0.08 | 0.17 |
## Variante migliore e sensibilità
Migliore per t: Mom6mJunk V-B (t 2,79, Sharpe 0,81, 3 anni negativi, p 0,10): le tre versioni del momento a 6 mesi hanno t 2,5-2,8 ma tutte con anni negativi. Senza costi (Sharpe 0,9-1,0) i migliori sono lontani anche dallo 0,80 di probabilità: il costo non è la causa.
## Anomalie
Nessun errore del dato visto. Nota: 179 segnali in V-B (non 212); 14 serie V-A, 10 V-B e 12 V-C hanno meno di 100 mesi (segnali con dato terminato). Il file scaricato contiene il 2025: tagliato prima di ogni conto, mai guardato.
## Varianti non previste che proporrei (non eseguite)
Nessuna.
## Domande aperte
1. N dello sconto: 636 (come scritto) o 603 (serie esistenti)? Non cambia l'esito. 2. V simmetrica applicata escludendo le serie con |t semplice| > 3 (lettura mia, VERIFICA.md n. 3). 3. Il costo di 0,30% è forfettario: senza costi nessuna serie passa comunque.
## Letture scelte
Vedi `VERIFICA.md` (15 righe), scritta prima del calcolo dei rendimenti netti.
