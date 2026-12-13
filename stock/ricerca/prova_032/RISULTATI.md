# Prova 32: le operazioni dei membri della Camera — risultati

Eseguita il 13 dicembre 2026 dalla sessione «trading stock» (strategy-researcher). Periodo di sviluppo: depositi dal 2 gennaio 2016 al 31 dicembre 2024. Il periodo chiuso non è stato guardato.

## Riepilogo
* **Esito secondo l'esame scritto prima: non promettente.** 16 varianti calcolate su 18 (le 2 della famiglia D, commissioni, senza dato), **0 candidate**: con il conto ufficiale, con la V simmetrica e con le famiglie per correlazione (5 gruppi). Nessuna variante ha t robusto da 3; la migliore ha t 1.2.
* Migliore per Sharpe: «A acquisti / importo_da_50001 / tenuta=63 / pari», Sharpe 0.38 (SPY 0.86), 816 eventi, due anni non positivi (2018, 2024), probabilità di battere lo SPY 0.08. Le altre 15 varianti hanno Sharpe tra -0.80 e -0.18: dopo la pubblicazione non resta niente di misurabile, né sugli acquisti né sulle vendite.
* **Due letture che cambiano gli eventi, da sapere subito** (VERIFICA.md punti 25 e 27): (1) i rapporti fino al 2018 non hanno il codice [ST]: le righe senza codice sono tenute se il simbolo è nell'elenco di Alpaca e il nome non è un fondo (alla lettera, 2016-2018 sarebbero rimasti senza operazioni); (2) Alpaca non ha prezzi giornalieri prima del 4 gennaio 2016: il 2015 non ha rendimenti.
* Rapporti: 6746 letti, 4848 con testo, 1898 scansionati senza testo (28%); la quota scansionata scende dal 43% (2015) all'11% (2024).

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `stock/ricerca/prova_032/REGOLE.md` e `griglia.py` (commit 2911fa4). Citazione dei punti che decidono: «**Qui si compra solo dopo la pubblicazione**: il test è proprio se resta qualcosa»; «il segnale esiste alla **chiusura del primo giorno di borsa dopo la FilingDate** (f); l'ordine è alla **chiusura di f+1**»; «ogni evento valido apre una posizione del **5% del capitale** sul titolo, tenuta H giorni di borsa (entrata alla chiusura di f+1, uscita alla chiusura di f+1+H), coperta con un 5% opposto in SPY»; «Una variante è **candidata** solo se: passa con lo sconto, **ogni anno positivo**, t robusto almeno 3, beta fra −0,3 e +0,3, batte lo SPY con probabilità 0,80, e **ha almeno 150 eventi**». Scala di tempo: giorni di borsa (tenute di 21 e 63 giorni), ordine alla chiusura; serie giornaliera dal 4 gennaio 2016 al 31 dicembre 2024 (2264 giorni). Letture di ogni ambiguità: `VERIFICA.md` (27 punti, scritto prima del calcolo e poi completato con i punti 25-27 durante la lettura dei dati e prima di ogni rendimento).

## Implementazione (file, commit)
Cartella `stock/ricerca/prova_032/`: `scarica_rapporti.py` (indici e PDF dal sito del Clerk, 0,55 s fra le richieste, User-Agent generico, zip compressi in `stock/ricerca/dati/p32_*`), `lettore_ptr.py` (copia della logica della skill trader-pelosi con tre correzioni, VERIFICA.md punto 26), `leggi_rapporti.py`, `eventi.py`, `motore.py`, `controllo.py` (`risultati/controllo_dati.md`, scritto prima di ogni rendimento), `prova.py`, `scrivi.py`, `test_prova032_motore.py` (10 controlli, tutti passati). Commit di partenza (HEAD al lancio): 826af82 (codice della prova non ancora committato); **il codice della prova non è ancora committato** (non richiesto: lo fa la sessione principale). Seme 32. Costi, funding e liquidazione: quelli delle regole (non c'è funding né liquidazione nelle azioni; costi per lato 0,02% sulle prime 100, 0,05% fino a 500, 0,10% fuori, tassa SEC, prestito 3% sui titoli venduti, 0,3% sullo SPY venduto).

## Varianti provate
18 in griglia: 16 calcolate, 2 «senza_dato» (famiglia D: nessun elenco storico gratuito delle commissioni raggiungibile da questa sessione; restano nel conto N = 18). 0 fallite. Registro: `stock/ricerca/prova_032/varianti.csv` (35 righe: 16 calcolate, 2 senza dato, 16 verdetti). Letture seconde: costi misurati dalla prova 30 (colonna «Sharpe costi misurati»: cambia al massimo di 0,07, nessun segno); ordine a f+5: non eseguita, perché nessuna candidata (regola); lettura «f dal giorno stesso del deposito» (VERIFICA.md punto 1) sulla migliore: Sharpe 0.38 contro 0.38, t 1.1: nessuna differenza.

## Controllo del dato (prima di ogni rendimento; completo in `risultati/controllo_dati.md` e `.csv`)
Anno = anno del deposito. Nessun anno supera il 60% di rapporti scansionati. Il pregiudizio verso chi deposita in elettronico c'è: nel 2015-2018 mancano circa un terzo dei membri (nessun rapporto con testo in quell'anno), nel 2024 l'8%.

