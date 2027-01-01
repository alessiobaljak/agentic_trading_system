# Prova 365: risultati (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. Il periodo chiuso non va aperto. Nessun minuto riletto né scaricato, perché nessuna versione è passata.

| Condizione | A (principale) | B | C |
|---|---|---|---|
| Netto, somma delle settimane | +5,0% | +61,4% | -34,4% |
| Netto, conto composto | -8,9% | +49,4% | -36,2% |
| Anno 2021, somma delle settimane | -15,1% | +112,3% | -36,0% |
| Anno 2022, somma delle settimane | +9,9% | -22,6% | -1,0% |
| Anno 2023, somma delle settimane | +2,9% | -2,6% | -15,7% |
| Anno 2024, somma delle settimane | +7,4% | -25,7% | +17,5% |
| t robusto (serve 3) | 0,09 | 0,77 | -0,78 |
| Probabilità che non sia fortuna (serve 0,80) | 0,54 | 0,78 | 0,21 |
| Esito | non passa | non passa | non passa |

## La prova come è scritta
File di regole `research/programma7/TRECENTOSESSANTACINQUESIMA.md` (salvataggio 7b9156bf), con i nove punti di «Chiuso prima del calcolo». Conto da 1.000 USDT. Gli anni 2018-2020 non si fanno, come scritto nelle regole.

## Implementazione
* `research/programma7/trecentosessantacinquesima.py`: scarico, abbinamento, segnale, conteggi.
* `research/programma7/trecentosessantacinquesima_calcolo.py`: conto, esame, controlli.
* `research/programma7/risultati_trecentosessantacinquesima/`: serie, operazioni, conteggi, impronte dei dati scaricati, `risultati.json`.
* Dati in `research/data/p365/` (fuori da git). Niente è ancora salvato in git; seme 365.

## Versioni provate
Tre, quelle dichiarate, tutte registrate in `research/trials/365.csv`: A (quinto alto comprato, quinto basso venduto, finestre 7 e 60), B (solo quinto alto, Bitcoin venduto, 7 e 60), C (come A, 28 e 90).

## Risultati per versione
| Misura | A | B | C |
|---|---|---|---|
| Conto finale (USDT) | 911 | 1494 | 638 |
| Discesa più grande, chiusure | -40,9% | -60,2% | -56,6% |
| Discesa ai prezzi peggiori | -80,0% | -63,8% | -90,3% |
| Sharpe, 365 giorni | 0,10 | 0,48 | -0,18 |
| Sharpe, 52 settimane | 0,05 | 0,47 | -0,38 |
| Spese, somma sul conto | +17,4% | +9,2% | +9,9% |
| Funding pagato, somma sul conto | +3,4% | +2,2% | +1,9% |
| Costo medio per ordine | 0,070% | 0,070% | 0,070% |
| Operazioni | 2779 | 1400 | 1383 |
| Uscite per tipo | ribilancio 2545, cambio di lato 209, fine 18, sparita 7 | ribilancio 1388, fine 9, sparita 3 | ribilancio 1350, fine 18, cambio di lato 11, sparita 4 |
| Monete comprate / vendute (media) | 11,5 / 11,6 | 11,6 / 0,0 | 10,8 / 10,8 |
| Settimane con posizioni | 208 | 208 | 207 |
| Moneta più pesante | 7,1% | 7,1% | 10,2% |
| Ordini saltati per minimo o passo | 1092 | 385 | 1915 |
| Chiusure forzate di monete sparite | 7 | 3 | 4 |
| Vendite che perdono oltre il 100% | 10 | 0 | 13 |
| Conto senza la settimana migliore | -22,6% | +24,1% | -42,1% |
| 30-31 dicembre 2024 (fuori esame) | -0,08% | -0,06% | -0,08% |

Il 1-3 gennaio 2021 è a zero. Nessun ordine è un ordine limite. Nella versione B resta scoperto in media circa l'1,2% del conto, per il passo del Bitcoin.

### Per anno (giorni veri)
Vincita, perdita e peggiore sono il risultato dell'operazione diviso il suo primo valore. Funding positivo vuol dire pagato.

**Versione A**

