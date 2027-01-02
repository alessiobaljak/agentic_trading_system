# Prova 384 — giudizio della ricerca nei dati (tutti i dati del giorno insieme)

Calcolato il 2 gennaio 2027, a partire dalle 15:28 UTC, da un ricercatore diverso da quello che ha cercato, una volta sola. Programma congelato `trecentottantaquattresima.py` (salvato nel commit 2473d73e, non toccato). Controlli in più: `trecentottantaquattresima_giudizio.py` (nuovo, importa il congelato). Il 2025-2026 non è stato letto.

## Riepilogo
**Nessuna delle tre ricette passa.** Il motivo comune è il **2024 in perdita** (A -14%, B -25%, C -4% sul conto composto). La A supera la probabilità 0,95 sul 2023-2024 ma non ha i due anni in guadagno; B e C mancano tutti e due i criteri del 2023-2024.

| criterio | A | B | C |
|---|---|---|---|
| 2021-2024: netto positivo (media annua delle settimane) | +200% sì | +142% sì | +94% sì |
| 2021-2024: ogni anno in guadagno | 2024 -12,2% **no** | 2024 -24,5% **no** | 2024 -2,8% **no** |
| 2021-2024: t robusto (almeno 3) | 5,99 sì | 4,82 sì | 3,81 sì |
| 2021-2024: probabilità che non sia fortuna (almeno 0,80) | 1,0000 sì | 1,0000 sì | 1,0000 sì |
| 2023-2024: tutti e due gli anni in guadagno | +122% e -12% **no** | +74% e -25% **no** | +45% e -3% **no** |
| 2023-2024: probabilità (almeno 0,95) | 0,9959 sì | 0,9207 **no** | 0,8914 **no** |
| 2023-2024: t robusto (non richiesto) | 2,58 | 1,39 | 1,22 |
| **esito** | **non passa** | **non passa** | **non passa** |

Nell'esame i numeri per anno sono la media delle settimane per 52 (somma, non composto); gli anni composti hanno lo stesso segno. Con 10.000 USDT gli esiti sono uguali (t 5,95 / 4,78 / 3,80; probabilità 2023-2024 0,9959 / 0,9208 / 0,8920).

## La prova come è scritta
Sezione «Ricette congelate» del file delle regole: tre ricette, esame in vigore sul 2021-2024 e, sul 2023-2024 da solo (da lunedì 2 gennaio 2023), due anni in guadagno e probabilità almeno 0,95. Ogni ricetta fa l'esame da sola.

**Quota di monete operate su quelle dell'universo**: 2021 96,0%, 2022 98,1%, 2023 98,5%, 2024 93,2%. Mai sotto il 90%. Giorni senza decisione per il premio mancante: 2023 uno (9 aprile), 2024 nessuno. Nessuna moneta senza candele a 1 ora o senza funding.

## Passo 1: il programma guarda avanti?
Letto riga per riga (programma e lettori). **Nessun errore che cambi i risultati**: misure, classifica, sensibilità al mercato e modelli usano solo dati chiusi alla mezzanotte; i modelli imparano solo da rendimenti già chiusi; il conto entra all'apertura dopo la decisione; il regolamento delle 00:00 va alla posizione vecchia; la leva usa i 60 giorni passati; protezione e freno usano solo il prezzo del momento. Tre cose da sapere, non corrette:
1. Un contratto senza scambi nei 7 giorni dopo viene chiuso all'ultima chiusura: il programma sa che il contratto sta finendo. Dal vivo Binance annuncia la rimozione e chiude d'ufficio; quanto pesa non è stato misurato.
2. Il premio e il funding usati alle 00:00 si conoscono in quello stesso istante, e l'ordine parte all'apertura delle 00:00: lo misurano i controlli 2 minuti, 5 minuti e un'ora dopo.
3. Minimi e passi degli ordini sono quelli di oggi (scelta fissa del metodo).

