# Prova 348: risultati (ordine d'acquisto lontano agganciato al Bitcoin)

Periodo: solo 2021-2024. Regole: `TRECENTOQUARANTOTTESIMA.md` (compreso «Chiuso prima del calcolo»). Calcolo del 1° gennaio 2027, una volta sola. Seme 348 (il conto non usa numeri a caso).

## Riepilogo
| versione | X | entrate | netto l'anno (media settimane x 52) | netto composto 4 anni | discesa peggiore | t robusto | probabilità | primi 10 giorni | esito |
|---|---|---|---|---|---|---|---|---|---|
| A | +8% | 1368 | +65,7% | +1059% | -23,0% | 3,72 | 0,9998 | +25,1% | PROMETTENTE |
| B | +5% | 4307 | +88,5% | +2449% | -26,2% | 4,24 | 0,9999 | +18,1% | PROMETTENTE |
| C | +12% | 581 | +71,4% | +1418% | -9,9% | 4,31 | 1,0000 | +35,0% | PROMETTENTE |

**Discesa minuto per minuto** (revisore, 1° gennaio 2027): il 19 maggio 2021 la C arriva a −35,1%, la A a −37,1%, la B a −35,6%; la tabella sopra guarda solo le mezzanotti.

Versione che si aprirebbe per le regole (t più alto fra quelle che passano): **C**. Non è un giudizio di validità: lo dà il revisore.

## La prova come è scritta
Vedi il file di regole. Esame: netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80 sulla sola serie.

## Implementazione
`research/programma7/trecentoquarantottesima.py` (comandi `conta`, `scarico`, `cancello`, `sintetico`, `esegui`). Il programma ha modifiche non ancora committate rispetto al commit 4a1acc6c (misure in più e salvataggio dei file).
Risultati in `risultati_trecentoquarantottesima/`: `settimane_X.csv.gz`, `giorni_X.csv.gz`, `operazioni_X.csv.gz`, `misure.json`, `conteggi.json`, `cancello_5m.json`, `scarico.jsonl` (impronte).
Scarico: 2.478 file a 5 minuti, nessuno assente, 0,87 GB; 0 candele di Bitcoin e 21 di moneta mancanti su 20,2 milioni.

## Versioni provate
Tre (A, B, C), registrate in `research/trials/trecentoquarantottesima.csv`. La colonna severa è un controllo, non una versione.

