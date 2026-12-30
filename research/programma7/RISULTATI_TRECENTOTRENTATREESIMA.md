# Prova 333: la tendenza del rapporto Ether / Bitcoin, risultati

Calcolata il 30 dicembre 2026. Solo 2021-2024 e 2018-2020; nessun dato dal 2025. Le percentuali sono sul conto.

### Riepilogo

**Non promettente.** Nessuna delle tre versioni passa l'esame da sola e nessuna passa come compagna di F5, di F5 con la tendenza o di G1. Sul 2021-2024 il netto è negativo per tutte (A -2,1%, B -23,8%, C -1,6%) e nelle 21 settimane in cui F5 perde più del 5% tutte perdono in media (A -2,11%, B -1,46%, C -1,64% a settimana). Il 2018-2020 è positivo (A +52,9%, B +81,3%, C +142,9% con i costi di allora), ma nel 2023 e nel 2024 le tre versioni perdono. Il periodo chiuso non va aperto.

### La prova come è scritta, e scala di tempo

> ## Segnale
> `r(d) = logaritmo(chiusura Ether / chiusura Bitcoin)` del giorno d (chiusura alle 00:00 UTC). La posizione `p` vale +1 (comprato Ether, venduto Bitcoin), -1 (il contrario) o una frazione. Si usa solo la storia fino a d.
>
> Tre varianti fisse:
> * **A, 4 settimane, decisa il lunedì**: `p = segno(r(domenica) - r(28 giorni prima))`, decisa sulla chiusura della domenica e tenuta fino alla successiva. Perché: 4 settimane è l'orizzonte del momento di Liu e Tsyvinski; una decisione a settimana spende poco.
> * **B, più orizzonti, ogni giorno**: `p = media dei segni di r(d) - r(d-k)` per k = 10, 20, 40, 80 giorni (vale -1, -0,5, 0, 0,5 o 1). Perché: non si sceglie un solo orizzonte; 10-80 raddoppiando copre da due settimane a tre mesi.
> * **C, rottura a 20 giorni**: `p = +1` se r(d) supera il massimo delle 20 chiusure precedenti (d escluso), `-1` se scende sotto il minimo; altrimenti resta com'era. Perché: la rottura a 20 giorni delle «tartarughe», regola pubblica e senza scelte nostre; entra una volta e cambia poco.

> ## Esecuzione, capitale, costi
> * Ordine a mercato all'apertura del giorno d+1. Gambe: **50% del conto ciascuna** quando |p| = 1 (esposizione totale 100%), in proporzione a |p| altrimenti.
> * Le gambe si riportano al peso ogni lunedì e a ogni cambio di `p`; fra un cambio e l'altro restano le quantità.
> * Conto da **1.000 USDT**, minimo d'ordine 100 USDT sul contratto Bitcoin e 20 sull'Ether (il ricercatore controlla i valori di Binance e li scrive). Un aggiustamento sotto il minimo si salta, non si arrotonda in su, e si conta. Un'apertura si fa sulle due gambe o su nessuna.
> * Costi: 0,05% a mercato, scarto 0,01% (tutte e due sono fra le monete con lo scarto basso), funding vero per giorno (chi è comprato paga il positivo). Nel 2018-2020 a pronti non c'è funding né vendita allo scoperto vera: stessi costi, funding zero, e accanto il conto con i costi «di allora»
>   della 332 (0,10% e 0,05% di scarto); si dice che è un controllo del segnale, non di un conto che si poteva fare.

