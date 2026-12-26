# Prova 303 (VG): risultati — un lato venduto meno esplosivo per F5 (26 dicembre 2026)

Solo periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024). Il periodo chiuso non è stato letto.

### Riepilogo
* **Secondo l'esame scritto prima nessuna delle due è promettente.** VG-A passa solo il punto 4; VG-B passa i punti 3 e 4.
* Composto, Sharpe e lato venduto sono peggiori di F5 per tutte e due. La differenza in logaritmo sta entro un errore («pari») per entrambe.
* 2 varianti calcolate, nessun ritocco.

### La prova come è scritta, e scala di tempo
Regole `TRECENTOTREESIMA.md` (6623070; «Chiuso prima del calcolo» 5bbb72b). VG-A: «il lato venduto si sceglie con la stessa regola di F5 (quinto con il funding più alto, banda 20/40, pesi secondo l'inverso della volatilità), ma fra le **50** monete più scambiate della settimana invece che fra le 100». VG-B: «ogni peso venduto di F5 si dimezza e l'altra metà del lato (75% del conto) è una vendita del perpetuo del Bitcoin». Scala: settimanale con candele a 1 ora, stop di conto orario.

### Implementazione
`research/programma7/trecentotreesima.py` (non committato; commit di partenza 5bbb72b). Importa dalla 302 controllo dei dati, conto senza stop, giri e classi; motore, stop, spese e funding dalle prove 296 e 257. Uso: `python3 -m research.programma7.trecentotreesima` (seme 303). File in `risultati_trecentotreesima/`.

### Controlli
Parità dei pesi: scarto 0e+00. Cancello 0: 3496 vendite cambiate in 191 settimane, passato; ripiego sul venduto di F5 il 2024-01-22, 2024-01-29, 2024-02-05. F5 ricalcolata coincide con quella della 302 (soglia 1e-9).

### Varianti provate
2: VG-A e VG-B. Registro `research/trials/trecentotreesima.csv` (6 righe: 2 varianti, F5 di riferimento, 3 controlli).

### Risultati
| strategia | composto | 2021 | 2022 | 2023 | 2024 | Sharpe (365) | discesa oraria | giorno peggiore | giorni sotto −4,5% | stop | giri l'anno | spese l'anno | costo medio al giorno | monete comprate / vendute |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 | +2819% | +415% | +58% | +50% | +139% | 2,140 | -43,0% | -16,2% | 25 | 2 | 109,6 | 4,9% | 0,014% | 24,6 / 24,6 |
| VG-A | +1614% | +388% | +46% | +21% | +99% | 1,639 | -63,2% | -21,8% | 55 | 3 | 110,3 | 4,7% | 0,013% | 24,6 / 13,3 |
| VG-B | +1307% | +757% | +6% | +13% | +37% | 1,663 | -44,6% | -14,9% | 29 | 1 | 80,1 | 3,3% | 0,009% | 24,3 / 25,4 |

| punto (contro F5) | VG-A | VG-B |
|---|---|---|
| 1. composto più alto e in almeno 3 anni | **no** | **no** |
| 2. Sharpe non più basso | **no** | **no** |
| 3. discesa entro 3 punti | **no** | sì |
| 4. nessun anno negativo | sì | sì |
| 5. differenza in logaritmo oltre il suo errore | **no** | **no** |
| 6. esame in vigore | **no** | **no** |
| **passa** | **no** | **no** |

| variante | anni in cui batte F5 | differenza in logaritmo | errore | lettura | ricampionamenti a zero o meno | settimana più grande | differenza senza | probabilità | t | regola di prima (non ufficiale) |
|---|---|---|---|---|---|---|---|---|---|---|
| VG-A | 0 | -0,532 | 0,539 | pari | 84% | 2024-02-26: -0,342 | -0,190 | 0,473 | 2,66 | 0,241 |
| VG-B | 1 | -0,730 | 0,850 | pari | 82% | 2021-02-08: 0,384 | -1,114 | 0,463 | 2,46 | 0,191 |

Mazzo dell'esame: 753 serie, 251 famiglie, 196 in V.

#### Settimane secondo il Bitcoin (lunedì-domenica; descrittivo, non decide)
Lati dal conto a tavolino senza stop e con spese a mercato, in punti di conto.

| classe | strategia | settimane | media | mediana | quota in guadagno | lato comprato (media) | lato venduto (media) |
|---|---|---|---|---|---|---|---|
| BTC oltre +5% | F5 | 52 | +1,33% | +1,31% | 63% | +19,35% | -18,03% |
| BTC oltre +5% | VG-A | 52 | +0,77% | +2,08% | 63% | +19,35% | -18,93% |
| BTC oltre +5% | VG-B | 52 | +1,96% | +1,82% | 62% | +18,87% | -16,91% |
| BTC da 0 a +5% | F5 | 55 | +1,47% | +1,22% | 55% | +6,64% | -5,19% |
| BTC da 0 a +5% | VG-A | 55 | +2,03% | +1,50% | 58% | +6,64% | -4,75% |
| BTC da 0 a +5% | VG-B | 55 | +2,58% | +0,56% | 55% | +6,58% | -4,01% |
| BTC da -5% a 0 | F5 | 61 | +0,98% | +0,65% | 56% | -3,32% | +4,36% |
| BTC da -5% a 0 | VG-A | 61 | +1,06% | +1,72% | 61% | -3,32% | +4,56% |
| BTC da -5% a 0 | VG-B | 61 | +0,36% | -0,21% | 46% | -3,23% | +3,60% |
| BTC sotto -5% | F5 | 40 | +4,35% | +3,53% | 80% | -18,57% | +22,92% |
| BTC sotto -5% | VG-A | 40 | +3,41% | +1,65% | 62% | -18,57% | +21,98% |
| BTC sotto -5% | VG-B | 40 | +1,22% | +0,33% | 52% | -18,06% | +19,26% |

Sopra +5% la media di VG-A è più bassa di F5 (mediana più alta, quota in guadagno uguale); la media di VG-B è più alta (quota in guadagno 62% contro 63%).

#### I due lati e il funding (somme sulle 208 settimane, senza stop, non composte)
| strategia | lato comprato: somma 4 anni | lato venduto: somma 4 anni | funding comprato incassato / pagato | funding venduto incassato / pagato |
|---|---|---|---|---|
| F5 | +426% | -40% | 69% / 68% | 129% / 7% |
| VG-A | +426% | -88% | 69% / 68% | 128% / 7% |
| VG-B | +423% | -111% | 69% / 64% | 102% / 4% |

#### La perdita più grande fatta da una sola moneta venduta in una settimana
| strategia | moneta | lunedì | perdita sul conto | peso venduto | prezzo | funding della moneta | stop in quella settimana |
|---|---|---|---|---|---|---|---|
| F5 | IOTAUSDT | 2021-02-08 | -26,3% | 17,9% | +152,3% | +5,4% | sì |
| VG-A | 1000SHIBUSDT | 2024-02-26 | -30,3% | 28,0% | +109,4% | +0,9% | sì |
| VG-B (con Bitcoin) | BTCUSDT | 2023-03-13 | -20,2% | 75,0% | +27,2% | +0,3% | no |
| VG-B senza Bitcoin | XRPUSDT | 2021-01-25 | -10,7% | 13,4% | +81,1% | +1,4% | no |

#### Stop
| strategia | date e ora degli stop |
|---|---|
| F5 | 2021-02-13 (3), 2024-01-12 (14) |
| VG-A | 2021-02-13 (3), 2023-12-31 (18), 2024-03-02 (0) |
| VG-B | 2024-04-13 (13) |

#### Le 10 settimane che fanno più differenza
**VG-A contro F5**

| lunedì | Bitcoin | VG-A | F5 | differenza |
|---|---|---|---|---|
| 2024-02-26 | +22,0% | -44,6% | -22,0% | -22,6% |
| 2023-12-25 | -1,6% | -13,3% | +0,7% | -14,0% |
| 2021-08-16 | +4,8% | +8,0% | -5,8% | +13,7% |
| 2021-12-20 | +8,8% | -22,2% | -9,1% | -13,2% |
| 2021-08-30 | +6,2% | +18,2% | +9,5% | +8,7% |
| 2022-10-24 | +5,4% | -16,9% | -8,4% | -8,4% |
| 2024-09-02 | -4,2% | -2,0% | -10,4% | +8,4% |
| 2023-09-04 | -0,5% | +5,5% | -2,8% | +8,3% |
| 2022-06-13 | -22,6% | -0,0% | -8,2% | +8,1% |
| 2022-11-21 | +0,9% | +6,3% | -1,1% | +7,4% |

**VG-B contro F5**

| lunedì | Bitcoin | VG-B | F5 | differenza |
|---|---|---|---|---|
| 2021-02-08 | +25,2% | +6,6% | -27,4% | +34,0% |
| 2023-06-05 | -4,4% | -4,0% | +11,7% | -15,7% |
| 2021-05-17 | -25,4% | -16,9% | -1,3% | -15,7% |
| 2024-04-08 | -5,4% | -3,2% | +12,4% | -15,6% |
| 2022-06-13 | -22,6% | +6,4% | -8,2% | +14,6% |
| 2024-12-09 | +3,2% | +0,4% | +14,2% | -13,8% |
| 2021-08-09 | +7,3% | +5,9% | -7,5% | +13,4% |
| 2022-05-09 | -8,0% | -15,9% | -2,5% | -13,4% |
| 2024-12-16 | -8,9% | -6,0% | +7,4% | -13,3% |
| 2021-06-07 | +8,9% | -21,5% | -9,2% | -12,3% |

### Variante migliore e sensibilità alle vicine
Nessuna passa. Le due non hanno varianti vicine (nessuna soglia da muovere oltre quelle fissate).

### Anomalie, cose che non tornano, limiti
* **«Meno esplosivo» non si vede in VG-A**: con 13 vendite in mediana contro 26 la perdita peggiore di una moneta è -30,3% contro -26,3% di F5, il giorno peggiore -21,8% contro -16,2%, la discesa -63,2% contro -43,0%.
* In VG-B la moneta più pericolosa diventa il Bitcoin stesso, perché pesa il 75% del conto.
* VG-B batte F5 solo nel 2021; negli altri tre anni rende molto meno. La differenza senza la sua settimana più grande (che è a favore) è peggiore.
* La differenza di VG-A è fatta per buona parte da una settimana (26 febbraio 2024).
* «Pari» secondo la regola, con composti molto più bassi: l'errore è grande, la prova non distingue bene.
* **Minimo d'ordine non simulato** (nemmeno per F5): con 1.000 USDT, in VG-B 97 cambi di peso del Bitcoin su 117 starebbero sotto i 100 USDT di Binance (conteggio della verifica).
* Nessun possibile errore di motore o di dati trovato in questa prova.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Le 13 di `verifica_trecentotreesima.md`, accettate. In più, nel calcolo: la perdita di una sola moneta non comprende le spese; nella settimana di uno stop il funding è in proporzione alle ore, come nel motore.