## Per versione e per anno
Netto: somma delle settimane (quella dell'esame) e conto composto. Lordo (senza spese né scarto), spese (commissioni e scarto) e funding: somma delle operazioni divise per il conto alla loro entrata, attribuite all'anno d'entrata (per questo non tornano al decimale con il netto delle settimane).

| ver. | anno | netto settimane | netto composto | lordo | spese | funding | discesa |
|---|---|---|---|---|---|---|---|
| A | 2021 | +163,6% | +370,2% | +170,3% | -8,9% | +0,8% | -18,3% |
| A | 2022 | +41,2% | +48,5% | +44,3% | -4,1% | +1,6% | -13,5% |
| A | 2023 | +36,8% | +42,0% | +38,9% | -5,6% | +3,4% | -13,4% |
| A | 2024 | +21,1% | +16,9% | +25,5% | -5,7% | +0,1% | -23,0% |
| B | 2021 | +232,3% | +763,5% | +250,1% | -27,6% | -0,8% | -25,1% |
| B | 2022 | +37,5% | +41,1% | +50,4% | -14,6% | +3,2% | -18,3% |
| B | 2023 | +52,0% | +63,1% | +63,6% | -15,9% | +5,2% | -16,6% |
| B | 2024 | +32,2% | +28,3% | +47,8% | -16,9% | -0,0% | -26,2% |
| C | 2021 | +149,5% | +315,4% | +151,4% | -3,9% | +0,9% | -9,9% |
| C | 2022 | +36,0% | +41,8% | +36,3% | -1,5% | +0,7% | -6,7% |
| C | 2023 | +43,0% | +51,9% | +42,6% | -2,2% | +2,7% | -8,1% |
| C | 2024 | +57,2% | +69,7% | +58,7% | -2,8% | +0,2% | -9,2% |

| ver. | anno | entrate | durata media (ore) | vinte | vincita media (sul conto) | perdita media (sul conto) | con altre 5 o più nella stessa ora | parte scoperta |
|---|---|---|---|---|---|---|---|---|
| A | 2021 | 539 | 13,0 | +75,9% | +0,64% | -0,78% | 227 | +10,6% |
| A | 2022 | 228 | 15,9 | +69,7% | +0,58% | -0,74% | 103 | +2,0% |
| A | 2023 | 293 | 18,7 | +62,5% | +0,53% | -0,55% | 152 | +1,8% |
| A | 2024 | 308 | 16,2 | +60,4% | +0,62% | -0,79% | 150 | +2,5% |
| B | 2021 | 1687 | 11,2 | +73,1% | +0,41% | -0,63% | 509 | +9,2% |
| B | 2022 | 813 | 14,1 | +68,0% | +0,34% | -0,58% | 279 | +1,4% |
| B | 2023 | 864 | 15,5 | +62,7% | +0,38% | -0,47% | 403 | +1,0% |
| B | 2024 | 943 | 13,8 | +63,5% | +0,42% | -0,65% | 322 | +1,2% |
| C | 2021 | 239 | 12,8 | +79,5% | +0,98% | -0,76% | 132 | +12,2% |
| C | 2022 | 79 | 17,0 | +77,2% | +0,91% | -1,11% | 31 | +2,1% |
| C | 2023 | 114 | 20,4 | +74,6% | +0,74% | -0,69% | 69 | +2,1% |
| C | 2024 | 149 | 18,3 | +74,5% | +0,85% | -1,02% | 107 | +2,1% |

Uscite per tipo:

| ver. | anno | limite | apertura | tempo (24 ore) | fine dati | fine periodo |
|---|---|---|---|---|---|---|
| A | 2021 | 327 | 5 | 207 | 0 | 0 |
| A | 2022 | 109 | 2 | 117 | 0 | 0 |
| A | 2023 | 97 | 1 | 195 | 0 | 0 |
| A | 2024 | 137 | 2 | 169 | 0 | 0 |
| B | 2021 | 1137 | 16 | 534 | 0 | 0 |
| B | 2022 | 436 | 21 | 355 | 1 | 0 |
| B | 2023 | 420 | 3 | 441 | 0 | 0 |
| B | 2024 | 535 | 13 | 395 | 0 | 0 |
| C | 2021 | 143 | 1 | 95 | 0 | 0 |
| C | 2022 | 33 | 0 | 46 | 0 | 0 |
| C | 2023 | 29 | 1 | 84 | 0 | 0 |
| C | 2024 | 55 | 0 | 94 | 0 | 0 |

| versione | saltate per posti pieni | saltate per riposo | saltate per minimi | copertura media (1 = tutta) |
|---|---|---|---|---|
| A | 2648 | 2435 | 0 | 0,945 |
| B | 7166 | 12073 | 0 | 0,957 |
| C | 1111 | 662 | 0 | 0,937 |

«Primi 10 giorni»: somma dei 10 rendimenti giornalieri migliori divisa per la somma di tutti i rendimenti giornalieri.

## Colonna severa (informa, non blocca)
Riempimento solo se il minimo passa sotto L x 0,995; scarto 0,10% sulla gamba di Bitcoin.

| ver. | 2021 | 2022 | 2023 | 2024 | composto | discesa | entrate |
|---|---|---|---|---|---|---|---|
| A | +116,3% | +29,1% | +22,5% | -1,2% | +358% | -27,9% | 1180 |
| B | +126,5% | -3,8% | +1,7% | -15,8% | +129% | -45,7% | 3413 |
| C | +132,4% | +29,3% | +33,1% | +46,8% | +891% | -9,5% | 540 |

## I 10 casi peggiori
**Versione A**

| moneta | data d'entrata | sulla posizione | sul conto | uscita |
|---|---|---|---|---|
| REEFUSDT | 2024-10-15 | -62,8% | -6,28% | tempo |
| DOGEUSDT | 2021-01-29 | -49,0% | -4,90% | tempo |
| BNTUSDT | 2023-11-13 | -46,8% | -4,67% | tempo |
| XRPUSDT | 2021-02-01 | -43,0% | -4,30% | tempo |
| FTMUSDT | 2021-05-19 | -32,6% | -3,26% | tempo |
| TRBUSDT | 2023-09-17 | -26,8% | -2,67% | tempo |
| TRBUSDT | 2023-11-09 | -26,1% | -2,61% | tempo |
| CELRUSDT | 2022-05-11 | -26,1% | -2,61% | tempo |
| AGLDUSDT | 2023-10-25 | -26,1% | -2,60% | tempo |
| DOTUSDT | 2021-05-19 | -25,3% | -2,52% | tempo |

**Versione B**

| moneta | data d'entrata | sulla posizione | sul conto | uscita |
|---|---|---|---|---|
| DOGEUSDT | 2021-01-29 | -50,8% | -5,07% | tempo |
| TLMUSDT_prima_del_2023-03-29 | 2022-05-11 | -35,3% | -3,53% | tempo |
| SRMUSDT | 2021-05-19 | -33,7% | -3,37% | tempo |
| MTLUSDT | 2023-06-07 | -31,5% | -3,15% | tempo |
| LEVERUSDT | 2023-10-04 | -29,8% | -2,98% | tempo |
| TRBUSDT | 2022-08-30 | -29,8% | -2,97% | tempo |
| TRBUSDT | 2023-09-17 | -29,7% | -2,96% | tempo |
| ZECUSDT | 2021-05-19 | -29,2% | -2,92% | tempo |
| CELRUSDT | 2022-05-11 | -29,1% | -2,91% | tempo |
| TOMOUSDT | 2023-06-29 | -28,7% | -2,87% | tempo |

**Versione C**

| moneta | data d'entrata | sulla posizione | sul conto | uscita |
|---|---|---|---|---|
| REEFUSDT | 2024-10-15 | -66,6% | -6,66% | tempo |
| BNTUSDT | 2023-11-13 | -45,2% | -4,52% | tempo |
| XRPUSDT | 2021-02-01 | -40,5% | -4,05% | tempo |
| TLMUSDT_prima_del_2023-03-29 | 2022-05-11 | -25,5% | -2,55% | tempo |
| CELRUSDT | 2022-05-11 | -23,6% | -2,36% | tempo |
| DOTUSDT | 2021-05-19 | -22,7% | -2,24% | tempo |
| AGLDUSDT | 2023-10-25 | -22,3% | -2,23% | tempo |
| NEIROETHUSDT | 2024-12-09 | -20,8% | -2,08% | tempo |
| TRBUSDT | 2023-11-09 | -20,1% | -1,99% | tempo |
| SXPUSDT | 2021-05-19 | -19,6% | -1,96% | tempo |

## Controllo fatto dopo il calcolo (versione A)
* Le ore in casa coincidono con le candele a 5 minuti scaricate (1.808.570 ore, nessuna diversa oltre 0,2%).
* Le 1.368 operazioni rifatte con un giro semplice separato, prendendo il rapporto dalle candele a 5 minuti: entrate e uscite tutte uguali.
* Nel 5,4% delle entrate il minimo passa sotto il livello per meno dello 0,1%, nel 24,7% per meno dello 0,5%.

## Anomalie e possibili errori
* Nessun errore trovato nei motori o nei dati. Il risultato è molto forte: va guardato dal revisore con sospetto.
* La colonna severa toglie molto: in A il 2024 diventa negativo (si veda la tabella).
* Con il conto composto gli ordini crescono (posizione più grande: circa 1.500 USDT in A, 3.100 in B, 1.600 in C): che il libro delle monete li assorba non è verificato.
* La copertura in Bitcoin è scoperta in parte all'inizio (passo 0,001).

## Test
`tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 78 passati, 1 fallito. Il fallimento viene solo dai file delle operazioni della prova 347 (data nella prima colonna); i file di questa prova passano.

## Non verificato
Coda degli ordini e riempimento parziale (le candele a 5 minuti non dicono quanto volume è passato sotto il livello); tempo vero fra riempimento e copertura (si usa la chiusura della candela); spostare l'ordine ogni 5 minuti su fino a 50 monete; margine e liquidazione con esposizione fino al 200%; 18 mesi-moneta su 2.400 senza funding (contati zero); il 2018-2020 a pronti è nella sezione in fondo; periodo 2025-2026 (chiuso).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Letture delle regole scelte
I punti 1-11 di «Chiuso prima del calcolo»; in più: per i primi 10 giorni la definizione qui sopra; il conto giornaliero salvato porta il giorno che finisce alla mezzanotte segnata.

## Controllo 2018-2020 a pronti (punto 10; informa e non decide)
Coppie in Bitcoin, ordine sotto la chiusura dell'ora prima, senza copertura né funding, conto in Bitcoin composto, senza minimi di Binance.
Programma `trecentoquarantottesima_2018.py`; file `controllo_2018_*`. Scarico 2.638 file (9 assenti), 0,73 GB; candele mancanti 101919 su 15782400.

| ver. | colonna | 2018 | 2019 | 2020 | discesa 2018 / 2019 / 2020 | discesa peggiore | entrate 2018 / 2019 / 2020 |
|---|---|---|---|---|---|---|---|
| A | spese della prova | +1372% | +2269% | +339% | -7,7% / -10,3% / -6,2% | -10,3% | 690 / 722 / 485 |
| A | spese del pronti (0,10%) | +1232% | +2048% | +310% | -7,9% / -10,3% / -6,3% | -10,3% | 690 / 722 / 485 |
| A | severa (spese della prova) | +940% | +1175% | +209% | -5,2% / -10,3% / -8,5% | -10,3% | 607 / 602 / 421 |
| B | spese della prova | +4850% | +7251% | +751% | -12,8% / -10,8% / -15,1% | -15,1% | 2074 / 1921 / 1573 |
| B | spese del pronti (0,10%) | +3567% | +5546% | +579% | -13,1% / -10,9% / -15,2% | -15,2% | 2074 / 1921 / 1573 |
| B | severa (spese della prova) | +3035% | +2980% | +378% | -11,9% / -12,2% / -13,5% | -13,5% | 1695 / 1627 / 1255 |
| C | spese della prova | +726% | +729% | +140% | -2,4% / -7,0% / -2,7% | -7,0% | 257 / 255 / 140 |
| C | spese del pronti (0,10%) | +695% | +700% | +135% | -2,5% / -7,1% / -2,8% | -7,1% | 257 / 255 / 140 |
| C | severa (spese della prova) | +526% | +690% | +122% | -2,6% / -7,0% / -2,7% | -7,0% | 227 / 247 / 124 |

Ogni anno è in guadagno in tutte le versioni e colonne. **Le cifre non sono raggiungibili nella realtà** e non vanno lette come rendimento atteso:
il conto composto moltiplica il capitale migliaia di volte, ma gli scatti all'ingiù di coppie piccole assorbono solo ordini minuscoli; il passo di prezzo (un satoshi) non è applicato; coda e riempimenti parziali non si vedono.

* A: media per operazione sulla posizione +3,9%, vinte +74,6%; coppie sotto 100 satoshi: +29,6% delle operazioni, media +6,3%; le altre +2,9%; uscite {'tempo': 738, 'limite': 682, 'apertura': 476, 'fine dati': 1}.
* B: media per operazione sulla posizione +1,9%, vinte +72,7%; coppie sotto 100 satoshi: +24,0% delle operazioni, media +3,8%; le altre +1,3%; uscite {'limite': 2341, 'tempo': 1947, 'apertura': 1279, 'fine dati': 1}.
* C: media per operazione sulla posizione +8,0%, vinte +81,0%; coppie sotto 100 satoshi: +29,9% delle operazioni, media +10,6%; le altre +7,0%; uscite {'limite': 254, 'tempo': 237, 'apertura': 161}.

Letture scelte qui: volume in Bitcoin con tutti i 30 giorni; «spese del pronti» = 0,10% per lato più lo stesso scarto sugli ordini a mercato; scaricati il mese dell'universo, quello prima e quello dopo.
