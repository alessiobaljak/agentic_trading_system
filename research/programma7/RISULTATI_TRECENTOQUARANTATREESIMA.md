# Prova 343 — risultati (solo 2021-2024)

## Riepilogo

Nessuna variante passa l'esame. Il periodo 2025-2026 non è stato letto.

| variante | esito | 4 anni composto | l'anno | discesa (chiusure giornaliere) | discesa (ore) | t robusto | probabilità | Sharpe 365 | primi 10 giorni sul netto | severa, 4 anni |
|---|---|---|---|---|---|---|---|---|---|---|
| A | NON PROMETTENTE: anni non positivi 2022; t robusto 1.39 sotto 3 | +70.3% | +14.2% | -31.3% | -33.2% | 1.39 | 0.922 | 0.66 | 139% | +51.4% |
| B | NON PROMETTENTE: netto non positivo; anni non positivi 2022,2023,2024; t robusto -1.44 sotto 3; probabilita' che non sia fortuna 0.03 sotto 0,80 | -17.9% | -4.8% | -21.4% | -25.4% | -1.44 | 0.031 | -0.60 | non definita (netto non positivo) | -25.0% |
| C | NON PROMETTENTE: netto non positivo; anni non positivi 2022,2023,2024; t robusto -0.70 sotto 3; probabilita' che non sia fortuna 0.23 sotto 0,80 | -43.8% | -13.4% | -44.3% | -47.5% | -0.70 | 0.233 | -0.34 | non definita (netto non positivo) | -54.6% |

Condizioni dell'esame (netto positivo; ogni anno positivo; t robusto da 3; probabilità da 0,80):

| variante | netto positivo | ogni anno positivo | t da 3 | probabilità da 0,80 |
|---|---|---|---|---|
| A | sì | no | no (1.39) | sì (0.922) |
| B | no | no | no (-1.44) | no (0.031) |
| C | no | no | no (-0.70) | no (0.233) |

## La prova come è scritta

`TRECENTOQUARANTATREESIMA.md` con la sezione «Chiuso prima del calcolo» (commit 907ca24a). Ordine d'acquisto limite all'1% sotto il minimo di 20 giorni vecchio di almeno 4, sulle 40 monete più scambiate, uscita dopo 24 ore (A); in B anche vendita al livello; in C anche lo specchio in vendita. 20 posti da 1/20, conto da 1.000 USDT.

## Implementazione

`trecentoquarantatreesima.py` (modi `prove`, `cancello`, `calcolo`, `completa`), non ancora in git al momento del calcolo; il registro porta il commit di partenza. Serie in `risultati_trecentoquarantatreesima/`: `giorni_*`, `operazioni_*`, `settimane_*` (colonna `netto`), `cancello.json`, `risultati.json`. Niente estrazioni a caso nel conto (seme 343 solo nei dati inventati).

Cancello: acquisti riempiti 331 / 460 / 345 / 355 (identici alle regole), vendite 412 / 242 / 368 / 368 (2022: 243 nelle regole); entrate di A con i posti (solo orari) 299 / 444 / 333 / 348.

## Versioni provate

