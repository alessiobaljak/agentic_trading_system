# Prova 20: la fabbrica a eventi, risultati (12 dicembre 2026)

## Riepilogo
* **Candidate: 0** su 556 varianti calcolate (0 fallite). Esito secondo l'esame scritto prima: **non promettente: nessuna candidata**.
* Distribuzione degli Sharpe netti (minimo, 10%, 25%, mediana, 75%, 90%, massimo): [-1.41, -0.72, -0.48, -0.2, 0.16, 0.41, 1.13]. Sharpe dello SPY sul periodo: 0.86.
* Varianti con Sharpe > 0: 205; con prob. senza sconto ≥ 0,80: 102; con prob. con sconto (N = 556) ≥ 0,80: 0; che passano `esame.py` con il confronto con lo SPY: 1 (senza contare gli anni).
* Famiglie per correlazione (conto non ufficiale): 252. Candidate se N = 10 (non ufficiale): 1 (solo probabilità, senza altri controlli).
* Non giudico la credibilità: questo lo fa backtest-auditor; la promozione la decide il proprietario.

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_020/REGOLE.md` (commit fe1282b) e `griglia.py` (non modificato): 10 famiglie di eventi, 556 varianti; barre giornaliere, entrata e uscita alla chiusura di un giorno di borsa (scala: giorni di borsa, 252 l'anno); periodo 2016-2024 (periodo di sviluppo). Le letture scelte sono in `VERIFICA.md` (scritto prima del calcolo).

## Implementazione
`prova.py` (eventi, gambe, simulazione con `prova_018/fabbrica.simula` non modificata, esame con `prova_001/esame.py` non modificato, sconto con `prova_018/conto.py`), `scarica.py` (barre raw e split), `scrivi.py` (questo rapporto). Dati nuovi: `stock/ricerca/dati/p20_raw_universo.csv.gz`, `p20_split_universo.csv.gz`. Commit: vedi `varianti.csv` (campo commit; il codice della prova è committato dalla sessione principale dopo il lancio).

## Varianti provate
Totale 556 calcolate + 0 fallite = 556. Per famiglia: {"entrata e uscita dall'universo": 48, 'frazionamento': 36, 'giorno di notizia': 48, 'riunione della Fed': 64, 'salto grande': 72, 'scadenza mensile delle opzioni': 64, 'scadenza trimestrale (le quattro streghe)': 64, 'ultimo giorno del trimestre': 64, 'vetrina di fine periodo': 32, 'vigilia di festa': 64}. Registro: `stock/ricerca/prova_020/varianti.csv` (anche le non misurabili). Non misurabili (sotto 30 eventi): 0.

Calendari trovati (eventi prima dello scarto per sovrapposizione): {"scadenza mensile delle opzioni": 108, "scadenza trimestrale (le quattro streghe)": 36, "ultimo giorno del trimestre": 36, "vigilia di festa": 83, "riunione della Fed": 71, "ultimo giorno del mese": 108}; frazionamenti diretti riconosciuti nel pannello: 70; righe di date fra pannello e SPY in più/in meno: [0, 0].

## Risultati: le prime 10 per Sharpe netto

| variante | eventi | netto per evento (punti base) | costo per evento (punti base) | Sharpe | t robusto | prob. senza sconto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | controlli a/b/c | Sharpe senza salti >100% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 73 | 121.2 | 4.1 | 1.13 | 3.60 | 1.00 | 0.249 | 0.81 | 2022 | +0.24 | si/si/si | 1.13 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 73 | 156.0 | 4.1 | 1.13 | 3.43 | 1.00 | 0.254 | 0.79 | 2022 | +0.29 | si/si/si | 1.13 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 76 | 73.2 | 4.2 | 0.96 | 2.75 | 1.00 | 0.131 | 0.61 | 2018,2022 | +0.14 | si/si/si | 0.96 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 76 | 97.6 | 4.2 | 0.92 | 2.73 | 1.00 | 0.101 | 0.57 | 2018,2022 | +0.16 | si/si/si | 0.92 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 76 | 87.2 | 4.2 | 0.89 | 2.69 | 1.00 | 0.089 | 0.54 | 2018,2022 | +0.16 | si/si/si | 0.89 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=SPY|segno=lungo | 82 | 52.4 | 3.9 | 0.83 | 2.83 | 1.00 | 0.037 | 0.46 | - | +0.11 | si/si/si | 0.83 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 73 | 119.3 | 4.1 | 0.82 | 2.92 | 1.00 | 0.029 | 0.44 | 2022 | +0.28 | si/si/si | 0.82 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=1|copertura=pura | 467 | 139.9 | 9.2 | 0.80 | 2.22 | 1.00 | 0.026 | 0.41 | 2016,2018 | -0.01 | si/si/NO | 0.80 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 82 | 65.0 | 3.9 | 0.78 | 2.46 | 0.99 | 0.033 | 0.39 | - | +0.13 | si/si/si | 0.78 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=21|copertura=spy | 1611 | 139.0 | 35.9 | 0.77 | 2.12 | 0.98 | 0.060 | 0.42 | 2017 | +0.03 | si/si/si | 0.82 |

## Risultati: le candidate

Nessuna.

### Sulla stessa lista: le prime 10 per probabilità con sconto

| variante | eventi | netto per evento (punti base) | costo per evento (punti base) | Sharpe | t robusto | prob. senza sconto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | controlli a/b/c | Sharpe senza salti >100% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 73 | 156.0 | 4.1 | 1.13 | 3.43 | 1.00 | 0.254 | 0.79 | 2022 | +0.29 | si/si/si | 1.13 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 73 | 121.2 | 4.1 | 1.13 | 3.60 | 1.00 | 0.249 | 0.81 | 2022 | +0.24 | si/si/si | 1.13 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 76 | 73.2 | 4.2 | 0.96 | 2.75 | 1.00 | 0.131 | 0.61 | 2018,2022 | +0.14 | si/si/si | 0.96 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 76 | 97.6 | 4.2 | 0.92 | 2.73 | 1.00 | 0.101 | 0.57 | 2018,2022 | +0.16 | si/si/si | 0.92 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 76 | 87.2 | 4.2 | 0.89 | 2.69 | 1.00 | 0.089 | 0.54 | 2018,2022 | +0.16 | si/si/si | 0.89 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=21|copertura=spy | 1611 | 139.0 | 35.9 | 0.77 | 2.12 | 0.98 | 0.060 | 0.42 | 2017 | +0.03 | si/si/si | 0.82 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=SPY|segno=lungo | 82 | 52.4 | 3.9 | 0.83 | 2.83 | 1.00 | 0.037 | 0.46 | - | +0.11 | si/si/si | 0.83 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 82 | 65.0 | 3.9 | 0.78 | 2.46 | 0.99 | 0.033 | 0.39 | - | +0.13 | si/si/si | 0.78 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=63|copertura=pura | 389 | 421.2 | 10.6 | 0.65 | 1.74 | 0.96 | 0.032 | 0.30 | 2018,2022 | +0.58 | si/si/si | 0.65 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 73 | 119.3 | 4.1 | 0.82 | 2.92 | 1.00 | 0.029 | 0.44 | 2022 | +0.28 | si/si/si | 0.82 |

### Per famiglia: migliore Sharpe, mediana, quante con Sharpe > 0

| famiglia | varianti | migliore (Sharpe) | mediana | con Sharpe > 0 | con prob. senza sconto ≥ 0,80 |
|---|---|---|---|---|---|
| entrata e uscita dall'universo | 48 | 0.77 | -0.20 | 21 | 11 |
| frazionamento | 36 | 0.34 | -0.04 | 17 | 5 |
| giorno di notizia | 48 | 0.09 | -0.35 | 3 | 0 |
| riunione della Fed | 64 | 0.63 | -0.16 | 28 | 14 |
| salto grande | 72 | 0.80 | -0.19 | 19 | 6 |
| scadenza mensile delle opzioni | 64 | 0.58 | -0.23 | 21 | 11 |
| scadenza trimestrale (le quattro streghe) | 64 | 0.76 | -0.11 | 26 | 13 |
| ultimo giorno del trimestre | 64 | 0.74 | -0.14 | 31 | 17 |
| vetrina di fine periodo | 32 | 0.46 | -0.19 | 12 | 6 |
| vigilia di festa | 64 | 1.13 | -0.24 | 27 | 19 |

Quota di eventi (famiglie 1 e 2) in giorni con volume ≥ 3 volte la mediana dei 60 giorni prima (approssimazione dell'insieme della prova 3, vedi VERIFICA.md punto 21): giorno di notizia: 1.00, salto grande: 0.51.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe netto: **CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo** (Sharpe 1.13, 73 eventi, candidata: NO).
Vicine (cambia un solo parametro): uscita=0: Sharpe 0.96; entrata=0: Sharpe 0.49; entrata=1: Sharpe 0.83; segno=corto: Sharpe -1.34; strumento=QQQ: Sharpe 1.13; strumento=IWM: Sharpe 0.82; strumento=IWM-SPY: Sharpe -0.29.

## Tabella delle 556 varianti ordinate per Sharpe netto

Tutte le varianti calcolate, nell'ordine dello Sharpe (completo, anche per le non misurabili: `eventi` sotto 30).

| variante | eventi | netto per evento (punti base) | costo per evento (punti base) | Sharpe | t robusto | prob. senza sconto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | controlli a/b/c | Sharpe senza salti >100% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 73 | 121.2 | 4.1 | 1.13 | 3.60 | 1.00 | 0.249 | 0.81 | 2022 | +0.24 | si/si/si | 1.13 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 73 | 156.0 | 4.1 | 1.13 | 3.43 | 1.00 | 0.254 | 0.79 | 2022 | +0.29 | si/si/si | 1.13 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 76 | 73.2 | 4.2 | 0.96 | 2.75 | 1.00 | 0.131 | 0.61 | 2018,2022 | +0.14 | si/si/si | 0.96 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 76 | 97.6 | 4.2 | 0.92 | 2.73 | 1.00 | 0.101 | 0.57 | 2018,2022 | +0.16 | si/si/si | 0.92 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 76 | 87.2 | 4.2 | 0.89 | 2.69 | 1.00 | 0.089 | 0.54 | 2018,2022 | +0.16 | si/si/si | 0.89 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=SPY|segno=lungo | 82 | 52.4 | 3.9 | 0.83 | 2.83 | 1.00 | 0.037 | 0.46 | - | +0.11 | si/si/si | 0.83 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 73 | 119.3 | 4.1 | 0.82 | 2.92 | 1.00 | 0.029 | 0.44 | 2022 | +0.28 | si/si/si | 0.82 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=1|copertura=pura | 467 | 139.9 | 9.2 | 0.80 | 2.22 | 1.00 | 0.026 | 0.41 | 2016,2018 | -0.01 | si/si/NO | 0.80 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 82 | 65.0 | 3.9 | 0.78 | 2.46 | 0.99 | 0.033 | 0.39 | - | +0.13 | si/si/si | 0.78 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=21|copertura=spy | 1611 | 139.0 | 35.9 | 0.77 | 2.12 | 0.98 | 0.060 | 0.42 | 2017 | +0.03 | si/si/si | 0.82 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=SPY|segno=corto | 36 | 38.2 | 5.0 | 0.76 | 2.37 | 1.00 | 0.003 | 0.33 | 2017,2019,2024 | -0.01 | si/si/NO | 0.76 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 35 | 135.4 | 4.2 | 0.74 | 2.97 | 1.00 | 0.005 | 0.30 | 2016,2022 | +0.16 | si/si/si | 0.74 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=QQQ|segno=lungo | 35 | 107.6 | 4.2 | 0.68 | 2.46 | 0.99 | 0.006 | 0.25 | 2022 | +0.09 | si/si/si | 0.68 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=63|copertura=pura | 389 | 421.2 | 10.6 | 0.65 | 1.74 | 0.96 | 0.032 | 0.30 | 2018,2022 | +0.58 | si/si/si | 0.65 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 35 | 144.2 | 4.2 | 0.64 | 2.56 | 1.00 | 0.002 | 0.19 | 2022 | +0.19 | si/si/si | 0.64 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=IWM|segno=lungo | 36 | 47.3 | 4.2 | 0.63 | 1.64 | 0.96 | 0.020 | 0.26 | 2022 | +0.02 | si/si/si | 0.63 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 35 | 91.0 | 4.2 | 0.63 | 2.15 | 0.99 | 0.005 | 0.20 | 2022 | +0.08 | si/si/si | 0.63 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=SPY|segno=lungo | 35 | 79.8 | 4.2 | 0.63 | 2.74 | 1.00 | 0.001 | 0.15 | 2016,2024 | +0.08 | si/si/si | 0.63 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=IWM-SPY|segno=corto | 71 | 19.1 | 7.1 | 0.63 | 1.89 | 0.97 | 0.014 | 0.24 | 2016,2018,2020,2023 | -0.01 | si/si/si | 0.63 |
| SALTO|soglia=0.1|condizione=conferma|verso=contro|tenuta=1|copertura=spy | 1526 | 46.4 | 12.4 | 0.61 | 1.61 | 0.97 | 0.013 | 0.22 | 2016,2017,2023 | +0.01 | si/si/NO | 0.61 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=IWM|segno=lungo | 82 | 51.1 | 3.9 | 0.61 | 2.13 | 0.99 | 0.005 | 0.19 | 2020 | +0.12 | si/si/si | 0.61 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=SPY|segno=lungo | 35 | 68.7 | 4.2 | 0.60 | 2.18 | 0.99 | 0.001 | 0.15 | 2016,2022 | +0.06 | si/si/si | 0.60 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=QQQ|segno=lungo | 108 | 51.1 | 4.2 | 0.58 | 1.91 | 0.97 | 0.006 | 0.18 | 2018,2019 | +0.27 | si/si/si | 0.58 |
| SALTO|soglia=0.05|condizione=riempie|verso=con|tenuta=1|copertura=pura | 3220 | 37.6 | 8.0 | 0.58 | 1.46 | 0.94 | 0.019 | 0.22 | 2016,2017,2018,2022,2024 | +0.02 | si/si/NO | 0.58 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=QQQ|segno=corto | 36 | 33.0 | 5.0 | 0.58 | 1.76 | 0.99 | 0.002 | 0.14 | 2017,2019,2022 | -0.01 | si/si/NO | 0.58 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=QQQ|segno=lungo | 75 | 56.8 | 4.2 | 0.57 | 1.69 | 0.96 | 0.011 | 0.20 | 2019,2023,2024 | +0.15 | si/si/si | 0.57 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=21|copertura=pura | 389 | 168.9 | 10.3 | 0.57 | 1.44 | 0.92 | 0.024 | 0.24 | 2018,2022 | +0.23 | si/si/si | 0.57 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=QQQ|segno=corto | 108 | 18.0 | 5.0 | 0.56 | 1.73 | 0.97 | 0.005 | 0.17 | 2017,2019 | -0.04 | si/si/NO | 0.56 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=QQQ|segno=lungo | 71 | 39.1 | 4.2 | 0.56 | 1.62 | 0.95 | 0.008 | 0.18 | 2016,2021,2024 | +0.07 | si/si/si | 0.56 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=IWM|segno=lungo | 83 | 32.2 | 4.2 | 0.55 | 1.64 | 0.95 | 0.009 | 0.18 | 2017,2018,2022 | +0.06 | si/si/NO | 0.55 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=SPY|segno=corto | 36 | 38.3 | 7.5 | 0.54 | 1.34 | 0.93 | 0.012 | 0.18 | 2016,2017,2019,2022,2024 | -0.03 | si/si/NO | 0.54 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=SPY|segno=lungo | 83 | 23.8 | 4.2 | 0.54 | 1.57 | 0.94 | 0.011 | 0.18 | 2018,2022 | +0.05 | si/si/si | 0.54 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=IWM-SPY|segno=corto | 35 | 22.6 | 7.6 | 0.53 | 1.34 | 0.91 | 0.021 | 0.21 | 2019 | -0.00 | si/si/si | 0.53 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=IWM|segno=corto | 71 | 33.5 | 5.0 | 0.53 | 1.61 | 0.97 | 0.002 | 0.12 | 2016,2019,2023,2024 | -0.05 | si/si/si | 0.53 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=IWM-SPY|segno=corto | 83 | 6.0 | 5.6 | 0.52 | 1.61 | 0.95 | 0.004 | 0.13 | 2018 | -0.00 | si/si/si | 0.52 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 108 | 63.3 | 4.2 | 0.52 | 1.63 | 0.95 | 0.005 | 0.14 | 2018,2022 | +0.53 | si/si/si | 0.52 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=IWM|segno=corto | 83 | 22.5 | 7.1 | 0.51 | 1.58 | 0.94 | 0.005 | 0.14 | 2016,2018 | -0.04 | si/si/si | 0.51 |
| SALTO|soglia=0.1|condizione=nessuna|verso=con|tenuta=1|copertura=pura | 3062 | 31.4 | 8.0 | 0.49 | 1.06 | 0.87 | 0.025 | 0.20 | 2016,2018,2019,2022,2024 | -0.05 | si/si/NO | 0.44 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=IWM-SPY|segno=corto | 71 | 7.1 | 4.6 | 0.49 | 1.49 | 0.94 | 0.003 | 0.11 | 2016,2018,2023 | -0.01 | si/si/NO | 0.49 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=SPY|segno=lungo | 75 | 36.4 | 4.2 | 0.49 | 1.55 | 0.94 | 0.003 | 0.12 | 2019,2023,2024 | +0.13 | si/si/si | 0.49 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=IWM|segno=corto | 36 | 26.2 | 5.0 | 0.49 | 1.48 | 0.96 | 0.001 | 0.09 | 2016,2017,2024 | -0.01 | si/NO/si | 0.49 |
| UNIVERSO|tipo=uscita_500|segno=lungo|tenuta=21|copertura=pura | 1511 | 97.0 | 10.0 | 0.48 | 1.40 | 0.92 | 0.005 | 0.14 | 2018,2022 | +0.74 | si/si/si | 0.48 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=1|copertura=spy | 447 | 70.0 | 15.2 | 0.47 | 1.24 | 0.92 | 0.005 | 0.12 | 2016,2018,2020,2023 | +0.00 | si/si/NO | 0.47 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 36 | 72.1 | 4.2 | 0.47 | 1.95 | 0.98 | 0.000 | 0.05 | 2018,2022 | +0.09 | si/si/si | 0.47 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=IWM|segno=corto | 36 | 36.8 | 7.5 | 0.46 | 1.39 | 0.93 | 0.002 | 0.10 | 2016,2017,2022 | -0.02 | si/NO/NO | 0.46 |
| VETRINA|calendario=ultimo giorno del mese|entrata=0|uscita=5|orizzonte=63|verso=con | 104 | 30.0 | 12.2 | 0.46 | 1.18 | 0.88 | 0.013 | 0.15 | 2023 | -0.04 | si/NO/si | 0.45 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=IWM|segno=lungo | 83 | 16.3 | 4.2 | 0.46 | 1.44 | 0.93 | 0.003 | 0.10 | 2017,2018,2021 | +0.02 | si/si/NO | 0.46 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=SPY|segno=corto | 36 | 33.9 | 5.9 | 0.46 | 1.46 | 0.95 | 0.001 | 0.08 | 2016,2017,2019,2023,2024 | -0.03 | si/NO/si | 0.46 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=SPY|segno=lungo | 108 | 32.3 | 4.2 | 0.46 | 1.39 | 0.92 | 0.003 | 0.11 | 2018,2019,2023 | +0.23 | si/si/si | 0.46 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 108 | 36.5 | 4.2 | 0.45 | 1.51 | 0.94 | 0.001 | 0.09 | 2016,2019 | +0.23 | si/si/si | 0.45 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=QQQ|segno=corto | 36 | 42.1 | 5.9 | 0.45 | 1.38 | 0.93 | 0.001 | 0.09 | 2016,2017,2019,2023,2024 | -0.03 | si/NO/si | 0.45 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=0|orizzonte=63|verso=contro | 105 | 22.4 | 10.7 | 0.45 | 1.38 | 0.93 | 0.002 | 0.09 | 2016,2020,2023 | +0.02 | si/NO/NO | 0.47 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=SPY|segno=lungo | 83 | 12.2 | 4.2 | 0.44 | 1.37 | 0.90 | 0.004 | 0.11 | 2017,2018 | +0.02 | si/si/NO | 0.44 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 35 | 99.2 | 4.2 | 0.43 | 1.61 | 0.95 | 0.000 | 0.05 | 2022,2024 | +0.18 | si/si/si | 0.43 |
| UNIVERSO|tipo=uscita_500|segno=lungo|tenuta=63|copertura=pura | 1511 | 105.4 | 7.1 | 0.42 | 1.18 | 0.88 | 0.004 | 0.11 | 2018,2022 | +1.06 | si/si/si | 0.42 |
| UNIVERSO|tipo=ingresso_100|segno=lungo|tenuta=5|copertura=pura | 761 | 60.0 | 4.2 | 0.42 | 1.15 | 0.88 | 0.005 | 0.11 | 2017,2018,2022 | +0.10 | si/si/si | 0.42 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=SPY|segno=lungo | 108 | 27.1 | 4.2 | 0.41 | 1.21 | 0.89 | 0.003 | 0.09 | 2016,2019,2023 | +0.20 | si/si/si | 0.41 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=IWM|segno=corto | 71 | 47.4 | 10.0 | 0.41 | 1.25 | 0.90 | 0.002 | 0.08 | 2016,2023 | -0.18 | si/si/NO | 0.41 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=IWM-SPY|segno=lungo | 36 | 9.2 | 5.2 | 0.40 | 1.22 | 0.90 | 0.001 | 0.07 | 2018,2022,2023 | -0.00 | si/NO/NO | 0.40 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=63|copertura=spy | 1611 | 67.3 | 38.0 | 0.39 | 1.11 | 0.87 | 0.003 | 0.10 | 2017,2020 | +0.04 | si/si/si | 0.44 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 71 | 40.2 | 4.2 | 0.38 | 1.19 | 0.88 | 0.002 | 0.07 | 2016,2018,2022 | +0.15 | si/si/si | 0.38 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=IWM|segno=corto | 36 | 71.6 | 10.0 | 0.38 | 1.10 | 0.89 | 0.001 | 0.06 | 2017,2019,2023 | -0.14 | si/NO/si | 0.38 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=0|orizzonte=21|verso=contro | 105 | 15.7 | 10.7 | 0.38 | 1.28 | 0.91 | 0.000 | 0.05 | 2016,2018,2023 | +0.02 | si/NO/NO | 0.38 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=QQQ|segno=lungo | 35 | 31.2 | 4.2 | 0.38 | 1.17 | 0.87 | 0.002 | 0.08 | 2017,2022,2024 | +0.03 | si/si/si | 0.38 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=0|orizzonte=21|verso=contro | 35 | 27.1 | 10.5 | 0.38 | 1.37 | 0.92 | 0.000 | 0.04 | 2018,2020 | +0.00 | si/si/si | 0.38 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 71 | 28.1 | 4.2 | 0.38 | 1.07 | 0.86 | 0.003 | 0.09 | 2018,2022 | +0.11 | si/si/si | 0.38 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=IWM-SPY|segno=corto | 36 | 20.4 | 10.2 | 0.37 | 1.14 | 0.88 | 0.001 | 0.07 | 2017,2018,2020 | -0.01 | si/si/si | 0.37 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=IWM|segno=lungo | 108 | 29.6 | 4.2 | 0.36 | 1.12 | 0.87 | 0.001 | 0.06 | 2018,2019,2023 | +0.22 | si/si/si | 0.36 |
| UNIVERSO|tipo=uscita_500|segno=lungo|tenuta=5|copertura=pura | 1511 | 37.8 | 10.0 | 0.36 | 0.86 | 0.80 | 0.009 | 0.12 | 2017,2022,2024 | +0.20 | si/si/si | 0.36 |
| UNIVERSO|tipo=uscita_100|segno=corto|tenuta=5|copertura=spy | 387 | 35.4 | 21.1 | 0.36 | 0.88 | 0.81 | 0.008 | 0.11 | 2016,2017,2019,2020,2023,2024 | -0.01 | si/NO/si | 0.36 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=QQQ|segno=lungo | 71 | 20.1 | 4.2 | 0.36 | 1.08 | 0.87 | 0.001 | 0.06 | 2016,2018,2024 | +0.04 | si/NO/NO | 0.36 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 36 | 45.1 | 4.2 | 0.35 | 1.40 | 0.93 | 0.000 | 0.02 | 2016,2022,2024 | +0.08 | si/NO/si | 0.35 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=SPY|segno=lungo | 71 | 17.5 | 4.2 | 0.35 | 0.99 | 0.84 | 0.002 | 0.07 | 2016,2018,2021,2024 | +0.05 | si/NO/NO | 0.35 |
| VETRINA|calendario=ultimo giorno del mese|entrata=0|uscita=5|orizzonte=21|verso=con | 104 | 19.3 | 12.2 | 0.35 | 1.19 | 0.88 | 0.000 | 0.04 | 2016,2018,2019 | -0.04 | si/NO/si | 0.33 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 71 | 36.1 | 4.2 | 0.35 | 0.95 | 0.83 | 0.003 | 0.08 | 2016,2018,2022 | +0.13 | si/si/NO | 0.35 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=QQQ|segno=lungo | 83 | 19.9 | 4.2 | 0.35 | 1.03 | 0.84 | 0.002 | 0.07 | 2018,2022 | +0.06 | si/si/si | 0.35 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=1|orizzonte=21|verso=contro | 35 | 29.1 | 11.5 | 0.35 | 1.03 | 0.84 | 0.002 | 0.06 | 2018,2020 | +0.01 | si/NO/si | 0.35 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=IWM|segno=lungo | 108 | 30.8 | 4.2 | 0.35 | 1.06 | 0.86 | 0.001 | 0.06 | 2018,2019,2023 | +0.26 | si/si/si | 0.35 |
| SPLIT|entrata=-1|tenuta=5|segno=corto|copertura=spy | 70 | 73.7 | 19.2 | 0.34 | 1.16 | 0.87 | 0.001 | 0.04 | 2019,2024 | -0.00 | si/si/si | 0.34 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=IWM-SPY|segno=corto | 35 | 13.0 | 6.6 | 0.34 | 0.91 | 0.81 | 0.004 | 0.09 | 2019,2020 | -0.00 | si/si/si | 0.34 |
| UNIVERSO|tipo=ingresso_100|segno=lungo|tenuta=63|copertura=pura | 761 | 182.4 | 4.6 | 0.34 | 1.06 | 0.85 | 0.001 | 0.06 | 2018,2021,2022 | +1.02 | si/si/si | 0.34 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=IWM|segno=corto | 36 | 31.1 | 5.9 | 0.33 | 1.15 | 0.89 | 0.000 | 0.03 | 2016,2017,2023 | -0.03 | si/NO/si | 0.33 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=SPY|segno=lungo | 36 | 18.4 | 4.2 | 0.31 | 0.89 | 0.82 | 0.001 | 0.05 | 2017,2021,2022,2024 | +0.02 | si/NO/si | 0.31 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 71 | 46.2 | 4.2 | 0.31 | 0.99 | 0.84 | 0.000 | 0.04 | 2018,2021,2022 | +0.32 | si/si/si | 0.31 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=IWM-SPY|segno=corto | 71 | 13.3 | 10.0 | 0.31 | 1.01 | 0.84 | 0.000 | 0.03 | 2020 | -0.02 | si/si/si | 0.31 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=QQQ|segno=lungo | 108 | 10.2 | 4.2 | 0.30 | 0.89 | 0.81 | 0.001 | 0.05 | 2018,2020,2021,2022 | +0.04 | si/NO/si | 0.30 |
| SALTO|soglia=0.05|condizione=nessuna|verso=con|tenuta=20|copertura=pura | 8183 | 9.1 | 6.9 | 0.30 | 0.91 | 0.82 | 0.001 | 0.04 | 2016,2017,2019,2021,2022 | -0.19 | si/si/si | 0.30 |
| SPLIT|entrata=0|tenuta=63|segno=lungo|copertura=pura | 70 | 336.9 | 8.5 | 0.30 | 0.94 | 0.82 | 0.000 | 0.04 | 2017,2018,2019,2022 | +0.11 | si/NO/si | 0.30 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 108 | 28.2 | 4.2 | 0.29 | 0.91 | 0.82 | 0.000 | 0.04 | 2018,2020,2022 | +0.46 | si/si/si | 0.29 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=QQQ|segno=corto | 108 | 13.8 | 5.9 | 0.29 | 0.86 | 0.81 | 0.001 | 0.04 | 2016,2017,2019 | -0.08 | si/NO/si | 0.29 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=IWM|segno=lungo | 71 | 20.4 | 4.2 | 0.29 | 0.83 | 0.80 | 0.001 | 0.04 | 2016,2018,2019,2024 | +0.06 | si/NO/NO | 0.29 |
| UNIVERSO|tipo=uscita_500|segno=corto|tenuta=63|copertura=spy | 1502 | 39.6 | 41.5 | 0.29 | 0.86 | 0.80 | 0.001 | 0.05 | 2016,2018,2019,2023 | +0.05 | NO/si/si | 0.29 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=IWM-SPY|segno=corto | 36 | 11.3 | 7.1 | 0.28 | 0.86 | 0.81 | 0.001 | 0.04 | 2017,2020 | -0.00 | si/NO/si | 0.28 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=IWM-SPY|segno=corto | 71 | 7.6 | 6.7 | 0.28 | 0.86 | 0.81 | 0.001 | 0.04 | 2016,2018,2020,2023 | -0.01 | si/si/si | 0.28 |
| SPLIT|entrata=-1|tenuta=63|segno=lungo|copertura=pura | 70 | 324.3 | 8.5 | 0.28 | 0.93 | 0.82 | 0.000 | 0.03 | 2017,2018,2019,2022 | +0.11 | si/NO/si | 0.28 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=IWM-SPY|segno=corto | 75 | 8.0 | 8.0 | 0.28 | 1.02 | 0.84 | 0.000 | 0.02 | 2016,2019,2022 | -0.00 | NO/si/NO | 0.28 |
| SPLIT|entrata=-1|tenuta=21|segno=lungo|copertura=pura | 70 | 153.7 | 8.4 | 0.28 | 1.11 | 0.87 | 0.000 | 0.01 | 2018,2019,2024 | +0.04 | si/si/si | 0.28 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=SPY|segno=lungo | 36 | 39.0 | 4.2 | 0.28 | 0.73 | 0.78 | 0.001 | 0.05 | 2016,2017,2019,2023 | +0.10 | si/NO/si | 0.28 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=IWM|segno=lungo | 36 | 11.1 | 4.2 | 0.28 | 0.84 | 0.81 | 0.000 | 0.03 | 2017,2022 | +0.01 | si/NO/NO | 0.28 |
| SPLIT|entrata=0|tenuta=5|segno=corto|copertura=spy | 70 | 60.3 | 19.3 | 0.28 | 0.77 | 0.78 | 0.002 | 0.05 | 2016,2017,2019,2023,2024 | -0.00 | si/NO/si | 0.28 |
| SALTO|soglia=0.05|condizione=riempie|verso=con|tenuta=20|copertura=pura | 2422 | 37.5 | 14.0 | 0.27 | 0.79 | 0.79 | 0.001 | 0.04 | 2016,2017,2019,2021,2022 | -0.12 | si/si/si | 0.26 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=QQQ|segno=lungo | 36 | 43.6 | 4.2 | 0.27 | 0.89 | 0.82 | 0.000 | 0.02 | 2016,2018,2019,2023 | +0.11 | si/NO/si | 0.27 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=IWM-SPY|segno=corto | 35 | 5.2 | 5.2 | 0.27 | 0.82 | 0.82 | 0.000 | 0.03 | 2016,2017,2021,2022 | -0.00 | NO/NO/si | 0.27 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=SPY|segno=corto | 108 | 6.9 | 5.0 | 0.26 | 0.80 | 0.79 | 0.000 | 0.03 | 2017,2019 | -0.03 | si/NO/NO | 0.26 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=SPY|segno=lungo | 35 | 18.2 | 4.2 | 0.26 | 0.78 | 0.77 | 0.001 | 0.04 | 2020,2024 | +0.02 | si/NO/si | 0.26 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=IWM|segno=corto | 71 | 21.3 | 5.8 | 0.25 | 0.73 | 0.77 | 0.001 | 0.03 | 2016,2021,2023,2024 | -0.09 | si/NO/si | 0.25 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=QQQ|segno=lungo | 36 | 11.0 | 4.2 | 0.24 | 0.73 | 0.78 | 0.000 | 0.03 | 2017,2022,2024 | +0.01 | si/NO/si | 0.24 |
| SPLIT|entrata=-5|tenuta=5|segno=corto|copertura=spy | 70 | 50.5 | 19.1 | 0.24 | 0.72 | 0.76 | 0.001 | 0.03 | 2019,2020,2022 | +0.00 | si/NO/si | 0.24 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=IWM-SPY|segno=corto | 71 | 5.0 | 5.0 | 0.24 | 0.69 | 0.76 | 0.001 | 0.04 | 2016,2018,2021,2023 | -0.01 | NO/NO/si | 0.24 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=QQQ|segno=lungo | 83 | 8.3 | 4.2 | 0.24 | 0.72 | 0.76 | 0.001 | 0.03 | 2016,2017,2018 | +0.02 | si/NO/si | 0.24 |
| SPLIT|entrata=-5|tenuta=21|segno=corto|copertura=spy | 70 | 96.3 | 38.0 | 0.24 | 0.92 | 0.82 | 0.000 | 0.01 | 2022 | -0.00 | si/NO/si | 0.24 |
| UNIVERSO|tipo=ingresso_100|segno=corto|tenuta=21|copertura=spy | 749 | 50.6 | 32.7 | 0.24 | 0.75 | 0.77 | 0.000 | 0.03 | 2019,2020,2022,2023 | -0.01 | si/si/si | 0.25 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=SPY|segno=lungo | 36 | 34.3 | 4.2 | 0.23 | 0.72 | 0.78 | 0.000 | 0.02 | 2016,2017,2018,2019,2023 | +0.11 | si/NO/si | 0.23 |
| SALTO|soglia=0.1|condizione=conferma|verso=contro|tenuta=5|copertura=spy | 1412 | 28.7 | 15.7 | 0.23 | 0.70 | 0.76 | 0.000 | 0.03 | 2017,2021,2024 | +0.02 | si/si/si | 0.23 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=QQQ|segno=corto | 36 | 17.9 | 7.5 | 0.23 | 0.61 | 0.74 | 0.001 | 0.04 | 2017,2019,2022,2024 | -0.02 | si/NO/NO | 0.23 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=IWM-SPY|segno=corto | 83 | 3.5 | 6.1 | 0.23 | 0.76 | 0.78 | 0.000 | 0.02 | 2016,2018,2019,2023 | -0.00 | NO/NO/si | 0.23 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=QQQ|segno=lungo | 83 | 13.1 | 4.2 | 0.23 | 0.71 | 0.76 | 0.000 | 0.02 | 2022,2024 | +0.06 | si/NO/si | 0.23 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=IWM|segno=corto | 36 | 56.8 | 16.2 | 0.23 | 0.86 | 0.81 | 0.000 | 0.01 | 2017,2019,2023 | -0.26 | si/NO/si | 0.23 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=SPY|segno=corto | 71 | 10.0 | 5.0 | 0.22 | 0.68 | 0.77 | 0.000 | 0.02 | 2016,2019,2021,2023,2024 | -0.04 | si/NO/si | 0.22 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=QQQ|segno=corto | 71 | 12.3 | 5.0 | 0.22 | 0.66 | 0.76 | 0.000 | 0.02 | 2016,2019,2023,2024 | -0.05 | si/NO/si | 0.22 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=SPY|segno=corto | 36 | 34.8 | 10.0 | 0.22 | 0.63 | 0.75 | 0.000 | 0.02 | 2016,2017,2019,2023,2024 | -0.14 | si/NO/si | 0.22 |
| UNIVERSO|tipo=ingresso_100|segno=corto|tenuta=63|copertura=spy | 749 | 75.7 | 71.2 | 0.22 | 0.63 | 0.74 | 0.001 | 0.03 | 2019,2020,2022 | +0.00 | si/si/si | 0.22 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=QQQ|segno=lungo | 36 | 15.7 | 4.2 | 0.22 | 0.62 | 0.74 | 0.001 | 0.03 | 2017,2021,2022,2024 | +0.02 | si/NO/si | 0.22 |
| SALTO|soglia=0.1|condizione=riempie|verso=contro|tenuta=20|copertura=spy | 396 | 100.2 | 33.0 | 0.22 | 0.72 | 0.76 | 0.000 | 0.02 | 2018,2019 | -0.00 | si/NO/si | 0.27 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 71 | 20.0 | 4.2 | 0.21 | 0.68 | 0.75 | 0.000 | 0.02 | 2018,2019,2021 | +0.13 | si/NO/si | 0.21 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=QQQ|segno=lungo | 36 | 31.9 | 4.2 | 0.21 | 0.65 | 0.75 | 0.000 | 0.02 | 2016,2017,2019,2023 | +0.10 | si/NO/NO | 0.21 |
| SPLIT|entrata=-5|tenuta=63|segno=lungo|copertura=pura | 70 | 241.4 | 8.4 | 0.21 | 0.69 | 0.75 | 0.000 | 0.02 | 2017,2018,2019,2022 | +0.11 | si/NO/si | 0.21 |
| UNIVERSO|tipo=ingresso_100|segno=lungo|tenuta=21|copertura=pura | 761 | 59.1 | 4.2 | 0.21 | 0.64 | 0.74 | 0.000 | 0.02 | 2016,2018,2021,2022,2024 | +0.42 | si/NO/si | 0.20 |
| UNIVERSO|tipo=ingresso_500|segno=lungo|tenuta=63|copertura=pura | 1640 | 50.1 | 6.4 | 0.21 | 0.57 | 0.72 | 0.001 | 0.04 | 2016,2018,2022,2023 | +0.95 | si/si/si | 0.18 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=IWM|segno=lungo | 35 | 29.5 | 4.2 | 0.21 | 0.66 | 0.75 | 0.000 | 0.02 | 2016,2017,2022,2024 | +0.07 | si/NO/si | 0.21 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 71 | 22.1 | 4.2 | 0.20 | 0.62 | 0.73 | 0.000 | 0.02 | 2018,2021,2022 | +0.26 | si/si/si | 0.20 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=QQQ|segno=lungo | 35 | 13.1 | 4.2 | 0.19 | 0.58 | 0.71 | 0.000 | 0.03 | 2017,2018,2023,2024 | +0.02 | si/NO/NO | 0.19 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=1|orizzonte=63|verso=contro | 105 | 11.1 | 11.5 | 0.19 | 0.60 | 0.73 | 0.000 | 0.02 | 2016,2017,2020,2021,2023 | +0.03 | NO/NO/NO | 0.21 |
| SPLIT|entrata=-5|tenuta=63|segno=corto|copertura=spy | 70 | 157.6 | 85.6 | 0.19 | 0.56 | 0.71 | 0.000 | 0.02 | 2020,2021 | -0.00 | si/NO/si | 0.19 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=0|orizzonte=63|verso=contro | 35 | 14.3 | 10.5 | 0.18 | 0.57 | 0.72 | 0.000 | 0.02 | 2020,2022,2023 | +0.00 | si/NO/si | 0.18 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=5|copertura=spy | 1611 | 16.5 | 20.1 | 0.18 | 0.53 | 0.70 | 0.000 | 0.02 | 2016,2017,2022 | +0.00 | NO/NO/si | 0.18 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=IWM-SPY|segno=lungo | 76 | 5.1 | 7.1 | 0.18 | 0.58 | 0.72 | 0.000 | 0.01 | 2016,2018,2022,2024 | +0.01 | NO/NO/NO | 0.18 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=QQQ|segno=lungo | 36 | 43.0 | 4.2 | 0.18 | 0.63 | 0.73 | 0.000 | 0.01 | 2018,2022 | +0.25 | si/NO/si | 0.18 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 36 | 25.2 | 4.2 | 0.16 | 0.70 | 0.76 | 0.000 | 0.00 | 2016,2017,2019,2022,2024 | +0.09 | si/NO/si | 0.16 |
| SALTO|soglia=0.1|condizione=riempie|verso=contro|tenuta=20|copertura=pura | 415 | 86.6 | 19.3 | 0.16 | 0.52 | 0.70 | 0.000 | 0.01 | 2018,2019,2023 | +0.05 | si/NO/si | 0.21 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=IWM-SPY|segno=lungo | 36 | 6.3 | 7.2 | 0.16 | 0.60 | 0.73 | 0.000 | 0.00 | 2018,2019,2020 | +0.00 | NO/NO/NO | 0.16 |
| SPLIT|entrata=0|tenuta=21|segno=corto|copertura=spy | 70 | 69.8 | 38.0 | 0.16 | 0.56 | 0.71 | 0.000 | 0.01 | 2016,2017,2021,2022,2023 | -0.00 | si/NO/NO | 0.16 |
| SPLIT|entrata=0|tenuta=21|segno=lungo|copertura=pura | 70 | 87.4 | 8.4 | 0.16 | 0.55 | 0.71 | 0.000 | 0.01 | 2018,2019,2024 | +0.04 | si/NO/si | 0.16 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=IWM|segno=lungo | 36 | 26.1 | 4.2 | 0.15 | 0.44 | 0.67 | 0.000 | 0.02 | 2016,2017,2019,2022,2023 | +0.11 | si/NO/NO | 0.15 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=QQQ|segno=lungo | 36 | 8.0 | 4.2 | 0.15 | 0.46 | 0.68 | 0.000 | 0.02 | 2018,2021 | +0.01 | si/NO/si | 0.15 |
| SALTO|soglia=0.1|condizione=conferma|verso=contro|tenuta=5|copertura=pura | 1443 | 25.3 | 10.2 | 0.15 | 0.57 | 0.72 | 0.000 | 0.00 | 2017,2021,2024 | +0.18 | si/si/si | 0.15 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=SPY|segno=lungo | 35 | 7.9 | 4.2 | 0.14 | 0.41 | 0.65 | 0.000 | 0.02 | 2018,2020,2023,2024 | +0.02 | si/NO/si | 0.14 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=1|orizzonte=21|verso=contro | 105 | 6.6 | 11.5 | 0.14 | 0.42 | 0.66 | 0.000 | 0.01 | 2016,2018,2020,2023 | +0.03 | NO/NO/NO | 0.14 |
| SALTO|soglia=0.05|condizione=conferma|verso=contro|tenuta=1|copertura=spy | 7213 | 3.2 | 9.8 | 0.13 | 0.43 | 0.67 | 0.000 | 0.01 | 2016,2017,2018,2019,2022,2023,2024 | +0.02 | NO/si/si | 0.13 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=SPY|segno=lungo | 83 | 5.7 | 4.2 | 0.13 | 0.43 | 0.67 | 0.000 | 0.01 | 2018,2022,2023,2024 | +0.05 | si/NO/NO | 0.13 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=IWM-SPY|segno=corto | 35 | 7.5 | 10.6 | 0.13 | 0.40 | 0.66 | 0.000 | 0.01 | 2016,2017,2019,2022,2023 | -0.01 | NO/NO/si | 0.13 |
| SPLIT|entrata=-1|tenuta=63|segno=corto|copertura=spy | 70 | 107.7 | 86.1 | 0.13 | 0.39 | 0.65 | 0.000 | 0.01 | 2020,2021,2023,2024 | -0.00 | si/NO/si | 0.13 |
| SALTO|soglia=0.05|condizione=nessuna|verso=con|tenuta=1|copertura=pura | 14179 | 2.9 | 6.7 | 0.12 | 0.30 | 0.62 | 0.001 | 0.04 | 2016,2018,2019,2022,2023,2024 | -0.04 | NO/si/NO | 0.09 |
| SALTO|soglia=0.05|condizione=riempie|verso=con|tenuta=20|copertura=spy | 2348 | 14.0 | 21.0 | 0.12 | 0.37 | 0.65 | 0.000 | 0.01 | 2016,2017,2018,2019,2021 | +0.03 | NO/NO/NO | 0.11 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=IWM|segno=lungo | 71 | 6.9 | 4.2 | 0.12 | 0.37 | 0.64 | 0.000 | 0.01 | 2016,2017,2018,2019,2024 | +0.04 | si/NO/NO | 0.12 |
| SPLIT|entrata=-5|tenuta=5|segno=corto|copertura=pura | 70 | 29.0 | 14.1 | 0.12 | 0.40 | 0.65 | 0.000 | 0.01 | 2018,2019,2020 | -0.01 | si/NO/si | 0.12 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=IWM|segno=lungo | 35 | 19.6 | 4.2 | 0.12 | 0.42 | 0.66 | 0.000 | 0.00 | 2016,2017,2023,2024 | +0.09 | si/NO/si | 0.12 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=SPY|segno=lungo | 36 | 4.8 | 4.2 | 0.12 | 0.36 | 0.64 | 0.000 | 0.01 | 2017,2021,2022,2024 | +0.01 | si/NO/si | 0.12 |
| SPLIT|entrata=-5|tenuta=21|segno=lungo|copertura=pura | 70 | 63.5 | 8.3 | 0.12 | 0.54 | 0.71 | 0.000 | 0.00 | 2016,2017,2018,2020,2024 | +0.04 | si/NO/si | 0.12 |
| SALTO|soglia=0.05|condizione=conferma|verso=con|tenuta=20|copertura=pura | 4811 | 7.1 | 10.9 | 0.12 | 0.35 | 0.64 | 0.000 | 0.01 | 2016,2017,2019,2022 | -0.18 | NO/si/si | 0.12 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=IWM|segno=corto | 36 | 6.5 | 6.7 | 0.11 | 0.33 | 0.63 | 0.000 | 0.01 | 2016,2017,2022,2023 | -0.01 | NO/NO/NO | 0.11 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=IWM-SPY|segno=corto | 36 | 3.9 | 7.4 | 0.10 | 0.33 | 0.63 | 0.000 | 0.01 | 2016,2017,2018,2024 | -0.01 | NO/NO/si | 0.10 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=1|orizzonte=63|verso=contro | 35 | 8.9 | 11.5 | 0.10 | 0.28 | 0.61 | 0.000 | 0.02 | 2020,2022,2023 | +0.01 | NO/NO/si | 0.10 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=IWM|segno=corto | 71 | 9.6 | 9.2 | 0.10 | 0.29 | 0.62 | 0.000 | 0.01 | 2016,2017,2020,2022,2023 | -0.13 | si/NO/NO | 0.10 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 108 | 8.5 | 4.2 | 0.10 | 0.30 | 0.62 | 0.000 | 0.01 | 2018,2021,2022,2024 | +0.27 | si/NO/si | 0.10 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=IWM-SPY|segno=corto | 35 | 2.2 | 5.7 | 0.09 | 0.33 | 0.63 | 0.000 | 0.00 | 2016,2017,2021,2022 | -0.00 | NO/NO/si | 0.09 |
| SALTO|soglia=0.05|condizione=riempie|verso=con|tenuta=1|copertura=spy | 3111 | 4.1 | 12.5 | 0.09 | 0.29 | 0.61 | 0.000 | 0.01 | 2016,2017,2018,2020,2023,2024 | +0.02 | NO/NO/NO | 0.09 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 108 | 11.6 | 4.2 | 0.09 | 0.31 | 0.62 | 0.000 | 0.01 | 2018,2020,2021,2022 | +0.51 | si/NO/si | 0.09 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|orizzonte=63|verso=contro | 35 | 5.3 | 10.5 | 0.09 | 0.33 | 0.63 | 0.000 | 0.00 | 2016,2020,2022 | +0.01 | NO/NO/NO | 0.09 |
| NOTIZIA|rho=5|sigma=4|verso=contro|tenuta=1|copertura=pura | 1396 | 3.4 | 9.8 | 0.09 | 0.31 | 0.63 | 0.000 | 0.00 | 2017,2018,2019,2022,2024 | +0.00 | NO/NO/NO | 0.09 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=SPY|segno=lungo | 71 | 3.6 | 4.2 | 0.09 | 0.27 | 0.60 | 0.000 | 0.01 | 2016,2018,2019,2023,2024 | +0.03 | NO/NO/NO | 0.09 |
| SPLIT|entrata=0|tenuta=63|segno=corto|copertura=spy | 70 | 71.5 | 86.0 | 0.09 | 0.26 | 0.60 | 0.000 | 0.01 | 2016,2021,2023,2024 | -0.00 | NO/NO/si | 0.09 |
| UNIVERSO|tipo=ingresso_500|segno=lungo|tenuta=5|copertura=pura | 1640 | 9.4 | 9.8 | 0.08 | 0.22 | 0.59 | 0.000 | 0.02 | 2018,2022,2023 | +0.19 | NO/NO/si | 0.08 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=IWM-SPY|segno=lungo | 36 | 1.4 | 4.6 | 0.08 | 0.24 | 0.59 | 0.000 | 0.01 | 2018,2019,2022,2023,2024 | -0.00 | NO/NO/NO | 0.08 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=SPY|segno=lungo | 71 | 5.7 | 4.2 | 0.08 | 0.25 | 0.60 | 0.000 | 0.01 | 2018,2019,2021 | +0.11 | si/NO/si | 0.08 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=IWM|segno=corto | 108 | 6.8 | 10.0 | 0.07 | 0.23 | 0.59 | 0.000 | 0.01 | 2016,2017,2019,2023 | -0.27 | NO/NO/si | 0.07 |
| UNIVERSO|tipo=uscita_500|segno=corto|tenuta=21|copertura=spy | 1502 | 9.5 | 36.7 | 0.07 | 0.23 | 0.59 | 0.000 | 0.01 | 2016,2018,2020,2021,2023 | +0.01 | NO/NO/si | 0.07 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=IWM|segno=lungo | 36 | 11.7 | 4.2 | 0.07 | 0.21 | 0.58 | 0.000 | 0.01 | 2016,2018,2019,2022,2023 | +0.12 | si/NO/si | 0.07 |
| SALTO|soglia=0.1|condizione=conferma|verso=contro|tenuta=20|copertura=pura | 1334 | 14.5 | 17.3 | 0.06 | 0.21 | 0.58 | 0.000 | 0.00 | 2017,2018,2020,2023,2024 | +0.23 | NO/NO/si | 0.05 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=21|copertura=pura | 1640 | 14.3 | 33.5 | 0.06 | 0.17 | 0.57 | 0.000 | 0.02 | 2017,2019,2020,2023,2024 | -0.73 | NO/NO/si | 0.09 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=21|copertura=spy | 387 | 12.8 | 43.1 | 0.06 | 0.14 | 0.56 | 0.001 | 0.03 | 2018,2021,2022,2024 | +0.00 | NO/NO/NO | 0.06 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|orizzonte=21|verso=contro | 35 | 2.9 | 10.5 | 0.05 | 0.17 | 0.57 | 0.000 | 0.01 | 2016,2017,2020,2022 | +0.01 | NO/NO/NO | 0.05 |
| NOTIZIA|rho=3|sigma=2|verso=contro|tenuta=20|copertura=spy | 5007 | 1.5 | 12.6 | 0.05 | 0.14 | 0.56 | 0.000 | 0.01 | 2017,2018,2020,2023 | +0.02 | NO/NO/si | 0.06 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=IWM|segno=lungo | 75 | 4.4 | 4.2 | 0.04 | 0.15 | 0.56 | 0.000 | 0.00 | 2019,2020,2021,2023,2024 | +0.14 | si/NO/si | 0.04 |
| NOTIZIA|rho=5|sigma=2|verso=contro|tenuta=20|copertura=pura | 1605 | 5.5 | 21.0 | 0.04 | 0.12 | 0.55 | 0.000 | 0.01 | 2017,2019,2021,2024 | -0.06 | NO/NO/si | 0.07 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=SPY|segno=lungo | 108 | 1.2 | 4.2 | 0.04 | 0.13 | 0.55 | 0.000 | 0.01 | 2018,2020,2021 | +0.04 | NO/NO/si | 0.04 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=IWM|segno=corto | 108 | 1.8 | 5.9 | 0.04 | 0.12 | 0.55 | 0.000 | 0.00 | 2016,2017,2019,2020 | -0.07 | NO/NO/NO | 0.04 |
| SALTO|soglia=0.1|condizione=conferma|verso=contro|tenuta=20|copertura=spy | 1307 | 6.2 | 25.1 | 0.03 | 0.10 | 0.54 | 0.000 | 0.01 | 2016,2017,2020,2023 | -0.00 | NO/NO/NO | 0.02 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=QQQ|segno=lungo | 71 | 2.7 | 4.2 | 0.03 | 0.10 | 0.54 | 0.000 | 0.01 | 2016,2017,2018,2022 | +0.09 | NO/NO/NO | 0.03 |
| SPLIT|entrata=-1|tenuta=21|segno=corto|copertura=spy | 70 | 13.4 | 38.1 | 0.03 | 0.12 | 0.55 | 0.000 | 0.00 | 2020,2021,2023 | -0.00 | NO/NO/si | 0.03 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=IWM|segno=corto | 35 | 2.5 | 6.2 | 0.03 | 0.09 | 0.54 | 0.000 | 0.01 | 2016,2017,2019,2021,2022 | -0.02 | NO/NO/si | 0.03 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=IWM|segno=corto | 71 | 4.4 | 15.8 | 0.03 | 0.09 | 0.54 | 0.000 | 0.00 | 2016,2017,2019,2020,2023,2024 | -0.31 | NO/NO/NO | 0.03 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=IWM|segno=lungo | 35 | 2.4 | 4.2 | 0.03 | 0.08 | 0.53 | 0.000 | 0.01 | 2018,2020,2023,2024 | +0.03 | NO/NO/NO | 0.03 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=QQQ|segno=lungo | 71 | 2.9 | 4.2 | 0.03 | 0.08 | 0.53 | 0.000 | 0.01 | 2018,2019,2021,2022 | +0.17 | NO/NO/si | 0.03 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=5|copertura=pura | 389 | 3.4 | 10.2 | 0.02 | 0.05 | 0.52 | 0.001 | 0.03 | 2018,2021,2022 | +0.06 | NO/NO/si | 0.02 |
| SPLIT|entrata=-1|tenuta=5|segno=corto|copertura=pura | 70 | 5.9 | 14.2 | 0.02 | 0.08 | 0.53 | 0.000 | 0.00 | 2016,2019,2020,2021,2023,2024 | -0.01 | NO/NO/NO | 0.02 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=SPY|segno=corto | 108 | 0.9 | 5.9 | 0.02 | 0.07 | 0.53 | 0.000 | 0.01 | 2016,2017,2019,2020,2024 | -0.06 | NO/NO/NO | 0.02 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=IWM|segno=corto | 83 | 1.3 | 8.0 | 0.02 | 0.08 | 0.53 | 0.000 | 0.00 | 2016,2018,2019,2020 | -0.06 | NO/NO/si | 0.02 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=SPY|segno=corto | 71 | 1.4 | 5.8 | 0.02 | 0.07 | 0.53 | 0.000 | 0.01 | 2016,2017,2019,2021,2023,2024 | -0.07 | NO/NO/si | 0.02 |
| SALTO|soglia=0.1|condizione=conferma|verso=con|tenuta=1|copertura=pura | 1560 | 1.8 | 8.1 | 0.02 | 0.04 | 0.52 | 0.000 | 0.02 | 2016,2018,2019,2021,2022,2023,2024 | -0.09 | NO/NO/NO | 0.02 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=QQQ|segno=lungo | 83 | 0.8 | 4.2 | 0.02 | 0.05 | 0.52 | 0.000 | 0.01 | 2019,2022,2023,2024 | +0.04 | NO/NO/si | 0.02 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=QQQ|segno=corto | 108 | 0.6 | 7.6 | 0.01 | 0.03 | 0.51 | 0.000 | 0.01 | 2016,2017,2019,2023,2024 | -0.08 | NO/NO/NO | 0.01 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=IWM-SPY|segno=corto | 36 | 0.3 | 6.1 | 0.01 | 0.04 | 0.51 | 0.000 | 0.00 | 2017,2018,2021,2023,2024 | -0.01 | NO/NO/si | 0.01 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=IWM-SPY|segno=lungo | 108 | 0.1 | 4.6 | 0.01 | 0.02 | 0.51 | 0.000 | 0.01 | 2018,2019,2022,2023,2024 | -0.00 | NO/NO/NO | 0.01 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=IWM-SPY|segno=corto | 108 | 0.0 | 7.1 | 0.00 | 0.00 | 0.50 | 0.000 | 0.00 | 2016,2017,2018,2020,2023 | -0.01 | NO/NO/si | 0.00 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=QQQ|segno=lungo | 36 | -1.4 | 4.2 | -0.01 | -0.02 | 0.49 | 0.000 | 0.00 | 2018,2020,2021,2022,2024 | +0.15 | NO/NO/si | -0.01 |
| SALTO|soglia=0.1|condizione=riempie|verso=contro|tenuta=5|copertura=pura | 450 | -3.7 | 11.6 | -0.01 | -0.04 | 0.48 | 0.000 | 0.00 | 2017,2019,2021 | +0.03 | NO/NO/si | -0.01 |
| NOTIZIA|rho=3|sigma=2|verso=contro|tenuta=20|copertura=pura | 5230 | -0.4 | 10.6 | -0.01 | -0.04 | 0.48 | 0.000 | 0.00 | 2017,2018,2020,2023 | +0.05 | NO/NO/si | -0.00 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=5|copertura=spy | 430 | -4.9 | 19.4 | -0.02 | -0.07 | 0.47 | 0.000 | 0.00 | 2016,2018,2020,2022,2023 | -0.00 | NO/NO/NO | -0.02 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=IWM-SPY|segno=corto | 36 | -0.4 | 5.5 | -0.02 | -0.06 | 0.47 | 0.000 | 0.00 | 2016,2017,2018,2020 | +0.00 | NO/NO/NO | -0.02 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=SPY|segno=corto | 83 | -0.7 | 7.1 | -0.02 | -0.07 | 0.47 | 0.000 | 0.00 | 2016,2017,2018,2020 | -0.03 | NO/NO/NO | -0.02 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=SPY|segno=corto | 36 | -4.6 | 16.3 | -0.02 | -0.08 | 0.47 | 0.000 | 0.00 | 2016,2017,2019,2021,2023,2024 | -0.24 | NO/NO/NO | -0.02 |
| SPLIT|entrata=0|tenuta=5|segno=lungo|copertura=pura | 70 | -7.4 | 8.3 | -0.03 | -0.08 | 0.47 | 0.000 | 0.01 | 2018,2020,2022 | +0.01 | NO/NO/si | -0.03 |
| NOTIZIA|rho=5|sigma=2|verso=contro|tenuta=1|copertura=pura | 1693 | -1.2 | 9.8 | -0.03 | -0.09 | 0.46 | 0.000 | 0.00 | 2017,2019,2020,2022,2024 | -0.00 | NO/NO/NO | -0.03 |
| SALTO|soglia=0.1|condizione=nessuna|verso=contro|tenuta=5|copertura=pura | 2729 | -3.5 | 10.4 | -0.03 | -0.09 | 0.46 | 0.000 | 0.00 | 2017,2019,2021 | +0.14 | NO/NO/NO | 0.00 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=SPY|segno=corto | 108 | -1.3 | 7.6 | -0.03 | -0.09 | 0.46 | 0.000 | 0.01 | 2016,2017,2019,2022,2023,2024 | -0.07 | NO/NO/NO | -0.03 |
| UNIVERSO|tipo=uscita_500|segno=corto|tenuta=5|copertura=spy | 1502 | -2.5 | 20.6 | -0.04 | -0.09 | 0.46 | 0.000 | 0.01 | 2016,2018,2019,2020,2023 | -0.00 | NO/NO/NO | -0.04 |
| NOTIZIA|rho=5|sigma=2|verso=contro|tenuta=20|copertura=spy | 1547 | -5.1 | 26.4 | -0.04 | -0.12 | 0.45 | 0.000 | 0.01 | 2017,2019,2021,2022 | +0.02 | NO/NO/NO | -0.01 |
| SALTO|soglia=0.05|condizione=riempie|verso=con|tenuta=5|copertura=spy | 2835 | -3.8 | 15.1 | -0.05 | -0.13 | 0.45 | 0.000 | 0.00 | 2016,2017,2018,2020 | +0.02 | NO/NO/si | -0.10 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|orizzonte=63|verso=con | 34 | -5.2 | 12.4 | -0.05 | -0.15 | 0.44 | 0.000 | 0.00 | 2016,2018,2019,2023 | -0.02 | NO/NO/NO | -0.05 |
| SALTO|soglia=0.05|condizione=conferma|verso=contro|tenuta=5|copertura=pura | 6109 | -3.1 | 8.9 | -0.05 | -0.18 | 0.43 | 0.000 | 0.00 | 2016,2017,2019,2021,2024 | +0.20 | NO/NO/NO | -0.05 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=5|copertura=pura | 450 | -19.2 | 11.3 | -0.06 | -0.21 | 0.42 | 0.000 | 0.00 | 2016,2018,2020,2022,2023,2024 | -0.03 | NO/NO/NO | -0.06 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=SPY|segno=corto | 71 | -4.9 | 10.0 | -0.06 | -0.18 | 0.43 | 0.000 | 0.00 | 2016,2017,2023,2024 | -0.15 | NO/NO/NO | -0.06 |
| SPLIT|entrata=0|tenuta=5|segno=corto|copertura=pura | 70 | -15.2 | 14.2 | -0.06 | -0.16 | 0.44 | 0.000 | 0.01 | 2016,2017,2019,2021,2023,2024 | -0.01 | NO/NO/NO | -0.06 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=IWM-SPY|segno=lungo | 83 | -0.9 | 5.1 | -0.06 | -0.18 | 0.43 | 0.000 | 0.00 | 2017,2019,2022,2023,2024 | +0.00 | NO/NO/NO | -0.06 |
| UNIVERSO|tipo=ingresso_100|segno=corto|tenuta=5|copertura=spy | 749 | -7.1 | 15.1 | -0.06 | -0.19 | 0.42 | 0.000 | 0.00 | 2016,2019,2022,2023 | -0.00 | NO/NO/NO | -0.06 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=IWM-SPY|segno=corto | 108 | -2.0 | 10.3 | -0.06 | -0.20 | 0.42 | 0.000 | 0.00 | 2016,2017,2018,2020,2024 | -0.02 | NO/NO/NO | -0.06 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|orizzonte=21|verso=contro | 34 | -6.6 | 12.5 | -0.07 | -0.24 | 0.40 | 0.000 | 0.00 | 2017,2020,2022,2023,2024 | +0.02 | NO/NO/si | -0.07 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=QQQ|segno=corto | 36 | -12.8 | 10.0 | -0.07 | -0.21 | 0.42 | 0.000 | 0.00 | 2016,2017,2019,2023 | -0.15 | NO/NO/NO | -0.07 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=SPY|segno=corto | 36 | -3.6 | 6.7 | -0.07 | -0.21 | 0.42 | 0.000 | 0.00 | 2016,2017,2019,2022,2023,2024 | -0.01 | NO/NO/NO | -0.07 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=SPY|segno=lungo | 36 | -15.9 | 4.2 | -0.08 | -0.29 | 0.39 | 0.000 | 0.00 | 2016,2018,2020,2022 | +0.24 | NO/NO/si | -0.08 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=IWM|segno=corto | 108 | -2.4 | 5.0 | -0.08 | -0.23 | 0.41 | 0.000 | 0.00 | 2016,2017,2019,2020,2021 | -0.03 | NO/NO/NO | -0.08 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=IWM|segno=lungo | 108 | -3.0 | 4.2 | -0.08 | -0.25 | 0.40 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2023 | +0.04 | NO/NO/si | -0.08 |
| NOTIZIA|rho=3|sigma=4|verso=con|tenuta=5|copertura=pura | 4013 | -3.4 | 11.6 | -0.08 | -0.31 | 0.38 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023 | -0.07 | NO/NO/NO | -0.08 |
| SALTO|soglia=0.05|condizione=riempie|verso=contro|tenuta=5|copertura=pura | 2930 | -8.6 | 9.6 | -0.09 | -0.23 | 0.41 | 0.000 | 0.01 | 2019,2021,2023,2024 | +0.04 | NO/NO/NO | -0.05 |
| SALTO|soglia=0.1|condizione=nessuna|verso=con|tenuta=20|copertura=pura | 2431 | -12.7 | 15.2 | -0.10 | -0.31 | 0.38 | 0.000 | 0.00 | 2016,2021,2022,2024 | -0.15 | NO/NO/NO | -0.09 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 108 | -6.8 | 4.2 | -0.10 | -0.29 | 0.38 | 0.000 | 0.00 | 2018,2020,2021,2022 | +0.24 | NO/NO/NO | -0.10 |
| SALTO|soglia=0.1|condizione=nessuna|verso=contro|tenuta=5|copertura=spy | 2663 | -8.9 | 14.8 | -0.10 | -0.28 | 0.39 | 0.000 | 0.00 | 2017,2019,2021,2024 | +0.02 | NO/NO/NO | -0.06 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=IWM-SPY|segno=lungo | 71 | -3.1 | 7.1 | -0.10 | -0.29 | 0.38 | 0.000 | 0.00 | 2016,2017,2018,2019,2022,2023 | +0.01 | NO/NO/NO | -0.10 |
| SALTO|soglia=0.05|condizione=riempie|verso=con|tenuta=5|copertura=pura | 2930 | -10.4 | 9.4 | -0.10 | -0.27 | 0.39 | 0.000 | 0.01 | 2016,2017,2018,2020,2022 | -0.05 | NO/NO/NO | -0.15 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=SPY|segno=corto | 108 | -7.4 | 10.0 | -0.11 | -0.32 | 0.38 | 0.000 | 0.00 | 2016,2017,2019,2023,2024 | -0.24 | NO/NO/NO | -0.11 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=SPY|segno=lungo | 71 | -9.3 | 4.2 | -0.11 | -0.34 | 0.37 | 0.000 | 0.00 | 2018,2019,2020,2021,2022 | +0.15 | NO/NO/si | -0.11 |
| NOTIZIA|rho=5|sigma=4|verso=contro|tenuta=20|copertura=pura | 1366 | -13.6 | 21.0 | -0.11 | -0.28 | 0.39 | 0.000 | 0.01 | 2017,2019,2021,2023,2024 | -0.05 | NO/NO/NO | -0.07 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=IWM|segno=lungo | 108 | -5.4 | 4.2 | -0.11 | -0.31 | 0.38 | 0.000 | 0.00 | 2018,2020,2021,2022,2023 | +0.07 | NO/NO/si | -0.11 |
| SPLIT|entrata=-1|tenuta=5|segno=lungo|copertura=pura | 70 | -28.4 | 8.3 | -0.11 | -0.39 | 0.35 | 0.000 | 0.00 | 2017,2018,2022 | +0.01 | NO/NO/NO | -0.11 |
| SALTO|soglia=0.1|condizione=riempie|verso=contro|tenuta=5|copertura=spy | 430 | -34.2 | 19.6 | -0.12 | -0.47 | 0.32 | 0.000 | 0.00 | 2017,2019,2021,2024 | +0.00 | NO/NO/si | -0.12 |
| NOTIZIA|rho=5|sigma=2|verso=con|tenuta=5|copertura=spy | 1595 | -8.2 | 17.1 | -0.12 | -0.42 | 0.34 | 0.000 | 0.00 | 2018,2020,2021,2023,2024 | -0.00 | NO/NO/NO | -0.12 |
| SALTO|soglia=0.05|condizione=conferma|verso=contro|tenuta=1|copertura=pura | 7458 | -4.3 | 6.8 | -0.12 | -0.30 | 0.38 | 0.000 | 0.01 | 2017,2020,2023,2024 | +0.05 | NO/NO/si | -0.12 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-1|uscita=1|orizzonte=21|verso=contro | 105 | -4.0 | 10.4 | -0.12 | -0.36 | 0.36 | 0.000 | 0.00 | 2016,2020,2023 | +0.01 | NO/NO/NO | -0.12 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=IWM-SPY|segno=lungo | 36 | -1.5 | 4.7 | -0.12 | -0.37 | 0.35 | 0.000 | 0.00 | 2017,2018,2019,2020,2023 | -0.00 | NO/NO/NO | -0.12 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=IWM|segno=corto | 108 | -6.4 | 7.6 | -0.13 | -0.37 | 0.35 | 0.000 | 0.00 | 2016,2017,2019,2024 | -0.07 | NO/NO/NO | -0.13 |
| SALTO|soglia=0.1|condizione=nessuna|verso=contro|tenuta=20|copertura=pura | 2431 | -18.1 | 15.6 | -0.14 | -0.43 | 0.33 | 0.000 | 0.00 | 2017,2018,2019,2020,2023 | +0.15 | NO/NO/si | -0.14 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=IWM-SPY|segno=lungo | 36 | -3.6 | 5.0 | -0.14 | -0.45 | 0.33 | 0.000 | 0.00 | 2017,2018,2019,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.14 |
| NOTIZIA|rho=5|sigma=2|verso=con|tenuta=5|copertura=pura | 1658 | -9.9 | 11.9 | -0.14 | -0.47 | 0.32 | 0.000 | 0.00 | 2016,2018,2020,2021,2023 | +0.02 | NO/NO/si | -0.14 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=SPY|segno=lungo | 36 | -7.3 | 4.2 | -0.14 | -0.43 | 0.33 | 0.000 | 0.00 | 2018,2020,2021 | +0.01 | NO/NO/si | -0.14 |
| NOTIZIA|rho=5|sigma=4|verso=con|tenuta=5|copertura=pura | 1387 | -10.7 | 12.0 | -0.15 | -0.50 | 0.31 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023 | +0.00 | NO/NO/NO | -0.15 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=IWM|segno=corto | 36 | -26.4 | 10.5 | -0.15 | -0.46 | 0.32 | 0.000 | 0.00 | 2016,2017,2020,2021,2024 | -0.12 | NO/NO/NO | -0.15 |
| NOTIZIA|rho=5|sigma=4|verso=con|tenuta=5|copertura=spy | 1342 | -10.4 | 17.3 | -0.15 | -0.54 | 0.29 | 0.000 | 0.00 | 2018,2020,2021,2023 | +0.00 | NO/NO/NO | -0.15 |
| SALTO|soglia=0.1|condizione=nessuna|verso=con|tenuta=5|copertura=pura | 2729 | -16.9 | 10.1 | -0.15 | -0.45 | 0.33 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | -0.14 | NO/NO/NO | -0.19 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=IWM|segno=corto | 35 | -13.8 | 7.2 | -0.15 | -0.46 | 0.33 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022 | -0.03 | NO/NO/si | -0.15 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 71 | -24.4 | 4.2 | -0.16 | -0.50 | 0.31 | 0.000 | 0.00 | 2017,2018,2021,2022 | +0.31 | NO/NO/si | -0.16 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=QQQ|segno=corto | 71 | -17.1 | 10.0 | -0.16 | -0.48 | 0.32 | 0.000 | 0.00 | 2016,2017,2020,2023,2024 | -0.17 | NO/NO/NO | -0.16 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=IWM|segno=lungo | 35 | -12.9 | 4.2 | -0.16 | -0.47 | 0.30 | 0.000 | 0.00 | 2018,2019,2020,2023,2024 | +0.02 | NO/NO/NO | -0.16 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=QQQ|segno=corto | 71 | -12.8 | 5.9 | -0.16 | -0.48 | 0.32 | 0.000 | 0.00 | 2019,2020,2021,2023,2024 | -0.09 | NO/NO/si | -0.16 |
| SALTO|soglia=0.1|condizione=nessuna|verso=contro|tenuta=20|copertura=spy | 2376 | -17.9 | 20.6 | -0.17 | -0.50 | 0.31 | 0.000 | 0.00 | 2017,2018,2019,2020,2022,2023 | -0.02 | NO/NO/NO | -0.17 |
| SALTO|soglia=0.1|condizione=conferma|verso=contro|tenuta=1|copertura=pura | 1560 | -18.0 | 8.1 | -0.17 | -0.43 | 0.32 | 0.000 | 0.00 | 2016,2017,2020,2021,2023 | +0.09 | NO/NO/si | -0.17 |
| NOTIZIA|rho=5|sigma=4|verso=contro|tenuta=20|copertura=spy | 1323 | -20.7 | 26.7 | -0.18 | -0.47 | 0.32 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023 | -0.00 | NO/NO/NO | -0.13 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=IWM-SPY|segno=lungo | 71 | -3.6 | 5.0 | -0.18 | -0.58 | 0.28 | 0.000 | 0.00 | 2016,2017,2019,2022,2024 | +0.01 | NO/NO/NO | -0.18 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|orizzonte=63|verso=contro | 34 | -19.6 | 12.4 | -0.18 | -0.58 | 0.28 | 0.000 | 0.00 | 2016,2017,2020,2021,2022,2024 | +0.02 | NO/NO/NO | -0.18 |
| SALTO|soglia=0.05|condizione=nessuna|verso=con|tenuta=5|copertura=pura | 11041 | -5.8 | 7.7 | -0.19 | -0.54 | 0.29 | 0.000 | 0.00 | 2018,2020,2022,2023 | -0.20 | NO/NO/si | -0.20 |
| NOTIZIA|rho=5|sigma=4|verso=contro|tenuta=5|copertura=pura | 1387 | -13.5 | 12.2 | -0.19 | -0.62 | 0.27 | 0.000 | 0.00 | 2017,2019,2022,2024 | -0.00 | NO/NO/NO | -0.19 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=SPY|segno=lungo | 71 | -11.4 | 4.2 | -0.19 | -0.56 | 0.28 | 0.000 | 0.00 | 2017,2018,2020,2022 | +0.07 | NO/NO/NO | -0.19 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|orizzonte=21|verso=con | 34 | -18.4 | 12.5 | -0.19 | -0.68 | 0.25 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023 | -0.02 | NO/NO/NO | -0.19 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=IWM-SPY|segno=lungo | 36 | -5.1 | 5.9 | -0.19 | -0.63 | 0.26 | 0.000 | 0.00 | 2019,2022,2023,2024 | -0.00 | NO/NO/NO | -0.19 |
| SPLIT|entrata=-5|tenuta=21|segno=corto|copertura=pura | 70 | -104.7 | 33.0 | -0.20 | -0.89 | 0.19 | 0.000 | 0.00 | 2019,2021,2022,2023,2024 | -0.04 | NO/NO/NO | -0.20 |
| SALTO|soglia=0.1|condizione=nessuna|verso=con|tenuta=1|copertura=spy | 2987 | -10.4 | 11.7 | -0.20 | -0.49 | 0.31 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2024 | -0.01 | NO/NO/NO | -0.27 |
| UNIVERSO|tipo=ingresso_100|segno=lungo|tenuta=5|copertura=spy | 749 | -24.0 | 16.0 | -0.20 | -0.65 | 0.26 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2024 | +0.00 | NO/NO/NO | -0.20 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=IWM-SPY|segno=lungo | 71 | -3.0 | 4.6 | -0.20 | -0.61 | 0.27 | 0.000 | 0.00 | 2016,2017,2018,2019,2022,2024 | +0.00 | NO/NO/NO | -0.20 |
| NOTIZIA|rho=5|sigma=2|verso=contro|tenuta=5|copertura=pura | 1658 | -14.3 | 12.3 | -0.20 | -0.68 | 0.25 | 0.000 | 0.00 | 2017,2019,2022,2024 | -0.02 | NO/NO/NO | -0.20 |
| UNIVERSO|tipo=uscita_100|segno=corto|tenuta=5|copertura=pura | 389 | -29.8 | 16.2 | -0.21 | -0.47 | 0.32 | 0.000 | 0.01 | 2016,2017,2019,2020,2023,2024 | -0.06 | NO/NO/NO | -0.21 |
| NOTIZIA|rho=3|sigma=4|verso=contro|tenuta=20|copertura=spy | 3734 | -8.2 | 15.8 | -0.21 | -0.57 | 0.28 | 0.000 | 0.00 | 2016,2017,2018,2019,2023 | +0.02 | NO/NO/NO | -0.20 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=IWM|segno=corto | 75 | -20.4 | 11.9 | -0.21 | -0.71 | 0.24 | 0.000 | 0.00 | 2016,2017,2018,2019,2022 | -0.14 | NO/NO/NO | -0.21 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=63|copertura=spy | 387 | -89.1 | 102.0 | -0.21 | -0.53 | 0.30 | 0.000 | 0.00 | 2017,2018,2021,2022,2023,2024 | -0.02 | NO/NO/NO | -0.21 |
| SALTO|soglia=0.05|condizione=conferma|verso=con|tenuta=20|copertura=spy | 4618 | -10.0 | 14.9 | -0.21 | -0.64 | 0.26 | 0.000 | 0.00 | 2016,2017,2018,2019,2022,2023 | +0.00 | NO/NO/NO | -0.20 |
| SALTO|soglia=0.05|condizione=nessuna|verso=con|tenuta=20|copertura=spy | 7868 | -4.6 | 9.2 | -0.21 | -0.65 | 0.26 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2024 | -0.00 | NO/NO/NO | -0.21 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=IWM|segno=corto | 35 | -34.7 | 10.9 | -0.21 | -0.74 | 0.23 | 0.000 | 0.00 | 2018,2019,2020,2021,2022 | -0.09 | NO/NO/NO | -0.21 |
| NOTIZIA|rho=3|sigma=4|verso=contro|tenuta=20|copertura=pura | 3901 | -9.2 | 13.0 | -0.21 | -0.63 | 0.26 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | +0.06 | NO/NO/NO | -0.20 |
| SPLIT|entrata=-5|tenuta=5|segno=lungo|copertura=pura | 70 | -51.3 | 8.2 | -0.21 | -0.70 | 0.24 | 0.000 | 0.00 | 2016,2017,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.21 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=IWM|segno=lungo | 108 | -6.8 | 4.2 | -0.21 | -0.64 | 0.26 | 0.000 | 0.00 | 2018,2020,2021,2022,2023,2024 | +0.03 | NO/NO/NO | -0.21 |
| NOTIZIA|rho=5|sigma=2|verso=contro|tenuta=1|copertura=spy | 1628 | -8.8 | 13.4 | -0.21 | -0.65 | 0.27 | 0.000 | 0.00 | 2016,2017,2019,2022 | +0.00 | NO/NO/NO | -0.21 |
| SALTO|soglia=0.1|condizione=conferma|verso=con|tenuta=20|copertura=pura | 1334 | -49.1 | 17.4 | -0.21 | -0.70 | 0.24 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | -0.23 | NO/NO/NO | -0.20 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=IWM|segno=corto | 108 | -8.0 | 6.8 | -0.22 | -0.65 | 0.25 | 0.000 | 0.00 | 2016,2017,2022,2023,2024 | -0.04 | NO/NO/NO | -0.22 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-1|uscita=1|orizzonte=63|verso=con | 105 | -8.3 | 10.4 | -0.22 | -0.65 | 0.26 | 0.000 | 0.00 | 2017,2018,2019,2021,2022,2023,2024 | -0.01 | NO/NO/si | -0.22 |
| NOTIZIA|rho=5|sigma=4|verso=con|tenuta=20|copertura=pura | 1366 | -27.6 | 20.2 | -0.22 | -0.57 | 0.29 | 0.000 | 0.00 | 2016,2018,2020,2022,2023 | +0.05 | NO/NO/NO | -0.26 |
| SALTO|soglia=0.1|condizione=nessuna|verso=con|tenuta=20|copertura=spy | 2376 | -24.0 | 21.2 | -0.22 | -0.67 | 0.25 | 0.000 | 0.00 | 2016,2021,2022,2024 | +0.02 | NO/NO/NO | -0.22 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=IWM-SPY|segno=corto | 82 | -5.6 | 6.2 | -0.23 | -0.81 | 0.20 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023 | -0.00 | NO/NO/NO | -0.23 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=IWM|segno=corto | 36 | -38.3 | 8.0 | -0.23 | -0.65 | 0.25 | 0.000 | 0.00 | 2018,2020,2021,2024 | -0.11 | NO/NO/NO | -0.23 |
| NOTIZIA|rho=5|sigma=4|verso=contro|tenuta=1|copertura=spy | 1350 | -8.4 | 13.5 | -0.23 | -0.75 | 0.24 | 0.000 | 0.00 | 2016,2017,2018,2019,2022,2024 | +0.00 | NO/NO/NO | -0.23 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 108 | -21.1 | 4.2 | -0.23 | -0.71 | 0.24 | 0.000 | 0.00 | 2018,2020,2021,2022,2024 | +0.27 | NO/NO/NO | -0.23 |
| SPLIT|entrata=0|tenuta=21|segno=corto|copertura=pura | 70 | -128.8 | 33.0 | -0.23 | -0.81 | 0.21 | 0.000 | 0.00 | 2016,2017,2020,2021,2022,2023 | -0.04 | NO/NO/NO | -0.23 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=IWM|segno=lungo | 71 | -23.0 | 4.2 | -0.23 | -0.70 | 0.24 | 0.000 | 0.00 | 2017,2018,2019,2021,2023,2024 | +0.13 | NO/NO/si | -0.23 |
| SALTO|soglia=0.1|condizione=nessuna|verso=con|tenuta=5|copertura=spy | 2663 | -20.8 | 15.0 | -0.23 | -0.65 | 0.26 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | -0.02 | NO/NO/NO | -0.28 |
| SPLIT|entrata=-1|tenuta=21|segno=lungo|copertura=spy | 70 | -95.2 | 43.8 | -0.23 | -0.86 | 0.19 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2024 | +0.00 | NO/NO/NO | -0.23 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=IWM-SPY|segno=lungo | 108 | -3.4 | 5.9 | -0.24 | -0.69 | 0.25 | 0.000 | 0.00 | 2019,2022,2023,2024 | +0.00 | NO/NO/NO | -0.24 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=IWM|segno=lungo | 83 | -13.5 | 4.2 | -0.24 | -0.79 | 0.21 | 0.000 | 0.00 | 2017,2018,2021,2022,2023,2024 | +0.06 | NO/NO/NO | -0.24 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=20|copertura=pura | 415 | -125.3 | 19.4 | -0.24 | -0.76 | 0.23 | 0.000 | 0.00 | 2016,2017,2020,2021,2022,2023,2024 | -0.05 | NO/NO/NO | -0.28 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=IWM-SPY|segno=corto | 73 | -9.9 | 10.9 | -0.24 | -0.95 | 0.17 | 0.000 | 0.00 | 2016,2017,2019,2020,2022,2023 | -0.02 | NO/NO/NO | -0.24 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=IWM|segno=lungo | 108 | -11.8 | 4.2 | -0.24 | -0.83 | 0.20 | 0.000 | 0.00 | 2018,2021,2022,2023,2024 | +0.07 | NO/NO/NO | -0.24 |
| UNIVERSO|tipo=uscita_100|segno=corto|tenuta=63|copertura=spy | 387 | -103.3 | 90.5 | -0.24 | -0.61 | 0.27 | 0.000 | 0.00 | 2016,2017,2019,2020,2021 | +0.02 | NO/NO/NO | -0.24 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=IWM-SPY|segno=corto | 36 | -6.5 | 5.0 | -0.24 | -0.80 | 0.21 | 0.000 | 0.00 | 2016,2017,2018,2020,2023 | -0.00 | NO/NO/NO | -0.24 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=IWM-SPY|segno=lungo | 108 | -4.8 | 6.1 | -0.25 | -0.80 | 0.21 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023 | +0.01 | NO/NO/NO | -0.25 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=IWM-SPY|segno=corto | 36 | -6.6 | 5.9 | -0.25 | -0.81 | 0.21 | 0.000 | 0.00 | 2016,2017,2018,2020,2021 | +0.00 | NO/NO/si | -0.25 |
| SALTO|soglia=0.1|condizione=nessuna|verso=contro|tenuta=1|copertura=spy | 2987 | -13.0 | 11.7 | -0.25 | -0.63 | 0.27 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023 | +0.01 | NO/NO/NO | -0.18 |
| UNIVERSO|tipo=ingresso_500|segno=lungo|tenuta=21|copertura=pura | 1640 | -57.6 | 9.8 | -0.25 | -0.68 | 0.25 | 0.000 | 0.00 | 2016,2018,2021,2022,2023 | +0.73 | NO/NO/NO | -0.28 |
| SALTO|soglia=0.05|condizione=conferma|verso=con|tenuta=5|copertura=pura | 6109 | -14.5 | 8.7 | -0.25 | -0.84 | 0.20 | 0.000 | 0.00 | 2018,2019,2020,2022,2023 | -0.20 | NO/NO/NO | -0.25 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=IWM|segno=corto | 108 | -32.2 | 16.4 | -0.26 | -0.85 | 0.20 | 0.000 | 0.00 | 2016,2017,2019,2023,2024 | -0.51 | NO/NO/NO | -0.26 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=QQQ|segno=corto | 108 | -22.8 | 10.1 | -0.26 | -0.81 | 0.21 | 0.000 | 0.00 | 2016,2017,2019,2020,2023 | -0.27 | NO/NO/NO | -0.26 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=QQQ|segno=corto | 36 | -39.6 | 10.2 | -0.26 | -1.10 | 0.13 | 0.000 | 0.00 | 2016,2018,2020,2021,2023 | -0.09 | NO/NO/NO | -0.26 |
| SALTO|soglia=0.05|condizione=conferma|verso=contro|tenuta=5|copertura=spy | 5887 | -11.8 | 12.4 | -0.26 | -0.84 | 0.20 | 0.000 | 0.00 | 2016,2017,2019,2021,2024 | +0.03 | NO/NO/NO | -0.26 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=SPY|segno=corto | 71 | -19.1 | 9.2 | -0.26 | -0.83 | 0.20 | 0.000 | 0.00 | 2016,2017,2020,2022,2023,2024 | -0.11 | NO/NO/NO | -0.26 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=QQQ|segno=corto | 36 | -63.5 | 16.3 | -0.26 | -0.93 | 0.18 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.25 | NO/NO/NO | -0.26 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=QQQ|segno=corto | 83 | -12.0 | 7.1 | -0.26 | -0.79 | 0.21 | 0.000 | 0.00 | 2016,2017,2018,2020,2021 | -0.04 | NO/NO/NO | -0.26 |
| SALTO|soglia=0.05|condizione=conferma|verso=con|tenuta=1|copertura=pura | 7458 | -9.3 | 6.8 | -0.26 | -0.66 | 0.26 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | -0.05 | NO/NO/NO | -0.26 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=QQQ|segno=lungo | 108 | -12.4 | 4.2 | -0.26 | -0.71 | 0.23 | 0.000 | 0.00 | 2018,2020,2021,2022 | +0.08 | NO/NO/si | -0.26 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=IWM-SPY|segno=lungo | 83 | -2.6 | 4.7 | -0.27 | -0.81 | 0.22 | 0.000 | 0.00 | 2017,2019,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.27 |
| SALTO|soglia=0.1|condizione=conferma|verso=con|tenuta=5|copertura=pura | 1443 | -45.6 | 10.0 | -0.27 | -1.03 | 0.15 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | -0.18 | NO/NO/NO | -0.27 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=SPY|segno=lungo | 108 | -10.5 | 4.2 | -0.27 | -0.72 | 0.23 | 0.000 | 0.00 | 2018,2020,2021,2023 | +0.07 | NO/NO/si | -0.27 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=IWM-SPY|segno=lungo | 82 | -6.9 | 6.2 | -0.28 | -1.00 | 0.16 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.00 | NO/NO/si | -0.28 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=IWM|segno=corto | 71 | -16.1 | 5.0 | -0.28 | -0.85 | 0.19 | 0.000 | 0.00 | 2017,2020,2021,2022,2023 | -0.04 | NO/NO/si | -0.28 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=IWM-SPY|segno=lungo | 73 | -11.8 | 10.9 | -0.29 | -1.12 | 0.13 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.02 | NO/NO/NO | -0.29 |
| SPLIT|entrata=-5|tenuta=63|segno=corto|copertura=pura | 70 | -330.3 | 80.6 | -0.29 | -0.94 | 0.17 | 0.000 | 0.00 | 2016,2019,2020,2021,2023,2024 | -0.11 | NO/NO/NO | -0.29 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=QQQ|segno=corto | 36 | -44.1 | 8.0 | -0.29 | -0.90 | 0.17 | 0.000 | 0.00 | 2018,2020,2021,2022,2024 | -0.10 | NO/NO/NO | -0.29 |
| NOTIZIA|rho=5|sigma=4|verso=con|tenuta=20|copertura=spy | 1323 | -34.3 | 28.3 | -0.29 | -0.79 | 0.22 | 0.000 | 0.00 | 2018,2020,2023,2024 | +0.00 | NO/NO/NO | -0.34 |
| SALTO|soglia=0.05|condizione=conferma|verso=con|tenuta=5|copertura=spy | 5887 | -13.3 | 12.7 | -0.29 | -0.94 | 0.17 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023 | -0.03 | NO/NO/NO | -0.29 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=IWM-SPY|segno=corto | 108 | -6.6 | 7.4 | -0.30 | -0.96 | 0.17 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2024 | -0.01 | NO/NO/NO | -0.30 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=SPY|segno=lungo | 108 | -10.9 | 4.2 | -0.30 | -0.90 | 0.18 | 0.000 | 0.00 | 2018,2020,2021,2022,2023 | +0.06 | NO/NO/NO | -0.30 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=IWM|segno=corto | 35 | -42.6 | 8.9 | -0.30 | -0.94 | 0.16 | 0.000 | 0.00 | 2018,2019,2020,2021,2023 | -0.07 | NO/NO/NO | -0.30 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=IWM|segno=lungo | 36 | -17.4 | 4.2 | -0.30 | -0.89 | 0.17 | 0.000 | 0.00 | 2018,2019,2020,2021,2024 | +0.01 | NO/NO/si | -0.30 |
| SALTO|soglia=0.05|condizione=nessuna|verso=con|tenuta=5|copertura=spy | 10632 | -7.6 | 10.5 | -0.30 | -0.84 | 0.20 | 0.000 | 0.00 | 2016,2018,2020,2022,2023 | -0.03 | NO/NO/NO | -0.32 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=5|copertura=pura | 1640 | -34.8 | 15.6 | -0.30 | -0.81 | 0.21 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | -0.19 | NO/NO/NO | -0.30 |
| NOTIZIA|rho=3|sigma=2|verso=con|tenuta=5|copertura=pura | 5536 | -10.1 | 11.2 | -0.31 | -1.10 | 0.14 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023 | -0.04 | NO/NO/NO | -0.31 |
| SALTO|soglia=0.05|condizione=nessuna|verso=contro|tenuta=5|copertura=pura | 11041 | -9.7 | 7.8 | -0.31 | -0.90 | 0.19 | 0.000 | 0.00 | 2016,2017,2019,2021,2023,2024 | +0.20 | NO/NO/NO | -0.29 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=IWM|segno=lungo | 36 | -77.2 | 4.2 | -0.31 | -1.16 | 0.12 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023,2024 | +0.26 | NO/NO/NO | -0.31 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=SPY|segno=lungo | 36 | -48.9 | 4.2 | -0.31 | -0.88 | 0.16 | 0.000 | 0.00 | 2016,2018,2020,2021,2022 | +0.14 | NO/NO/NO | -0.31 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=SPY|segno=lungo | 83 | -10.6 | 4.2 | -0.31 | -0.97 | 0.18 | 0.000 | 0.00 | 2019,2021,2022,2023,2024 | +0.03 | NO/NO/NO | -0.31 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=SPY|segno=corto | 35 | -18.4 | 6.2 | -0.31 | -0.94 | 0.20 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023 | -0.02 | NO/NO/NO | -0.31 |
| SPLIT|entrata=0|tenuta=63|segno=lungo|copertura=spy | 70 | -260.9 | 103.4 | -0.32 | -0.95 | 0.17 | 0.000 | 0.00 | 2017,2018,2019,2020,2022,2024 | +0.00 | NO/NO/NO | -0.32 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=SPY|segno=corto | 71 | -12.8 | 5.0 | -0.32 | -0.95 | 0.17 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023 | -0.03 | NO/NO/si | -0.32 |
| SALTO|soglia=0.05|condizione=riempie|verso=contro|tenuta=5|copertura=spy | 2835 | -26.3 | 14.9 | -0.32 | -0.91 | 0.18 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023,2024 | -0.02 | NO/NO/NO | -0.28 |
| SALTO|soglia=0.1|condizione=conferma|verso=con|tenuta=20|copertura=spy | 1307 | -57.4 | 26.1 | -0.32 | -0.96 | 0.17 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2024 | +0.00 | NO/NO/NO | -0.31 |
| UNIVERSO|tipo=ingresso_100|segno=corto|tenuta=21|copertura=pura | 761 | -92.4 | 29.1 | -0.32 | -0.99 | 0.16 | 0.000 | 0.00 | 2017,2019,2020,2023,2024 | -0.42 | NO/NO/NO | -0.31 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=IWM-SPY|segno=corto | 108 | -3.4 | 5.5 | -0.32 | -0.96 | 0.16 | 0.000 | 0.00 | 2016,2017,2018,2020,2024 | -0.00 | NO/NO/NO | -0.32 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=IWM-SPY|segno=corto | 108 | -4.6 | 5.0 | -0.32 | -1.14 | 0.12 | 0.000 | 0.00 | 2016,2017,2018,2020 | -0.00 | NO/NO/NO | -0.32 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=IWM-SPY|segno=corto | 71 | -6.5 | 5.0 | -0.33 | -1.06 | 0.14 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | -0.01 | NO/NO/si | -0.33 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-1|uscita=1|orizzonte=63|verso=contro | 105 | -12.5 | 10.4 | -0.33 | -0.98 | 0.16 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023 | +0.01 | NO/NO/NO | -0.33 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=SPY|segno=corto | 36 | -49.0 | 10.5 | -0.33 | -1.03 | 0.13 | 0.000 | 0.00 | 2020,2021,2022,2024 | -0.11 | NO/NO/NO | -0.33 |
| NOTIZIA|rho=5|sigma=4|verso=contro|tenuta=5|copertura=spy | 1342 | -23.6 | 16.8 | -0.34 | -1.20 | 0.12 | 0.000 | 0.00 | 2016,2017,2019,2022,2024 | -0.00 | NO/NO/NO | -0.34 |
| NOTIZIA|rho=3|sigma=2|verso=contro|tenuta=5|copertura=spy | 5291 | -10.6 | 13.9 | -0.34 | -1.13 | 0.13 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2024 | -0.01 | NO/NO/NO | -0.34 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=QQQ|segno=corto | 35 | -23.5 | 6.2 | -0.35 | -1.04 | 0.17 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023 | -0.02 | NO/NO/NO | -0.35 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=SPY|segno=corto | 36 | -14.1 | 5.2 | -0.35 | -1.05 | 0.15 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023 | -0.01 | NO/NO/NO | -0.35 |
| SPLIT|entrata=-1|tenuta=63|segno=lungo|copertura=spy | 70 | -297.5 | 103.7 | -0.35 | -1.06 | 0.14 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2024 | +0.00 | NO/NO/NO | -0.35 |
| SPLIT|entrata=0|tenuta=21|segno=lungo|copertura=spy | 70 | -151.5 | 43.7 | -0.35 | -1.19 | 0.11 | 0.000 | 0.00 | 2018,2019,2020,2022,2024 | +0.00 | NO/NO/NO | -0.35 |
| SALTO|soglia=0.1|condizione=riempie|verso=con|tenuta=20|copertura=spy | 396 | -165.7 | 32.4 | -0.36 | -1.19 | 0.12 | 0.000 | 0.00 | 2016,2017,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.42 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=QQQ|segno=corto | 36 | -26.0 | 6.2 | -0.36 | -1.02 | 0.15 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2023 | -0.02 | NO/NO/NO | -0.36 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=1|orizzonte=63|verso=con | 35 | -31.9 | 11.5 | -0.36 | -0.99 | 0.16 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023,2024 | -0.01 | NO/NO/NO | -0.36 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=QQQ|segno=corto | 71 | -33.4 | 9.2 | -0.36 | -1.14 | 0.13 | 0.000 | 0.00 | 2016,2017,2020,2022,2023,2024 | -0.13 | NO/NO/NO | -0.36 |
| SPLIT|entrata=-1|tenuta=21|segno=corto|copertura=pura | 70 | -195.1 | 33.0 | -0.36 | -1.40 | 0.08 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023,2024 | -0.04 | NO/NO/NO | -0.36 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=QQQ|segno=corto | 36 | -18.9 | 6.7 | -0.36 | -1.08 | 0.14 | 0.000 | 0.00 | 2016,2017,2019,2020,2022,2023,2024 | -0.01 | NO/NO/NO | -0.36 |
| SPLIT|entrata=-1|tenuta=63|segno=corto|copertura=pura | 70 | -413.8 | 81.0 | -0.36 | -1.19 | 0.12 | 0.000 | 0.00 | 2016,2020,2021,2023,2024 | -0.11 | NO/NO/NO | -0.36 |
| NOTIZIA|rho=3|sigma=4|verso=con|tenuta=5|copertura=spy | 3836 | -13.1 | 14.8 | -0.36 | -1.27 | 0.10 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023 | +0.00 | NO/NO/NO | -0.36 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=QQQ|segno=corto | 36 | -58.4 | 10.5 | -0.37 | -1.18 | 0.11 | 0.000 | 0.00 | 2017,2020,2021,2022,2024 | -0.11 | NO/NO/NO | -0.37 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=IWM-SPY|segno=lungo | 108 | -8.2 | 7.4 | -0.37 | -1.19 | 0.12 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023 | +0.01 | NO/NO/NO | -0.37 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=IWM|segno=lungo | 71 | -31.4 | 4.2 | -0.37 | -1.07 | 0.13 | 0.000 | 0.00 | 2017,2018,2019,2020,2022,2024 | +0.09 | NO/NO/NO | -0.37 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=IWM-SPY|segno=corto | 71 | -11.1 | 7.1 | -0.37 | -1.05 | 0.14 | 0.000 | 0.00 | 2019,2020,2021,2024 | -0.01 | NO/NO/NO | -0.37 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=SPY|segno=corto | 36 | -51.2 | 8.0 | -0.37 | -0.95 | 0.15 | 0.000 | 0.00 | 2018,2020,2021,2022,2024 | -0.10 | NO/NO/NO | -0.37 |
| NOTIZIA|rho=5|sigma=2|verso=con|tenuta=20|copertura=pura | 1605 | -46.4 | 19.9 | -0.37 | -1.01 | 0.16 | 0.000 | 0.00 | 2016,2018,2020,2022,2023,2024 | +0.06 | NO/NO/NO | -0.40 |
| NOTIZIA|rho=3|sigma=2|verso=contro|tenuta=5|copertura=pura | 5536 | -12.3 | 11.2 | -0.37 | -1.30 | 0.10 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | +0.04 | NO/NO/NO | -0.37 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=SPY|segno=corto | 71 | -42.1 | 15.8 | -0.37 | -1.18 | 0.12 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.26 | NO/NO/NO | -0.37 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=IWM-SPY|segno=corto | 108 | -7.4 | 6.1 | -0.37 | -1.21 | 0.11 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2024 | -0.01 | NO/NO/NO | -0.37 |
| NOTIZIA|rho=5|sigma=2|verso=contro|tenuta=5|copertura=spy | 1595 | -25.5 | 16.6 | -0.37 | -1.30 | 0.10 | 0.000 | 0.00 | 2016,2017,2019,2022,2024 | +0.00 | NO/NO/NO | -0.37 |
| SPLIT|entrata=0|tenuta=63|segno=corto|copertura=pura | 70 | -426.4 | 81.0 | -0.37 | -1.18 | 0.12 | 0.000 | 0.00 | 2016,2020,2021,2023,2024 | -0.11 | NO/NO/NO | -0.37 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=1|uscita=5|strumento=IWM-SPY|segno=lungo | 36 | -12.6 | 6.1 | -0.38 | -1.30 | 0.09 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023 | +0.01 | NO/NO/NO | -0.38 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=QQQ|segno=lungo | 36 | -29.6 | 4.2 | -0.38 | -1.01 | 0.14 | 0.000 | 0.00 | 2016,2018,2020,2021,2023 | +0.02 | NO/NO/si | -0.38 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=QQQ|segno=lungo | 71 | -21.6 | 4.2 | -0.38 | -1.15 | 0.10 | 0.000 | 0.00 | 2017,2018,2020,2021,2022 | +0.05 | NO/NO/NO | -0.38 |
| UNIVERSO|tipo=ingresso_500|segno=corto|tenuta=63|copertura=pura | 1640 | -93.6 | 37.0 | -0.38 | -1.07 | 0.14 | 0.000 | 0.00 | 2017,2019,2020,2021,2024 | -0.95 | NO/NO/NO | -0.36 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=IWM-SPY|segno=lungo | 108 | -5.5 | 5.0 | -0.39 | -1.37 | 0.09 | 0.000 | 0.00 | 2017,2019,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.39 |
| NOTIZIA|rho=3|sigma=4|verso=con|tenuta=20|copertura=pura | 3901 | -17.1 | 13.3 | -0.39 | -1.17 | 0.12 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023,2024 | -0.06 | NO/NO/NO | -0.40 |
| NOTIZIA|rho=3|sigma=2|verso=contro|tenuta=1|copertura=pura | 5733 | -7.7 | 9.4 | -0.39 | -1.45 | 0.08 | 0.000 | 0.00 | 2016,2017,2019,2020,2022,2023,2024 | +0.01 | NO/NO/NO | -0.39 |
| SALTO|soglia=0.05|condizione=nessuna|verso=con|tenuta=1|copertura=spy | 13697 | -7.2 | 9.3 | -0.40 | -1.16 | 0.12 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | -0.03 | NO/NO/NO | -0.44 |
| SALTO|soglia=0.05|condizione=conferma|verso=contro|tenuta=20|copertura=spy | 4618 | -19.1 | 14.2 | -0.40 | -1.21 | 0.11 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | -0.00 | NO/NO/NO | -0.41 |
| SPLIT|entrata=-5|tenuta=63|segno=lungo|copertura=spy | 70 | -346.4 | 103.1 | -0.41 | -1.23 | 0.11 | 0.000 | 0.00 | 2016,2017,2018,2019,2022,2023,2024 | +0.00 | NO/NO/NO | -0.41 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=SPY|segno=corto | 83 | -17.9 | 8.0 | -0.41 | -1.33 | 0.09 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2024 | -0.05 | NO/NO/NO | -0.41 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=SPY|segno=corto | 35 | -29.6 | 7.2 | -0.41 | -1.26 | 0.12 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023 | -0.02 | NO/NO/NO | -0.41 |
| NOTIZIA|rho=5|sigma=2|verso=con|tenuta=20|copertura=spy | 1547 | -49.1 | 27.9 | -0.42 | -1.19 | 0.12 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023,2024 | -0.02 | NO/NO/NO | -0.46 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=SPY|segno=corto | 108 | -12.2 | 6.8 | -0.43 | -1.27 | 0.11 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023,2024 | -0.04 | NO/NO/NO | -0.43 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=IWM|segno=corto | 71 | -30.5 | 5.9 | -0.43 | -1.24 | 0.10 | 0.000 | 0.00 | 2017,2018,2020,2021,2022,2023,2024 | -0.06 | NO/NO/si | -0.43 |
| SPLIT|entrata=-5|tenuta=5|segno=lungo|copertura=spy | 70 | -89.9 | 20.3 | -0.43 | -1.25 | 0.11 | 0.000 | 0.00 | 2016,2017,2018,2021,2022,2023,2024 | -0.00 | NO/NO/NO | -0.43 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=SPY|segno=lungo | 71 | -19.2 | 4.2 | -0.43 | -1.30 | 0.06 | 0.000 | 0.00 | 2017,2018,2020,2022 | +0.04 | NO/NO/NO | -0.43 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=IWM-SPY|segno=corto | 71 | -6.3 | 4.6 | -0.43 | -1.30 | 0.09 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2023 | -0.00 | NO/NO/si | -0.43 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=IWM|segno=lungo | 36 | -41.1 | 4.2 | -0.43 | -1.51 | 0.05 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2024 | +0.03 | NO/NO/NO | -0.43 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|orizzonte=21|verso=con | 35 | -24.0 | 10.6 | -0.43 | -1.34 | 0.12 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.01 | NO/NO/si | -0.43 |
| UNIVERSO|tipo=uscita_100|segno=corto|tenuta=21|copertura=spy | 387 | -95.1 | 39.3 | -0.43 | -1.05 | 0.15 | 0.000 | 0.00 | 2016,2017,2019,2020,2023,2024 | -0.00 | NO/NO/NO | -0.43 |
| NOTIZIA|rho=3|sigma=4|verso=con|tenuta=1|copertura=pura | 4069 | -8.9 | 9.5 | -0.44 | -1.47 | 0.07 | 0.000 | 0.00 | 2016,2017,2018,2020,2022,2024 | -0.01 | NO/NO/NO | -0.44 |
| NOTIZIA|rho=5|sigma=2|verso=con|tenuta=1|copertura=spy | 1628 | -18.0 | 13.5 | -0.44 | -1.31 | 0.08 | 0.000 | 0.00 | 2018,2020,2021,2023,2024 | -0.00 | NO/NO/NO | -0.44 |
| SPLIT|entrata=-5|tenuta=21|segno=lungo|copertura=spy | 70 | -177.9 | 43.6 | -0.44 | -1.66 | 0.05 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | +0.00 | NO/NO/NO | -0.44 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=QQQ|segno=corto | 71 | -66.2 | 15.8 | -0.44 | -1.41 | 0.08 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.32 | NO/NO/NO | -0.44 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=QQQ|segno=corto | 83 | -25.3 | 8.0 | -0.44 | -1.36 | 0.09 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023 | -0.06 | NO/NO/NO | -0.44 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=QQQ|segno=corto | 36 | -20.4 | 5.2 | -0.45 | -1.34 | 0.08 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023 | -0.01 | NO/NO/NO | -0.45 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=0|orizzonte=63|verso=con | 35 | -35.3 | 10.5 | -0.45 | -1.39 | 0.08 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023,2024 | -0.00 | NO/NO/NO | -0.45 |
| NOTIZIA|rho=5|sigma=2|verso=con|tenuta=1|copertura=pura | 1693 | -18.2 | 9.7 | -0.45 | -1.35 | 0.08 | 0.000 | 0.00 | 2016,2018,2020,2021,2023,2024 | +0.00 | NO/NO/NO | -0.45 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|orizzonte=63|verso=con | 35 | -26.3 | 10.5 | -0.45 | -1.58 | 0.08 | 0.000 | 0.00 | 2017,2018,2019,2021,2023,2024 | -0.01 | NO/NO/NO | -0.45 |
| NOTIZIA|rho=3|sigma=4|verso=contro|tenuta=5|copertura=spy | 3836 | -16.3 | 14.5 | -0.45 | -1.55 | 0.06 | 0.000 | 0.00 | 2017,2018,2019,2022,2024 | -0.00 | NO/NO/NO | -0.45 |
| SPLIT|entrata=0|tenuta=5|segno=lungo|copertura=spy | 70 | -100.2 | 20.6 | -0.46 | -1.26 | 0.11 | 0.000 | 0.00 | 2017,2018,2020,2021,2022,2024 | +0.00 | NO/NO/NO | -0.46 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=IWM|segno=lungo | 36 | -85.7 | 4.2 | -0.46 | -1.32 | 0.07 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2024 | +0.14 | NO/NO/NO | -0.46 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=SPY|segno=corto | 36 | -59.6 | 10.3 | -0.47 | -1.83 | 0.03 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023 | -0.08 | NO/NO/NO | -0.47 |
| SALTO|soglia=0.05|condizione=conferma|verso=contro|tenuta=20|copertura=pura | 4811 | -28.9 | 11.0 | -0.47 | -1.43 | 0.08 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.18 | NO/NO/NO | -0.48 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=SPY|segno=corto | 36 | -28.8 | 6.2 | -0.48 | -1.37 | 0.07 | 0.000 | 0.00 | 2016,2018,2019,2020,2023 | -0.02 | NO/NO/NO | -0.48 |
| UNIVERSO|tipo=ingresso_100|segno=corto|tenuta=63|copertura=pura | 761 | -255.4 | 68.4 | -0.48 | -1.48 | 0.07 | 0.000 | 0.00 | 2016,2017,2019,2020,2023,2024 | -1.02 | NO/NO/NO | -0.48 |
| SALTO|soglia=0.05|condizione=riempie|verso=contro|tenuta=20|copertura=pura | 2422 | -65.6 | 14.0 | -0.48 | -1.37 | 0.09 | 0.000 | 0.00 | 2018,2020,2023,2024 | +0.12 | NO/NO/NO | -0.47 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=5|strumento=IWM-SPY|segno=lungo | 36 | -18.7 | 7.4 | -0.48 | -1.55 | 0.05 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.48 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=IWM|segno=corto | 71 | -50.3 | 10.0 | -0.48 | -1.31 | 0.09 | 0.000 | 0.00 | 2017,2019,2020,2021,2023,2024 | -0.13 | NO/NO/NO | -0.48 |
| NOTIZIA|rho=3|sigma=4|verso=contro|tenuta=5|copertura=pura | 4013 | -19.6 | 11.4 | -0.49 | -1.76 | 0.04 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2024 | +0.07 | NO/NO/NO | -0.49 |
| SALTO|soglia=0.1|condizione=conferma|verso=con|tenuta=5|copertura=spy | 1412 | -60.4 | 16.0 | -0.49 | -1.45 | 0.07 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | -0.02 | NO/NO/NO | -0.49 |
| NOTIZIA|rho=3|sigma=2|verso=contro|tenuta=1|copertura=spy | 5481 | -9.0 | 11.8 | -0.49 | -1.58 | 0.06 | 0.000 | 0.00 | 2016,2017,2019,2022,2023,2024 | -0.01 | NO/NO/NO | -0.49 |
| SALTO|soglia=0.05|condizione=riempie|verso=contro|tenuta=20|copertura=spy | 2348 | -55.7 | 20.7 | -0.49 | -1.48 | 0.07 | 0.000 | 0.00 | 2018,2020,2021,2022,2023,2024 | -0.03 | NO/NO/NO | -0.48 |
| NOTIZIA|rho=3|sigma=4|verso=contro|tenuta=1|copertura=pura | 4069 | -10.0 | 9.4 | -0.49 | -1.67 | 0.05 | 0.000 | 0.00 | 2017,2018,2019,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.49 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=IWM-SPY|segno=lungo | 35 | -28.7 | 10.6 | -0.49 | -1.51 | 0.07 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.49 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-2|uscita=0|strumento=QQQ|segno=lungo | 108 | -23.9 | 4.2 | -0.49 | -1.48 | 0.06 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023,2024 | +0.08 | NO/NO/NO | -0.49 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=SPY|segno=corto | 108 | -48.8 | 16.4 | -0.50 | -1.58 | 0.06 | 0.000 | 0.00 | 2016,2017,2019,2021,2023,2024 | -0.46 | NO/NO/NO | -0.50 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=QQQ|segno=corto | 83 | -17.6 | 5.1 | -0.50 | -1.53 | 0.07 | 0.000 | 0.00 | 2019,2020,2021,2022,2023,2024 | -0.02 | NO/NO/NO | -0.50 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=IWM|segno=corto | 36 | -20.5 | 5.2 | -0.51 | -1.52 | 0.05 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2023,2024 | -0.01 | NO/NO/si | -0.51 |
| NOTIZIA|rho=5|sigma=4|verso=con|tenuta=1|copertura=spy | 1350 | -18.7 | 13.6 | -0.51 | -1.67 | 0.03 | 0.000 | 0.00 | 2018,2020,2021,2023,2024 | -0.00 | NO/NO/NO | -0.51 |
| NOTIZIA|rho=3|sigma=4|verso=contro|tenuta=1|copertura=spy | 3891 | -9.8 | 12.0 | -0.51 | -1.44 | 0.09 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.51 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=IWM|segno=corto | 108 | -45.5 | 10.6 | -0.51 | -1.57 | 0.06 | 0.000 | 0.00 | 2016,2017,2020,2021,2022,2024 | -0.26 | NO/NO/NO | -0.51 |
| SALTO|soglia=0.05|condizione=nessuna|verso=contro|tenuta=5|copertura=spy | 10632 | -13.1 | 10.3 | -0.51 | -1.45 | 0.07 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023,2024 | +0.03 | NO/NO/NO | -0.49 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=IWM|segno=corto | 108 | -41.8 | 8.0 | -0.51 | -1.57 | 0.05 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2024 | -0.22 | NO/NO/NO | -0.51 |
| UNIVERSO|tipo=ingresso_100|segno=corto|tenuta=5|copertura=pura | 761 | -74.4 | 10.2 | -0.51 | -1.42 | 0.08 | 0.000 | 0.00 | 2016,2019,2020,2021,2023,2024 | -0.10 | NO/NO/NO | -0.51 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=QQQ|segno=corto | 35 | -42.6 | 7.2 | -0.52 | -1.58 | 0.07 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023 | -0.03 | NO/NO/NO | -0.52 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=0|strumento=QQQ|segno=corto | 71 | -29.4 | 5.0 | -0.52 | -1.57 | 0.05 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023,2024 | -0.04 | NO/NO/si | -0.52 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=QQQ|segno=corto | 71 | -54.4 | 10.0 | -0.52 | -1.60 | 0.05 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.15 | NO/NO/NO | -0.52 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-1|uscita=1|orizzonte=21|verso=con | 105 | -16.9 | 10.4 | -0.52 | -1.54 | 0.06 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2024 | -0.01 | NO/NO/si | -0.52 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=IWM|segno=corto | 35 | -120.4 | 17.0 | -0.52 | -1.94 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023 | -0.18 | NO/NO/NO | -0.52 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=QQQ|segno=corto | 83 | -30.2 | 6.1 | -0.53 | -1.56 | 0.07 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.07 | NO/NO/NO | -0.53 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=IWM|segno=lungo | 71 | -61.6 | 4.2 | -0.53 | -1.63 | 0.05 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2024 | +0.18 | NO/NO/si | -0.53 |
| SPLIT|entrata=-1|tenuta=5|segno=lungo|copertura=spy | 70 | -113.3 | 20.5 | -0.53 | -1.74 | 0.05 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023 | +0.00 | NO/NO/NO | -0.53 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=IWM-SPY|segno=corto | 36 | -20.7 | 7.2 | -0.54 | -1.95 | 0.03 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023,2024 | -0.00 | NO/NO/NO | -0.54 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=0|uscita=1|strumento=IWM-SPY|segno=lungo | 36 | -10.5 | 5.5 | -0.54 | -1.61 | 0.03 | 0.000 | 0.00 | 2019,2020,2021,2022,2023,2024 | -0.00 | NO/NO/NO | -0.54 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=SPY|segno=corto | 71 | -27.5 | 5.9 | -0.55 | -1.55 | 0.05 | 0.000 | 0.00 | 2016,2017,2019,2020,2022,2023,2024 | -0.05 | NO/NO/si | -0.55 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=QQQ|segno=lungo | 36 | -52.1 | 4.2 | -0.56 | -1.70 | 0.03 | 0.000 | 0.00 | 2017,2018,2020,2021,2022 | +0.03 | NO/NO/NO | -0.56 |
| UNIVERSO|tipo=ingresso_100|segno=lungo|tenuta=21|copertura=spy | 749 | -120.1 | 36.8 | -0.56 | -1.77 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2021,2022,2024 | +0.01 | NO/NO/NO | -0.57 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=0|strumento=IWM|segno=corto | 36 | -86.6 | 10.3 | -0.56 | -2.31 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.09 | NO/NO/NO | -0.56 |
| NOTIZIA|rho=3|sigma=2|verso=con|tenuta=1|copertura=pura | 5733 | -11.0 | 9.4 | -0.56 | -2.05 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.01 | NO/NO/NO | -0.56 |
| NOTIZIA|rho=3|sigma=2|verso=con|tenuta=5|copertura=spy | 5291 | -17.5 | 14.2 | -0.56 | -1.91 | 0.03 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.56 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=0|strumento=SPY|segno=corto | 71 | -42.3 | 10.0 | -0.57 | -1.61 | 0.05 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.11 | NO/NO/NO | -0.57 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=1|strumento=IWM-SPY|segno=lungo | 35 | -13.6 | 5.7 | -0.57 | -1.97 | 0.01 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | +0.00 | NO/NO/NO | -0.57 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=IWM-SPY|segno=corto | 36 | -10.6 | 4.6 | -0.57 | -1.72 | 0.03 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2024 | +0.00 | NO/NO/NO | -0.57 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=IWM-SPY|segno=lungo | 108 | -18.6 | 10.3 | -0.58 | -1.88 | 0.03 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | +0.02 | NO/NO/NO | -0.58 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=IWM-SPY|segno=corto | 83 | -9.3 | 5.1 | -0.58 | -1.79 | 0.03 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022 | -0.00 | NO/NO/si | -0.58 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-2|uscita=0|strumento=SPY|segno=lungo | 36 | -44.0 | 4.2 | -0.59 | -1.87 | 0.02 | 0.000 | 0.00 | 2017,2018,2020,2021,2022 | +0.03 | NO/NO/NO | -0.59 |
| NOTIZIA|rho=3|sigma=2|verso=con|tenuta=20|copertura=pura | 5230 | -20.8 | 10.6 | -0.59 | -1.79 | 0.04 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023,2024 | -0.05 | NO/NO/NO | -0.60 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=1|orizzonte=63|verso=con | 105 | -34.1 | 11.5 | -0.59 | -1.85 | 0.03 | 0.000 | 0.00 | 2017,2018,2019,2021,2022,2023,2024 | -0.03 | NO/NO/NO | -0.61 |
| UNIVERSO|tipo=uscita_500|segno=lungo|tenuta=5|copertura=spy | 1502 | -39.6 | 21.5 | -0.60 | -1.49 | 0.06 | 0.000 | 0.00 | 2016,2017,2021,2022,2024 | +0.00 | NO/NO/NO | -0.60 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=1|strumento=IWM-SPY|segno=corto | 108 | -8.5 | 5.9 | -0.60 | -1.74 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2020,2021 | -0.00 | NO/NO/NO | -0.60 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=SPY|segno=corto | 108 | -39.3 | 8.0 | -0.60 | -1.75 | 0.03 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2024 | -0.20 | NO/NO/NO | -0.60 |
| NOTIZIA|rho=5|sigma=4|verso=con|tenuta=1|copertura=pura | 1396 | -22.9 | 9.7 | -0.60 | -2.11 | 0.01 | 0.000 | 0.00 | 2016,2018,2020,2021,2023,2024 | -0.00 | NO/NO/si | -0.60 |
| UNIVERSO|tipo=uscita_500|segno=corto|tenuta=5|copertura=pura | 1511 | -63.5 | 15.8 | -0.60 | -1.45 | 0.08 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2023,2024 | -0.20 | NO/NO/NO | -0.60 |
| UNIVERSO|tipo=uscita_500|segno=corto|tenuta=63|copertura=pura | 1511 | -153.4 | 40.9 | -0.60 | -1.72 | 0.04 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -1.06 | NO/NO/NO | -0.60 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=1|uscita=5|strumento=QQQ|segno=corto | 108 | -48.7 | 8.0 | -0.61 | -2.01 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | -0.23 | NO/NO/NO | -0.61 |
| NOTIZIA|rho=3|sigma=4|verso=con|tenuta=20|copertura=spy | 3734 | -24.0 | 16.5 | -0.61 | -1.68 | 0.05 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2024 | -0.02 | NO/NO/NO | -0.62 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=IWM|segno=lungo | 36 | -48.5 | 4.2 | -0.61 | -1.81 | 0.02 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2023,2024 | +0.02 | NO/NO/si | -0.61 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=QQQ|segno=corto | 108 | -21.2 | 6.8 | -0.61 | -1.85 | 0.04 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023,2024 | -0.04 | NO/NO/NO | -0.61 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=0|strumento=IWM-SPY|segno=lungo | 108 | -14.3 | 7.1 | -0.61 | -1.87 | 0.03 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2024 | +0.01 | NO/NO/NO | -0.61 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=1|orizzonte=21|verso=con | 105 | -29.6 | 11.5 | -0.61 | -1.90 | 0.03 | 0.000 | 0.00 | 2017,2018,2019,2021,2022,2024 | -0.03 | NO/NO/NO | -0.61 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=SPY|segno=lungo | 108 | -16.1 | 4.2 | -0.61 | -1.88 | 0.03 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023,2024 | +0.03 | NO/NO/si | -0.61 |
| SALTO|soglia=0.05|condizione=nessuna|verso=contro|tenuta=20|copertura=spy | 7868 | -13.5 | 8.9 | -0.61 | -1.89 | 0.03 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.62 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=1|orizzonte=21|verso=con | 35 | -52.2 | 11.5 | -0.62 | -1.80 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.01 | NO/NO/NO | -0.62 |
| UNIVERSO|tipo=ingresso_500|segno=lungo|tenuta=5|copertura=spy | 1611 | -57.4 | 20.7 | -0.62 | -1.84 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.00 | NO/NO/NO | -0.62 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-1|uscita=0|strumento=IWM-SPY|segno=corto | 36 | -7.9 | 4.7 | -0.62 | -1.86 | 0.03 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2024 | +0.00 | NO/NO/si | -0.62 |
| SALTO|soglia=0.05|condizione=nessuna|verso=contro|tenuta=1|copertura=spy | 13697 | -11.4 | 9.3 | -0.63 | -1.81 | 0.04 | 0.000 | 0.00 | 2017,2018,2019,2021,2022,2023,2024 | +0.03 | NO/NO/NO | -0.59 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=0|strumento=IWM-SPY|segno=lungo | 36 | -25.5 | 7.1 | -0.64 | -1.90 | 0.03 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.64 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=IWM|segno=lungo | 36 | -35.4 | 4.2 | -0.65 | -1.97 | 0.01 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023 | +0.01 | NO/NO/NO | -0.65 |
| UNIVERSO|tipo=ingresso_100|segno=lungo|tenuta=63|copertura=spy | 749 | -228.9 | 82.0 | -0.66 | -1.92 | 0.03 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.00 | NO/NO/NO | -0.67 |
| SALTO|soglia=0.05|condizione=riempie|verso=contro|tenuta=1|copertura=spy | 3111 | -29.1 | 12.5 | -0.66 | -1.99 | 0.02 | 0.000 | 0.00 | 2019,2021,2022,2023 | -0.02 | NO/NO/NO | -0.66 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=SPY|segno=corto | 108 | -47.1 | 10.6 | -0.67 | -2.02 | 0.02 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023,2024 | -0.23 | NO/NO/NO | -0.67 |
| VETRINA|calendario=ultimo giorno del trimestre|entrata=-3|uscita=0|orizzonte=21|verso=con | 35 | -48.2 | 10.5 | -0.67 | -2.36 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.00 | NO/NO/NO | -0.67 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=IWM|segno=lungo | 71 | -42.7 | 4.2 | -0.67 | -2.04 | 0.01 | 0.000 | 0.00 | 2017,2018,2020,2021,2022 | +0.05 | NO/NO/NO | -0.67 |
| UNIVERSO|tipo=uscita_500|segno=lungo|tenuta=21|copertura=spy | 1502 | -86.9 | 40.7 | -0.67 | -2.10 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.01 | NO/NO/NO | -0.67 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=IWM-SPY|segno=corto | 76 | -19.3 | 7.1 | -0.67 | -2.17 | 0.01 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023 | -0.01 | NO/NO/NO | -0.67 |
| SALTO|soglia=0.1|condizione=riempie|verso=contro|tenuta=1|copertura=spy | 447 | -100.4 | 15.2 | -0.67 | -1.76 | 0.02 | 0.000 | 0.00 | 2017,2019,2021,2022,2024 | -0.00 | NO/NO/si | -0.67 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=IWM-SPY|segno=corto | 83 | -6.7 | 4.7 | -0.68 | -2.11 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2022,2023 | -0.00 | NO/NO/si | -0.68 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-5|uscita=5|strumento=QQQ|segno=corto | 108 | -84.0 | 16.4 | -0.68 | -2.16 | 0.02 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.53 | NO/NO/NO | -0.68 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=IWM-SPY|segno=lungo | 35 | -26.1 | 6.6 | -0.69 | -1.80 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.69 |
| UNIVERSO|tipo=uscita_500|segno=corto|tenuta=21|copertura=pura | 1511 | -141.0 | 34.1 | -0.69 | -2.03 | 0.02 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.74 | NO/NO/NO | -0.69 |
| CAL|calendario=riunione della Fed|entrata=-2|uscita=0|strumento=QQQ|segno=corto | 71 | -49.2 | 5.9 | -0.70 | -2.03 | 0.02 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | -0.07 | NO/NO/NO | -0.70 |
| SALTO|soglia=0.05|condizione=nessuna|verso=contro|tenuta=1|copertura=pura | 14179 | -16.4 | 6.8 | -0.70 | -1.66 | 0.05 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | +0.04 | NO/NO/si | -0.66 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=1|strumento=SPY|segno=lungo | 36 | -50.0 | 4.2 | -0.70 | -1.73 | 0.02 | 0.000 | 0.00 | 2016,2018,2020,2021,2023 | +0.03 | NO/NO/si | -0.70 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=SPY|segno=corto | 75 | -52.5 | 11.9 | -0.70 | -2.22 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2024 | -0.13 | NO/NO/NO | -0.70 |
| CAL|calendario=riunione della Fed|entrata=-1|uscita=1|strumento=IWM-SPY|segno=lungo | 71 | -15.0 | 5.0 | -0.71 | -2.09 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2024 | +0.01 | NO/NO/NO | -0.71 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=SPY|segno=corto | 35 | -81.8 | 8.9 | -0.72 | -2.55 | 0.00 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | -0.06 | NO/NO/NO | -0.72 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=IWM|segno=corto | 83 | -25.6 | 5.1 | -0.72 | -2.26 | 0.01 | 0.000 | 0.00 | 2016,2017,2019,2020,2022,2023,2024 | -0.02 | NO/NO/si | -0.72 |
| CAL|calendario=ultimo giorno del trimestre|entrata=1|uscita=5|strumento=QQQ|segno=corto | 35 | -104.2 | 8.9 | -0.72 | -2.42 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.08 | NO/NO/NO | -0.72 |
| UNIVERSO|tipo=uscita_100|segno=corto|tenuta=21|copertura=pura | 389 | -214.5 | 35.4 | -0.72 | -1.82 | 0.04 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.23 | NO/NO/NO | -0.72 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=IWM|segno=corto | 83 | -42.4 | 6.1 | -0.72 | -2.15 | 0.02 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.06 | NO/NO/si | -0.72 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=1|strumento=IWM-SPY|segno=lungo | 108 | -7.6 | 5.5 | -0.72 | -2.16 | 0.02 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.72 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=QQQ|segno=lungo | 36 | -42.2 | 4.2 | -0.73 | -2.22 | 0.00 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2023,2024 | +0.01 | NO/NO/si | -0.73 |
| NOTIZIA|rho=3|sigma=4|verso=con|tenuta=1|copertura=spy | 3891 | -14.2 | 12.0 | -0.73 | -2.06 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2024 | -0.00 | NO/NO/NO | -0.73 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=QQQ|segno=corto | 75 | -72.9 | 11.9 | -0.74 | -2.15 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022 | -0.15 | NO/NO/NO | -0.74 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=QQQ|segno=corto | 35 | -165.4 | 17.0 | -0.74 | -2.89 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.19 | NO/NO/NO | -0.74 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-5|uscita=5|strumento=IWM-SPY|segno=lungo | 36 | -40.9 | 10.2 | -0.74 | -2.22 | 0.01 | 0.000 | 0.00 | 2016,2019,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.74 |
| SALTO|soglia=0.1|condizione=nessuna|verso=contro|tenuta=1|copertura=pura | 3062 | -47.6 | 8.1 | -0.75 | -1.57 | 0.04 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023 | +0.05 | NO/NO/si | -0.69 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=SPY|segno=corto | 35 | -95.0 | 10.9 | -0.75 | -3.18 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.08 | NO/NO/NO | -0.75 |
| SALTO|soglia=0.05|condizione=nessuna|verso=contro|tenuta=20|copertura=pura | 8183 | -23.2 | 7.1 | -0.75 | -2.31 | 0.01 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | +0.19 | NO/NO/NO | -0.75 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=0|uscita=5|strumento=QQQ|segno=corto | 108 | -65.9 | 10.6 | -0.75 | -2.46 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.27 | NO/NO/NO | -0.75 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=IWM|segno=lungo | 83 | -33.8 | 4.2 | -0.76 | -2.36 | 0.01 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023,2024 | +0.04 | NO/NO/NO | -0.76 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=IWM|segno=corto | 82 | -63.6 | 8.6 | -0.76 | -2.63 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.12 | NO/NO/NO | -0.76 |
| CAL|calendario=vigilia di festa|entrata=-2|uscita=0|strumento=SPY|segno=corto | 83 | -34.0 | 6.1 | -0.76 | -2.25 | 0.02 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.05 | NO/NO/NO | -0.76 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=IWM|segno=corto | 36 | -57.7 | 6.2 | -0.76 | -1.97 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.02 | NO/NO/NO | -0.76 |
| CAL|calendario=riunione della Fed|entrata=-5|uscita=5|strumento=IWM-SPY|segno=lungo | 71 | -33.2 | 10.0 | -0.77 | -2.51 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | +0.02 | NO/NO/NO | -0.77 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=QQQ|segno=corto | 35 | -122.7 | 10.9 | -0.77 | -2.77 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.09 | NO/NO/NO | -0.77 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=0|strumento=SPY|segno=corto | 83 | -21.5 | 5.1 | -0.77 | -2.40 | 0.01 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023,2024 | -0.02 | NO/NO/NO | -0.77 |
| CAL|calendario=riunione della Fed|entrata=1|uscita=5|strumento=IWM-SPY|segno=lungo | 71 | -21.0 | 6.7 | -0.78 | -2.35 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -0.78 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=1|strumento=IWM-SPY|segno=lungo | 35 | -15.6 | 5.2 | -0.78 | -2.35 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | +0.00 | NO/NO/NO | -0.78 |
| NOTIZIA|rho=3|sigma=2|verso=con|tenuta=1|copertura=spy | 5481 | -14.6 | 11.8 | -0.79 | -2.52 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | +0.01 | NO/NO/NO | -0.79 |
| UNIVERSO|tipo=uscita_100|segno=lungo|tenuta=5|copertura=spy | 387 | -78.4 | 22.0 | -0.79 | -1.95 | 0.03 | 0.000 | 0.00 | 2018,2019,2021,2022,2024 | +0.01 | NO/NO/NO | -0.79 |
| VETRINA|calendario=ultimo giorno del mese|entrata=0|uscita=5|orizzonte=21|verso=contro | 104 | -43.8 | 12.2 | -0.80 | -2.69 | 0.00 | 0.000 | 0.00 | 2017,2020,2021,2022,2023,2024 | +0.04 | NO/NO/NO | -0.78 |
| UNIVERSO|tipo=uscita_100|segno=corto|tenuta=63|copertura=pura | 389 | -518.5 | 86.7 | -0.80 | -2.13 | 0.02 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.58 | NO/NO/NO | -0.80 |
| SALTO|soglia=0.05|condizione=riempie|verso=contro|tenuta=1|copertura=pura | 3220 | -53.5 | 7.9 | -0.82 | -1.99 | 0.01 | 0.000 | 0.00 | 2019,2020,2021,2022,2023 | -0.02 | NO/NO/si | -0.82 |
| VETRINA|calendario=ultimo giorno del mese|entrata=0|uscita=5|orizzonte=63|verso=contro | 104 | -54.4 | 12.2 | -0.84 | -2.14 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2024 | +0.04 | NO/NO/NO | -0.82 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-2|uscita=0|strumento=IWM-SPY|segno=corto | 36 | -19.6 | 5.2 | -0.85 | -2.47 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | +0.00 | NO/NO/si | -0.85 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=QQQ|segno=lungo | 108 | -27.2 | 4.2 | -0.85 | -2.61 | 0.00 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023,2024 | +0.04 | NO/NO/si | -0.85 |
| CAL|calendario=ultimo giorno del trimestre|entrata=-5|uscita=5|strumento=SPY|segno=corto | 35 | -156.7 | 17.0 | -0.85 | -3.36 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.16 | NO/NO/NO | -0.85 |
| UNIVERSO|tipo=ingresso_500|segno=lungo|tenuta=63|copertura=spy | 1611 | -147.0 | 41.7 | -0.85 | -2.43 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.04 | NO/NO/NO | -0.90 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=5|strumento=IWM-SPY|segno=lungo | 75 | -24.0 | 8.0 | -0.86 | -3.03 | 0.00 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.86 |
| NOTIZIA|rho=3|sigma=2|verso=con|tenuta=20|copertura=spy | 5007 | -27.2 | 13.1 | -0.86 | -2.45 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.02 | NO/NO/NO | -0.87 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=0|orizzonte=63|verso=con | 105 | -43.8 | 10.7 | -0.87 | -2.69 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2024 | -0.02 | NO/NO/NO | -0.90 |
| CAL|calendario=ultimo giorno del trimestre|entrata=0|uscita=5|strumento=IWM-SPY|segno=lungo | 35 | -37.7 | 7.6 | -0.88 | -2.18 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -0.88 |
| VETRINA|calendario=ultimo giorno del mese|entrata=-3|uscita=0|orizzonte=21|verso=con | 105 | -37.2 | 10.7 | -0.90 | -3.01 | 0.00 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2024 | -0.02 | NO/NO/NO | -0.90 |
| SALTO|soglia=0.1|condizione=riempie|verso=contro|tenuta=1|copertura=pura | 467 | -158.4 | 9.2 | -0.90 | -2.44 | 0.00 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023,2024 | +0.01 | NO/NO/si | -0.90 |
| SALTO|soglia=0.05|condizione=conferma|verso=con|tenuta=1|copertura=spy | 7213 | -23.0 | 9.9 | -0.92 | -2.85 | 0.00 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023 | -0.02 | NO/NO/NO | -0.92 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=QQQ|segno=corto | 82 | -77.5 | 8.6 | -0.92 | -2.90 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.13 | NO/NO/NO | -0.92 |
| UNIVERSO|tipo=uscita_500|segno=lungo|tenuta=63|copertura=spy | 1502 | -128.6 | 47.5 | -0.93 | -2.79 | 0.00 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | -0.05 | NO/NO/NO | -0.93 |
| SALTO|soglia=0.1|condizione=conferma|verso=con|tenuta=1|copertura=spy | 1526 | -71.3 | 12.5 | -0.93 | -2.30 | 0.00 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2024 | -0.01 | NO/NO/NO | -0.93 |
| CAL|calendario=scadenza trimestrale (le quattro streghe)|entrata=-1|uscita=0|strumento=SPY|segno=lungo | 36 | -47.4 | 4.2 | -0.93 | -2.87 | 0.00 | 0.000 | 0.00 | 2016,2018,2020,2021,2022,2023 | +0.01 | NO/NO/NO | -0.93 |
| CAL|calendario=scadenza mensile delle opzioni|entrata=-1|uscita=0|strumento=IWM-SPY|segno=corto | 108 | -9.3 | 4.6 | -0.96 | -2.93 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2024 | +0.00 | NO/NO/NO | -0.96 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=IWM|segno=corto | 73 | -141.1 | 17.6 | -0.97 | -3.43 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.28 | NO/NO/NO | -0.97 |
| CAL|calendario=vigilia di festa|entrata=-1|uscita=1|strumento=IWM-SPY|segno=lungo | 83 | -15.7 | 6.1 | -1.00 | -3.25 | 0.00 | 0.000 | 0.00 | 2017,2019,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -1.00 |
| CAL|calendario=vigilia di festa|entrata=1|uscita=5|strumento=SPY|segno=corto | 82 | -64.8 | 8.6 | -1.02 | -3.46 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.11 | NO/NO/NO | -1.02 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=QQQ|segno=corto | 76 | -101.4 | 10.0 | -1.03 | -3.12 | 0.00 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.16 | NO/NO/NO | -1.03 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=IWM|segno=corto | 76 | -111.8 | 10.0 | -1.05 | -3.11 | 0.00 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.16 | NO/NO/NO | -1.05 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=1|strumento=IWM-SPY|segno=lungo | 71 | -16.4 | 4.6 | -1.09 | -3.36 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2024 | +0.01 | NO/NO/NO | -1.09 |
| CAL|calendario=riunione della Fed|entrata=0|uscita=5|strumento=IWM-SPY|segno=lungo | 71 | -33.3 | 7.1 | -1.09 | -3.25 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.01 | NO/NO/NO | -1.09 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=0|strumento=SPY|segno=corto | 76 | -87.4 | 10.0 | -1.14 | -3.27 | 0.00 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2023,2024 | -0.14 | NO/NO/NO | -1.14 |
| UNIVERSO|tipo=ingresso_500|segno=lungo|tenuta=21|copertura=spy | 1611 | -213.3 | 38.4 | -1.18 | -3.25 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.03 | NO/NO/NO | -1.23 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=QQQ|segno=corto | 73 | -177.8 | 17.7 | -1.28 | -3.87 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.29 | NO/NO/NO | -1.28 |
| CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=corto | 73 | -143.0 | 17.6 | -1.34 | -4.21 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.24 | NO/NO/NO | -1.34 |
| CAL|calendario=vigilia di festa|entrata=0|uscita=1|strumento=IWM-SPY|segno=lungo | 83 | -17.3 | 5.6 | -1.41 | -4.38 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.00 | NO/NO/NO | -1.41 |

## Anomalie e possibili errori di motore o dati

* Nessun errore di motore o di caricatore trovato; 0 varianti fallite. I dati sporchi (salti sopra +100%) restano come dicono le regole: la sensibilità che li azzera cambia lo Sharpe al massimo di 0,07 (differenza media 0,00), quindi nessun risultato dipende da quei salti.
* La quota di eventi della famiglia «giorno di notizia» in giorni con volume ≥ 3 volte la mediana dei 60 giorni prima è circa 1,00 (per costruzione: volume ≥ 3 volte la media implica quasi sempre ≥ 3 volte la mediana), quindi il conto «in comune con la prova 3» è solo un limite alto, non un conto vero (VERIFICA.md punto 21); per «salto grande» è circa 0,51.
* Frazionamenti riconosciuti nel pannello: 70 (per esempio AAPL e TSLA il 31/8/2020, NVDA il 20/7/2021 e il 10/6/2024, GOOGL il 18/7/2022, AMZN il 6/6/2022: controllati a mano). L'endpoint delle azioni societarie di Alpaca non è stato usato come controllo.
* Conto delle famiglie per correlazione: 252 gruppi su 556 varianti (le varianti dei calendari e delle finestre sui fondi hanno serie quasi vuote e poco correlate fra loro): il conto a famiglie è quindi poco informativo; il conto ufficiale è N = 556.
* Lo Sharpe dello SPY sul periodo (0,86) dipende dall'inizio di ogni serie (calendari dal 4/1/2016, famiglie sulle azioni dal 4/4/2016, famiglia 4 dall'1/8/2016): il confronto è sempre sugli stessi giorni della variante.
* Nelle uscite dall'universo il titolo tolto dalla borsa non ha prezzo e salta (VERIFICA.md punto 4): possibile favore verso il corto, non misurato.
* La vigilia di festa comprende 83 giorni senza barra (compresa la chiusura del 5/12/2018): 76 finestre dopo lo scarto per sovrapposizione nella finestra (-5,0), 73 nella (-5,+5) e 82-83 nelle altre.

## Varianti non previste che proporrei (non eseguite)
* Uscite dall'universo con la lettura «in almeno uno dei 3 mesi prima» (VERIFICA.md punto 5).
* Per la vigilia di festa (l'unica famiglia dove le migliori hanno prob. senza sconto sopra 0,99): finestre scelte da un calendario scritto prima (per esempio festa per festa) e un secondo periodo di conferma: il periodo chiuso resta chiuso, quindi solo come idea nuova con le regole scritte prima.
* Una variante a un solo titolo per tutta la lista dei frazionamenti con il dato delle azioni societarie (endpoint di Alpaca), se si vuole il controllo.

## Domande aperte
* Le regole non dicono se il blocco «un evento mentre la posizione è aperta» guarda il giorno dell'evento o quello di entrata: scelto il giorno dell'evento (può cambiare di poco il numero degli eventi).
* Il conto ufficiale con N = 556 e V = dispersione di tutti gli Sharpe dà come massimo una probabilità di 0,25: nessuna variante può passare lo sconto. Chi decide può voler guardare il conto per famiglie (non ufficiale) accanto: con N = 10 una sola variante passa le probabilità (vedi `varianti.csv`, nessuna passa anni e controlli).

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (24 punti), le più importanti: salti oltre +100% restano con sensibilità accanto (1); uscite dall'universo «in tutti e 3 i mesi prima» (5); evento mentre la posizione è aperta = giorno D prima dell'uscita (6); ridimensionamento giornaliero oltre le 20 posizioni (12); evento di copertura saltato se il beta non è valido (13); costi del mese di entrata per tutta la tenuta (14); serie dal primo giorno con dati (16); quota in comune con la prova 3 solo approssimata (21).
