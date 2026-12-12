# Prova 26: il momento del comunicato degli utili, risultati (12 dicembre 2026)

## Riepilogo
* **Candidate: 0.** Esito secondo l'esame scritto prima: **non promettente**. Calcolate 28 varianti su 31; 3 mai in posizione (VENERDI_SERA: solo 258 comunicati in 9 anni, mai 10 titoli attivi insieme, nemmeno a 63 giorni): contano nel registro come fallite e nel conto N = 31.
* Sharpe netti: minimo -1.18, 25% -0.66, mediana -0.49, 75% -0.32, massimo 0.11 (VENERDI|tenuta=63|lato=corto|contro=spy); positivi 3 su 28; positivi senza costi 13. Soglia dello sconto (N = 31, V di tutte): Sharpe annuo circa 0.60. Famiglie per correlazione: 11.
* Le 16 classifiche sul ritardo hanno **tutte Sharpe negativo** (da -0.86 a -0.32): nel campione chi ritarda non va peggio, va un po' meglio di chi anticipa. Il verso contrario non era nella griglia e non si prova (vedi proposte).
* I 3 Sharpe positivi con costi sono venerdì a 63 giorni (0,11, sempre in posizione), venerdì a 5 giorni (0,02) e in ritardo a 5 giorni (0,01; questi due con posizione in meno del 15% dei giorni): tutti circa zero; nessuno batte lo SPY con probabilità 0,80 (massimo 0,14).
* Registro: `stock/ricerca/prova_026/varianti.csv` (39 righe: 31 + 8 ripetizioni dichiarate, vedi anomalie).

## La prova come è scritta e scala di tempo
Regole in `stock/ricerca/prova_026/REGOLE.md` (committate prima del calcolo, commit 30478d1) e `griglia.py`; letture chiuse in `VERIFICA.md`. Ritardo del comunicato 2.02 sull'anno prima e sulla media dei 3 anni, in classifica (10%/20%, tenuta 21/63 giorni, in pari o con SPY) e a eventi (IN_RITARDO ≥7 giorni, IN_ANTICIPO ≤−7, VENERDI, VENERDI_SERA, e «due lati»; tenuta 5/21/63). Giorni di borsa, entrata alla chiusura del giorno di reazione, guadagno dal giorno dopo; costi del motore (0,02% / 0,05%, SPY 0,01%, tassa SEC, prestito 3%). Periodo 2016-2024 (fino al 31/12/2024); il periodo chiuso non è stato toccato.

## Implementazione
`segnali26.py` (pulizia dei comunicati, ritardi, matrici, controllo di data), `prova.py` (motore della prova 18 e funzioni della 22 senza modifiche; gamba SPY lunga con copia controllata), `test_prova26.py` (6 prove del codice, passate), `scrivi.py`. Codice non ancora committato al momento del calcolo (lo fa la sessione principale); seme 18.

