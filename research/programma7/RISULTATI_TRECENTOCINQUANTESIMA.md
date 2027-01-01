# Prova 350: risultati (2021-2024)

## Riepilogo
**Nessuna delle tre versioni passa l'esame.** Perdono tutte sul conto composto. La principale (A) fa -42,5%, t robusto -1,00, probabilità 0,18.
Il periodo 2025-2026 non è stato letto. I dieci giorni peggiori al minuto non sono stati riletti (servono solo a chi passa) e non ho scaricato niente.

| Versione | netto composto | netto positivo | ogni anno positivo (somma delle settimane: 2021 / 22 / 23 / 24) | t robusto (da 3) | probabilità (da 0,80) | esito |
|---|---|---|---|---|---|---|
| A residuo, due lati | -42,5% | no | no: +0,3 / -21,0 / -1,5 / -23,2% | -1,00 | 0,18 | non passa |
| B guadagno grezzo, due lati | -63,9% | no | no: -8,2 / -32,5 / -14,4 / -26,9% | -1,48 | 0,08 | non passa |
| C solo comprate, Bitcoin venduto | -9,2% (somma +5,2%) | somma sì, conto no | no: +66,1 / -21,1 / -16,6 / -23,3% | 0,08 | 0,53 | non passa |

## La prova come è scritta
`TRECENTOCINQUANTESIMA.md`, con «Chiuso prima del calcolo» (11 punti) e `METODO_PROVE.md`.

