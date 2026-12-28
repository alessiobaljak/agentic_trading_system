# Paper a tavolino delle prove 60, 61, 35, 20, 50, 56, 13, 88, 96 e 116 (aggiornato 2026-12-28 05:56 New York)

Solo calcoli, nessun ordine. 60 e 61: quote decise alla chiusura del 15/12/2026, ordini all'apertura del 16/12/2026; 35: decisione alla chiusura del 17/12/2026, primo ordine all'apertura del 18/12/2026; 20 e 50: decisione alla chiusura del 17/12/2026, primo ordine alla chiusura del 18/12/2026; 56: prima decisione e primo ordine alla chiusura del 18/12/2026; 13: prima decisione e primo ordine all'asta di chiusura del 18/12/2026, uscita all'asta d'apertura del giorno dopo; 88 e 96: prima decisione alla chiusura del 18/12/2026 (88: IEF comprato alla chiusura di T-3 e venduto alla chiusura di T0, l'ultimo giorno di borsa del mese; 96: decisione dopo la chiusura, ordine all'apertura del giorno dopo); 116: quota di SPY (50%, 100% o 125%) decisa dal DIX e dalla GEX del giorno t, ordine all'apertura di t+2, prima quota dal DIX del 17/12/2026, partenza e primo ordine all'apertura del 21/12/2026; ogni linea da 100. Le 60 rendono da apertura ad apertura (confronto: SPY-apertura); le 61 da chiusura a chiusura (confronto: SPY); la 35 e' nel QQQ solo nei giorni del segnale, liquidita' (zero) negli altri (confronto: QQQ tenuto, comprato all'apertura del 18/12); la 20, la 50 e la 56 sono nello SPY o fuori (zero, contanti tolti), da chiusura a chiusura (confronto: SPY dalla chiusura del 17/12; per la 56 del 18/12); la 13 e' lunga e corta in pari solo di notte, e la L2 e' la stessa a leva 2 (confronto: SPY dalla chiusura del 18/12, solo per riferimento); la 88 e la 96 sono sul conto con i contanti DTB3 dentro quando fuori, come nella prova (confronto: SPY dalla chiusura del 18/12); la 116 e' sul conto come nella prova (contanti DTB3 sulla parte fuori, prestito 3% l'anno sulla parte oltre il 100%; confronto: SPY dalla chiusura del 18/12). Ultimo giorno chiuso usato: 2026-12-24. Righe nuove in questo giro: 0. Periodo chiuso: nessuna riga prima del 2026-12-16 (60 e 61), del 2026-12-18 (35, QQQ, 20, 50, 56, 13, 88 e 96) e del 2026-12-21 (116) (controllo `controlla_righe`, righe nel file: 106).
* **Fonti in questo giro**: Yahoo GLD non arrivata (HTTPError('429 Client Error: Too Many Requests')): ferme 61-V1, 61-V2; Yahoo DBC non arrivata (HTTPError('429 Client Error: Too Many Requests')): ferme 61-V1, 61-V2.
* **Avviso**: 4 righe gia' scritte differiscono dal ricalcolo (restano come sono): ('2026-12-21', '13-notte', 'giorno'): scritto -0.00359402, ricalcolato -0.00359376

| Linea | Valore | Da inizio | Confronto sulla stessa base | Differenza | Quota o posizioni ora |
|---|---|---|---|---|---|
| 60-V1 | 103.10 | +3.10% | SPY-apertura +5.63% | -2.53 punti | 0.5488 |
| 60-V5 | 104.12 | +4.12% | SPY-apertura +5.63% | -1.51 punti | 0.7318 |
| 61-V1 | 105.90 | +5.90% | SPY +6.49% | -0.60 punti | SPY=1.0000 TLT=-0.3437 GLD=-0.1478 DBC=+0.2303 UUP=+0.5000 (**ferma** in questo giro, righe fino al 2026-12-23) |
| 61-V2 | 105.90 | +5.90% | SPY +6.49% | -0.60 punti | SPY=1.0000 TLT=-0.3437 GLD=-0.1478 DBC=+0.2303 UUP=+0.5000 (**ferma** in questo giro, righe fino al 2026-12-23) |
| SPY | 107.33 | +7.33% |  |  | SPY=1.0000 |
| SPY-apertura | 106.81 | +6.81% |  |  | SPY=1.0000 |
| 35-IBS-QQQ | 100.00 | +0.00% | QQQ +2.58% | -2.58 punti | QQQ=0.0000 |
| QQQ | 102.58 | +2.58% |  |  | QQQ=1.0000 |
| 20-vigilia | 101.75 | +1.75% | SPY dal 17/12 +3.27% | -1.52 punti | SPY=1.0000 |
| 50-VIX9D | 101.75 | +1.75% | SPY dal 17/12 +3.27% | -1.52 punti | SPY=1.0000 |
| 56-incertezza | 101.76 | +1.76% | SPY dal 18/12 +1.77% | -0.01 punti | SPY=1.0000 ordine=1.0000 |
| 13-notte | 96.59 | -3.41% | SPY dal 18/12 +1.77% | -5.18 punti | lunghi=50 corti=50; +1pb 96.51, +2pb 96.43 |
| 13-notte-L2 | 93.25 | -6.75% | SPY dal 18/12 +1.77% | -8.52 punti | lunghi=50 corti=50 leva=2 |
| 88-IEF-fine-mese | 100.05 | +0.05% | SPY dal 18/12 +0.97% | -0.92 punti | IEF=0.0000 |
| 96-volatilità | 100.05 | +0.05% | SPY dal 18/12 +0.97% | -0.92 punti | SPY=0.0000 |
| 116-DIX-GEX | 101.17 | +1.17% | SPY dal 18/12 +1.77% | -0.60 punti | SPY=1.0000 |
| 153-SPY-IEF | 100.79 | +0.79% | SPY dal 23/12 +0.79% | +0.00 punti | SPY=1.0000 IEF=0.0000 |