> ## Esame
> * Da sola: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, serie settimanale 2021-2024 (lunedì-domenica). Netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80.
> * Come compagna: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`. Si riporta il rendimento medio nelle settimane in cui F5 perde più del 5%, perde meno del 5% e nelle altre.
> * Il 2018-2020 non entra nell'esame: **prima di proporre il periodo chiuso** la variante promossa deve avere netto positivo sul 2018-2020. Il 2025-2026 resta chiuso.

Valgono anche i dieci punti di «Chiuso prima del calcolo» del file di regole. Scala: un giorno (segnale alla chiusura, ordine all'apertura del giorno dopo).

### Implementazione

`research/programma7/trecentotrentatreesima.py` (non ancora committato); regole al commit cb67c67. Uso: `python3 -W ignore -m research.programma7.trecentotrentatreesima` (17 secondi). Seme 378. Risultati in `research/programma7/risultati_trecentotrentatreesima/`.

Controlli del programma: la tabella dei casi torna esatta; il rapporto a pronti coincide con la coppia Ether/Bitcoin (scarto massimo 2 su 10 alla sedicesima); un secondo conto scritto a parte per la versione A rifà il netto 2021-2024 (-2,08% contro -2,1%); `tests/test_vault.py` passa e le serie salvate finiscono entro il 2024.

### Varianti provate

Tre (A, B, C), tutte quelle previste. Registro: `research/trials/trecentotrentatreesima.csv`.

### Risultati

2018-2020: mercato a pronti, costi di allora, funding zero. 2021-2024: perpetui, costi normali. Spese e funding con il segno sul conto (negativo = costo). L'anno è quello del lunedì della settimana; le operazioni per anno di entrata.


**Versione A**

| anno | netto | lordo | spese | funding | operazioni | cambi | durata media (giorni) | quota vinte | vincita / perdita media | calo massimo | peggior giorno / settimana | Sharpe (52 settimane) | senza le 5 giornate migliori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | +61.7 | +65.0 | -3.3 | -0.0 | 9 | 9 | 44 | 44% | +21.2 / -5.6 | -28.6 | -9.2 / -16.3 | 1,49 | +26.7 |
| 2019 | -7.9 | -4.1 | -3.8 | -0.0 | 11 | 11 | 32 | 45% | +3.9 / -3.6 | -22.5 | -7.0 / -10.5 | -0,34 | -24.5 |
| 2020 | -0.9 | +3.2 | -4.1 | -0.0 | 12 | 12 | 29 | 50% | +6.2 / -5.8 | -27.7 | -6.0 / -8.1 | -0,04 | -22.8 |
| totale 2018-2020 | +52.9 | +64.1 | -11.2 | -0.0 | 32 | 32 | 34 | 47% | +9.4 / -5.0 | -40.8 | -9.2 / -16.3 | 0,57 | +17.0 |
| 2021 | +17.2 | +19.3 | -1.6 | -0.5 | 12 | 11 | 30 | 42% | +9.5 / -4.3 | -20.9 | -6.2 / -9.2 | 0,48 | -14.4 |
| 2022 | +35.6 | +36.5 | -1.5 | +0.6 | 11 | 11 | 34 | 64% | +6.0 / -2.0 | -6.9 | -3.4 / -5.8 | 1,87 | +17.1 |
| 2023 | -18.4 | -16.3 | -2.3 | +0.1 | 18 | 18 | 21 | 22% | +2.6 / -2.3 | -21.5 | -4.5 / -7.3 | -1,46 | -30.1 |
| 2024 | -36.4 | -34.6 | -2.3 | +0.5 | 17 | 17 | 21 | 29% | +4.2 / -4.4 | -35.8 | -6.0 / -11.0 | -1,57 | -48.3 |
| totale 2021-2024 | -2.1 | +4.8 | -7.6 | +0.7 | 58 | 57 | 25 | 36% | +5.8 / -3.3 | -46.6 | -6.2 / -11.0 | -0,02 | -34.0 |

2018-2020: capitale finale 1473 USDT; spese medie per operazione 0.35%; uscite inversione 31, fine periodo 1; perdite peggiori 2018-11-26 - 2018-12-24 -12.9%; 2020-11-30 - 2020-12-21 -9.7%; 2020-04-20 - 2020-05-11 -8.9%; aggiustamenti saltati per il minimo 127, aperture saltate 0; esposizione massima 147% del conto.

2021-2024: capitale finale 871 USDT; spese medie per operazione 0.13%; uscite inversione 57, fine periodo 1; perdite peggiori 2024-05-06 - 2024-05-27 -8.8%; 2024-02-12 - 2024-02-26 -7.9%; 2024-11-11 - 2024-11-18 -7.7%; aggiustamenti saltati per il minimo 180, aperture saltate 0; esposizione massima 132% del conto.

2018-2020 con i costi normali: +59.0% (2018 +63.3, 2019 -5.9, 2020 +1.5).

**Versione B**

| anno | netto | lordo | spese | funding | operazioni | cambi | durata media (giorni) | quota vinte | vincita / perdita media | calo massimo | peggior giorno / settimana | Sharpe (52 settimane) | senza le 5 giornate migliori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | +61.9 | +68.6 | -6.6 | -0.0 | 20 | 78 | 16 | 55% | +6.2 / -1.1 | -8.2 | -5.6 / -4.2 | 2,24 | +30.1 |
| 2019 | +6.8 | +14.0 | -7.1 | -0.0 | 25 | 89 | 11 | 28% | +3.5 / -0.7 | -10.4 | -6.9 / -7.9 | 0,42 | -7.5 |
| 2020 | +12.5 | +19.9 | -7.4 | -0.0 | 25 | 84 | 11 | 24% | +6.0 / -1.2 | -12.7 | -4.8 / -4.5 | 0,64 | -8.8 |
| totale 2018-2020 | +81.3 | +102.4 | -21.1 | -0.0 | 70 | 251 | 13 | 34% | +5.4 / -1.0 | -12.7 | -6.9 / -7.9 | 1,24 | +48.4 |
| 2021 | +0.9 | +6.1 | -3.6 | -1.6 | 34 | 105 | 8 | 26% | +4.3 / -1.5 | -23.6 | -6.2 / -7.4 | 0,03 | -28.3 |
| 2022 | -4.1 | -0.6 | -3.8 | +0.2 | 35 | 117 | 8 | 23% | +2.2 / -0.8 | -13.4 | -3.6 / -6.3 | -0,32 | -17.7 |
| 2023 | -9.8 | -5.4 | -4.5 | +0.1 | 42 | 128 | 7 | 26% | +0.8 / -0.6 | -11.6 | -3.2 / -2.2 | -1,08 | -18.1 |
| 2024 | -10.8 | -7.4 | -3.6 | +0.3 | 31 | 102 | 10 | 13% | +1.6 / -0.7 | -14.1 | -5.8 / -5.3 | -0,79 | -20.1 |
| totale 2021-2024 | -23.8 | -7.4 | -15.4 | -1.0 | 142 | 452 | 8 | 23% | +2.2 / -0.9 | -41.8 | -6.2 / -7.4 | -0,34 | -53.0 |

2018-2020: capitale finale 2101 USDT; spese medie per operazione 0.30%; uscite piatto 67, inversione 2, fine periodo 1; perdite peggiori 2020-03-07 - 2020-03-09 -3.6%; 2020-01-08 - 2020-01-15 -2.6%; 2020-09-11 - 2020-09-17 -2.3%; aggiustamenti saltati per il minimo 122, aperture saltate 0; esposizione massima 117% del conto.

2021-2024: capitale finale 743 USDT; spese medie per operazione 0.11%; uscite piatto 119, inversione 22, fine periodo 1; perdite peggiori 2021-06-01 - 2021-06-14 -5.8%; 2024-05-07 - 2024-05-21 -4.2%; 2021-01-05 - 2021-01-09 -4.0%; aggiustamenti saltati per il minimo 208, aperture saltate 0; esposizione massima 124% del conto.

2018-2020 con i costi normali: +93.7% (2018 +65.9, 2019 +11.0, 2020 +16.7).

**Versione C**

| anno | netto | lordo | spese | funding | operazioni | cambi | durata media (giorni) | quota vinte | vincita / perdita media | calo massimo | peggior giorno / settimana | Sharpe (52 settimane) | senza le 5 giornate migliori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | +106.7 | +109.3 | -2.6 | -0.0 | 7 | 6 | 55 | 71% | +22.2 / -2.0 | -8.0 | -5.6 / -4.6 | 3,11 | +71.0 |
| 2019 | -4.4 | -0.7 | -3.7 | -0.0 | 11 | 11 | 32 | 27% | +9.1 / -3.3 | -24.9 | -7.0 / -16.6 | -0,17 | -21.3 |
| 2020 | +40.6 | +44.2 | -3.6 | -0.0 | 10 | 10 | 36 | 60% | +8.5 / -2.2 | -10.6 | -6.0 / -7.0 | 1,67 | +17.4 |
| totale 2018-2020 | +142.9 | +152.8 | -9.9 | -0.0 | 28 | 27 | 39 | 50% | +13.5 / -2.8 | -24.9 | -7.0 / -16.6 | 1,64 | +106.2 |
| 2021 | +39.4 | +42.6 | -1.5 | -1.7 | 11 | 10 | 40 | 64% | +9.3 / -4.9 | -22.3 | -6.2 / -8.0 | 1,12 | +7.3 |
| 2022 | +18.1 | +19.2 | -1.3 | +0.2 | 10 | 10 | 29 | 50% | +5.8 / -3.3 | -11.8 | -3.5 / -4.4 | 1,08 | -0.2 |
| 2023 | -20.6 | -18.9 | -1.9 | +0.2 | 15 | 15 | 25 | 20% | +2.1 / -2.5 | -19.4 | -4.5 / -7.1 | -1,43 | -29.3 |
| 2024 | -38.5 | -36.8 | -2.0 | +0.2 | 15 | 15 | 24 | 27% | +2.7 / -4.1 | -33.5 | -5.5 / -9.2 | -1,91 | -50.6 |
| totale 2021-2024 | -1.6 | +6.2 | -6.6 | -1.2 | 51 | 50 | 29 | 37% | +5.9 / -3.5 | -52.5 | -6.2 / -9.2 | -0,02 | -33.7 |

2018-2020: capitale finale 3670 USDT; spese medie per operazione 0.35%; uscite inversione 27, fine periodo 1; perdite peggiori 2019-05-17 - 2019-06-10 -5.6%; 2020-10-13 - 2020-10-21 -4.3%; 2019-06-13 - 2019-06-17 -4.1%; aggiustamenti saltati per il minimo 141, aperture saltate 0; esposizione massima 136% del conto.

2021-2024: capitale finale 884 USDT; spese medie per operazione 0.13%; uscite inversione 50, fine periodo 1; perdite peggiori 2024-11-10 - 2024-11-16 -10.1%; 2024-11-16 - 2024-12-05 -7.0%; 2022-08-29 - 2022-09-06 -6.1%; aggiustamenti saltati per il minimo 256, aperture saltate 0; esposizione massima 129% del conto.

2018-2020 con i costi normali: +148.9% (2018 +108.3, 2019 -2.1, 2020 +42.7).

**Controlli scritti prima** (netto della somma delle settimane)

| versione | periodo | netto | un giorno di ritardo | solo Bitcoin (netto, Sharpe) | solo Ether (netto, Sharpe) | il rapporto fa meglio di entrambe | spostamenti a caso: percentile del netto vero (5%-95% dei casi) |
|---|---|---|---|---|---|---|---|
| A | 2018-2020 | +52.9 | +43.4 | +99.2, 0,44 | +194.8, 0,64 | no | 77.0 (-101.7 / +133.7) |
| A | 2021-2024 | -2.1 | +31.7 | +286.6, 1,21 | +223.5, 0,74 | no | 34.5 (-68.0 / +115.3) |
| B | 2018-2020 | +81.3 | +76.6 | +176.6, 1,08 | +173.0, 0,77 | sì | 91.5 (-79.4 / +106.1) |
| B | 2021-2024 | -23.8 | -27.8 | +96.2, 0,52 | +12.0, 0,05 | no | 17.5 (-44.6 / +89.9) |
| C | 2018-2020 | +142.9 | +123.2 | +267.2, 1,21 | +393.8, 1,35 | sì | 96.0 (-105.4 / +132.0) |
| C | 2021-2024 | -1.6 | +0.8 | +26.4, 0,11 | -4.9, -0,02 | no | 34.5 (-70.4 / +125.2) |

**Ai prezzi peggiori della giornata, 2021-2024** (comprata al minimo, venduta al massimo: i due estremi non capitano per forza insieme)

| versione | peggior giorno | peggior settimana | calo massimo | minimo del capitale rispetto all'esposizione |
|---|---|---|---|---|
| A | -28.1 (2021-05-19) | -27.4 | -50.1 | 69% |
| B | -28.1 (2021-05-19) | -27.4 | -46.0 | 77% |
| C | -28.1 (2021-05-19) | -27.4 | -54.8 | 73% |

Nessuna liquidazione: il capitale resta sempre almeno al 69% dell'esposizione. Nel 2018-2020 questo conto non si calcola (i massimi e i minimi del pannello non sono veri).

**Esame da sola (2021-2024)**

| versione | netto | t robusto | probabilità che non sia fortuna | ogni anno positivo | esito |
|---|---|---|---|---|---|
| A | -2.1 | -0,04 | 0,48 | no | non promettente |
| B | -23.8 | -0,68 | 0,26 | no | non promettente |
| C | -1.6 | -0,03 | 0,49 | no | non promettente |

**Tre gruppi di settimane di F5** (rendimento medio della versione, % a settimana)

| versione | F5 sotto -5% (21 settimane) | da -5% a 0 (57) | da 0 in su (130) |
|---|---|---|---|
| A | -2.11 | +0.20 | +0.24 |
| B | -1.46 | -0.39 | +0.22 |
| C | -1.64 | -0.16 | +0.32 |

Il primo gruppo è negativo per tutte: come compagna è un no in ogni caso.

**Come compagna (80% base, 20% versione)**. Criteri: a) Sharpe almeno 0,10 sopra la base; b) calo non peggiore; c) non più anni negativi; d) meglio della base con il 20% di Bitcoin; e) meglio del caso.

| versione | base | a | b | c | d | e | Sharpe base / con 20% Bitcoin / miscela | calo base / miscela | correlazione | passa |
|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | no | sì | sì | no | no | 2,04 / 2,20 / 1,97 | -40.5 / -37.1 | 0,20 | no |
| A | F5 con la tendenza | no | sì | sì | no | no | 2,19 / 2,32 / 2,15 | -33.7 / -27.2 | 0,11 | no |
| A | G1 | no | sì | sì | no | no | 1,79 / 1,93 / 1,74 | -43.8 / -40.2 | 0,14 | no |
| B | F5 | no | sì | sì | no | no | 2,04 / 2,20 / 1,96 | -40.5 / -34.6 | 0,24 | no |
| B | F5 con la tendenza | no | sì | sì | no | no | 2,19 / 2,32 / 2,13 | -33.7 / -27.7 | 0,15 | no |
| B | G1 | no | sì | sì | no | no | 1,79 / 1,93 / 1,72 | -43.8 / -37.9 | 0,23 | no |
| C | F5 | no | sì | sì | no | no | 2,04 / 2,20 / 1,97 | -40.5 / -36.0 | 0,23 | no |
| C | F5 con la tendenza | no | sì | sì | no | no | 2,19 / 2,32 / 2,15 | -33.7 / -26.6 | 0,13 | no |
| C | G1 | no | sì | sì | no | no | 1,79 / 1,93 / 1,74 | -43.8 / -39.2 | 0,17 | no |

### Variante migliore e sensibilità alle vicine
Non c'è una variante che passa. La meno lontana sul 2021-2024 è la C (-1,6%), di poco sopra la A (-2,1%); la B fa peggio (-23,8%). Le tre hanno la stessa forma: bene nel 2018 e nel 2021, male nel 2023 e nel 2024. Con un giorno di ritardo la A passa da -2,1% a +31,7% e la C da -1,6% a +0,8%: il netto dipende molto dal giorno di esecuzione. Sul 2021-2024 le tre stanno al 34,5, 17,5 e 34,5 percentile degli spostamenti a caso (A, B, C): il momento scelto non si distingue dal caso.

### Anomalie e possibili errori di motore o dati
* Nessun errore trovato; nessun buco nelle serie di Bitcoin ed Ether. Il buco del 2022 non tocca la strategia e, poiché nessuna versione passa né manca un solo criterio, non si rifà niente.
* Con 1.000 USDT il minimo di 100 USDT su Bitcoin fa saltare molti riporti del lunedì; fra un cambio e l'altro l'esposizione arriva fino al 147% del conto (2018-2020) e al 131% (2021-2024) invece del 100%. Nella versione A, senza nessun minimo il netto 2021-2024 sarebbe -3,0% (controllo del programma, non una variante): il verdetto non cambia.
* Le regole scrivono 100 USDT di minimo su Bitcoin; il file dei filtri di Binance del 6 novembre dice 50. Usato 100.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Oltre ai dieci punti chiusi prima del calcolo:
1. Nelle tabelle per anno, giorni e settimane stanno nell'anno del lunedì; le operazioni nell'anno di entrata; il loro netto è in quota del capitale all'entrata.
2. «Cambi» contati nel giorno di esecuzione, compreso il primo giorno se il segnale differisce da quello del giorno prima.
3. In un'inversione le spese si dividono in proporzione fra l'operazione che chiude e quella che apre.
4. Il minimo di aperture e inversioni si confronta con la dimensione dell'ordine (la differenza da comprare o vendere) su ogni gamba; un aggiustamento saltato si ritenta al lunedì o al cambio dopo.
5. «Spese medie per operazione» = somma delle spese sul conto divisa per il numero di operazioni.
6. Calo massimo sulla serie settimanale.
7. «Passa come compagna» = i cinque criteri e media positiva nel primo gruppo di settimane di F5.