## Implementazione
Comando scritto nell'incarico, con `--fonte sviluppo --al 2024-12-31 --controlli`, cartella degli alberi nuova e vuota. **Le settimane fino a dicembre 2022 sono uguali a quelle di ricerca**: 103 su 103 per A, B e C, differenza massima 4e-15 (controllato prima di guardare il resto). La variante del conto usata per i controlli, senza tetto e con le stesse spese, ridà il giro principale (differenza massima 1e-16).

## Versioni provate
Tre (A, B, C), nessuna aggiunta. Nel registro delle varianti della prova le righe `giudizio_ricetta_A`, `_B`, `_C`.

## Risultati per ricetta e per anno (conto da 1.000 USDT, dopo spese e funding)

### Ricetta A

| | 2021 | 2022 | 2023 | 2024 | 2023-2024 | 2021-2024 |
|---|---|---|---|---|---|---|
| conto composto | +7078% | +823% | +222% | -14% | +176% | +182793% |
| somma dei giorni | +441% | +229% | +122% | -13% | +109% | +778% |
| Sharpe (365 giorni) | 9,45 | 6,72 | 3,92 | -0,57 | 1,99 | 5,44 |
| discesa alle mezzanotti | -13% | -9% | -12% | -30% | -30% | -30% |
| mesi in guadagno | 12 su 12 | 12 su 12 | 11 su 12 | 6 su 12 | 17 su 24 | 41 su 48 |
| mese peggiore | +2,2% | +6,2% | -1,1% | -14,0% | -14,0% | -14,0% |
| giorno peggiore | -7,2% | -5,5% | -8,3% | -4,7% | -8,3% | -8,3% |
| spese | -42% | -55% | -53% | -37% | -90% | -187% |
| funding (incassato se positivo) | +36% | +23% | +27% | +8% | +34% | +93% |
| lato comprato, prima delle spese | +472% | -68% | +210% | +33% | +244% | +648% |
| lato venduto, prima delle spese | +12% | +351% | -35% | -9% | -44% | +319% |
| scambiato (volte il conto) | 599 | 785 | 761 | 538 | 1299 | 2684 |
| posizioni medie (volte il conto) | 2,34 | 2,89 | 2,96 | 1,62 | 2,29 | 2,45 |
| guadagno prima delle spese per dollaro di posizioni, l'anno (con funding) | +206% | +98% | +59% | +15% | +44% | +99% |
| di cui dal solo prezzo | +191% | +90% | +50% | +10% | +36% | +89% |
| spese per dollaro di posizioni, l'anno | +18% | +19% | +18% | +23% | +20% | +19% |
| operazioni (di cui comprate) | 3491 (1687) | 4287 (2119) | 4309 (2128) | 4937 (2432) | 9246 (4560) | 17024 (8366) |
| vinte | 54% | 54% | 51% | 51% | 51% | 53% |
| vinte: comprate / vendute | 56% / 53% | 48% / 60% | 51% / 51% | 48% / 54% | 50% / 52% | 51% / 54% |
| vincita / perdita media | +11,2% / -9,4% | +7,0% / -6,8% | +5,7% / -5,3% | +6,2% / -6,2% | +6,0% / -5,8% | +7,3% / -6,7% |
| durata media, giorni | 9,5 | 10,8 | 11,6 | 14,9 | 13,4 | 11,9 |
| correlazione giornaliera con Bitcoin | -0,05 | -0,04 | -0,04 | 0,04 | -0,00 | -0,04 |

