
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