| Anno | Composto | Netto (somma) | Lordo | Spese | Funding | Operazioni | Entrate | Durata (giorni) | Vinte | Vincita media | Perdita media | Peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -21,0% | -12,6% | -8,3% | +4,6% | -0,3% | 689 | 715 | 11,6 | 50,5% | +21,3% | -23,1% | -335% |
| 2022 | +7,8% | +16,2% | +22,0% | +4,0% | +1,7% | 729 | 729 | 12,6 | 50,2% | +15,9% | -14,8% | -100% |
| 2023 | +2,4% | +3,4% | +9,6% | +4,3% | +1,9% | 712 | 710 | 12,2 | 49,7% | +11,5% | -11,5% | -86% |
| 2024 | +4,5% | +6,2% | +10,8% | +4,5% | +0,1% | 649 | 625 | 11,9 | 50,1% | +15,5% | -15,1% | -139% |

**Versione B**

| Anno | Composto | Netto (somma) | Lordo | Spese | Funding | Operazioni | Entrate | Durata (giorni) | Vinte | Vincita media | Perdita media | Peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +167,5% | +107,8% | +115,5% | +2,4% | +5,3% | 338 | 351 | 11,8 | 52,4% | +22,8% | -12,9% | -47% |
| 2022 | -21,3% | -20,9% | -22,2% | +2,1% | -3,4% | 360 | 360 | 12,9 | 40,3% | +10,9% | -9,0% | -55% |
| 2023 | -3,6% | -1,4% | +0,6% | +2,3% | -0,3% | 368 | 367 | 11,8 | 41,3% | +9,1% | -7,8% | -46% |
| 2024 | -26,4% | -26,3% | -23,3% | +2,4% | +0,6% | 334 | 322 | 11,5 | 36,2% | +15,4% | -11,1% | -50% |

**Versione C**

| Anno | Composto | Netto (somma) | Lordo | Spese | Funding | Operazioni | Entrate | Durata (giorni) | Vinte | Vincita media | Perdita media | Peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -33,3% | -34,8% | -34,2% | +2,6% | -2,0% | 299 | 323 | 22,0 | 50,2% | +26,8% | -32,3% | -216% |
| 2022 | -2,7% | +9,9% | +12,9% | +2,3% | +0,7% | 390 | 390 | 23,1 | 49,7% | +20,4% | -19,5% | -121% |
| 2023 | -15,4% | -15,5% | -10,4% | +2,4% | +2,7% | 369 | 369 | 22,4 | 44,4% | +16,5% | -15,4% | -103% |
| 2024 | +16,3% | +17,3% | +20,5% | +2,6% | +0,6% | 325 | 301 | 22,6 | 52,3% | +21,8% | -21,2% | -128% |

### Perdite peggiori
* A, operazioni: DOGEUSDT venduta dal 25/01/2021 -335%; FTMUSDT venduta dal 04/01/2021 -236%; WLDUSDT venduta dal 12/02/2024 -139%; FTMUSDT venduta dal 05/04/2021 -128%; AXSUSDT venduta dal 05/07/2021 -123%.
* A, settimane: 25/01/2021 -15,6%; 08/02/2021 -13,7%; 08/11/2021 -13,0%; 18/01/2021 -8,3%; 12/02/2024 -8,1%.
* B, operazioni: ENJUSDT comprata dal 18/04/2022 -55%; PENDLEUSDT comprata dal 03/06/2024 -50%; BZRXUSDT comprata dal 15/02/2021 -47%; STGUSDT comprata dal 27/02/2023 -46%; COMPUSDT comprata dal 03/05/2021 -44%.
* B, settimane: 17/05/2021 -14,7%; 16/12/2024 -10,5%; 15/02/2021 -10,4%; 07/06/2021 -9,5%; 05/06/2023 -8,8%.
* C, operazioni: FTMUSDT venduta dal 25/01/2021 -216%; MATICUSDT venduta dal 12/04/2021 -132%; EOSUSDT venduta dal 14/10/2024 -128%; COTIUSDT venduta dal 09/08/2021 -127%; AXSUSDT venduta dal 05/07/2021 -123%.
* C, settimane: 15/02/2021 -14,0%; 08/02/2021 -13,8%; 26/04/2021 -10,6%; 05/07/2021 -10,4%; 20/09/2021 -8,9%.