| Anno | Rapporti P letti | con testo | scansionati senza testo | quota scansionati | membri senza nessun rapporto con testo | righe con codice [ST] | righe senza codice | ... non in elenco Alpaca (tolte) | eventi (dopo doppioni) | eventi con codice [ST] | eventi senza prezzi | eventi che passano i filtri | ritardo mediano (giorni) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2015 | 690 | 390 | 300 | 0.43 | 0.44 | 0 | 3902 | 1812 | 1552 | 0 | 7 | 0 | 24.00 |
| 2016 | 777 | 450 | 327 | 0.42 | 0.36 | 0 | 3839 | 1781 | 1666 | 0 | 1 | 1421 | 26.00 |
| 2017 | 803 | 506 | 297 | 0.37 | 0.33 | 0 | 3757 | 1571 | 1717 | 0 | 0 | 1685 | 27.00 |
| 2018 | 832 | 533 | 299 | 0.36 | 0.36 | 1850 | 2098 | 980 | 2360 | 1413 | 158 | 2097 | 27.00 |
| 2019 | 691 | 520 | 171 | 0.25 | 0.27 | 3373 | 1534 | 581 | 3510 | 2725 | 303 | 3113 | 28.00 |
| 2020 | 735 | 597 | 138 | 0.19 | 0.18 | 5573 | 977 | 345 | 4972 | 4458 | 330 | 4438 | 28.50 |
| 2021 | 683 | 565 | 118 | 0.17 | 0.16 | 4818 | 170 | 170 | 3566 | 3566 | 118 | 3276 | 28.00 |
| 2022 | 621 | 505 | 116 | 0.19 | 0.17 | 2925 | 50 | 48 | 2337 | 2336 | 79 | 2154 | 29.00 |
| 2023 | 469 | 388 | 81 | 0.17 | 0.15 | 3555 | 0 | 0 | 3120 | 3120 | 450 | 2573 | 32.00 |
| 2024 | 445 | 394 | 51 | 0.11 | 0.08 | 2202 | 0 | 0 | 1735 | 1735 | 73 | 1618 | 24.00 |

Eventi del periodo (depositati dal 2/1/2016) esclusi per motivo: fuori periodo prima 2016 1552, oltre la fine 14, simbolo senza prezzi 1765, prezzo sotto 5 375, dollari sotto 2 milioni 450, senza prezzo all ingresso 4. Simboli letti: 2.824, senza prezzi 468 (soprattutto titoli esteri quotati fuori borsa, per esempio «AAGIY»). Il 2015 ha 690 rapporti letti ma nessun prezzo: serve solo come elenco.

## Risultati
## Tabella delle varianti (ordinata per Sharpe netto)

