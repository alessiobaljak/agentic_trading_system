# Prova 78: uscite da S&P 500, MidCap 400 e SmallCap 600 vendute allo scoperto fino al giorno prima dell'entrata in vigore, risultati
**Cosa può sbagliare (in cima):** (1) non so se i titoli fossero vendibili allo scoperto allora, il prestito (3% e 5%) è ipotizzato; (2) 400 del 2016 e 2017 esclusi (date d'annuncio sotto il 50%) e 600 solo dal 2020: il 76% delle uscite pure 400/600 è del 2023-2024; (3) nome Alpaca di oggi per i simboli riusati; (4) i conteggi delle regole (400: 37, 23...) erano più bassi dei miei perché mancavano le righe sotto un `rowspan` (VERIFICA.md); (5) il codice non è committato e il log di git è bloccato (commit regole 99409d5 dal brief).
### Riepilogo
**Nessuna delle 5 varianti giudicate passa: non promettente.** 6 varianti, tutte registrate. Il **controllo spostato di 60 giorni (V6) guadagna** (Sharpe 0,97, +2,4% l'anno) mentre la V1 perde (-0,13): l'effetto d'annuncio non c'è; nessuna variante batte il controllo (probabilità 0,00). Migliore per Sharpe fra le giudicate: V4 (tutte le classi, copertura SPY) 0,06, t robusto 0,22.
### La prova come è scritta e scala di tempo
`prova_078/REGOLE.md` (commit 99409d5). «ordine all'apertura del primo giorno di borsa dopo `A`; riacquisto alla chiusura del giorno di borsa prima di `E`»; 2016-2024 (600 dal 2020), conto sui giorni di borsa (252). 20 letture scelte in `VERIFICA.md` (scritte prima di ogni rendimento).
### Implementazione
`scarica.py`, `tabella.py` (400 e 600: rowspan e riferimenti), `eventi.py`, `prova.py`, `test_prova078_regole.py` (12 test, passano), `risultati/` (`varianti.csv`, `varianti.json`, `eventi.csv`, `controllo_dati.md`, `rendimenti_giornalieri.csv`). Nessun seme. Non committato; registro condiviso non toccato.
### Varianti provate: 6 (V1 uscite pure 400/600 con ETF dell'indice; V2 riacquisto 5 giorni dopo E; V3 migrazioni verso il basso; V4 tutte con SPY; V5 un giorno dopo; V6 controllo -60 giorni). `risultati/varianti.csv` ha 12 righe: la prima corsa (6) aveva la colonna degli anni senza posizioni incompleta (anni prima del primo ordine non contati), corretta e rieseguita (stessi numeri); valgono le ultime 6.
### Risultati (oltre i contanti, netto di costi e prestito 3-5%; lordo/costo per evento in % del capitale)
Var | eventi | Sharpe | annuo | disc. max | t robusto | prob. N=15 (N=6) | batte copertura / controllo | lordo, costo, netto per evento | anni non positivi
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
V1 | 109 | -0,13 | -0,5% | -9,2% | -0,63 | 0,00 (0,00) | 0,83 / 0,00 | -0,003, 0,014, -0,023 | 2018 2019 2022 2023 2024 (+ 2016 2017 senza posizioni)
V2 | 109 | -0,60 | -2,5% | -17,1% | -1,86 | 0,00 (0,00) | 0,21 / 0,00 | -0,110, 0,014, -0,137 | 2018 2019 2022 2023 2024 (+ 2016 2017)
V3 | 178 | -0,35 | -0,8% | -9,9% | -1,25 | 0,00 (0,00) | 0,51 / 0,00 | -0,016, 0,014, -0,034 | 2016 2020 2021 2022 2023
V4 | 285 (8 saltati) | 0,06 | +0,2% | -10,8% | 0,22 | 0,00 (0,00) | 0,77 / 0,00 | +0,031, 0,015, +0,012 | 2016 2019 2020 2021 2022
V5 | 109 | -0,12 | -0,4% | -8,2% | -0,53 | 0,00 (0,00) | 0,49 / 0,00 | +0,000, 0,014, -0,019 | 2019 2022 2023 2024 (+ 2016 2017 2018)
V6 (controllo) | 109 | 0,97 | +2,4% | -3,5% | 2,13 | 0,22 (0,55) | 1,00 (copertura) | +0,175, 0,014, +0,155 | 2020 2022
Eventi per indice e anno (V1): 400: 2018 1, 2019 7, 2020 1, 2023 3; 600: 2020 3, 2021 3, 2022 11, 2023 45, 2024 35. V3: 400>600 14, 23, 22, 38, 24 (2020-2024); 500>400 2, 8, 5, 2, 5, 9, 5, 1, 6 (2016-2024); 500>600 2, 0, 0, 6, 6 (2020, 2023, 2024). Giorni da A a E: 3-6 (2016-2019), 10-11 (dopo). **Marzo 2020: nessun evento** (solo contanti). **2022** (composto): V1 -0,8%, V2 -3,0%, V3 -1,4%, V4 -1,1%, V5 -1,5%, V6 -2,9%.
Per classe (netto medio per evento, % capitale): uscite pure 400 -0,011 (12), pure 600 -0,025 (97); migrazione 500>x +0,049 (57) contro 400>600 -0,073 (121) con l'ETF d'arrivo. Con prestito 1% / 10%: V1 -0,11 / -0,16, V4 0,08 / 0,02; scarto 0,10%: V1 -0,17, V4 0,00. Sconto N=75 e N=4.955: 0,00 per tutte tranne V6 (0,02 e 0,00).
### Variante migliore e sensibilità
V4 (Sharpe 0,06, t 0,22) non è vicina alla soglia. Le vicine (V1, V3, V5) stanno fra -0,35 e -0,12; V2 (tenere 5 giorni dopo E) peggiora a -0,60: dopo l'entrata in vigore il titolo non rimbalza, cala ancora. V4 e V1 differiscono quasi solo per la copertura (SPY contro IJR): sulle uscite pure del 600 +0,052% netto con SPY contro -0,025% con IJR: la copertura pesa più dell'evento.
### Anomalie
Nessun errore di motore o dati trovato. Nota: V6 (stessi titoli, 60 giorni prima) rende +2,4%: i titoli piccoli in uscita salgono nei mesi prima dell'annuncio (deriva), cioè dopo l'annuncio non c'è un di più da vendere. Il controllo è una sola serie per tutte le varianti (lettura 10 di VERIFICA.md).
### Varianti non previste che proporrei (non eseguite)
Controllo spostato per ciascuna variante (2-5); copertura V1 con SPY per misurare il peso della copertura; uscite del 600 solo dal 2022 con regole scritte prima. Nessuna prometterebbe un t da 3 con 109 eventi di cui 83 in due anni.
### Domande aperte
(a) «N = tutte le varianti registrate fino alla 76»: ho usato 4.955 (righe dei varianti.csv), accanto 75: è quella la lettura giusta? (b) Un anno senza posizioni conta come non positivo (lettura 16): conferma? (c) Prestito delle migrazioni al tasso dell'indice d'arrivo (5% per 400>600): conferma? (d) `spin` non trova «spun off» (lettura 19): voluto?