## Controlli scritti prima (informano, non bloccano)
| Conto composto / Sharpe 52 settimane | A | B | C |
|---|---|---|---|
| Solo le monete comprate | +112,0% / 0,64 | +112,0% / 0,64 | +54,7% / 0,47 |
| Solo il lato venduto (in B il Bitcoin) | -80,3% / -0,62 | -52,3% / -0,52 | -81,3% / -0,69 |
| Ritardo di un'ora | -13,6% / 0,00 | +39,9% / 0,41 | -34,5% / -0,35 |
| Senza i cinque giorni migliori (composto) | -53,3% | -2,0% | -61,8% |
| A caso, mediana composto (200 estrazioni) | -29,9% | +20,6% | -30,3% |
| A caso, 95 su 100 stanno sotto | +45,8% | +97,3% | +35,3% |
| Estrazioni peggiori della versione vera | 69,5% | 78,0% | 40,0% |

Nessuna versione sta sopra il 95 su 100 del caso.

Lati separati, conto composto per anno:

| Lato | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A, comprate | +190,4% | -52,2% | +51,6% | +0,8% |
| A, vendute | -80,8% | +84,4% | -38,9% | -8,7% |
| B, comprate | +190,4% | -52,2% | +51,6% | +0,8% |
| B, vendute | -21,3% | +48,3% | -40,2% | -31,7% |
| C, comprate | +108,6% | -51,4% | +35,4% | +12,7% |
| C, vendute | -76,5% | +60,6% | -44,0% | -11,4% |

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni. Con finestre 28 e 90 (C) il netto passa da circa zero a negativo. La B, senza vendite di monete piccole, ha la somma più alta ma è positiva solo nel 2021.

## Anomalie e possibili errori
* **UNFIUSDT, 7 giugno 2022**: massimo 43,90 contro 3,42 di chiusura il giorno prima, chiusura 18,78 (ultima ora del giorno). La coppia in Bitcoin conferma la chiusura (18,75). È un fatto vero; A e C erano vendute: quel giorno perdono il 27% e il 32%, e ai prezzi peggiori il 75% e l'85%.
* **Passo di oggi sui prezzi di allora** (punto 24 del metodo): alcune monete care non si possono aprire. Circa 11 monete-settimana in A, 1 in B, 15 in C. Nella settimana del 17 maggio 2021 A non compra YFI e KSM (scese di oltre il 50%) e fa circa 5 punti meglio di un conto senza passi.
* Gli altri ordini saltati sono quasi tutti ritocchi sotto il minimo.
* La liquidazione non è simulata: alcune vendite perdono oltre il 100% del loro valore, e la più grave (DOGE, fine gennaio 2021) pesa molto: la settimana del 25 gennaio 2021 di A fa -15,6%.
* La C ha 106 rinvii contati giorno per giorno: sono uscite da contratti fermi, eseguite alla prima apertura con scambi.
* Riprove: il funding regolamento per regolamento coincide con il pannello (0 giorni diversi); le scelte rifatte con il pannello tagliato alla domenica, un lunedì ogni otto, sono identiche (0 differenze); la somma delle operazioni è uguale al conto finale; lordo settimanale contro un calcolo semplice, scarto mediano fra 0,05 e 0,13 punti, massimo 5,6 punti (passo di oggi, vedi sopra, per la settimana controllata). `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 superati.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte da me (oltre a quelle chiuse nelle regole)
1. Moneta che cambia lato ma non scambia il lunedì: esce alla prima apertura con scambi, la nuova posizione non si apre.
2. Ritardo di un'ora: lunedì e ultima uscita all'apertura delle 01:00; se l'ora manca non si entra, si esce alla prima ora dopo.
3. Bitcoin venduto da solo (controllo di B): 50% del conto nelle settimane in cui la B ha monete.
4. Risultato di un'operazione in percentuale: sul valore del primo ordine, anche se dopo è stata ritoccata.
5. Funding e copertura del Bitcoin nella B spartiti fra le monete in proporzione al valore.

## Fatti per la scheda
* Il 7 giugno 2022 il perpetuo UNFIUSDT passò da 3,42 a un massimo di 43,90 in giornata (chiusura 18,78, confermata dalla coppia a pronti in Bitcoin).
* Con il passo di oggi e circa 45 USDT a moneta, alcuni contratti cari del 2021 (per esempio YFI e KSM a maggio) non si possono aprire.
* Candele giornaliere a pronti in Bitcoin (data-api.binance.vision), luglio 2020 - 2024: su 305 sigle di perpetui chieste, 245 hanno dati.