| Variante | Eventi | Giorni | Sharpe | Rend. composto annuo | Discesa max | t robusto | Anni non positivi | Beta | Costo (punti base/giorno) | Prob. con sconto | Prob. batte SPY | Eccesso su SPY (annuo) | Sharpe senza costi | Sharpe costi misurati | Giorni investiti |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A acquisti / importo_da_50001 / tenuta=63 / pari | 816 | 2264 | 0.38 | 2.8% | -19.9% | 1.2 | 2 | 0.05 | 0.29 | 0.34 | 0.08 | -12.0% | 0.47 | 0.39 | 97.8% |
| C vendite / importo_da_50001 / tenuta=21 / pari_inverso | 950 | 2264 | -0.18 | -1.2% | -20.1% | -0.6 | 4 | -0.01 | 0.73 | 0.01 | 0.00 | -16.1% | 0.14 | -0.17 | 95.8% |
| A acquisti / importo_da_50001 / tenuta=21 / pari | 816 | 2264 | -0.24 | -1.5% | -19.8% | -0.6 | 5 | 0.03 | 0.28 | 0.03 | 0.00 | -16.4% | -0.12 | -0.23 | 90.4% |
| B gruppo / due_membri_30g / tenuta=21 / pari | 2723 | 2264 | -0.26 | -1.5% | -20.6% | -0.8 | 5 | 0.02 | 0.40 | 0.01 | 0.00 | -16.4% | -0.07 | -0.23 | 99.0% |
| C vendite / tutte / tenuta=63 / pari_inverso | 11462 | 2264 | -0.27 | -2.0% | -29.0% | -0.8 | 5 | -0.06 | 1.46 | 0.01 | 0.00 | -16.8% | 0.29 | -0.25 | 99.0% |
| C vendite / importo_da_50001 / tenuta=63 / pari_inverso | 950 | 2264 | -0.29 | -2.5% | -39.6% | -0.8 | 6 | -0.05 | 1.16 | 0.02 | 0.00 | -17.3% | 0.09 | -0.28 | 99.0% |
| A acquisti / importo_da_15001 / tenuta=63 / pari | 2420 | 2264 | -0.31 | -2.6% | -29.4% | -0.9 | 6 | 0.02 | 0.42 | 0.01 | 0.00 | -17.4% | -0.17 | -0.30 | 98.9% |
| A acquisti / tutti / tenuta=63 / pari | 10913 | 2264 | -0.39 | -2.6% | -27.1% | -1.1 | 6 | 0.04 | 0.38 | 0.00 | 0.00 | -17.5% | -0.24 | -0.37 | 99.0% |
| B gruppo / due_membri_30g / tenuta=63 / pari | 2723 | 2264 | -0.39 | -2.2% | -20.3% | -1.1 | 7 | 0.01 | 0.29 | 0.00 | 0.00 | -17.1% | -0.25 | -0.37 | 99.0% |
| E buon passato / membro_passato_positivo / tenuta=63 / pari | 3359 | 2264 | -0.57 | -3.8% | -30.6% | -1.7 | 7 | 0.05 | 0.38 | 0.00 | 0.00 | -18.7% | -0.42 | -0.55 | 96.0% |
| C vendite / tutte / tenuta=21 / pari_inverso | 11462 | 2264 | -0.58 | -4.2% | -36.2% | -1.9 | 6 | -0.07 | 2.01 | 0.00 | 0.00 | -19.1% | 0.15 | -0.52 | 99.0% |
| A acquisti / importo_da_15001 / tenuta=21 / pari | 2420 | 2264 | -0.60 | -4.8% | -42.0% | -1.6 | 7 | 0.05 | 0.66 | 0.00 | 0.00 | -19.7% | -0.39 | -0.57 | 98.5% |
| A acquisti / solo_membro / tenuta=63 / pari | 4947 | 2264 | -0.60 | -4.4% | -35.7% | -1.7 | 8 | 0.04 | 0.39 | 0.00 | 0.00 | -19.3% | -0.46 | -0.58 | 98.9% |
| E buon passato / membro_passato_positivo / tenuta=21 / pari | 3359 | 2264 | -0.61 | -4.4% | -34.2% | -1.7 | 7 | 0.02 | 0.76 | 0.00 | 0.00 | -19.4% | -0.34 | -0.57 | 94.4% |
| A acquisti / tutti / tenuta=21 / pari | 10913 | 2264 | -0.71 | -4.8% | -39.7% | -2.0 | 6 | 0.03 | 0.94 | 0.00 | 0.00 | -19.7% | -0.36 | -0.65 | 99.0% |
| A acquisti / solo_membro / tenuta=21 / pari | 4947 | 2264 | -0.80 | -6.4% | -46.5% | -2.4 | 8 | 0.05 | 0.86 | 0.00 | 0.00 | -21.4% | -0.53 | -0.76 | 98.9% |

