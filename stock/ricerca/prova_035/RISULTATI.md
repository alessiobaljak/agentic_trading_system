# Prova 35: il ritorno alla media da manuale (IBS e RSI a 2 giorni): risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente. Candidate: 0 su 20.** Nessuna variante passa (ogni variante ha almeno 4 anni non positivi; l'esame vuole ogni anno positivo).
* Migliore per Sharpe netto: IBS sullo SPY, soglia 0,10, uscita alla chiusura di t+2: Sharpe 0,64 (SPY comprato e tenuto: 0,48), 618 operazioni, 6 anni non positivi (2000, 2005, 2011, 2014, 2017, 2018), probabilità di battere lo SPY 0,83, ma con lo sconto N = 20 la probabilità è 0,00.
* Le due varianti fra azioni (C) perdono: Sharpe -6,4 e -6,7 netto, -1,0 senza costi; il costo è 12 punti base al giorno (circa 31% l'anno).
* Il vantaggio pubblicato nei libri e nei video è più debole nei soli anni 2013-2024 per alcune varianti (colonna 2013-24 della tabella): per esempio IBS su SPY (0,10; t+2) rende 5,1% l'anno in 2013-2024; IBS su IWM (0,20; t+1) -1,7%.
* Le letture alternative (VERIFICA 6 e 11) non cambiano l'esito: nessuna candidata anche con uscita all'apertura per B e con lo scarto d'apertura solo sull'entrata.

## La prova come è scritta (citata) e scala di tempo
Da `REGOLE.md`: «Segnale con le barre fino alla chiusura del giorno t; **ordine all'apertura di t+1** (primo prezzo del giorno dopo; mai alla chiusura di t, che non si conosce prima di chiudere).» Tre famiglie, 20 varianti: A IBS sui fondi (SPY, QQQ, IWM; soglia 0,10 o 0,20; uscita t+1 o t+2; 12), B RSI a 2 giorni sui fondi con filtro della media di 200 giorni (soglia 5 o 10; uscita alla chiusura sopra la media di 5 giorni, al massimo 10 giorni; 6), C IBS fra azioni, il 10% più basso, in pari con lo SPY (con o senza filtro della media di 200; 2).
Esame: «come la prova 18: `prova_001/esame.py` (battere lo SPY a probabilità 0,80) con lo sconto **N = 20** in 3 famiglie, ogni anno positivo, t robusto almeno 3» (beta per C; almeno 200 operazioni per A e B).
Scala di tempo: giorni di borsa; fondi dal 3/1/2000 (IWM dal 26/5/2000), azioni dal 2/5/2016 (con filtro dal 18/10/2016); tutto al 31/12/2024 (2025-2026 non guardato). Sharpe su 252 giorni.

## Implementazione (file, commit)
`griglia.py` (non modificato), `prova.py` (motore e lancio), `test_prova035_nofuturo.py` (4 test, passano: indicatori senza sguardo nel futuro, entrata all'apertura di t+1, nessuna nuova entrata in posizione), `VERIFICA.md`. `scarica.py` non serve (IWM già in `dati/yahoo_IWM.csv`). Commit di partenza del registro: b8b74ca (codice della prova non ancora committato). Seme 35. Dati: `giornalieri_yahoo` per i fondi (1999-2024; il 1999 solo per le medie), `fabbrica.Pannello` + `giornalieri_universo` + barre dello SPY di Alpaca per C, tutti tagliati al 31/12/2024.

## Varianti provate
20 calcolate, 0 fallite, tutte nella griglia. Registro: `stock/ricerca/prova_035/varianti.csv` (20 righe, sola aggiunta; un lancio a secco prima senza scrivere nel registro, per controllare il codice, cancellato). Serie nette: `risultati/serie_nette.csv.gz`; tutto in `risultati/risultati.json`.

## Risultati (per Sharpe netto; Sharpe 252 giorni; rendimento composto annuo; costi in punti base del capitale)
Colonne: variante | operazioni | giorni in posizione | rendimento composto | discesa più grande | Sharpe | Sharpe senza costi | t robusto | probabilità senza sconto (esame) | probabilità di battere lo SPY | probabilità con sconto N=20 | probabilità a famiglie (non ufficiale) | anni non positivi | beta | rendimento medio annuo 2013-2024 | costo medio punti base per giorno | costo punti base per operazione | rendimento medio lordo per operazione (punti base) | Sharpe dello SPY sugli stessi giorni | candidata.

| variante | op. | giorni pos. | rend. | discesa | Sharpe | senza costi | t | prob. | batte SPY | sconto N20 | famiglie | anni neg. | beta | 2013-24 | costo/giorno | costo/op. | lordo/op. | Sharpe SPY | candidata |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A IBS|SPY|soglia=0.1|uscita=t+2 | 618 | 1236 | 6.2% | -22.5% | 0.64 | 0.74 | 3.57 | 1.00 | 0.83 | 0.00 | 1.00 | 6 | 0.28 | 5.1% | 0.39 | 4.0 | 30 | 0.48 | no |
| A IBS|QQQ|soglia=0.2|uscita=t+2 | 1040 | 2080 | 9.6% | -35.9% | 0.62 | 0.72 | 3.89 | 1.00 | 0.82 | 0.00 | 1.00 | 4 | 0.47 | 9.5% | 0.66 | 4.0 | 29 | 0.48 | no |
| A IBS|QQQ|soglia=0.1|uscita=t+2 | 638 | 1276 | 7.3% | -25.8% | 0.56 | 0.63 | 3.57 | 1.00 | 0.71 | 0.00 | 1.00 | 4 | 0.33 | 9.0% | 0.41 | 4.0 | 35 | 0.48 | no |
| A IBS|SPY|soglia=0.2|uscita=t+2 | 1038 | 2076 | 5.9% | -29.8% | 0.54 | 0.67 | 2.98 | 1.00 | 0.63 | 0.00 | 0.99 | 4 | 0.40 | 5.2% | 0.66 | 4.0 | 19 | 0.48 | no |
| A IBS|IWM|soglia=0.2|uscita=t+2 | 1074 | 2148 | 5.7% | -28.4% | 0.45 | 0.56 | 2.36 | 0.99 | 0.39 | 0.00 | 0.97 | 10 | 0.43 | 2.9% | 0.69 | 4.0 | 19 | 0.50 | no |
| A IBS|SPY|soglia=0.1|uscita=t+1 | 685 | 685 | 2.6% | -20.0% | 0.43 | 0.60 | 2.31 | 0.99 | 0.40 | 0.00 | 0.97 | 10 | 0.11 | 1.3% | 0.44 | 4.0 | 14 | 0.48 | no |
| B RSI2|QQQ|soglia=10 | 194 | 718 | 3.2% | -15.7% | 0.42 | 0.46 | 3.31 | 1.00 | 0.34 | 0.00 | 1.00 | 9 | 0.13 | 3.3% | 0.12 | 4.0 | 47 | 0.48 | no |
| A IBS|QQQ|soglia=0.2|uscita=t+1 | 1242 | 1242 | 4.6% | -30.0% | 0.42 | 0.58 | 2.55 | 1.00 | 0.37 | 0.00 | 0.98 | 10 | 0.24 | 3.2% | 0.79 | 4.0 | 15 | 0.48 | no |
| B RSI2|SPY|soglia=10 | 184 | 636 | 2.3% | -15.9% | 0.40 | 0.44 | 2.51 | 0.99 | 0.31 | 0.00 | 0.97 | 8 | 0.10 | 2.5% | 0.12 | 4.0 | 36 | 0.48 | no |
| B RSI2|QQQ|soglia=5 | 99 | 344 | 2.3% | -11.7% | 0.39 | 0.41 | 3.18 | 1.00 | 0.23 | 0.00 | 0.99 | 7 | 0.08 | 3.6% | 0.06 | 4.0 | 64 | 0.48 | no |
| A IBS|IWM|soglia=0.1|uscita=t+2 | 662 | 1324 | 3.9% | -32.6% | 0.37 | 0.46 | 1.93 | 0.97 | 0.26 | 0.00 | 0.93 | 5 | 0.31 | 5.0% | 0.43 | 4.0 | 21 | 0.50 | no |
| B RSI2|IWM|soglia=10 | 174 | 657 | 1.9% | -23.4% | 0.29 | 0.33 | 1.53 | 0.94 | 0.09 | 0.00 | 0.86 | 10 | 0.10 | 1.5% | 0.12 | 4.0 | 32 | 0.54 | no |
| A IBS|QQQ|soglia=0.1|uscita=t+1 | 702 | 702 | 2.3% | -47.8% | 0.29 | 0.41 | 1.54 | 0.94 | 0.16 | 0.00 | 0.86 | 6 | 0.15 | 4.3% | 0.45 | 4.0 | 14 | 0.48 | no |
| A IBS|SPY|soglia=0.2|uscita=t+1 | 1249 | 1249 | 2.0% | -23.7% | 0.27 | 0.51 | 1.52 | 0.94 | 0.13 | 0.00 | 0.85 | 11 | 0.19 | 0.6% | 0.79 | 4.0 | 9 | 0.48 | no |
| B RSI2|SPY|soglia=5 | 94 | 323 | 1.1% | -17.2% | 0.24 | 0.27 | 1.46 | 0.92 | 0.08 | 0.00 | 0.82 | 7 | 0.06 | 1.7% | 0.06 | 4.0 | 34 | 0.48 | no |
| A IBS|IWM|soglia=0.2|uscita=t+1 | 1313 | 1313 | 2.0% | -33.3% | 0.24 | 0.44 | 1.28 | 0.90 | 0.08 | 0.00 | 0.80 | 12 | 0.20 | -1.7% | 0.85 | 4.0 | 9 | 0.50 | no |
| B RSI2|IWM|soglia=5 | 91 | 347 | 1.0% | -20.8% | 0.21 | 0.23 | 1.02 | 0.84 | 0.05 | 0.00 | 0.72 | 11 | 0.07 | 1.9% | 0.06 | 4.0 | 35 | 0.54 | no |
| A IBS|IWM|soglia=0.1|uscita=t+1 | 753 | 753 | 1.3% | -40.4% | 0.19 | 0.33 | 0.94 | 0.83 | 0.06 | 0.00 | 0.70 | 12 | 0.14 | 1.3% | 0.49 | 4.0 | 9 | 0.50 | no |
| C IBS azioni|10%|nessuno | 107246 | 2182 | -30.3% | -95.6% | -6.38 | -0.97 | -20.44 | 0.00 | 0.00 | 0.00 | 0.00 | 9 | 0.06 | -35.9% | 12.27 | 0.2 | nan | 0.87 | no |
| C IBS azioni|10%|sopra_media_200 | 64703 | 2059 | -30.2% | -94.8% | -6.69 | -1.04 | -19.85 | 0.00 | 0.00 | 0.00 | 0.00 | 9 | -0.02 | -35.8% | 12.22 | 0.4 | nan | 0.88 | no |

Note: il costo per operazione di A e B è 4 punti base (0,04%, VERIFICA 11); per C è sul capitale e per titolo (molte operazioni piccole). Il rendimento lordo per operazione è maggiore del costo (4 punti base) solo per le varianti migliori (14-64 punti base); per IWM con uscita a t+1 è 9, cioè poco più del doppio del costo. Il numero di operazioni di C è titoli-giorno (non il numero di giorni). Le prime 18 righe partono dal 2000 (IWM dal 26/5/2000); le due di C dal 2016.
Sconto N = 20: la soglia di Sharpe di confronto è 4,06 (V calcolata con tutti i 20 Sharpe; i -6,4 e -6,7 di C gonfiano la dispersione). Non cambia l'esito: con il conto a famiglie (non ufficiale, 4 gruppi per correlazione) la probabilità è alta (fino a 1,00) ma restano gli anni non positivi. Distribuzione degli Sharpe netti: minimo -6,69; mediana 0,38; massimo 0,64; le 18 varianti dei fondi vanno da 0,19 a 0,64.

## Variante migliore e sensibilità alle varianti vicine
Migliore: **A IBS SPY, soglia 0,10, uscita t+2** (Sharpe 0,64, t robusto 3,57, 6 anni non positivi). Vicine: stessa su QQQ 0,56 e IWM 0,37; soglia 0,20 su SPY 0,54; uscita t+1: 0,43. Tutte le uscite a t+2 battono quelle a t+1 su ogni fondo e soglia (6 coppie su 6). Il vantaggio dipende dal fondo (IWM sempre il più basso) e dall'uscita: non è un picco isolato ma resta sotto l'esame. Sul numero dei giorni in posizione: 1.236 di 6.289 (20%); rendimento composto 6,2% l'anno, con lo SPY tenuto sempre a 9,2% di rendimento medio annuo (somma dei giorni) sugli stessi giorni.

## Anomalie e possibili errori di motore o dati
* Nessun errore del motore o dei dati trovato. Controlli: nessun buco, nessun massimo = minimo, un solo salto di calendario (settembre 2001).
* **IWM parte dal 26/5/2000**, non da gennaio 2000 (le regole dicevano «dal 2000»); B su IWM parte quando c'è la media di 200 giorni (circa marzo 2001).
* C: il Sharpe è molto negativo anche senza costi (-1,0): la gamba lunga (IBS più basso) guadagna da apertura a chiusura meno dello SPY : ho controllato a mano le medie (apertura-chiusura del giorno dopo, titoli con IBS ≤ 0,05: +1,9 punti base contro +0,4 di tutti; salto notturno +9,6 punti base contro +5,1 di tutti: il ritorno alla media di questi titoli sta nella notte, non nella giornata dopo l'apertura). Non è un errore ma una proprietà: la regola compra all'apertura, quando il salto è già avvenuto.
* Rendimenti assurdi sopra +100% in un giorno: il numero con loro azzerato per C è quasi uguale (Sharpe -6,38 e -6,69): non pesano.
* Anni senza operazioni contano come «non positivi» per `esame.py` (media zero): influisce soprattutto su B (poche operazioni l'anno); non cambia l'esito: anche le A con molte operazioni hanno almeno 4 anni non positivi.
* Il codice è committato? No: nessun commit fatto da me (vincolo del brief); il registro scrive «codice non ancora committato».

## Varianti non previste che proporrei (non eseguite)
Uscita di B all'apertura del giorno dopo come variante vera (calcolata solo come numero non ufficiale: Sharpe 0,23-0,49, anni non positivi 6-11 per variante, sempre non candidata); lettura del filtro di C con la classifica sul 10% di tutti e poi il filtro; U = 3; uscita di C alla chiusura di t+2 (il rimbalzo c'è nella notte, non nel giorno dopo l'apertura); entrata di C alla chiusura di t come fanno i libri (qui vietata dalle regole). Queste sono una prova nuova, non un ritocco.

## Domande aperte
1. Lo sconto N = 20 (regole) e «niente sconto» (decisione dell'11 dicembre) sono incompatibili: ho applicato entrambi (più severo). Con N = 1 e senza sconto non cambia nulla perché nessuna variante supera gli anni positivi; la sessione principale deve decidere quale vale per il futuro.
2. L'esame chiede ogni anno positivo anche per strategie in posizione 20% dei giorni (e un anno senza operazioni è «non positivo»): è la regola scritta, la applico, ma è molto severa per A e B.
3. Il costo «scarto d'apertura per lato» è stato messo anche sull'uscita alla chiusura (lettera): se l'intenzione era solo sull'entrata, lo Sharpe sale al massimo di 0,06 (A SPY 0,10 t+2: 0,66).
4. `costi_per_fascia.csv` della prova 30 non c'era: la seconda lettura dei costi misurati non è stata fatta.

## Lettere scelte (ogni lettura delle regole che ho dovuto scegliere): VERIFICA.md punti 1-22
In sintesi: sconto e candidata (1); anni positivi come `esame.py` (2); serie su tutti i giorni con zero fuori posizione (4); apertura-chiusura aggiustata (5); uscita di B alla chiusura del giorno (6, con alternativa all'apertura); nessuna nuova entrata in posizione anche per A (7); RSI con partenza a 10 giorni (9); costi 0,02% per lato su entrambi i lati (11); filtro di C prima della classifica (13); SPY di copertura 0,5 aperto e chiuso lo stesso giorno (15); prestito dello SPY per i giorni di calendario (16).