## Ultima decisione
* 60-V1: 2026-12-18: volatilita' 30.2% l'anno, obiettivo 0.496, quota tenuta 0.549 (banda 0,10); prossima decisione 2026-12-24, ordine all'apertura dopo. 60-V5: 2026-12-18: volatilita' 30.2% l'anno, obiettivo 0.662, quota tenuta 0.732 (banda 0,10); prossima decisione 2026-12-24, ordine all'apertura dopo.
* 61-V1: **ferma** in questo giro (non arrivata: Yahoo GLD, Yahoo DBC); nessuna riga, si riprova al giro dopo. 61-V2: **ferma** in questo giro (non arrivata: Yahoo GLD, Yahoo DBC); nessuna riga, si riprova al giro dopo.
* 35-IBS-QQQ: 2026-12-24: IBS 0.465 (soglia 0.1); giorno di borsa dopo: fuori (liquidita'). 20-vigilia: 2026-12-24: in posizione dalla chiusura del 2026-12-18, uscita alla chiusura del 2027-01-04; prossima finestra: entrata alla chiusura del 2027-01-08, uscita alla chiusura del 2027-01-25 (finestra della regola 2026-12-17 -> 2027-01-04: cominciata prima della partenza, entrata alla prima chiusura possibile). 50-VIX9D: 2026-12-24: VIX9D 11.71 (2026-12-24), VIX 14.82 (2026-12-24): segnale SPY; ordine alla chiusura del giorno di borsa dopo.
* 56-incertezza: 2026-12-24 (dati fino al 2026-12-23): z +1.31, DZ4 +0.54 (soglia +1): SPY; prossima decisione l'ultimo giorno di borsa della settimana dopo, ordine alla chiusura.
* 13-notte (tre linee: costi della prova, +1 e +2 punti base per lato): 2026-12-24, 496 titoli: lunghi AAOI, AMAT, ANET, APH, APLD ...; corti ACN, ADBE, ADSK, ALNY, ASTS ...; entrata all'asta di chiusura, uscita all'asta d'apertura del giorno di borsa dopo.
* 88-IEF-fine-mese: 2026-12-24: fuori (contanti); prossima finestra: entrata alla chiusura del 2026-12-28, uscita alla chiusura del 2026-12-31; righe ferme al 2026-12-23 in attesa del tasso DTB3. 96-volatilità: decisione del 2026-12-18: volatilita' a 21 giorni 1.90% al giorno, soglia 1.03% (stati T0-1, T0: 1, 1); SPY dall'apertura dopo il 2026-12-24: 0%; prossima decisione l'ultimo giorno di borsa del mese, ordine all'apertura dopo; righe ferme al 2026-12-23 in attesa del tasso DTB3. 116-DIX-GEX: 2026-12-24: quota SPY 100% dall'apertura (DIX del 2026-12-22: DIX sopra la mediana: no, GEX sotto il 20° percentile: no); prossime quote, ordine all'apertura: 2026-12-28: SPY 100% (DIX del 2026-12-23); 2026-12-29: SPY 100% (DIX del 2026-12-24); ultimo DIX nel file: 2026-12-24.
* 153-SPY-IEF: SPY sempre al 100%; IEF al 95% a debito dalla chiusura del 2026-12-28 alla chiusura del 2026-12-31 (interessi 6,75%/360 dal regolamento).