Distribuzione degli Sharpe: min -0.80, mediana -0.39, max 0.38; sopra 0: 1; sopra 0,5: 0; sopra 0,8: 0; Sharpe dello SPY sugli stessi giorni: 0.86

Candidate: ufficiale (V di tutte le varianti calcolate, N = 18) 0; con V simmetrica 0; con famiglie per correlazione (5) 0. Sharpe di confronto dello sconto: 0.52 (V di tutte).

## Perché non sono candidate

| # | Variante | Sharpe | Perché non candidata |
|---|---|---|---|
| 1 | A acquisti / importo_da_50001 / tenuta=63 / pari | 0.38 | anni non positivi 2018,2024; t robusto 1.15 sotto 3; con lo sconto 0.34 sotto 0,80; batte lo SPY con probabilità 0.08 |
| 2 | C vendite / importo_da_50001 / tenuta=21 / pari_inverso | -0.18 | netto non positivo; anni non positivi 2019,2021,2022,2024; t robusto -0.58 sotto 3; probabilita' 0.28 sotto 0,80; con lo sconto 0.01 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 3 | A acquisti / importo_da_50001 / tenuta=21 / pari | -0.24 | netto non positivo; anni non positivi 2016,2018,2020,2021,2023; t robusto -0.61 sotto 3; probabilita' 0.27 sotto 0,80; con lo sconto 0.03 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 4 | B gruppo / due_membri_30g / tenuta=21 / pari | -0.26 | netto non positivo; anni non positivi 2017,2018,2020,2022,2023; t robusto -0.76 sotto 3; probabilita' 0.22 sotto 0,80; con lo sconto 0.01 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 5 | C vendite / tutte / tenuta=63 / pari_inverso | -0.27 | netto non positivo; anni non positivi 2016,2017,2019,2020,2022; t robusto -0.83 sotto 3; probabilita' 0.20 sotto 0,80; con lo sconto 0.01 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 6 | C vendite / importo_da_50001 / tenuta=63 / pari_inverso | -0.29 | netto non positivo; anni non positivi 2016,2019,2020,2021,2022,2024; t robusto -0.76 sotto 3; probabilita' 0.22 sotto 0,80; con lo sconto 0.02 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 7 | A acquisti / importo_da_15001 / tenuta=63 / pari | -0.31 | netto non positivo; anni non positivi 2017,2018,2019,2021,2023,2024; t robusto -0.87 sotto 3; probabilita' 0.19 sotto 0,80; con lo sconto 0.01 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 8 | A acquisti / tutti / tenuta=63 / pari | -0.39 | netto non positivo; anni non positivi 2017,2018,2019,2021,2023,2024; t robusto -1.15 sotto 3; probabilita' 0.13 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 9 | B gruppo / due_membri_30g / tenuta=63 / pari | -0.39 | netto non positivo; anni non positivi 2016,2018,2020,2021,2022,2023,2024; t robusto -1.13 sotto 3; probabilita' 0.13 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 10 | E buon passato / membro_passato_positivo / tenuta=63 / pari | -0.57 | netto non positivo; anni non positivi 2016,2017,2018,2019,2021,2023,2024; t robusto -1.65 sotto 3; probabilita' 0.05 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 11 | C vendite / tutte / tenuta=21 / pari_inverso | -0.58 | netto non positivo; anni non positivi 2016,2018,2019,2020,2022,2023; t robusto -1.87 sotto 3; probabilita' 0.03 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 12 | A acquisti / importo_da_15001 / tenuta=21 / pari | -0.60 | netto non positivo; anni non positivi 2017,2018,2019,2020,2021,2023,2024; t robusto -1.63 sotto 3; probabilita' 0.05 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 13 | A acquisti / solo_membro / tenuta=63 / pari | -0.60 | netto non positivo; anni non positivi 2016,2017,2018,2019,2020,2021,2023,2024; t robusto -1.69 sotto 3; probabilita' 0.05 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 14 | E buon passato / membro_passato_positivo / tenuta=21 / pari | -0.61 | netto non positivo; anni non positivi 2016,2017,2018,2019,2021,2023,2024; t robusto -1.73 sotto 3; probabilita' 0.04 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 15 | A acquisti / tutti / tenuta=21 / pari | -0.71 | netto non positivo; anni non positivi 2017,2018,2019,2021,2023,2024; t robusto -2.01 sotto 3; probabilita' 0.02 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |
| 16 | A acquisti / solo_membro / tenuta=21 / pari | -0.80 | netto non positivo; anni non positivi 2016,2017,2018,2019,2020,2021,2023,2024; t robusto -2.36 sotto 3; probabilita' 0.01 sotto 0,80; con lo sconto 0.00 sotto 0,80; batte lo SPY con probabilità 0.00 |