Tre (A, B, C), più la colonna severa di ognuna. Registro `research/trials/trecentoquarantatreesima.csv`: 4 righe, di cui una `interrotto` per C (il limite di tempo del comando ha fermato il primo giro durante l'esame di C; rifatta identica; A e B ricontrollate uguali al primo giro). Il numero di operazioni e le misure sono nelle righe.

## Risultati per variante e per anno

«Netto» è la somma dei rendimenti giornalieri sul capitale del giorno prima (netto = lordo - spese - funding); l'esame usa la somma settimanale, riportata accanto. Vincita, perdita, costo sono in percentuale del valore della posizione. Funding positivo = pagato.

### Variante A

| anno | netto | composto | somma esame | lordo | spese | funding | entrate | ore medie | vinte | vincita media | perdita media | costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +78.9% | +103.8% | +75.3% | +79.4% | +1.3% | -0.7% | 297 | 24.0 | 66% | +12.15% | -7.08% | 0.093% |
| 2022 | -20.1% | -20.5% | -20.4% | -19.9% | +1.9% | -1.7% | 443 | 24.0 | 50% | +4.32% | -6.29% | 0.089% |
| 2023 | +4.7% | +4.2% | +4.7% | +5.9% | +1.5% | -0.3% | 333 | 24.0 | 57% | +3.52% | -4.08% | 0.090% |
| 2024 | +2.3% | +0.9% | +2.4% | +4.0% | +1.6% | +0.1% | 352 | 23.9 | 51% | +6.55% | -6.32% | 0.090% |
| tutto | +65.7% | +70.3% | - | +69.4% | +6.3% | -2.6% | 1425 | 24.0 | 55% | +6.57% | -5.93% | 0.090% |

### Variante A — colonna severa (non ufficiale)

| anno | netto | composto | somma esame | lordo | spese | funding | entrate | ore medie | vinte | vincita media | perdita media | costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +76.2% | +98.5% | - | +78.0% | +1.3% | +0.5% | 290 | 24.0 | 66% | +12.24% | -7.25% | 0.093% |
| 2022 | -24.6% | -23.9% | - | -22.5% | +1.9% | +0.2% | 424 | 24.0 | 49% | +4.26% | -6.40% | 0.089% |
| 2023 | +1.4% | +0.8% | - | +3.1% | +1.4% | +0.2% | 321 | 24.0 | 56% | +3.46% | -4.23% | 0.090% |
| 2024 | +0.8% | -0.6% | - | +2.8% | +1.5% | +0.5% | 340 | 24.0 | 49% | +6.72% | -6.39% | 0.090% |
| tutto | +53.9% | +51.4% | - | +61.4% | +6.1% | +1.4% | 1375 | 24.0 | 54% | +6.66% | -6.05% | 0.090% |

Uscite: {'tempo': 1424, 'fine_periodo': 1}. Acquisti 1425, vendite 0. Peggiori: REEFUSDT 2024-10-15 -40%; PEOPLEUSDT 2024-07-04 -32%; TRBUSDT 2022-08-30 -32%; ALGOUSDT 2022-05-11 -29%; ZECUSDT 2021-05-19 -28%.

Conti: entrate con l'ora già oltre l'ordine: acquisti 0, vendite 0; saltate sotto il minimo 4; saltate per lordo oltre 1: 3; cancellate a 20 posti 57; ordini su moneta già in posizione 0; ordini senza candele orarie 38; due lati nella stessa ora 0; ore di posizione con funding stimato 336; uscite senza candela 0; entrate su Bitcoin 26; lordo massimo sul conto 1.02.

### Variante B

| anno | netto | composto | somma esame | lordo | spese | funding | entrate | ore medie | vinte | vincita media | perdita media | costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +2.0% | +1.6% | +1.6% | +2.4% | +0.6% | -0.3% | 302 | 3.5 | 93% | +0.97% | -10.18% | 0.043% |
| 2022 | -9.1% | -9.0% | -9.2% | -8.9% | +1.1% | -0.8% | 443 | 7.0 | 81% | +0.99% | -6.64% | 0.049% |
| 2023 | -0.9% | -1.1% | -0.9% | -0.3% | +0.8% | -0.2% | 337 | 6.9 | 82% | +0.97% | -4.82% | 0.049% |
| 2024 | -10.6% | -10.2% | -10.5% | -9.7% | +0.8% | +0.0% | 349 | 6.4 | 82% | +0.96% | -7.85% | 0.048% |
| tutto | -18.5% | -17.9% | - | -16.5% | +3.3% | -1.2% | 1431 | 6.1 | 84% | +0.98% | -6.84% | 0.048% |

### Variante B — colonna severa (non ufficiale)

| anno | netto | composto | somma esame | lordo | spese | funding | entrate | ore medie | vinte | vincita media | perdita media | costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +0.7% | +0.2% | - | +1.4% | +0.6% | +0.1% | 296 | 3.8 | 92% | +0.96% | -10.06% | 0.044% |
| 2022 | -13.0% | -12.5% | - | -11.9% | +1.0% | +0.0% | 422 | 7.6 | 79% | +0.97% | -6.83% | 0.049% |
| 2023 | -2.5% | -2.6% | - | -1.6% | +0.8% | +0.1% | 325 | 7.4 | 81% | +0.96% | -4.82% | 0.050% |
| 2024 | -12.7% | -12.2% | - | -11.8% | +0.8% | +0.1% | 335 | 7.0 | 81% | +0.96% | -7.85% | 0.049% |
| tutto | -27.4% | -25.0% | - | -23.9% | +3.3% | +0.3% | 1378 | 6.6 | 83% | +0.96% | -6.90% | 0.048% |

Uscite: {'livello': 1196, 'tempo': 235}. Acquisti 1431, vendite 0. Peggiori: TRBUSDT 2022-08-30 -32%; ZECUSDT 2021-05-19 -28%; DENTUSDT 2021-05-19 -27%; PNUTUSDT 2024-12-18 -26%; TRXUSDT 2021-05-19 -23%.

Conti: entrate con l'ora già oltre l'ordine: acquisti 0, vendite 0; saltate sotto il minimo 45; saltate per lordo oltre 1: 0; cancellate a 20 posti 13; ordini su moneta già in posizione 0; ordini senza candele orarie 38; due lati nella stessa ora 0; ore di posizione con funding stimato 21; uscite senza candela 0; entrate su Bitcoin 0; lordo massimo sul conto 1.00.

### Variante C

| anno | netto | composto | somma esame | lordo | spese | funding | entrate | ore medie | vinte | vincita media | perdita media | costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +1.8% | -9.4% | +3.7% | -0.2% | +3.0% | -5.0% | 662 | 24.0 | 55% | +9.28% | -11.07% | 0.093% |
| 2022 | -27.8% | -26.5% | -27.8% | -26.6% | +2.9% | -1.7% | 659 | 24.0 | 52% | +4.35% | -6.45% | 0.089% |
| 2023 | -6.0% | -6.9% | -5.9% | -2.3% | +3.0% | +0.6% | 682 | 24.0 | 57% | +4.11% | -5.95% | 0.090% |
| 2024 | -8.1% | -9.3% | -8.0% | -5.9% | +3.0% | -0.9% | 688 | 24.0 | 50% | +5.92% | -6.37% | 0.090% |
| tutto | -40.1% | -43.8% | - | -35.1% | +11.9% | -6.9% | 2691 | 24.0 | 54% | +5.91% | -7.41% | 0.090% |

### Variante C — colonna severa (non ufficiale)

| anno | netto | composto | somma esame | lordo | spese | funding | entrate | ore medie | vinte | vincita media | perdita media | costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -4.3% | -14.8% | - | -0.7% | +2.9% | +0.7% | 647 | 24.0 | 54% | +9.36% | -11.07% | 0.093% |
| 2022 | -31.1% | -28.9% | - | -28.0% | +2.7% | +0.4% | 629 | 24.0 | 50% | +4.37% | -6.50% | 0.089% |
| 2023 | -13.2% | -13.3% | - | -8.4% | +2.9% | +1.9% | 651 | 24.0 | 55% | +4.08% | -6.02% | 0.090% |
| 2024 | -12.8% | -13.5% | - | -9.2% | +2.9% | +0.8% | 662 | 24.0 | 50% | +5.91% | -6.50% | 0.090% |
| tutto | -61.4% | -54.6% | - | -46.2% | +11.4% | +3.8% | 2589 | 24.0 | 52% | +5.95% | -7.49% | 0.090% |

Uscite: {'tempo': 2690, 'fine_periodo': 1}. Acquisti 1380, vendite 1311. Peggiori: DOGEUSDT 2021-01-28 -640%; CHZUSDT 2021-03-08 -101%; 1000SHIBUSDT 2021-10-04 -62%; MASKUSDT 2022-11-02 -60%; XRPUSDT 2023-07-13 -54%.

Conti: entrate con l'ora già oltre l'ordine: acquisti 0, vendite 0; saltate sotto il minimo 126; saltate per lordo oltre 1: 2; cancellate a 20 posti 47; ordini su moneta già in posizione 2493; ordini senza candele orarie 84; due lati nella stessa ora 0; ore di posizione con funding stimato 336; uscite senza candela 0; entrate su Bitcoin 0; lordo massimo sul conto 1.00.

## Sensibilità alle versioni vicine

Non fatta: le regole ammettono solo le tre varianti. B (uscita al livello) e C (con la vendita) sono i soli confronti.

## Anomalie e possibili errori

* Senza candele orarie: COCOSUSDT (aprile-maggio 2023) e BSVUSDT (gennaio 2024); un ordine riempito sul giornaliero perso per ciascuno.
* Bitcoin: la quota (1/20 di 1.000 USDT) è al minimo di 50 USDT, quindi l'entrata passa solo quando capitale e passo della quantità lo consentono.
* Il primo giro è stato fermato dal limite di tempo durante l'esame di C (vedi Versioni provate).
* In C la vendita di DOGEUSDT del 28 gennaio 2021 perde il 640% del valore della posizione (un ventesimo del conto) in 24 ore: è il rialzo di quel giorno, senza chiusura automatica perché le regole non ne hanno.
* Il lordo sul conto arriva a 1,02 in A per il movimento dei prezzi dopo l'entrata (il tetto è controllato solo all'entrata).

## Versioni non previste che proporrei

Nessuna.

## Domande aperte

Nessuna per questa prova.

## Che cosa non è verificato

* Nessuna revisione separata del programma; le prove su dati inventati controllano sguardo in avanti su livello e universo, conto netto = lordo - spese - funding, posti, prezzo d'entrata.
* Riempimento dell'ordine e ordine degli eventi dentro l'ora: solo candele a 1 ora.
* Filtri di Binance del 6 novembre 2026 applicati agli anni 2021-2024.
* Le soglie del libro sono prese a memoria, come scritto nelle regole.

## Letture delle regole

Tutte chiuse per iscritto nella sezione «Chiuso prima del calcolo». In più: il lordo della posizione nuova è confrontato con il capitale delle 00:00 sui valori d'entrata; il funding si paga sul prezzo d'apertura dell'ora; «durata» conta le ore fra l'ora d'entrata e quella d'uscita.