## Implementazione
* Programma: `research/programma7/trecentocinquantesima.py`. La sessione principale lo ha salvato al commit 4391f5c6; dopo ho cambiato una riga (l'ultimo lunedì del 2018-2020), da salvare. Il 2021-2024 non ne è toccato.
* Dati: `lettori.giornaliere`, `coinmetrics`, `ore`, `funding`; per il 2018-2020 `pronti_2018_2020`.
* Controlli del programma: segnali identici con i dati tagliati alla domenica (26 lunedì, uno ogni otto, 0 differenze); somma delle operazioni uguale alla variazione del conto nelle tre versioni; senza spese, funding, minimi e passi le settimane differiscono dal calcolo semplice (peso per rendimento da apertura ad apertura) al massimo dello 0,11% (il salto fra chiusura della domenica e apertura del lunedì). `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 passati.
* Conteggi uguali alle regole: 55 serie, mediane 31,5 / 32 / 29 / 19, minimo 15, posti 996 / 1.110 / 944 / 646, 208 settimane.

## Versioni provate
Tre (A, B, C), una riga ciascuna in `research/trials/350.csv`, seme 350. Il 2018-2020 e i controlli non sono versioni.

## Risultati per versione e per anno

### Versione A

Netto composto -42.5% (somma delle settimane -45.4%), lordo -38.9%, spese 7.0%, funding +0.9% (segno: positivo = incassato). Sharpe -0.51 su 52 settimane, -0.49 su 365 giorni. Discesa 53.0% (57.1% ai prezzi peggiori). Lordo, spese e funding sono somme dei valori giornalieri.

| Anno | netto composto | netto somma | lordo | spese | funding incassato | entrate | durata giorni | vinte | vincita media USDT | perdita media USDT | costo medio USDT |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -4.8% | +1.0% | +2.4% | 2.0% | +0.6% | 200 | 27 | 50% | 15.0 | -16.5 | 0.089 |
| 2022 | -19.7% | -20.8% | -19.1% | 1.5% | -0.3% | 203 | 31 | 48% | 6.8 | -8.0 | 0.063 |
| 2023 | -3.1% | -1.7% | -0.4% | 1.5% | +0.2% | 173 | 45 | 53% | 6.5 | -6.0 | 0.070 |
| 2024 | -22.3% | -23.5% | -21.8% | 2.1% | +0.4% | 175 | 31 | 47% | 10.8 | -12.2 | 0.092 |

Operazioni 751 (contate sull'anno d'uscita); uscite: uscita settimanale 714, cambio di lato 23, fine periodo 13, moneta sparita 1.
Perdite peggiori: XRPUSDT venduta 2021-01-25 / 2021-04-12 -137.84 USDT; DASHUSDT venduta 2021-01-04 / 2021-02-22 -126.66 USDT; CRVUSDT venduta 2024-11-18 / 2024-12-16 -97.62 USDT; DOGEUSDT venduta 2021-02-01 / 2021-02-08 -94.6 USDT; 1000SHIBUSDT venduta 2023-09-18 / 2024-03-04 -84.16 USDT.
Monete per lato da 5 a 12; peso massimo di una moneta 12.6%; sbilancio massimo 12.7%. Ordini 2479, saltati per i minimi 1711 (pesi saltati, sommati: 16.2 volte il conto), saltati per moneta ferma 16, funding mancante 0.
Fuori dall'esame: 2024-12-30 -0.1%.

### Versione B

Netto composto -63.9% (somma delle settimane -82.1%), lordo -79.7%, spese 5.0%, funding +3.7% (segno: positivo = incassato). Sharpe -0.66 su 52 settimane, -0.63 su 365 giorni. Discesa 73.7% (75.3% ai prezzi peggiori). Lordo, spese e funding sono somme dei valori giornalieri.

| Anno | netto composto | netto somma | lordo | spese | funding incassato | entrate | durata giorni | vinte | vincita media USDT | perdita media USDT | costo medio USDT |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -18.7% | -5.9% | -5.6% | 1.6% | +1.3% | 137 | 36 | 35% | 28.0 | -20.7 | 0.100 |
| 2022 | -28.9% | -32.7% | -31.5% | 1.1% | -0.2% | 134 | 47 | 49% | 8.8 | -8.7 | 0.059 |
| 2023 | -15.8% | -15.5% | -16.1% | 0.9% | +1.4% | 96 | 69 | 43% | 8.2 | -4.6 | 0.054 |
| 2024 | -25.9% | -26.9% | -26.6% | 1.4% | +1.1% | 116 | 59 | 47% | 7.5 | -9.9 | 0.062 |

Operazioni 483 (contate sull'anno d'uscita); uscite: uscita settimanale 457, fine periodo 13, cambio di lato 10, moneta sparita 3.
Perdite peggiori: DASHUSDT venduta 2021-01-04 / 2021-02-22 -160.71 USDT; XRPUSDT venduta 2021-01-04 / 2021-04-12 -155.17 USDT; OMGUSDT venduta 2021-01-04 / 2021-05-10 -120.12 USDT; MANAUSDT venduta 2021-10-25 / 2021-11-01 -107.95 USDT; ETCUSDT venduta 2021-01-18 / 2021-02-15 -102.18 USDT.
Monete per lato da 5 a 12; peso massimo di una moneta 12.7%; sbilancio massimo 13.8%. Ordini 1890, saltati per i minimi 2015 (pesi saltati, sommati: 22.0 volte il conto), saltati per moneta ferma 16, funding mancante 0.
Fuori dall'esame: 2024-12-30 -0.1%.

### Versione C

Netto composto -9.2% (somma delle settimane +5.2%), lordo +9.3%, spese 3.4%, funding -2.7% (segno: positivo = incassato). Sharpe 0.05 su 52 settimane, 0.03 su 365 giorni. Discesa 57.6% (59.1% ai prezzi peggiori). Lordo, spese e funding sono somme dei valori giornalieri.

| Anno | netto composto | netto somma | lordo | spese | funding incassato | entrate | durata giorni | vinte | vincita media USDT | perdita media USDT | costo medio USDT |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +74.0% | +63.0% | +68.8% | 1.0% | -4.8% | 91 | 24 | 48% | 27.5 | -11.2 | 0.147 |
| 2022 | -19.3% | -19.3% | -21.0% | 0.7% | +2.4% | 95 | 35 | 35% | 10.6 | -8.8 | 0.123 |
| 2023 | -16.3% | -16.5% | -16.1% | 0.7% | +0.3% | 77 | 57 | 38% | 6.9 | -10.9 | 0.127 |
| 2024 | -22.7% | -23.9% | -22.4% | 0.9% | -0.6% | 73 | 41 | 32% | 12.3 | -10.8 | 0.138 |

Operazioni 336 (contate sull'anno d'uscita); uscite: uscita settimanale 330, fine periodo 6.
Perdite peggiori: XLMUSDT comprata 2021-02-08 / 2023-05-15 -75.75 USDT; LINKUSDT comprata 2024-03-04 / 2024-09-23 -57.9 USDT; MATICUSDT comprata 2023-01-30 / 2023-12-11 -49.53 USDT; SRMUSDT comprata 2022-06-20 / 2022-11-14 -44.67 USDT; LDOUSDT comprata 2023-06-12 / 2024-03-18 -43.05 USDT.
Monete per lato da 5 a 12; peso massimo di una moneta 12.0%; sbilancio massimo 9.7%. Ordini 1270, saltati per i minimi 720 (pesi saltati, sommati: 2.7 volte il conto), saltati per moneta ferma 0, funding mancante 0.
Fuori dall'esame: 2024-12-30 -0.1%.

## Controlli scritti prima (informano)

| Controllo | A | B | C |
|---|---|---|---|
| solo lato comprato (netto composto) | +31.5%, Sharpe 0.37 | +67.0%, Sharpe 0.51 | non previsto |
| solo lato venduto | -79.1%, Sharpe -0.68 | -85.5%, Sharpe -0.84 | non previsto |
| senza i 5 giorni migliori | -61.3% | -80.2% | -42.7% |
| entrata un'ora più tardi | -43.3%, Sharpe -0.52 | -62.4%, Sharpe -0.61 | -10.5%, Sharpe 0.03 |
| dato un giorno più tardi | -29.3%, Sharpe -0.30 | -67.8%, Sharpe -0.84 | -0.9%, Sharpe 0.12 |
| senza Bitcoin ed Ether | -52.7%, Sharpe -0.67 | -68.0%, Sharpe -0.71 | -5.6%, Sharpe 0.07 |
| senza la settimana migliore | -52.6% | -70.9% | -26.8% |
| 200 classifiche a caso: quota con netto almeno uguale | 66% | 91% | 78% |
| idem, Sharpe almeno uguale | 68% | 76% | 78% |
| netto mediano a caso | -27.5% | -27.5% | +10.0% |

Per anno (netto composto) i controlli sono in `risultati_trecentocinquantesima/risultati.json`.

## 2018-2020 (a pronti, informa)

Dal 2018-07-02, 130 settimane, minimo 22 monete ammesse, 0,15% per lato, senza funding. Il lato venduto a pronti non si poteva fare.

| Versione | netto composto | 2018 | 2019 | 2020 | Sharpe | discesa | operazioni |
|---|---|---|---|---|---|---|---|
| A | +13.9% | -9.4% | +22.4% | +2.7% | 0.34 | 18.0% | 485 |
| B | +37.8% | +0.6% | +28.0% | +7.0% | 0.64 | 21.5% | 266 |
| C | -33.1% | -19.1% | -17.1% | -0.2% | -0.50 | 41.7% | 234 |

## Sensibilità alle versioni vicine
Togliendo il rendimento passato dal guadagno (A contro B) il risultato migliora ma resta negativo. Coprendo con Bitcoin invece di vendere il terzo basso (C) il 2021 è molto positivo e i tre anni dopo no. Nel conto di A e B il lato comprato da solo guadagna e quello venduto da solo perde; sono conti separati, e il lato comprato non ha copertura dal mercato. Le 200 classifiche a caso fanno almeno bene quanto la strategia nel 66% (A), 91% (B) e 78% (C) dei casi sul netto.

## Anomalie e possibili errori
* Nessun errore trovato nei motori o nei dati.
* Molti ordini saltati per i minimi (la tabella sopra dice quanti): il conto è da 1.000 USDT, le posizioni sono piccole e i ritocchi settimanali spesso stanno sotto 5 USDT; il minimo di Bitcoin è 50 USDT.
* Le monete ammesse calano a una mediana di 19 nel 2024 (circa 6 per lato).
* La liquidazione non è simulata; il conto non va mai a zero.
* Durante la verifica ho eseguito per sbaglio un `c.py` di altri nella cartella temporanea condivisa. La sessione principale lo ha controllato: stampa solo conteggi e non scrive. Da allora uso una cartella mia.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna sul calcolo.

## Non verificato
* Che ogni sigla di Coin Metrics sia lo stesso gettone del contratto.
* Riserva delle regole: Coin Metrics può ricalcolare la storia; le monete coperte sono scelte oggi.
* Nessun revisore separato ha letto il programma.

## Letture che ho dovuto scegliere
1. Una moneta ferma il lunedì entra in classifica ma non si opera; le uscite restano in attesa, le entrate si saltano.
2. In C la parte comprata di Bitcoin non è un ordine a sé: minimo, passo e spese valgono sull'ordine netto. Prezzo, funding e spese della copertura si dividono fra le comprate in proporzione al valore, per contare le operazioni.
3. Prezzi peggiori: posizione netta per moneta, al minimo o al massimo del giorno.
4. Funding: ogni regolamento al prezzo di apertura dell'ora; quello delle 00:00 è della posizione vecchia.
5. Classifiche a caso: A e B hanno stesse ammesse e stessi posti, quindi le 200 estrazioni sono le stesse.
6. «Entrata un'ora più tardi»: anche l'uscita finale parte all'01:00.
7. «Senza i cinque giorni migliori»: quei giorni valgono zero.
8. Funding incassato e scarto: come da metodo (0,01% su Bitcoin, Ether e SOL, 0,02% sulle altre).
9. 2018-2020: ultima decisione il 21 dicembre 2020, tutto chiuso alla chiusura del 27 dicembre. Una prima esecuzione si fermava una settimana prima (129 settimane invece di 130): corretta.

## Fatti per la scheda
* Fra le 100 monete più scambiate, quelle con la serie del valore al costo e 183 chiusure sono in mediana circa 32 nel 2021-2022, 29 nel 2023 e 19 nel 2024.
* Il passo di 0,001 Bitcoin lascia scoperta una copertura piccola fino a circa 100 USDT quando Bitcoin vale 100.000.