## Eventi per anno e ritardo

| Variante | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Ritardo mediano operazione-pubblicazione (giorni) |
|---|---|---|---|---|---|---|---|---|---|---|
| A acquisti / importo_da_50001 / tenuta=63 / pari | 40 | 56 | 98 | 152 | 130 | 232 | 54 | 31 | 23 | 24 |
| C vendite / importo_da_50001 / tenuta=21 / pari_inverso | 27 | 69 | 120 | 151 | 137 | 155 | 117 | 144 | 30 | 25 |
| A acquisti / importo_da_50001 / tenuta=21 / pari | 40 | 56 | 98 | 152 | 130 | 232 | 54 | 31 | 23 | 24 |
| B gruppo / due_membri_30g / tenuta=21 / pari | 172 | 248 | 246 | 313 | 586 | 433 | 258 | 233 | 234 | 29 |
| C vendite / tutte / tenuta=63 / pari_inverso | 713 | 768 | 932 | 1650 | 2336 | 1625 | 1076 | 1573 | 789 | 28 |
| C vendite / importo_da_50001 / tenuta=63 / pari_inverso | 27 | 69 | 120 | 151 | 137 | 155 | 117 | 144 | 30 | 25 |
| A acquisti / importo_da_15001 / tenuta=63 / pari | 226 | 221 | 253 | 304 | 385 | 497 | 217 | 232 | 85 | 27 |
| A acquisti / tutti / tenuta=63 / pari | 707 | 914 | 1164 | 1451 | 2119 | 1646 | 1070 | 1013 | 829 | 28 |
| B gruppo / due_membri_30g / tenuta=63 / pari | 172 | 248 | 246 | 313 | 586 | 433 | 258 | 233 | 234 | 29 |
| E buon passato / membro_passato_positivo / tenuta=63 / pari | 178 | 216 | 379 | 414 | 669 | 532 | 493 | 328 | 150 | 26 |
| C vendite / tutte / tenuta=21 / pari_inverso | 713 | 768 | 932 | 1650 | 2336 | 1625 | 1076 | 1573 | 789 | 28 |
| A acquisti / importo_da_15001 / tenuta=21 / pari | 226 | 221 | 253 | 304 | 385 | 497 | 217 | 232 | 85 | 27 |
| A acquisti / solo_membro / tenuta=63 / pari | 274 | 512 | 465 | 667 | 1074 | 694 | 414 | 468 | 379 | 30 |
| E buon passato / membro_passato_positivo / tenuta=21 / pari | 178 | 216 | 379 | 414 | 669 | 532 | 493 | 328 | 150 | 26 |
| A acquisti / tutti / tenuta=21 / pari | 707 | 914 | 1164 | 1451 | 2119 | 1646 | 1070 | 1013 | 829 | 28 |
| A acquisti / solo_membro / tenuta=21 / pari | 274 | 512 | 465 | 667 | 1074 | 694 | 414 | 468 | 379 | 30 |


Controlli di lettura della parte di dato: su 360 rapporti con testo (40 per anno, 2016-2024) il lettore ha trovato tutte le righe di operazione che compaiono nel testo (0 differenze su 3.300 righe).