## Varianti provate
31 varianti della griglia, nessuna fuori griglia: 28 calcolate, 3 mai in posizione. Registro in sola aggiunta: `stock/ricerca/prova_026/varianti.csv`. Copertura: 95.4% delle azioni-giorno con CIK; comunicati tenuti nel pannello 35584; eventi (prima dell'ammissione giornaliera) {'IN_RITARDO': 4978, 'IN_ANTICIPO': 2054, 'VENERDI': 2226, 'VENERDI_SERA': 258}; ritardo sull'anno disponibile sul 81% delle azioni-giorno, sulla media sul 56%.

## Risultati (ordinati per Sharpe; tutti i numeri netti dei costi)
| variante | inizio | giorni | giorni senza posizione | eventi | Sharpe (252 giorni) | rendimento annuo composto | discesa più grande | t robusto | prob. con sconto (N=31) | prob. con famiglie | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | costo (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VENERDI|tenuta=63|lato=corto|contro=spy | 2016-04-06 | 2200 | 0 | 1047 | 0.11 | 0.4% | -15% | 0.31 | 0.077 | 0.136 | 0.01 | 2016,2017,2020,2022 | +0.00 | 0.50 | 0.73 |
| VENERDI|tenuta=5|lato=corto|contro=spy | 2016-04-25 | 2187 | 2068 | 1047 | 0.02 | 0.0% | -3% | 0.06 | 0.038 | 0.078 | 0.01 | 2019,2021,2022,2023 | +0.00 | 0.27 | 0.11 |
| IN_RITARDO|tenuta=5|lato=corto|contro=spy | 2016-04-22 | 2188 | 1809 | 2064 | 0.01 | -0.0% | -5% | 0.02 | 0.029 | 0.063 | 0.00 | 2016,2018,2020,2021,2022,2023 | -0.01 | 0.45 | 0.38 |
| VENERDI|tenuta=21|lato=corto|contro=spy | 2016-04-25 | 2187 | 1234 | 1047 | -0.21 | -0.7% | -15% | -0.59 | 0.010 | 0.023 | 0.00 | 2016,2018,2020,2021,2022 | +0.02 | 0.15 | 0.47 |
| IN_RITARDO|tenuta=21|lato=corto|contro=spy | 2016-04-08 | 2198 | 960 | 2064 | -0.24 | -0.9% | -14% | -0.62 | 0.014 | 0.029 | 0.00 | 2016,2018,2020,2021,2022 | -0.04 | 0.23 | 0.67 |
| IN_ANTICIPO|tenuta=5|lato=lungo|contro=spy | 2019-08-05 | 1362 | 1338 | 767 | -0.30 | -0.3% | -2% | -0.62 | 0.036 | 0.057 | 0.01 | 2019,2020,2023,2024 | +0.00 | -0.18 | 0.06 |
| RITARDO_MEDIA|tenuta=21|quota=0.1|copertura=spy | 2017-02-21 | 1979 | 0 |  | -0.32 | -1.5% | -18% | -0.91 | 0.004 | 0.010 | 0.00 | 2017,2018,2019,2020,2021,2022 | -0.05 | 0.09 | 0.69 |
| RITARDO_MEDIA|tenuta=21|quota=0.2|copertura=spy | 2017-02-21 | 1979 | 0 |  | -0.32 | -1.2% | -12% | -1.03 | 0.002 | 0.005 | 0.00 | 2017,2018,2020,2021,2022,2023 | -0.04 | 0.17 | 0.68 |
| RITARDO_ANNO|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 |  | -0.42 | -2.0% | -20% | -1.36 | 0.000 | 0.002 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | -0.06 | -0.03 | 0.69 |
| RITARDO_MEDIA|tenuta=63|quota=0.1|copertura=spy | 2017-04-21 | 1937 | 0 |  | -0.44 | -1.8% | -18% | -1.27 | 0.001 | 0.003 | 0.00 | 2017,2018,2019,2020,2021,2022 | -0.03 | -0.00 | 0.67 |
| ANTICIPO_E_RITARDO|tenuta=5|lato=due|contro=altro_lato | 2019-08-05 | 1362 | 1348 | 2831 | -0.44 | -0.4% | -2% | -0.88 | 0.018 | 0.031 | 0.01 | 2019,2020,2021,2022,2023,2024 | +0.00 | -0.28 | 0.05 |
| IN_RITARDO|tenuta=63|lato=corto|contro=spy | 2016-04-06 | 2200 | 0 | 2064 | -0.45 | -1.8% | -19% | -1.41 | 0.001 | 0.002 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | -0.06 | 0.03 | 0.74 |
| RITARDO_ANNO|tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 |  | -0.46 | -1.6% | -15% | -1.41 | 0.001 | 0.002 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.04 | 0.03 | 0.66 |
| ANTICIPO_E_RITARDO|tenuta=21|lato=due|contro=altro_lato | 2016-05-03 | 2181 | 1601 | 2831 | -0.48 | -2.2% | -21% | -1.67 | 0.000 | 0.000 | 0.00 | 2016,2017,2020,2021,2022,2024 | -0.00 | -0.20 | 0.49 |
| RITARDO_MEDIA|tenuta=63|quota=0.1|copertura=pari | 2017-04-21 | 1937 | 0 |  | -0.49 | -1.8% | -16% | -1.40 | 0.001 | 0.003 | 0.00 | 2017,2018,2021,2022,2023,2024 | -0.00 | 0.01 | 0.71 |
| RITARDO_ANNO|tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 |  | -0.49 | -1.8% | -16% | -1.62 | 0.000 | 0.001 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.05 | -0.02 | 0.68 |
| RITARDO_MEDIA|tenuta=63|quota=0.2|copertura=spy | 2017-04-21 | 1937 | 0 |  | -0.50 | -1.6% | -14% | -1.52 | 0.000 | 0.001 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | -0.03 | 0.02 | 0.66 |
| RITARDO_MEDIA|tenuta=21|quota=0.2|copertura=pari | 2017-02-21 | 1979 | 0 |  | -0.50 | -1.5% | -12% | -1.46 | 0.001 | 0.002 | 0.00 | 2017,2018,2019,2020,2023,2024 | -0.02 | 0.15 | 0.75 |
| RITARDO_MEDIA|tenuta=21|quota=0.1|copertura=pari | 2017-02-21 | 1979 | 0 |  | -0.52 | -2.3% | -19% | -1.53 | 0.000 | 0.001 | 0.00 | 2017,2018,2021,2023,2024 | -0.01 | -0.07 | 0.78 |
| RITARDO_ANNO|tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 |  | -0.54 | -2.3% | -21% | -1.66 | 0.000 | 0.001 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | -0.04 | -0.14 | 0.67 |
| RITARDO_MEDIA|tenuta=63|quota=0.2|copertura=pari | 2017-04-21 | 1937 | 0 |  | -0.66 | -1.7% | -13% | -1.83 | 0.000 | 0.001 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | -0.01 | 0.01 | 0.68 |
| IN_ANTICIPO|tenuta=21|lato=lungo|contro=spy | 2016-05-03 | 2181 | 1454 | 767 | -0.68 | -3.4% | -27% | -2.34 | 0.000 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023,2024 | +0.03 | -0.48 | 0.40 |
| RITARDO_ANNO|tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 |  | -0.75 | -3.6% | -27% | -2.25 | 0.000 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2024 | +0.01 | -0.34 | 0.77 |
| RITARDO_ANNO|tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 |  | -0.77 | -2.4% | -20% | -2.32 | 0.000 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.01 | -0.23 | 0.66 |
| RITARDO_ANNO|tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 |  | -0.84 | -2.8% | -22% | -2.57 | 0.000 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.01 | -0.28 | 0.74 |
| RITARDO_ANNO|tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 |  | -0.86 | -3.8% | -29% | -2.50 | 0.000 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.02 | -0.46 | 0.70 |
| IN_ANTICIPO|tenuta=63|lato=lungo|contro=spy | 2016-04-06 | 2200 | 74 | 767 | -0.93 | -5.5% | -39% | -2.90 | 0.000 | 0.000 | 0.00 | 2016,2017,2018,2021,2022,2023,2024 | +0.09 | -0.61 | 0.75 |
| ANTICIPO_E_RITARDO|tenuta=63|lato=due|contro=altro_lato | 2016-04-06 | 2200 | 74 | 2831 | -1.18 | -5.7% | -40% | -3.41 | 0.000 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | +0.03 | -0.74 | 0.87 |

Varianti VENERDI_SERA (3): nessuna posizione in 9 anni (mai 10 titoli attivi), nessuna misura.

## Variante migliore e sensibilità alle varianti vicine
Migliore per Sharpe: **VENERDI|tenuta=63|lato=corto|contro=spy**: Sharpe 0.11, rendimento annuo composto 0.4%, t robusto 0.31, probabilità con sconto 0.077, batte lo SPY con probabilità 0.01: **non passa**. Vicine: stesso segnale a 21 giorni Sharpe -0.21, a 5 giorni 0.02 (quasi sempre senza posizione): il segno non regge fra le tenute vicine. Sharpe senza costi 0.50, costo 0.73 punti base al giorno.
Correlazione giornaliera con le 16 varianti EAR della prova 22 (solo informazione): VENERDI|tenuta=63|lato=corto|contro=spy: da -0.12 a 0.29; IN_RITARDO|tenuta=63|lato=corto|contro=spy: da -0.61 a 0.20. Nessuna candidata, quindi niente confronto con candidate di altre prove (nessuna prova in `risultati.json` ne ha).

## Anomalie e possibili errori di motore o dati
* **Errore mio, corretto con ripetizione dichiarata**: nel primo lancio le 8 classifiche «con SPY» sono fallite per un errore di codice (`-` su una matrice booleana). Corretto (nessun parametro cambiato), ricalcolato tutto e ri-registrate solo quelle 8 righe come RIPETIZIONE; le 8 righe FALLITA restano nel registro. Le altre 20 varianti sono identiche nelle due esecuzioni (stesso codice, seme fisso).
* VENERDI_SERA mai in posizione (258 eventi in 9 anni): coerente con la regola dei 10 titoli, non un errore.
* Molte varianti a eventi con tenuta corta restano senza posizione quasi tutti i giorni (colonna «giorni senza posizione»): gli Sharpe di H5 riguardano pochi giorni e hanno poco peso.
* IN_ANTICIPO e «due lati» a 5 giorni cominciano solo ad agosto 2019 (prima mai 10 titoli attivi): gli «anni non positivi» prima del 2019 non sono significativi per quelle righe.
* Il ritardo sulla media comincia nel 2017 (servono 3 anni di comunicati dal 2014); gli anni giudicati sono 2017-2024. Nessun errore di dati visto: le date di accettazione sono sempre prima della reazione (controllo automatico).

## Varianti non previste che proporrei (non eseguite)
* **Il verso opposto del ritardo in classifica** (comprare chi ritarda, vendere chi anticipa): le 16 classifiche hanno Sharpe tutti negativi, ma provare il verso opposto dopo averlo visto sarebbe una scelta sul risultato; solo con regole nuove scritte prima e con un perché a parte.
* Soglia dei titoli attivi più bassa per gli eventi rari (VENERDI_SERA) o raggruppare la sera di venerdì con la sera dei giorni prima di una festa: solo con regole nuove.

## Domande aperte
1. L'8-K/A è stato escluso (la prova 22 li teneva): conferma? 2. «In pari» e «SPY»: ho letto «SPY» come solo i corti in ritardo con SPY lungo (non il contrario, come la 22): conferma?
3. Il minimo di 10 titoli per lato nel «due lati» (invece di 10 in tutto): conferma? 4. Il candidato è deciso con lo sconto N = 31 e V di tutte le 31 (come la 22); con le famiglie non cambia l'esito (nessuna candidata in entrambi i modi). 5. Nessuna variante ha 2016 completo per il ritardo sulla media (parte dal 2017): accettato come limite.

## Letture delle regole che ho dovuto scegliere (dettaglio in VERIFICA.md)
8-K/A fuori; pulizia dei 20 giorni in catena sulle date di reazione; ritardo = differenza − 364; ritardo sulla media con numero d'ordine nell'anno solare e limite ±30 giorni; classifica «SPY» = corti in ritardo + SPY lungo; seme 18 per le parità; eventi: pesi uguali fra attivi, 0,5 + 0,5, ricalcolo giornaliero con finestra r..r+H−1; «due lati» con 10 per lato; conteggio eventi sui giorni di reazione con titolo ammesso; candidata con sconto N = 31 e V di tutte (come la prova 22).
