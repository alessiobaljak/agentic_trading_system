# Prova 111: «Stocks on the Move» (19 dicembre 2026). Calcolata, non giudico la credibilità. Codice non committato.
**Cosa può sbagliare:** (1) il 2015 viene dai file per simbolo (1.189 titoli su 1.472), gli altri hanno la finestra più corta; l'universo parte da febbraio 2016, quindi gennaio 2016 è tutto in contanti. (2) Prezzo ≥ 5 $ e salto del 15% sul prezzo aggiustato (il grezzo non è nel caricatore; i frazionamenti sono già tolti). (3) Commissione 0,05% come scritto nelle regole, mentre `stock/README.md` dice 0 sulle azioni: con 0 i risultati salirebbero un poco. (4) Le società uscite sono chiuse all'ultimo prezzo noto: pochissime (1-4), non pesano. (5) 2008-2015: non misurabile (l'universo parte dal 2016).
Regole: `REGOLE.md` (fbe0b9a; la verifica con `git log` è bloccata dal controllo delle aree, ho solo letto il file). Scala: settimane, segnale alla chiusura del giorno prima del mercoledì, ordine all'apertura. Codice `prova.py`, test `test_prova111_regole.py` (8 passati), registro `varianti.csv` (7 righe), serie in `risultati/`.
Sharpe oltre i contanti 2016-2024 (SPY tenuto, stessi giorni: **0,73**; soglia dell'esame 0,73):
| Var | Sharpe | t rob. | rend. annuo comp. | discesa | anni negativi | p(N=7) | p(batte SPY) | giri/anno | quota | esito |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 libro | 0,60 | 2,14 | 7,2% | -19% | 2018, 2022 | 0,88 | 0,32 | 110 | 62% | non passa |
| V2 senza filtro | 0,58 | 2,03 | 7,3% | -20% | 2018, 2022 | 0,87 | 0,30 | 124 | 67% | non passa |
| V3 vende tutto | 0,73 | 2,66 | 8,7% | -16% | 2022, 2023 (-0,0) | 0,94 | 0,49 | 115 | 58% | non passa |
| V4 pesi uguali | 0,65 | 2,24 | 12,2% | -32% | 2018, 2022 | 0,90 | 0,38 | 110 | 85% | non passa |
| V5 60/50 giorni | 0,28 | 0,96 | 2,8% | -28% | 2018, 2022, 2024 | 0,59 | 0,07 | 164 | 62% | non passa |
| V6 10 posizioni | 0,69 | 2,21 | 4,6% | -12% | 2018, 2022 | 0,93 | 0,45 | 61 | 28% | non passa |
V7 (200 estrazioni a caso, seme 111): Sharpe 5° 0,31, mediana 0,48, 95° **0,66**; V1 (0,60) sta sotto il 95°: la classifica non aggiunge niente alla scelta a caso. La V2 non batte la V1 (0,58 contro 0,60); la V3 sì (0,73).
Accanto: correlazione con SPY V1 0,56 (V3 0,47); 2018 V1 -1,7% (SPY -4,6%), 2020 +17,7% (+18,3%), 2022 -7,2% (-18,2%). Con N=10 e N=110 la p di V1 è 0,86 e 0,74. Scarto raddoppiato: V1 scende a 0,57. Società uscite: V1 4, nessuna con danno (V5: 1, -5%). Somma dei pesi massima 100%.
Variante migliore: V3 (0,73, pari allo SPY); vicine V1 0,60 e V6 0,69: sensibile all'uscita dall'indice; V5 (finestre corte) crolla.
Anomalie: nessuna sul motore o sui dati. Varianti nuove proposte: nessuna.
Letture scelte: acquisto = classifica fra le ammesse nel primo 20% (10% in V6) fino a 20 posti; vendita di chi esce dal 20%; ribilancio ogni secondo mercoledì (anche tagli); V7 senza uscita per classifica (solo filtri), posti riempiti a caso; universo del mese del giorno-segnale; se il mercoledì è festa si ordina il giorno di borsa dopo; N «tutte» = 110; giri = chiusure complete di posizione l'anno.