## Variante migliore e sua sensibilità alle varianti vicine
Migliore: «A acquisti / importo_da_50001 / tenuta=63 / pari» (Sharpe 0,38). Vicine: stessa selezione con tenuta 21: −0,24; acquisti da 15.001 $ con tenuta 63: −0,31; tutti gli acquisti con tenuta 63: −0,39; solo il membro con tenuta 63: −0,60. Cioè il risultato più alto non ha vicini simili: cambiando la tenuta o la soglia dell'importo l'Sharpe diventa negativo; è il tipico massimo di un gruppo senza vantaggio (distribuzione degli Sharpe: sopra). Rendimento per anno (somma giornaliera, %): 2016 +2,6; 2017 +5,0; 2018 −8,4; 2019 +2,5; 2020 +5,8; 2021 +11,7; 2022 +9,9; 2023 +1,1; 2024 −2,8. Le famiglie di acquisti (A, B, E) sono correlate fra loro (0,3-0,9) e le vendite (C) sono correlate in negativo con gli acquisti (fino a −0,87): le due direzioni misurano soprattutto lo stesso fattore (titoli piccoli e medi contro lo SPY), non un vantaggio informativo. Correlazione con lo SPY sempre fra −0,18 e +0,14. Sharpe senza costi: da −0,53 a +0,47 (la migliore); le vendite hanno Sharpe senza costi positivo (da +0,09 a +0,29) ma negativo dopo il prestito e i costi.

## Anomalie e possibili errori di motore o dati
* Nessun errore del motore o dei caricatori trovato. Il lettore della skill (copiato) aveva tre difetti sui rapporti del 2015 (date con una cifra, simboli e tipi con lettere miste): corretti nella copia della prova (VERIFICA.md punto 26), non nella skill.
* Il codice titolo [ST] non c'è prima del 2018 (punti 25): la lettura scelta cambia quali eventi ci sono; eventi con codice [ST] alla lettera: 0 nel 2016-2017, 1.413 nel 2018, poi quasi tutti (tabella). Con la lettura alla lettera 2016-2017 non ci sarebbe nessuna operazione.
* Alpaca non ha prezzi del 2015 (punto 27). Famiglia E: nessun acquisto del 2015 nello storico; i primi con rendimento a 63 sedute noto sono di marzo 2016.
* 468 simboli senza prezzi: titoli esteri o non quotati sulle tre borse, esclusi e contati; potrebbero contenere anche società uscite con simbolo cambiato (non distinguibili). Un simbolo («ESS») risultava senza barre per un errore passeggero di rete ed è stato tolto dall'elenco prima dei calcoli.
* Dati sui prezzi: un solo salto di prezzo oltre il 100% in un giorno su 470.000 giorni-titolo tenuti (acquisti, tenuta 63): nessun effetto.
* Ritardo mediano fra operazione e pubblicazione: 24-32 giorni (nel limite dei 45 della legge): quando si può comprare, l'operazione ha già un mese.

## Varianti non previste che proporrei (non eseguite)
* Nessuna con un perché forte: il risultato non mostra un vantaggio dopo la pubblicazione. Per completezza, la lettura mancante è il Senato (esportazione fatta dal proprietario, `stock/da_fare_proprietario.md`, punto 6), come seconda lettura con le stesse varianti; e l'OCR dei 1898 rapporti scansionati (28%), solo se la prova trovasse una candidata.

## Domande aperte
1. Il codice [ST] manca nei rapporti fino al 2018: la lettura che ho scelto (simbolo nell'elenco di Alpaca, non fondo) va bene, o si vuole la lettura alla lettera (che lascia vuoti 2016-2017 e rende impossibile «ogni anno positivo»)? Non cambia l'esito di oggi (nessuna variante è vicina ai limiti: t massimo 1.2).
2. La famiglia D (commissioni) resta senza dato: serve un elenco storico delle commissioni per mese, non raggiungibile da questa sessione (GitHub non si apre). Si dichiara chiusa, o la fornisce il proprietario?
3. Il Senato resta fuori finché il proprietario non fa l'esportazione (punto 6 di `stock/da_fare_proprietario.md`).
4. Lo sconto ufficiale usato è la V di tutte le 16 calcolate con N = 18 (lettera delle regole); V simmetrica e gruppi per correlazione danno lo stesso esito (0 candidate). Se la sessione principale intende un'altra V, va detto: non cambia niente oggi.

## Elenco delle letture delle regole scelte
`VERIFICA.md` punti 1-27 (principali: f strettamente dopo il deposito; doppioni e rapporti corretti = prima pubblicazione; importo = fascia più alta; peso 5% con riduzione oltre 20 titoli e pesi costanti a ogni chiusura; costi per fascia di rango; beta calcolato su tutte le varianti; V di tutte per lo sconto; famiglia D senza dato; righe senza codice titolo; nessun prezzo prima del 2016).
