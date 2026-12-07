# Le perdite di G1 (giorni) e F5 (settimane): perché si perde

Misura descrittiva del 7 dicembre 2026 (richiesta del proprietario: «analizzare dall'inizio ad oggi [...] tutti i giorni in cui abbia perso»). Non è una prova e non cambia nessuna regola. Script: `research/programma7/misure_g1/perdite_g1_f5.py` (scomposizione), `perdite_famiglie.py` (famiglie), `perdite_rapporto.py` (questo testo), `perdite_moneta_ex_ante.py` (monete a mezzanotte, solo 2021-2023). Numeri: `perdite_numeri.json`, `perdite_famiglie.json`, righe per giorno/settimana in `perdite_periodi_G1.csv` e `perdite_periodi_F5.csv`.

## Cosa è stato misurato, e con quali dati
* **Serie**: le stesse della ricerca a 200% (ogni lato 100% del conto), **senza lo stop del conto vero**, spese a limite (0,02%) con scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre (confermati il 7 novembre), funding vero dove c'è. Motore e pannello di `capitale_finale.py` (`AGGIUNTA_CAPITALE_FINALE.md`, prove 158 e 174). **Parità**: il netto di ogni giorno (G1, 2155 giorni confrontabili) e di ogni settimana (F5, 308) coincide con `risultati_capitale_finale/giorni_G1_G1.csv.gz` e `settimane_F5_F5_senza_stop.csv.gz` con differenza massima 5e-16 e 1e-16.
* **Periodo**: G1 dal 4 gennaio 2021 al 29 novembre 2026 (2.156 giorni); F5 dal lunedì 4 gennaio 2021 al lunedì 23 novembre 2026 (308 settimane, l'ultima finisce il 29 novembre). Dopo il 29 novembre la ricerca non ha liste complete delle 100 monete: restano solo paper e demo (sezione finale). Il 200% è quello della ricerca; il 300% del bot da oggi moltiplica tutto per 1,5 senza cambiare le famiglie.
* **Scomposizione** di ogni periodo (in punti di capitale, somma = netto): prezzo del lato comprato, prezzo del lato venduto, funding (comprato e venduto; + = incassato), spese; accanto Bitcoin e la media delle 100 monete dell'universo del periodo (stesso orizzonte dei pesi) e le monete che hanno pesato di più. Le spese a limite sono ripartite fra i due lati in proporzione alle spese a mercato.
* **Famiglie**: per ogni periodo in perdita si prende la voce più negativa fra prezzo comprato, prezzo venduto, funding, spese. Il prezzo venduto è «A rialzo forte di una moneta venduta» se la moneta venduta peggiore fa da sola almeno metà della perdita di prezzo del lato venduto; altrimenti «B rimbalzo del mercato, lato venduto più forte» (media delle 100 monete sopra zero) o «C monete vendute salgono contro il mercato». Il prezzo comprato è «D calo del mercato, lato comprato» (media sotto zero) o «E lato comprato peggio del mercato». Poi «F funding contro» e «G spese». Regole scritte nel codice prima dei numeri.
* **Peso di una famiglia** = somma dei netti dei suoi periodi in perdita / somma di tutte le perdite (in punti sommati, non composti).

## 1. Il quadro
| | G1 (giorni) | F5 (settimane) |
|---|---|---|
| periodi | 2,156 | 308 |
| periodi in perdita | 996 | 118 |
| perdite sommate (punti) | 925.79 | 301.58 |
| guadagni sommati (punti) | 1249.78 | 658.76 |
| perdita media (punti) | 0.93 | 2.56 |
| perdita mediana (punti) | 0.68 | 1.80 |
| periodo peggiore (punti) | -8.50 | -14.68 |
| quota delle perdite fatta dalle 20 peggiori | 10% | 46% |

Dentro le perdite, il contributo di ogni voce (punti, somma sui periodi in perdita; + aiuta, − fa male):

| voce | G1 | F5 |
|---|---|---|
| prezzo lato comprato | +356.9 | +46.2 |
| prezzo lato venduto | -1342.4 | -397.0 |
| funding (comprato + venduto) | +78.0 | +55.5 |
| spese | -18.3 | -6.3 |

**Lettura**: le perdite vengono quasi tutte dal **prezzo**, e dentro il prezzo dal lato venduto che perde più di quanto il comprato guadagna. Il funding nei periodi in perdita **aiuta** (è positivo) e le spese sono quasi zero: «funding che si gira» e «spese» non spiegano le perdite (famiglie F e G: 0% e 0%).

### Per anno (punti sommati)
| anno | G1 giorni in perdita | G1 perdite | G1 guadagni | F5 sett. in perdita | F5 perdite | F5 guadagni |
|---|---|---|---|---|---|---|
| 2021 | 168/362 | 209.9 | 320.3 | 16/52 | 61.9 | 186.9 |
| 2022 | 176/365 | 138.7 | 170.1 | 22/52 | 40.0 | 73.1 |
| 2023 | 178/365 | 138.0 | 145.6 | 24/52 | 49.4 | 81.2 |
| 2024 | 161/366 | 156.2 | 225.7 | 17/53 | 53.9 | 122.8 |
| 2025 | 155/365 | 117.0 | 185.2 | 19/52 | 45.7 | 96.7 |
| 2026 | 158/333 | 166.0 | 203.0 | 20/47 | 50.7 | 98.0 |

## 2. Le famiglie di perdita (peso sul totale delle perdite)

### G1
| famiglia | periodi tutto | perdita (punti) | **peso** tutto | peso 2021-2023 | peso 2024-oggi | perdita media | mercato medio (100 monete) | Bitcoin medio |
|---|---|---|---|---|---|---|---|---|
| A rialzo forte di una moneta venduta | 76 | 76.3 | **8%** | 8% | 9% | 1.00 | +0.78% | +0.25% |
| B rimbalzo del mercato, lato venduto piu' forte | 554 | 590.8 | **64%** | 65% | 62% | 1.07 | +3.48% | +1.96% |
| C monete vendute salgono contro il mercato | 4 | 4.1 | **0%** | 0% | 1% | 1.03 | -0.23% | +0.57% |
| D calo del mercato, lato comprato | 352 | 248.8 | **27%** | 27% | 27% | 0.71 | -3.13% | -1.85% |
| E lato comprato peggio del mercato | 9 | 5.4 | **1%** | 0% | 1% | 0.60 | +0.27% | +0.28% |
| F funding contro | 0 | -0.0 | **-0%** | -0% | -0% | 0.00 | +0.00% | +0.00% |
| G spese | 1 | 0.3 | **0%** | 0% | -0% | 0.31 | +2.09% | -3.10% |

### F5
| famiglia | periodi tutto | perdita (punti) | **peso** tutto | peso 2021-2023 | peso 2024-oggi | perdita media | mercato medio (100 monete) | Bitcoin medio |
|---|---|---|---|---|---|---|---|---|
| A rialzo forte di una moneta venduta | 12 | 26.4 | **9%** | 10% | 7% | 2.20 | +1.54% | -0.16% |
| B rimbalzo del mercato, lato venduto piu' forte | 54 | 170.7 | **57%** | 61% | 52% | 3.16 | +9.59% | +5.08% |
| C monete vendute salgono contro il mercato | 0 | -0.0 | **-0%** | -0% | -0% | 0.00 | +0.00% | +0.00% |
| D calo del mercato, lato comprato | 50 | 102.1 | **34%** | 29% | 39% | 2.04 | -6.22% | -2.54% |
| E lato comprato peggio del mercato | 2 | 2.4 | **1%** | 0% | 2% | 1.19 | +0.50% | +2.93% |
| F funding contro | 0 | -0.0 | **-0%** | -0% | -0% | 0.00 | +0.00% | +0.00% |
| G spese | 0 | -0.0 | **-0%** | -0% | -0% | 0.00 | +0.00% | +0.00% |

## 3. Cosa faceva il mercato nei periodi in perdita
Perdite per grandezza del movimento del mercato (valore assoluto della media delle 100 monete nello stesso periodo; quinti dell'intero periodo):

| quinto | G1 movimento medio | G1 peso sulle perdite | G1 perdita media | F5 movimento medio | F5 peso sulle perdite | F5 perdita media |
|---|---|---|---|---|---|---|
| 1 | 0.5% | 18% | 0.80 | 1.2% | 18% | 1.71 |
| 2 | 1.4% | 16% | 0.75 | 3.8% | 25% | 2.19 |
| 3 | 2.4% | 18% | 0.83 | 7.0% | 17% | 2.29 |
| 4 | 3.9% | 22% | 1.02 | 11.8% | 21% | 3.27 |
| 5 | 8.0% | 26% | 1.29 | 21.1% | 19% | 5.70 |

Mercato su o giù, nei periodi in perdita:

| | G1 su | G1 giù | F5 su | F5 giù |
|---|---|---|---|---|
| perdite | 627 periodi, 72% delle perdite | 369 periodi, 28% delle perdite | 67 periodi, 66% delle perdite | 51 periodi, 34% delle perdite |

G1: contro la media delle 100 monete il lato comprato ha beta 0.92, il venduto 0.98 (per unità di peso), il netto -0.062 (correlazione -0.19).

F5: contro la media delle 100 monete il lato comprato ha beta 0.93, il venduto 0.96 (per unità di peso), il netto -0.036 (correlazione -0.11).

**Lettura**: la strategia è quasi neutra al mercato in media (beta del netto vicino a zero); le perdite non vengono da un beta strutturale ma dai periodi in cui il mercato si muove molto e i due panieri (le monete col funding più alto, vendute; quelle col funding più basso, comprate) non si muovono insieme: nei periodi in perdita, se il mercato sale il paniere venduto sale più del comprato, se il mercato scende il comprato cala più del venduto. Le perdite dei periodi di rialzo (famiglia B) sono la parte più grossa; quelle dei periodi di calo (D) la seconda.


### 3b. La moneta venduta che corre, comunque la si classifichi
La famiglia A guarda solo se UNA moneta fa da sola metà del danno del lato venduto. Qui un secondo sguardo, non esclusivo (si sovrappone a B e D): i periodi in cui la **moneta venduta peggiore** ha reso più di **+20% in un giorno (G1)** o **+50% in una settimana (F5)** (soglie scelte prima, vedi le regole della prova 179).

| | periodi con la soglia superata | di cui in perdita | perdita di questi (punti) | **peso sul totale delle perdite** | netto medio quando la soglia è superata | netto medio negli altri |
|---|---|---|---|---|---|---|
| G1 2021-2023 (soglia +20%) | 143 | 100 | 170.9 | **35%** | -0.70 | +0.26 |
| G1 2024-oggi (soglia +20%) | 193 | 132 | 184.0 | **42%** | -0.61 | +0.34 |
| G1 tutto (soglia +20%) | 336 | 232 | 354.9 | **38%** | -0.65 | +0.30 |
| F5 2021-2023 (soglia +50%) | 21 | 13 | 64.4 | **43%** | -0.87 | +1.54 |
| F5 2024-oggi (soglia +50%) | 37 | 24 | 96.5 | **64%** | -1.16 | +1.83 |
| F5 tutto (soglia +50%) | 58 | 37 | 160.9 | **53%** | -1.05 | +1.67 |

**Lettura**: guardata così, la moneta venduta che corre pesa **molto di più** della famiglia A (G1 35-42%, F5 43-64% delle perdite): nei periodi in cui capita il netto medio è negativo (G1 -0,6/-0,7 contro +0,26/+0,34 negli altri periodi; F5 -0,9/-1,2 contro +1,5 circa). In gran parte coincide con i rialzi del mercato (famiglia B): le monete vendute (funding alto, affollate) sono quelle che esplodono. Non è un segnale che si conosce prima (si vede solo a giorno o settimana chiusi), ma è un danno **tagliabile durante il periodo** con un'uscita sulla moneta.


## 4a. Le 20 peggiori di G1 (giorni)
Punti di capitale. Colonne: netto, prezzo comprato, prezzo venduto, funding (tutto), spese, Bitcoin %, media 100 monete %, famiglia, le 3 monete che pesano di più (V venduta / C comprata, peso, rendimento, punti).

| data | netto | prezzo comprato | prezzo venduto | funding | spese | Bitcoin | 100 monete | fam. | monete peggiori |
|---|---|---|---|---|---|---|---|---|---|
| 2021-01-30 | -8.50 | +2.44 | -11.10 | +0.16 | -0.00 | +0.1 | +4.2 | A | XRPUSDT(V16%,+57%,-8.95);EOSUSDT(V17%,+8%,-1.26);XLMUSDT(V7%,+12%,-0.80) |
| 2021-02-21 | -7.97 | +1.89 | -9.92 | +0.06 | -0.01 | +2.8 | +4.6 | B | NEOUSDT(V13%,+25%,-3.26);IOSTUSDT(V9%,+36%,-3.07);ONTUSDT(V13%,+15%,-1.85) |
| 2021-02-11 | -6.03 | +8.68 | -14.97 | +0.28 | -0.01 | +7.2 | +10.6 | B | IOTAUSDT(V12%,+33%,-3.63);ONTUSDT(V16%,+14%,-2.20);VETUSDT(V11%,+19%,-2.03) |
| 2021-02-18 | -5.95 | +1.92 | -8.09 | +0.22 | -0.00 | -1.1 | +4.3 | B | SXPUSDT(V10%,+25%,-2.48);IOTAUSDT(V9%,+15%,-1.30);BANDUSDT(V9%,+9%,-0.77) |
| 2026-08-06 | -4.81 | -1.12 | -3.81 | +0.12 | -0.00 | -0.5 | +0.2 | B | RIVERUSDT(V5%,+28%,-1.47);ZBTUSDT(V2%,+48%,-1.02);UBUSDT(V2%,+20%,-0.32) |
| 2024-10-14 | -4.25 | +4.82 | -9.17 | +0.11 | -0.02 | +5.1 | +7.4 | B | MEMEUSDT(V3%,+33%,-1.01);BOMEUSDT(V3%,+31%,-0.97);JTOUSDT(V4%,+17%,-0.69) |
| 2026-09-11 | -4.12 | +1.01 | -5.23 | +0.10 | -0.00 | +0.9 | +2.5 | A | LABUSDT(V4%,+65%,-2.66);RIVERUSDT(V5%,+27%,-1.32);BEATUSDT(V2%,+24%,-0.49) |
| 2024-03-17 | -4.10 | +3.50 | -7.64 | +0.04 | -0.00 | +4.7 | +6.3 | B | RNDRUSDT(V3%,+28%,-0.80);MKRUSDT(V5%,+15%,-0.73);PENDLEUSDT(V5%,+11%,-0.55) |
| 2022-05-12 | -4.07 | -10.13 | +5.75 | +0.33 | -0.02 | -0.2 | -8.2 | D | LUNAUSDT(C2%,-99%,-1.46);1INCHUSDT(C6%,-20%,-1.09);SANDUSDT(C4%,-16%,-0.64) |
| 2024-08-18 | -3.91 | -0.29 | -3.42 | -0.08 | -0.12 | -1.8 | +0.5 | A | DARUSDT(V4%,+57%,-2.63);ALICEUSDT(V5%,+12%,-0.57);HIGHUSDT(V3%,+8%,-0.28) |
| 2026-04-30 | -3.85 | -0.21 | -3.70 | +0.07 | -0.01 | +0.7 | +1.3 | A | BRUSDT(V2%,+90%,-2.07);SKYAIUSDT(V2%,+30%,-0.75);DRIFTUSDT(V3%,+17%,-0.50) |
| 2023-03-29 | -3.77 | +3.14 | -6.92 | +0.02 | -0.01 | +4.0 | +5.2 | B | C98USDT(V3%,+27%,-0.87);CELOUSDT(V4%,+21%,-0.75);KNCUSDT(V4%,+10%,-0.36) |
| 2021-10-31 | -3.71 | +1.09 | -4.85 | +0.05 | -0.01 | -0.9 | +3.2 | B | HOTUSDT(V3%,+32%,-1.05);ZENUSDT(V4%,+13%,-0.52);COTIUSDT(V3%,+20%,-0.52) |
| 2024-04-14 | -3.64 | +7.27 | -10.95 | +0.06 | -0.01 | +2.6 | +9.1 | B | TRUUSDT(V2%,+40%,-0.82);ARBUSDT(V5%,+14%,-0.75);WLDUSDT(V4%,+16%,-0.59) |
| 2021-01-22 | -3.59 | +6.07 | -9.72 | +0.07 | -0.01 | +6.8 | +8.2 | B | XTZUSDT(V13%,+18%,-2.30);LINKUSDT(V10%,+17%,-1.64);ETHUSDT(V12%,+11%,-1.28) |
| 2026-04-23 | -3.56 | +0.37 | -4.05 | +0.13 | -0.01 | +0.1 | +2.0 | B | BASUSDT(V2%,+45%,-0.84);SKYAIUSDT(V2%,+30%,-0.74);HUMAUSDT(V4%,+16%,-0.64) |
| 2021-01-14 | -3.50 | +0.76 | -4.38 | +0.12 | -0.01 | +4.7 | +2.0 | B | LINKUSDT(V11%,+13%,-1.45);ETHUSDT(V13%,+9%,-1.18);BTCUSDT(V19%,+5%,-0.86) |
| 2024-11-13 | -3.45 | -2.96 | -0.53 | +0.06 | -0.01 | +2.8 | -1.5 | D | 1000PEPEUSDT(V3%,+47%,-1.64);WIFUSDT(V3%,+28%,-0.96);MYROUSDT(V3%,+27%,-0.78) |
| 2022-07-30 | -3.43 | +0.62 | -3.94 | +0.03 | -0.14 | -0.6 | +1.9 | B | FILUSDT(V4%,+35%,-1.47);TRBUSDT(V2%,+36%,-0.56);HNTUSDT(V5%,+5%,-0.26) |
| 2023-02-17 | -3.42 | +5.16 | -8.59 | +0.02 | -0.01 | +4.5 | +7.1 | B | FILUSDT(V5%,+40%,-1.84);VETUSDT(V5%,+14%,-0.73);BLZUSDT(V3%,+20%,-0.62) |

Famiglie delle 20 peggiori: B 14, A 4, D 2.

## 4b. Le 20 peggiori di F5 (settimane, lunedì della settimana)
Punti di capitale. Colonne: netto, prezzo comprato, prezzo venduto, funding (tutto), spese, Bitcoin %, media 100 monete %, famiglia, le 3 monete che pesano di più (V venduta / C comprata, peso, rendimento, punti).

| data | netto | prezzo comprato | prezzo venduto | funding | spese | Bitcoin | 100 monete | fam. | monete peggiori |
|---|---|---|---|---|---|---|---|---|---|
| 2024-02-26 | -14.68 | +15.98 | -31.20 | +0.60 | -0.07 | +22.0 | +21.7 | B | 1000SHIBUSDT(V8%,+133%,-10.48);1000PEPEUSDT(V2%,+330%,-7.93);LINAUSDT(V4%,+34%,-1.29) |
| 2021-02-08 | -13.05 | +48.08 | -62.64 | +1.54 | -0.04 | +25.2 | +50.4 | B | IOTAUSDT(V12%,+113%,-12.61);NEOUSDT(V14%,+79%,-10.02);ZILUSDT(V13%,+76%,-8.94) |
| 2023-12-18 | -10.47 | +7.05 | -17.73 | +0.25 | -0.03 | +3.9 | +14.4 | B | BAKEUSDT(V2%,+199%,-3.08);OPUSDT(V4%,+71%,-2.63);TRBUSDT(V4%,+64%,-2.43) |
| 2026-06-01 | -9.38 | -11.67 | +1.01 | +1.31 | -0.03 | -14.1 | -8.5 | D | SIRENUSDT(V2%,+163%,-3.62);BEATUSDT(V2%,+183%,-3.34);BCHUSDT(C7%,-24%,-1.61) |
| 2025-05-05 | -7.88 | +23.74 | -31.60 | -0.00 | -0.02 | +10.4 | +27.6 | B | NEIROUSDT(V3%,+97%,-2.61);EIGENUSDT(V3%,+66%,-2.13);PEOPLEUSDT(V3%,+61%,-1.83) |
| 2026-06-22 | -7.83 | -6.59 | -1.88 | +0.75 | -0.10 | -5.9 | -2.9 | D | VELVETUSDT(V1%,+299%,-3.65);DEXEUSDT(V4%,+54%,-2.41);BEATUSDT(V2%,+50%,-0.92) |
| 2024-09-02 | -6.92 | +1.00 | -8.07 | +0.18 | -0.03 | -4.2 | +3.7 | A | REEFUSDT(V4%,+98%,-4.13);BNXUSDT(V5%,+21%,-0.95);BIGTIMEUSDT(V3%,+25%,-0.89) |
| 2024-08-12 | -6.34 | +0.64 | -7.13 | +0.17 | -0.03 | -0.5 | +3.7 | B | DARUSDT(V2%,+56%,-1.42);CRVUSDT(V4%,+25%,-1.05);BAKEUSDT(V5%,+17%,-0.84) |
| 2021-06-07 | -6.17 | -14.03 | +7.35 | +0.53 | -0.02 | +8.9 | -12.1 | D | KNCUSDT(C5%,-21%,-1.08);BALUSDT(C6%,-18%,-1.06);RUNEUSDT(C4%,-23%,-1.00) |
| 2021-12-20 | -6.04 | +15.27 | -21.52 | +0.24 | -0.03 | +8.8 | +18.7 | B | NEARUSDT(V3%,+80%,-2.56);AAVEUSDT(V5%,+46%,-2.09);ATOMUSDT(V4%,+45%,-1.74) |
| 2026-08-10 | -5.71 | -3.81 | -2.72 | +0.84 | -0.02 | -3.1 | -2.6 | D | VELVETUSDT(V3%,+129%,-3.64);WLFIUSDT(V16%,+12%,-1.87);AKEUSDT(V0%,+135%,-0.59) |
| 2022-10-24 | -5.63 | +5.10 | -10.94 | +0.23 | -0.02 | +5.4 | +7.0 | B | DOGEUSDT(V4%,+95%,-3.52);GALAUSDT(V4%,+29%,-1.02);THETAUSDT(V5%,+15%,-0.71) |
| 2022-06-13 | -5.44 | -9.12 | +3.39 | +0.31 | -0.02 | -22.6 | -6.3 | D | BNBUSDT(C8%,-16%,-1.15);YFIUSDT(C5%,-21%,-1.12);STORJUSDT(V4%,+26%,-1.10) |
| 2021-02-15 | -5.42 | +11.18 | -17.33 | +0.79 | -0.06 | +18.1 | +11.5 | B | IOSTUSDT(V9%,+81%,-6.76);SXPUSDT(V9%,+34%,-2.81);NEOUSDT(V12%,+25%,-2.56) |
| 2023-12-04 | -5.20 | +9.52 | -14.92 | +0.24 | -0.04 | +9.6 | +12.4 | B | BAKEUSDT(V3%,+58%,-1.90);SANDUSDT(V5%,+30%,-1.44);1000PEPEUSDT(V4%,+33%,-1.13) |
| 2021-08-09 | -5.03 | +20.44 | -25.72 | +0.30 | -0.04 | +7.3 | +25.6 | B | XLMUSDT(V5%,+36%,-1.86);SXPUSDT(V5%,+40%,-1.86);CHZUSDT(V5%,+34%,-1.79) |
| 2025-04-07 | -4.64 | +2.90 | -8.46 | +0.96 | -0.03 | +6.8 | +8.5 | B | OMUSDT(C6%,-82%,-4.60);POPCATUSDT(V3%,+77%,-1.94);FETUSDT(V4%,+29%,-1.09) |
| 2026-04-13 | -4.63 | +0.32 | -5.97 | +1.05 | -0.02 | +4.3 | +1.1 | B | DYDXUSDT(V5%,+47%,-2.45);DEXEUSDT(V4%,+53%,-1.99);ENAUSDT(V4%,+23%,-1.01) |
| 2024-03-18 | -4.49 | -2.33 | -1.83 | +0.16 | -0.50 | -1.7 | -0.9 | D | STXUSDT(V5%,+32%,-1.71);CFXUSDT(V4%,+26%,-1.02);LUNA2USDT(V3%,+38%,-1.02) |
| 2022-07-25 | -4.41 | +5.73 | -10.44 | +0.34 | -0.04 | +3.2 | +9.3 | B | ROSEUSDT(V4%,+59%,-2.31);PEOPLEUSDT(V3%,+31%,-0.84);ALICEUSDT(V3%,+22%,-0.75) |

Famiglie delle 20 peggiori: B 13, D 6, A 1.

## 5. Paper e demo (solo dove i dati sono nel repository)
**Fonte**: tabelle «G1: il demo contro il paper, giorno per giorno» delle letture `ops/results/*stato*.md` (ultimo valore scritto per giorno; il 6 e l'8 novembre mancano). Sono **solo variazioni giornaliere dell'equity**: nel repository **non ci sono** i pesi dei giorni passati del paper (le letture dicono che non sono su Firebase), quindi **la scomposizione per lato, prezzo, funding e monete non si può fare per il paper e il demo**; per gli stessi giorni si guarda la ricerca (sezione 4). Il paper di F5 ha solo il totale (+19,49% il 4 dicembre, `0809-5dic-stato-paper-f5.md`) e il conto per settimana **non c'è**: manca.

Paper G1: 42 giorni letti dal 25 ottobre al 7 dicembre, 22 in perdita (somma -24.16 punti), contro 19 in guadagno (somma 38.43). Demo (dal 25 ottobre con regimi diversi: 280 poi 1.000 USDT): 23 giorni in perdita su 42. Correlazione fra paper e ricerca sui 34 giorni in comune (fino al 29 novembre): 0.97.

Giorni in perdita del paper G1 (punti dell'equity), con demo e ricerca dello stesso giorno e, per i giorni in cui la ricerca c'è, la famiglia:

| giorno | paper | demo | ricerca | famiglia (ricerca) | prezzo comprato / venduto (ricerca) | Bitcoin / 100 monete |
|---|---|---|---|---|---|---|
| 2026-10-25 | -0.27 | -0.27 | -0.08 | D | -1.08 / +0.98 | -0.9 / -1.2 |
| 2026-10-27 | -2.13 | -1.85 | -1.91 | B | -0.13 / -1.82 | +0.9 / +0.2 |
| 2026-10-28 | -0.92 | -0.90 | -0.62 | A | -0.15 / -0.51 | +0.5 / +0.7 |
| 2026-10-31 | -0.68 | -0.49 | -0.24 | D | -1.25 / +0.76 | +0.3 / -0.6 |
| 2026-11-01 | -0.34 | -0.48 | -0.56 | D | -0.94 / +0.32 | +1.0 / -0.7 |
| 2026-11-02 | -1.02 | -1.11 | -1.06 | D | -3.99 / +2.83 | -1.9 / -4.1 |
| 2026-11-03 | -0.58 | -0.59 | -0.47 | B | +0.29 / -0.89 | +0.8 / +0.6 |
| 2026-11-07 | -0.40 | -0.32 | +0.26 | ricerca in guadagno | -0.67 / +0.82 | +0.0 / -0.9 |
| 2026-11-10 | -0.22 | -0.13 | -0.01 | D | -1.09 / +0.75 | -2.1 / -1.6 |
| 2026-11-11 | -1.38 | -1.25 | -1.24 | E | -1.57 / +0.05 | +0.3 / +0.1 |
| 2026-11-15 | -0.58 | -0.27 | -0.57 | B | +2.82 / -3.53 | +1.8 / +3.1 |
| 2026-11-17 | -0.17 | -0.79 | -0.40 | B | +1.82 / -2.34 | +0.1 / +1.3 |
| 2026-11-18 | -1.50 | -0.99 | -1.23 | D | -2.51 / +1.18 | -2.9 / -1.3 |
| 2026-11-19 | -1.13 | -1.11 | -1.14 | A | -0.41 / -0.87 | -1.7 / +0.2 |
| 2026-11-21 | -3.07 | -3.13 | -2.76 | B | -0.37 / -2.52 | +2.2 / +1.0 |
| 2026-11-22 | -1.33 | -2.09 | -1.84 | B | +0.59 / -2.55 | +1.7 / +0.6 |
| 2026-11-25 | -2.07 | -1.39 | -2.32 | B | +1.39 / -3.74 | +1.1 / +1.9 |
| 2026-11-29 | -2.72 | -0.81 | -2.90 | A | -0.26 / -2.76 | +1.1 / +2.5 |
| 2026-11-30 | -0.67 | -0.06 | non c'è | oltre i dati della ricerca | - | - |
| 2026-12-01 | -0.45 | -0.51 | non c'è | oltre i dati della ricerca | - | - |
| 2026-12-02 | -1.17 | -0.94 | non c'è | oltre i dati della ricerca | - | - |
| 2026-12-06 | -1.36 | -0.93 | non c'è | oltre i dati della ricerca | - | - |

Dove il paper e la ricerca divergono molto (per esempio il 29 novembre demo -0,81 contro paper -2,72), la differenza è l'esecuzione (monete mancanti sul demo, minimi di Binance: `misure_g1/voce11_rapporto.md`), non una causa di perdita nuova.

## 6. Cosa manca, detto chiaro
* Paper e demo **per lato, prezzo, funding e moneta**: non nel repository (pesi dei giorni passati non salvati). Si può avere solo in avanti, salvando ogni sera i pesi (proposta nel rapporto alla sessione).
* Paper F5 per settimana: solo il totale. Demo prima del 9 novembre: regime diverso (280 USDT, eventi), non confrontabile.
* Dopo il 29 novembre la ricerca non ha le liste delle 100 monete: gli ultimi 8 giorni di paper e demo restano senza scomposizione.
* Le serie sono a 200% senza stop; col 300% e con lo stop del conto vero i numeri cambiano di scala, non di famiglia (le prove 158 e 174 hanno mostrato che la leva non cambia la qualità).

## 7. Cosa si capisce (e cosa no)
1. **Il lato venduto è dove si perde**: nei periodi in perdita il prezzo venduto perde circa 3,8 volte quanto il comprato guadagna in G1 (-1.342 contro +357 punti) e 8,6 volte in F5 (-397 contro +46); è il paniere delle monete con funding alto, cioè le più affollate sul rialzo.
2. **Funding e spese non c'entrano** (famiglie F e G: 0%); il funding anzi è positivo anche nei periodi in perdita.
3. **Una moneta sola che fa da sola metà del danno** (A) pesa l'8-10%; ma guardando la moneta venduta peggiore in generale (sezione 3b) i periodi con una moneta venduta oltre +20% al giorno (G1) o +50% a settimana (F5) valgono il 35-42% (G1) e il 43-64% (F5) delle perdite. Le due cure già provate (tetto al 20% del lato, prova 152; uscita per 3 o 7 giorni dopo +20% **a giorno chiuso**, prova 156) non hanno battuto G1; **non è mai stata provata un'uscita durante il giorno o la settimana**.
4. **Il grosso (B + D, 91% per G1, 91% per F5) è il mercato che si muove forte con i due panieri che non si compensano**: non si prevede dal funding, dal giorno prima, dalla perdita di ieri (correlazioni sotto 0,07 per G1; per F5 fino a 0,26 su sole 156 settimane del 2021-2023; script `perdite_moneta_ex_ante.py`) né dalla singola moneta a mezzanotte (rendimento dei 7 giorni prima, agitazione: differenze di ±0,2% al giorno fra quinti, senza ordine). La sola cosa che anticipa la **grandezza** (non il segno) è l'agitazione recente (correlazione 0,25-0,33 con il valore assoluto), ed è già stata provata come freno (prove 42, 155, 173: no).

## 8. F5 giorno per giorno (aggiunta del 7 dicembre: «confrontare G1 e F5 sulla performance giornaliera»)

Misura descrittiva, nessuna variante. Le quantità di F5 restano ferme dal lunedì al lunedì dopo; il guadagno del giorno è la somma su ogni moneta di quantità × variazione del prezzo del giorno (apertura su apertura, come il motore), meno il funding del giorno, meno le spese a limite del lunedì messe tutte sul giorno del ribilancio; il rendimento del giorno è dato sul valore del conto a inizio giorno. Script `perdite_f5_giorni.py`, righe in `perdite_periodi_F5_giorni.csv`, numeri in `perdite_f5_giorni_numeri.json`. Le famiglie sono le stesse di prima (stesse regole, stesso codice).

**Parità**: 2156 giorni in 308 settimane. Il composto dei sette giorni di ogni settimana ridà la settimana delle serie committate (`risultati_capitale_finale/settimane_F5_F5_senza_stop.csv.gz`) con differenza massima **5.7e-16** (tolleranza dichiarata 1e-9; sul motore stesso 4.6e-16).

**F5 giornaliera**: 962 giorni in perdita su 2156 (45%), perdite sommate 985.8 punti (guadagni 1341.8), perdita media 1.02, giorno peggiore -10.16, le 20 peggiori valgono il 12% delle perdite.

### Famiglie di causa (F5 giorno per giorno)
| famiglia | giorni | perdita (punti) | **peso** tutto | peso 2021-2023 | peso 2024-oggi |
|---|---|---|---|---|---|
| A rialzo forte di una moneta venduta | 86 | 95.8 | **10%** | 9% | 10% |
| B rimbalzo del mercato, lato venduto piu' forte | 518 | 597.5 | **61%** | 62% | 59% |
| C monete vendute salgono contro il mercato | 2 | 3.7 | **0%** | 1% | -0% |
| D calo del mercato, lato comprato | 341 | 270.9 | **27%** | 27% | 28% |
| E lato comprato peggio del mercato | 14 | 17.1 | **2%** | 1% | 2% |
| F funding contro | 0 | -0.0 | **-0%** | -0% | -0% |
| G spese | 1 | 0.8 | **0%** | 0% | -0% |

### G1 e F5 sugli stessi giorni (4 gennaio 2021 - 29 novembre 2026)
| | G1 | F5 |
|---|---|---|
| giorni in perdita | 996 su 2156 | 962 su 2156 |
| perdita media (punti) | 0.93 | 1.02 |
| giorno peggiore (punti) | -8.50 | -10.16 |
| perdite sommate (punti) | 925.79 | 985.76 |
| guadagno medio al giorno (punti) | 0.15 | 0.17 |
| deviazione del giorno (punti) | 1.44 | 1.53 |

Giorni in cui **perdono tutte e due**: 774; solo G1: 222; solo F5: 188; nessuna delle due: 972. Correlazione dei rendimenti giornalieri G1-F5: 0.79.

F5 per giorno della settimana (lunedì = giorno del ribilancio con le spese): lun 46% in perdita, media +0.26; mar 44% in perdita, media +0.20; mer 46% in perdita, media +0.16; gio 41% in perdita, media +0.16; ven 44% in perdita, media +0.23; sab 46% in perdita, media +0.08; dom 46% in perdita, media +0.07.

### Le 20 giornate peggiori di F5
Punti di capitale (sul valore del conto a inizio giorno). Colonne come la sezione 4.

| data | netto | prezzo comprato | prezzo venduto | funding | spese | Bitcoin | 100 monete | fam. | monete peggiori |
|---|---|---|---|---|---|---|---|---|---|
| 2021-02-11 | -10.16 | +6.02 | -16.33 | +0.16 | -0.00 | +7.2 | +10.6 | B | IOTAUSDT(V12%,+33%,-5.65);VETUSDT(V10%,+19%,-2.13);ZILUSDT(V13%,+11%,-1.74) |
| 2021-01-30 | -9.33 | +2.49 | -11.95 | +0.13 | -0.00 | +0.1 | +4.2 | A | XRPUSDT(V18%,+57%,-9.72);XLMUSDT(V9%,+12%,-1.02);IOTAUSDT(V21%,+4%,-0.71) |
| 2021-02-21 | -9.09 | +1.31 | -10.44 | +0.04 | -0.00 | +2.8 | +4.6 | B | IOSTUSDT(V9%,+36%,-3.98);NEOUSDT(V12%,+25%,-2.92);ONTUSDT(V11%,+15%,-1.71) |
| 2021-01-06 | -8.14 | +8.71 | -17.04 | +0.19 | -0.00 | +8.3 | +12.4 | A | XLMUSDT(V8%,+78%,-9.82);BTCUSDT(V21%,+8%,-1.77);ETHUSDT(V12%,+10%,-1.36) |
| 2024-03-01 | -7.17 | +4.75 | -11.99 | +0.08 | -0.00 | +2.0 | +6.5 | B | 1000SHIBUSDT(V8%,+34%,-3.62);1000PEPEUSDT(V2%,+46%,-2.26);XEMUSDT(V6%,+13%,-0.82) |
| 2021-02-13 | -6.93 | +9.41 | -16.57 | +0.23 | -0.00 | -0.3 | +9.7 | B | ZILUSDT(V13%,+25%,-5.39);NEOUSDT(V14%,+13%,-2.85);IOTAUSDT(V12%,+6%,-1.69) |
| 2021-02-18 | -6.36 | +1.43 | -7.96 | +0.17 | -0.00 | -1.1 | +4.3 | B | SXPUSDT(V9%,+25%,-2.37);IOTAUSDT(V8%,+15%,-1.25);BANDUSDT(V8%,+9%,-0.65) |
| 2025-04-13 | -5.44 | -11.35 | +5.63 | +0.28 | -0.00 | -1.8 | -6.6 | D | OMUSDT(C6%,-84%,-5.07);EOSUSDT(C3%,-13%,-0.40);1000BONKUSDT(C3%,-9%,-0.38) |
| 2021-01-05 | -5.35 | +0.36 | -5.88 | +0.17 | -0.00 | +6.2 | +3.9 | B | XLMUSDT(V8%,+17%,-1.77);BTCUSDT(V21%,+6%,-1.19);TRXUSDT(C14%,-8%,-1.17) |
| 2021-02-12 | -5.27 | +10.89 | -16.44 | +0.27 | -0.00 | -1.4 | +7.6 | B | VETUSDT(V10%,+28%,-4.10);XTZUSDT(V12%,+22%,-3.20);XLMUSDT(V12%,+16%,-2.27) |
| 2026-08-05 | -5.23 | +1.07 | -6.42 | +0.12 | -0.00 | +0.9 | +2.5 | A | HEIUSDT(V3%,+108%,-5.64);ZBTUSDT(V3%,+18%,-0.43);KITEUSDT(V5%,+5%,-0.26) |
| 2026-04-23 | -5.22 | -0.22 | -5.12 | +0.12 | -0.00 | +0.1 | +2.0 | B | BASUSDT(V2%,+45%,-1.75);HUMAUSDT(V3%,+16%,-0.70);SKYAIUSDT(V2%,+30%,-0.62) |
| 2022-10-29 | -4.80 | +1.62 | -6.43 | +0.01 | -0.00 | +1.0 | +2.8 | B | DOGEUSDT(V4%,+45%,-2.35);HOTUSDT(V5%,+16%,-0.82);THETAUSDT(V5%,+8%,-0.43) |
| 2024-10-14 | -4.62 | +4.75 | -9.44 | +0.11 | -0.03 | +5.1 | +7.4 | B | MEMEUSDT(V3%,+33%,-1.11);BOMEUSDT(V3%,+31%,-1.06);JTOUSDT(V4%,+17%,-0.76) |
| 2026-06-07 | -4.42 | +4.55 | -9.12 | +0.15 | -0.00 | +4.0 | +6.6 | B | SIRENUSDT(V2%,+51%,-2.08);PIPPINUSDT(V7%,+33%,-1.79);BEATUSDT(V2%,+47%,-1.74) |
| 2024-03-09 | -4.12 | +3.41 | -7.67 | +0.15 | -0.00 | +0.3 | +5.2 | B | MKRUSDT(V9%,+16%,-1.32);NMRUSDT(V3%,+33%,-0.97);RNDRUSDT(V4%,+19%,-0.94) |
| 2026-07-16 | -4.04 | -3.18 | -1.02 | +0.15 | -0.00 | -1.4 | -1.0 | D | HOMEUSDT(C2%,-45%,-1.24);KAITOUSDT(V5%,+11%,-0.59);RAVEUSDT(V3%,+12%,-0.44) |
| 2023-12-22 | -3.99 | +1.37 | -5.42 | +0.06 | -0.00 | +0.2 | +3.4 | B | OPUSDT(V4%,+38%,-1.78);ARBUSDT(V5%,+23%,-1.26);SSVUSDT(V4%,+17%,-0.70) |
| 2026-06-06 | -3.78 | -0.60 | -3.32 | +0.14 | -0.00 | -0.3 | +1.3 | B | SKYAIUSDT(V2%,+88%,-1.49);BEATUSDT(V2%,+42%,-1.05);WLDUSDT(C3%,-22%,-0.91) |
| 2024-04-20 | -3.74 | +6.74 | -10.52 | +0.03 | -0.00 | +1.7 | +9.2 | B | LPTUSDT(V4%,+24%,-1.02);FETUSDT(V4%,+18%,-0.62);ARKMUSDT(V3%,+17%,-0.62) |

Famiglie delle 20 peggiori: B 15, A 3, D 2.

### La moneta venduta che corre, in giorni (per la soglia della variante B di F5)
Sulla giornata di F5 la moneta venduta peggiore sopra +20% pesa nel 2021-2023 il 38% delle perdite (netto medio -0.82 nei 135 giorni contro +0.31 negli altri); sopra +15%: 50% (219 giorni, -0.60 contro +0.37). Nel 2024-oggi: +20% 42%, +15% 55%.

### Proposta per una prova successiva (non toccata la prova 179, già in calcolo)
Le famiglie di F5 giorno per giorno (B 61%, D 27%, A 10%) sono quasi uguali a quelle di G1 (64%, 27%, 8%) e i due fanno quasi gli stessi giorni (correlazione 0,79; 774 giorni persi da tutti e due su 2.156). La soglia della variante B di F5 nella prova 179 è **+40% in una settimana dall'apertura del lunedì** (scelta come 15% × √7).
Il giorno dice che la perdita da moneta venduta che corre si forma **dentro la giornata** (soglia +15% in un giorno: 50% delle perdite giornaliere 2021-2023, +20%: 38%). Se la 179 B per F5 non passasse, si può proporre una prova con l'uscita **giornaliera** (+15% dall'apertura di **ogni giorno**, F5 che tiene le quantità ferme ma ricontrolla ogni mezzanotte il prezzo di riferimento); non si sceglie ora nessun numero nuovo, sarebbe lo stesso +15% di G1.