Sul 2021-2024 intero: discesa 30% alle mezzanotti, 31% a ore, 39% con i prezzi peggiori di ogni ora; conto finale 1828929 USDT (cifra teorica: l'effetto dei nostri ordini sul prezzo non è simulato). Ordini fatti 178453, saltati per i minimi 83745 (con 10.000: 55023); protezioni scattate 317. Giorni con il freno acceso nel 2024: 310 su 366.

### Ricetta B

| | 2021 | 2022 | 2023 | 2024 | 2023-2024 | 2021-2024 |
|---|---|---|---|---|---|---|
| conto composto | +2349% | +441% | +102% | -25% | +52% | +20086% |
| somma dei giorni | +331% | +174% | +74% | -26% | +48% | +554% |
| Sharpe (365 giorni) | 7,35 | 5,38 | 2,71 | -1,23 | 0,98 | 4,14 |
| discesa alle mezzanotti | -17% | -9% | -13% | -33% | -33% | -33% |
| mesi in guadagno | 10 su 12 | 12 su 12 | 10 su 12 | 5 su 12 | 15 su 24 | 37 su 48 |
| mese peggiore | -7,8% | +2,3% | -5,3% | -14,3% | -14,3% | -14,3% |
| giorno peggiore | -6,3% | -7,2% | -7,2% | -3,6% | -7,2% | -7,2% |
| spese | -39% | -52% | -51% | -37% | -88% | -179% |
| funding (incassato se positivo) | +39% | +30% | +25% | +10% | +35% | +104% |
| lato comprato, prima delle spese | +437% | -88% | +188% | +17% | +205% | +554% |
| lato venduto, prima delle spese | -66% | +314% | -62% | -7% | -69% | +179% |
| scambiato (volte il conto) | 563 | 743 | 732 | 526 | 1258 | 2564 |
| posizioni medie (volte il conto) | 2,35 | 2,87 | 2,97 | 1,66 | 2,31 | 2,46 |
| guadagno prima delle spese per dollaro di posizioni, l'anno (con funding) | +158% | +79% | +42% | +6% | +29% | +74% |
| di cui dal solo prezzo | +141% | +69% | +34% | -0% | +22% | +64% |
| spese per dollaro di posizioni, l'anno | +17% | +18% | +17% | +22% | +19% | +18% |
| operazioni (di cui comprate) | 3397 (1631) | 4225 (2094) | 4373 (2159) | 4879 (2405) | 9252 (4564) | 16874 (8289) |
| vinte | 51% | 54% | 51% | 50% | 50% | 51% |
| vinte: comprate / vendute | 53% / 49% | 47% / 60% | 52% / 50% | 47% / 52% | 49% / 51% | 50% / 53% |
| vincita / perdita media | +11,3% / -9,4% | +6,9% / -6,9% | +5,6% / -5,4% | +6,3% / -6,4% | +6,0% / -5,9% | +7,3% / -6,9% |
| durata media, giorni | 9,8 | 10,7 | 11,1 | 13,3 | 12,3 | 11,4 |
| correlazione giornaliera con Bitcoin | -0,04 | -0,04 | -0,02 | 0,06 | 0,02 | -0,03 |

Sul 2021-2024 intero: discesa 33% alle mezzanotti, 36% a ore, 38% con i prezzi peggiori di ogni ora; conto finale 201858 USDT (cifra teorica: l'effetto dei nostri ordini sul prezzo non è simulato). Ordini fatti 160415, saltati per i minimi 100086 (con 10.000: 71110); protezioni scattate 301. Giorni con il freno acceso nel 2024: 301 su 366.

### Ricetta C

| | 2021 | 2022 | 2023 | 2024 | 2023-2024 | 2021-2024 |
|---|---|---|---|---|---|---|
| conto composto | +856% | +133% | +51% | -4% | +44% | +3119% |
| somma dei giorni | +233% | +90% | +45% | -3% | +42% | +365% |
| Sharpe (365 giorni) | 6,21 | 2,85 | 1,63 | -0,13 | 0,89 | 3,04 |
| discesa alle mezzanotti | -18% | -13% | -19% | -24% | -28% | -28% |
| mesi in guadagno | 10 su 12 | 8 su 12 | 7 su 12 | 6 su 12 | 13 su 24 | 31 su 48 |
| mese peggiore | -14,5% | -3,0% | -11,9% | -7,5% | -11,9% | -14,5% |
| giorno peggiore | -6,1% | -7,2% | -7,6% | -4,2% | -7,6% | -7,6% |
| spese | -31% | -45% | -43% | -31% | -74% | -151% |
| funding (incassato se positivo) | +36% | +35% | +35% | +14% | +49% | +120% |
| lato comprato, prima delle spese | +344% | -122% | +170% | +8% | +178% | +400% |
| lato venduto, prima delle spese | -79% | +258% | -82% | +20% | -62% | +117% |
| scambiato (volte il conto) | 447 | 651 | 614 | 445 | 1060 | 2158 |
| posizioni medie (volte il conto) | 1,93 | 2,76 | 2,83 | 1,58 | 2,21 | 2,28 |
| guadagno prima delle spese per dollaro di posizioni, l'anno (con funding) | +137% | +49% | +31% | +18% | +26% | +57% |
| di cui dal solo prezzo | +119% | +37% | +18% | +9% | +15% | +44% |
| spese per dollaro di posizioni, l'anno | +16% | +16% | +15% | +20% | +17% | +17% |
| operazioni (di cui comprate) | 3694 (1779) | 3960 (1966) | 3821 (1876) | 4642 (2273) | 8463 (4149) | 16117 (7894) |
| vinte | 52% | 50% | 49% | 49% | 49% | 50% |
| vinte: comprate / vendute | 55% / 49% | 44% / 57% | 50% / 48% | 46% / 52% | 48% / 50% | 48% / 51% |
| vincita / perdita media | +11,1% / -9,8% | +7,3% / -7,1% | +6,0% / -5,9% | +6,9% / -7,1% | +6,5% / -6,6% | +7,8% / -7,4% |
| durata media, giorni | 8,8 | 11,4 | 12,5 | 13,0 | 12,7 | 11,5 |
| correlazione giornaliera con Bitcoin | -0,07 | 0,02 | -0,06 | 0,05 | -0,01 | -0,03 |

Sul 2021-2024 intero: discesa 28% alle mezzanotti, 29% a ore, 39% con i prezzi peggiori di ogni ora; conto finale 32194 USDT (cifra teorica: l'effetto dei nostri ordini sul prezzo non è simulato). Ordini fatti 132752, saltati per i minimi 132586 (con 10.000: 112353); protezioni scattate 306. Giorni con il freno acceso nel 2024: 280 su 366.

## Controlli che informano e non bloccano
In ogni casella: conto composto / somma dei giorni.

### Ricetta A, per anno

| controllo | 2021 | 2022 | 2023 | 2024 | 2023-2024 |
|---|---|---|---|---|---|
| principale | +7078% / +441% | +823% / +229% | +222% / +122% | -14% / -13% | +176% / +109% |
| 2 minuti dopo, uno scatto | +6479% / +432% | +610% / +202% | +116% / +82% | -18% / -17% | +78% / +65% |
| 5 minuti dopo, uno scatto | +6225% / +428% | +480% / +182% | +98% / +73% | -18% / -18% | +62% / +56% |
| uno scatto a mezzanotte (solo spesa) | +7006% / +440% | +752% / +221% | +177% / +107% | -17% / -16% | +131% / +91% |
| scarto 0,10% | +4225% / +389% | +356% / +158% | +75% / +61% | -38% / -46% | +8% / +15% |
| un'ora dopo | +4405% / +394% | +351% / +156% | +108% / +78% | -23% / -24% | +59% / +54% |
| tetto 0,5% del volume | +7078% / +441% | +824% / +229% | +214% / +119% | -14% / -12% | +171% / +107% |
| tetto 0,5% del volume, 10.000 | +7258% / +443% | +847% / +231% | +128% / +87% | -17% / -16% | +89% / +70% |
| solo le 50 più scambiate | +1582% / +293% | +402% / +168% | +236% / +130% | -32% / -36% | +130% / +94% |
| conto da 10.000 | +7258% / +443% | +823% / +229% | +222% / +122% | -14% / -13% | +176% / +109% |
| senza i cinque giorni migliori | +4503% / +394% | +594% / +199% | +146% / +94% | -29% / -32% | +110% / +81% |
| senza protezione (solo composto) | +7493% | +840% | +243% | -14% | |
| senza freno (solo composto) | +7078% | +823% | +222% | -9% | |
| protezione che scivola 5% (solo composto) | +6203% | +775% | +197% | -16% | |

### Ricetta A, 2023-2024 per trimestre

| controllo | 2023, trim. 1 | 2023, trim. 2 | 2023, trim. 3 | 2023, trim. 4 | 2024, trim. 1 | 2024, trim. 2 | 2024, trim. 3 | 2024, trim. 4 |
|---|---|---|---|---|---|---|---|---|
| principale | +34% / +31% | +52% / +42% | +21% / +20% | +31% / +29% | -16% / -16% | +0% / +1% | -13% / -13% | +17% / +16% |
| 2 minuti dopo, uno scatto | +18% / +18% | +36% / +31% | +10% / +11% | +22% / +22% | -18% / -18% | +0% / +1% | -14% / -15% | +16% / +15% |
| 5 minuti dopo, uno scatto | +13% / +14% | +33% / +29% | +8% / +9% | +22% / +22% | -16% / -16% | -0% / -0% | -15% / -16% | +15% / +14% |
| uno scatto a mezzanotte (solo spesa) | +30% / +28% | +46% / +39% | +16% / +15% | +26% / +25% | -16% / -16% | -0% / -0% | -13% / -14% | +15% / +15% |
| scarto 0,10% | +15% / +15% | +29% / +26% | +4% / +5% | +13% / +14% | -22% / -24% | -6% / -5% | -21% / -23% | +6% / +6% |
| un'ora dopo | +14% / +15% | +32% / +29% | +13% / +13% | +22% / +22% | -18% / -19% | -1% / -0% | -16% / -17% | +12% / +12% |
| tetto 0,5% del volume | +33% / +30% | +53% / +43% | +17% / +17% | +31% / +29% | -16% / -16% | +0% / +0% | -13% / -13% | +17% / +16% |
| tetto 0,5% del volume, 10.000 | +10% / +11% | +49% / +41% | +29% / +27% | +7% / +8% | -18% / -19% | +0% / +0% | -14% / -15% | +18% / +17% |
| solo le 50 più scambiate | +28% / +27% | +60% / +49% | +31% / +29% | +25% / +26% | -18% / -19% | -8% / -8% | -14% / -14% | +4% / +5% |
| conto da 10.000 | +34% / +31% | +52% / +42% | +21% / +20% | +31% / +29% | -16% / -16% | +0% / +1% | -13% / -13% | +17% / +16% |
| senza i cinque giorni migliori | +8% / +9% | +31% / +27% | +0% / +1% | +6% / +8% | -28% / -32% | -8% / -8% | -21% / -23% | +2% / +2% |

### Ricetta B, per anno

| controllo | 2021 | 2022 | 2023 | 2024 | 2023-2024 |
|---|---|---|---|---|---|
| principale | +2349% / +331% | +441% / +174% | +102% / +74% | -25% / -26% | +52% / +48% |
| 2 minuti dopo, uno scatto | +2150% / +323% | +345% / +155% | +50% / +44% | -27% / -29% | +10% / +15% |
| 5 minuti dopo, uno scatto | +2110% / +321% | +283% / +140% | +28% / +29% | -25% / -26% | -3% / +2% |
| uno scatto a mezzanotte (solo spesa) | +2317% / +330% | +401% / +167% | +74% / +59% | -27% / -29% | +27% / +30% |
| scarto 0,10% | +1464% / +286% | +201% / +115% | +2% / +5% | -41% / -51% | -40% / -46% |
| un'ora dopo | +1531% / +290% | +250% / +131% | +38% / +36% | -28% / -31% | -1% / +5% |
| tetto 0,5% del volume | +2349% / +331% | +441% / +174% | +102% / +74% | -25% / -26% | +52% / +48% |
| tetto 0,5% del volume, 10.000 | +2419% / +334% | +454% / +177% | +95% / +70% | -24% / -26% | +47% / +44% |
| solo le 50 più scambiate | +990% / +249% | +295% / +144% | +67% / +58% | -47% / -61% | -11% / -3% |
| conto da 10.000 | +2419% / +334% | +440% / +174% | +102% / +74% | -25% / -26% | +52% / +48% |
| senza i cinque giorni migliori | +1507% / +287% | +299% / +143% | +63% / +52% | -36% / -43% | +23% / +26% |
| senza protezione (solo composto) | +2528% | +455% | +113% | -24% | |
| senza freno (solo composto) | +2455% | +460% | +102% | -30% | |
| protezione che scivola 5% (solo composto) | +2027% | +415% | +90% | -26% | |

### Ricetta B, 2023-2024 per trimestre

| controllo | 2023, trim. 1 | 2023, trim. 2 | 2023, trim. 3 | 2023, trim. 4 | 2024, trim. 1 | 2024, trim. 2 | 2024, trim. 3 | 2024, trim. 4 |
|---|---|---|---|---|---|---|---|---|
| principale | +29% / +27% | +25% / +23% | +3% / +4% | +21% / +21% | -15% / -15% | -7% / -7% | -12% / -12% | +8% / +8% |
| 2 minuti dopo, uno scatto | +21% / +20% | +16% / +15% | -7% / -7% | +15% / +16% | -15% / -15% | -8% / -8% | -13% / -14% | +7% / +7% |
| 5 minuti dopo, uno scatto | +18% / +17% | +13% / +13% | -10% / -10% | +7% / +8% | -14% / -14% | -6% / -6% | -13% / -14% | +7% / +7% |
| uno scatto a mezzanotte (solo spesa) | +25% / +23% | +21% / +20% | -1% / -1% | +16% / +16% | -15% / -15% | -7% / -7% | -13% / -14% | +6% / +7% |
| scarto 0,10% | +12% / +12% | +7% / +8% | -15% / -15% | +0% / +0% | -13% / -14% | -13% / -14% | -20% / -22% | -2% / -1% |
| un'ora dopo | +14% / +14% | +9% / +9% | -6% / -6% | +18% / +18% | -16% / -16% | -8% / -8% | -15% / -16% | +8% / +8% |
| tetto 0,5% del volume | +29% / +27% | +25% / +23% | +3% / +4% | +21% / +21% | -15% / -15% | -7% / -7% | -12% / -12% | +8% / +8% |
| tetto 0,5% del volume, 10.000 | +24% / +23% | +27% / +24% | +2% / +3% | +20% / +20% | -15% / -15% | -7% / -7% | -11% / -12% | +8% / +8% |
| solo le 50 più scambiate | +12% / +13% | +49% / +41% | +6% / +7% | -6% / -4% | -18% / -19% | -16% / -17% | -19% / -20% | -5% / -5% |
| conto da 10.000 | +29% / +27% | +25% / +23% | +3% / +4% | +21% / +21% | -15% / -15% | -7% / -7% | -12% / -12% | +8% / +8% |
| senza i cinque giorni migliori | +8% / +8% | +13% / +13% | -11% / -11% | +1% / +2% | -26% / -30% | -13% / -14% | -20% / -22% | -3% / -3% |

### Ricetta C, per anno

| controllo | 2021 | 2022 | 2023 | 2024 | 2023-2024 |
|---|---|---|---|---|---|
| principale | +856% / +233% | +133% / +90% | +51% / +45% | -4% / -3% | +44% / +42% |
| 2 minuti dopo, uno scatto | +813% / +229% | +113% / +80% | +28% / +28% | -3% / -2% | +24% / +26% |
| 5 minuti dopo, uno scatto | +820% / +230% | +106% / +77% | +22% / +23% | -0% / +1% | +22% / +24% |
| uno scatto a mezzanotte (solo spesa) | +844% / +232% | +117% / +82% | +27% / +28% | -5% / -4% | +21% / +23% |
| scarto 0,10% | +469% / +181% | +28% / +29% | -8% / -7% | -24% / -26% | -31% / -34% |
| un'ora dopo | +821% / +229% | +112% / +80% | +25% / +26% | -10% / -9% | +13% / +17% |
| tetto 0,5% del volume | +856% / +233% | +133% / +90% | +51% / +45% | -4% / -3% | +44% / +42% |
| tetto 0,5% del volume, 10.000 | +877% / +236% | +133% / +90% | +51% / +45% | -4% / -2% | +45% / +42% |
| solo le 50 più scambiate | +391% / +165% | +103% / +75% | +69% / +58% | -35% / -41% | +10% / +16% |
| conto da 10.000 | +877% / +236% | +133% / +90% | +51% / +45% | -4% / -2% | +44% / +42% |
| senza i cinque giorni migliori | +541% / +192% | +77% / +61% | +19% / +21% | -17% / -17% | +14% / +18% |
| senza protezione (solo composto) | +851% | +132% | +56% | -8% | |
| senza freno (solo composto) | +894% | +134% | +56% | +1% | |
| protezione che scivola 5% (solo composto) | +723% | +123% | +37% | -4% | |

### Ricetta C, 2023-2024 per trimestre

| controllo | 2023, trim. 1 | 2023, trim. 2 | 2023, trim. 3 | 2023, trim. 4 | 2024, trim. 1 | 2024, trim. 2 | 2024, trim. 3 | 2024, trim. 4 |
|---|---|---|---|---|---|---|---|---|
| principale | +20% / +20% | +22% / +20% | +9% / +9% | -5% / -5% | -1% / -0% | -12% / -12% | -7% / -7% | +18% / +17% |
| 2 minuti dopo, uno scatto | +22% / +21% | +16% / +16% | -2% / -1% | -8% / -8% | +0% / +1% | -13% / -13% | -8% / -8% | +20% / +18% |
| 5 minuti dopo, uno scatto | +21% / +20% | +13% / +13% | -7% / -7% | -3% / -3% | -0% / +0% | -10% / -10% | -8% / -8% | +20% / +19% |
| uno scatto a mezzanotte (solo spesa) | +17% / +17% | +18% / +18% | +1% / +2% | -9% / -9% | +0% / +1% | -13% / -13% | -8% / -8% | +18% / +17% |
| scarto 0,10% | -1% / -0% | +4% / +5% | -5% / -5% | -7% / -7% | -5% / -5% | -16% / -17% | -14% / -15% | +10% / +10% |
| un'ora dopo | +18% / +17% | +9% / +9% | +5% / +6% | -7% / -6% | -4% / -4% | -12% / -13% | -9% / -9% | +17% / +16% |
| tetto 0,5% del volume | +20% / +20% | +22% / +20% | +9% / +9% | -5% / -5% | -1% / -0% | -12% / -12% | -7% / -7% | +18% / +17% |
| tetto 0,5% del volume, 10.000 | +20% / +20% | +22% / +20% | +9% / +9% | -5% / -5% | -1% / -0% | -12% / -13% | -7% / -7% | +18% / +17% |
| solo le 50 più scambiate | +24% / +23% | +36% / +32% | +19% / +19% | -16% / -17% | -13% / -13% | -13% / -14% | -10% / -10% | -5% / -4% |
| conto da 10.000 | +20% / +20% | +22% / +20% | +9% / +9% | -5% / -5% | -1% / -0% | -12% / -13% | -7% / -7% | +18% / +17% |
| senza i cinque giorni migliori | -1% / -0% | +5% / +5% | -8% / -8% | -16% / -17% | -11% / -11% | -22% / -24% | -16% / -17% | +8% / +8% |

**Quota coperta dai file dei minuti** (peso delle posizioni con il prezzo del minuto; uguale per 2 e 5 minuti): A: 2021 98,2%, 2022 92,0%, 2023 96,4%, 2024 95,9%; B: 2021 98,2%, 2022 92,1%, 2023 96,2%, 2024 96,1%; C: 2021 97,6%, 2022 91,2%, 2023 95,9%, 2024 94,5%. Dove il minuto manca resta il prezzo di mezzanotte.

Discesa riletta al minuto sui dieci giorni peggiori (punto 43 del metodo): **non fatta**, è prevista per le versioni che passano l'esame.

## Sensibilità alle versioni vicine
Fra le tre ricette l'ordine è lo stesso in ricerca e in giudizio (A, B, C per t), e il 2024 è negativo in tutte e tre. Nessun altro valore vicino calcolato (li prova il revisore).

## Anomalie e possibili errori
1. **Il vantaggio prima delle spese si è quasi spento nel 2024.** Ricetta A, guadagno prima delle spese per dollaro di posizioni: +206% nel 2021, +98% nel 2022, +59% nel 2023, +15% nel 2024, contro spese fra il 18% e il 23% l'anno.
2. **Trimestri del 2024**: la A perde nel primo e nel terzo, B e C nei primi tre; il freno è acceso per gran parte dell'anno.
3. **Con 10.000 USDT e tetto allo 0,5% del volume** la A nel 2023 fa +128% invece di +222%: dopo due anni di crescita il conto simulato è di milioni di USDT e gli ordini diventano grandi rispetto a certe monete. Con 1.000 il tetto cambia poco.
4. Le cifre composte del 2021-2022 portano a dimensioni di conto non realizzabili: guardare la somma dei giorni.
5. L'esame comune non accetta una serie sola con base vuota (errore in `gruppi` con una matrice vuota): le tre ricette sono state passate insieme; i voti in vigore di ognuna leggono solo la sua serie. Il motore non è stato toccato; lo segnalo.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Il 2023-2024 è ora letto: una variante scelta guardandolo non potrebbe più essere giudicata su questi anni.

## Domande aperte
Nessuna.

## Che cosa non è verificato
* L'effetto dei nostri ordini sul prezzo e la liquidazione non sono simulati.
* Il peso della chiusura anticipata dei contratti che finiscono (passo 1, punto 1).
* La discesa al minuto.
* Il testo della sezione 8 del documento dell'esame non è stato letto: il blocco sulle prove indipendenti ha fermato il comando che lo cercava e non l'ho aperto in altro modo. Le soglie usate sono quelle scritte nell'incarico, nel metodo (parte 1, punto 5) e nel codice dell'esame. Lo stesso blocco ha fermato una prima stesura di questo referto, che nominava quel file: ho tolto il nome.

## Letture delle regole scelte
* «2 e 5 minuti dopo»: apertura del minuto 00:02 e 00:05.
* «Uno scatto intero di scarto»: commissione più il maggiore fra lo scarto fisso e uno scatto di prezzo diviso il prezzo; lo scatto è stimato dalle candele a 1 ora dei 30 giorni precedenti (in casa non c'è il file degli scatti). La riga «solo spesa» separa l'effetto della spesa da quello del ritardo.
* «Mai oltre lo 0,5% del volume del giorno»: del volume del giorno chiuso prima; protezioni e chiusure di fine contratto senza tetto.
* «Senza i cinque giorni migliori»: in ogni periodo delle tabelle i suoi cinque giorni migliori valgono zero.
* «Solo le 50 più scambiate»: stessi punteggi, modelli non rifatti; si opera solo sulle 50.
* «Un'ora dopo»: prezzo delle 01:00.

## Fatti per la scheda
* Fra le 100 monete più scambiate il premio orario copre il 98,7% dei giorni-moneta nel 2023 e il 93,3% nel 2024.
