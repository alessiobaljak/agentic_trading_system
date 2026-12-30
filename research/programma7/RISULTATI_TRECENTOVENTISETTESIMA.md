# Prova 327: il letargo che si rompe

Calcolata il 30 dicembre 2026, solo sul periodo di sviluppo (2021-2024). Regole: `TRECENTOVENTISETTESIMA.md` con «Chiuso prima del calcolo» (commit 6684a6e). La credibilità la valuta il revisore; la promozione la decide il proprietario.

## Riepilogo
* **Non promettente.** Nessuna variante passa l'esame da sola e nessuna passa come compagna, con nessuna delle tre basi.
* Tutte e tre perdono in quattro anni: A con almeno un anno fortemente negativo (2022), B con 2022 e 2023, C azzera il conto il 27 febbraio 2024.
* Nelle 21 settimane in cui F5 perde più del 5%, A e B guadagnano in media; C no.
* Il motivo regge secondo il controllo scritto: il riferimento sulle monete non ferme rende meno della A.
* Il periodo chiuso non è stato toccato. Il rifacimento con i dati pieni del 2022 non scatta: nessuna variante passa e a ogni coppia variante e base mancano almeno due criteri.

## La prova come è scritta (citata, non riformulata) e scala di tempo
* «**In letargo** al giorno d: l'ampiezza dei giorni d−7..d−1 è più piccola di almeno l'80% delle ampiezze delle 180 finestre che finiscono nei giorni da d−181 a d−2 (almeno 90 finestre valide).»
* «ordine d'acquisto a scatto al massimo più alto dei giorni d−n..d−1. Vale solo il giorno d.»
* «**Stop**: M − 2 × A». «**Uscita a tempo**: apertura delle 00:00 del giorno d+14.» «10% del conto per posizione, al massimo 10».
* «**A**: livello a 7 giorni. **B**: livello a 20 giorni. **C**: come A, con una vendita di BTCUSDT di pari valore per ogni posizione.»
* Scala: decisione giornaliera alle 00:00 UTC, esecuzione su candele a 1 ora.

## Implementazione (file, commit)
* `research/programma7/trecentoventisettesima.py`: motore di ordini e stop copiato dalla 325; cambiano universo, segnale, tenuta di 14 giorni e priorità al volume. Non ancora committato: le righe del registro portano il commit delle regole (6684a6e).
* Comando: `python3 -W ignore -m research.programma7.trecentoventisettesima` (seme 305 per il controllo contro il caso).
* Risultati completi: `research/programma7/risultati_trecentoventisettesima/` (`misure.json`, `settimane_*`, `giorni_*`, `operazioni_*`).
* `tests/test_vault.py`: 4 test superati; in più tutte le serie salvate passano `vault.controlla_serie`.

## Varianti provate (numero totale, elenco, percorso del registro)
Tre: A, B, C. Nessuna variante in più. Registro `research/trials/trecentoventisettesima.csv` (tre righe). Il riferimento sulle monete non ferme, il ritardo di un'ora e lo scarto del 2% sono controlli scritti, non varianti.

**Cancello.** A, B e riferimento coincidono esattamente con i numeri scritti. C coincide nel 2021-2023; nel 2024 ha 32 entrate invece di 204 perché il conto si azzera il 27 febbraio (i segnali sono quelli della A).

## Risultati
| Misura | A | B | C |
|---|---|---|---|
| Netto composto 2021-2024 | -32,4% | -18,5% | -100,0% |
| Sharpe su 52 settimane | 0,06 | 0,02 | -1,08 |
| Discesa settimanale | -81,5% | -62,0% | -100,0% |
| Discesa giornaliera | -82,2% | -62,5% | -100,0% |
| Discesa ai prezzi peggiori | -82,6% | -63,5% | -100,0% |
| Settimana peggiore | -15,2% (2022-01-17) | -14,8% (2021-09-06) | -100,0% (2024-02-26) |
| Entrate | 877 | 579 | 705 |
| Netto medio per operazione sul valore | +0,1% | +0,1% | -4,6% |
| Lordo / spese / funding (USDT) | 166 / 105 / 385 | 102 / 78 / 210 | -839 / 191 / -16 |
| Ritardo di un'ora, netto composto | -43,2% | -26,7% | -100,0% |
| Scarto del 2% sugli stop, netto composto | -80,9% | -69,5% | -100,0% |
| t robusto (soglia 3) | 0,12 | 0,05 | -1,76 |
| Probabilità che non sia fortuna (soglia 0,80) | 0,55 | 0,52 | 0,00 |
| Correlazione settimanale con F5 | -0,11 | -0,20 | 0,15 |
| Esposizione massima alle 00:00 (comprato/conto) | 1,11 | 1,04 | 5,26 |

Lordo, spese e funding qui sotto sono in USDT sul conto da 1.000, per anno di entrata. Il netto del conto è per anno solare. La discesa ai prezzi peggiori è misurata dal massimo toccato dall'inizio, non dall'inizio dell'anno.

| Variante e anno | Netto del conto | Lordo | Spese | Funding pagato | Entrate | Durata media (giorni) | Vinte | Vincita media | Perdita media | Uscite | Discesa ai prezzi peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A 2021 | +29,7% | 693 | 45 | 343 | 208 | 8,7 | 46,6% | +20,7% | -13,8% | stop 146, tempo 61, stop entrata 1 | -49,0% |
| A 2022 | -55,1% | -665 | 26 | -19 | 243 | 8,6 | 36,2% | +10,8% | -10,1% | stop 171, tempo 72 | -74,8% |
| A 2023 | +10,6% | 33 | 18 | 19 | 222 | 8,8 | 34,7% | +13,8% | -6,8% | stop 166, tempo 56 | -79,0% |
| A 2024 | +5,1% | 106 | 16 | 42 | 204 | 8,7 | 38,2% | +17,9% | -9,5% | stop 140, tempo 58, fine periodo 6 | -82,6% |
| B 2021 | +15,5% | 365 | 25 | 185 | 140 | 7,7 | 40,7% | +21,7% | -12,1% | stop 113, tempo 25, stop entrata 2 | -33,9% |
| B 2022 | -29,4% | -350 | 20 | -27 | 145 | 7,1 | 35,9% | +12,3% | -10,1% | stop 113, tempo 27, stop entrata 5 | -52,7% |
| B 2023 | -14,5% | -83 | 18 | 14 | 162 | 6,9 | 32,1% | +13,0% | -7,0% | stop 136, tempo 22, stop entrata 4 | -63,5% |
| B 2024 | +16,9% | 170 | 15 | 38 | 132 | 7,0 | 37,1% | +18,4% | -8,3% | stop 116, tempo 14, stop entrata 2 | -59,7% |
| C 2021 | +32,0% | 496 | 84 | 77 | 208 | 8,7 | 39,4% | +20,1% | -10,0% | stop 146, tempo 61, stop entrata 1 | -49,8% |
| C 2022 | -49,5% | -645 | 60 | -56 | 243 | 8,6 | 30,0% | +10,3% | -8,0% | stop 171, tempo 72 | -72,5% |
| C 2023 | -67,2% | -464 | 43 | -30 | 222 | 8,8 | 29,7% | +11,0% | -11,0% | stop 166, tempo 56 | -94,0% |
| C 2024 | -100,0% | -227 | 5 | -7 | 32 | 8,7 | 12,5% | +27,1% | -75,3% | tempo 12, stop 11, rovina 9 | -100,0% |

### Perdite peggiori
| Variante | cinque operazioni peggiori (sul valore della posizione) |
|---|---|
| A | TRBUSDT 2021-04-09 -34,6%; BELUSDT 2021-06-14 -30,0%; RLCUSDT 2021-09-15 -29,8%; BELUSDT 2021-09-15 -29,0%; AKROUSDT 2021-09-15 -28,9% |
| B | FTMUSDT 2021-04-06 -29,0%; ZILUSDT 2021-05-06 -22,9%; KNCUSDT 2021-05-07 -22,1%; ENJUSDT 2021-08-30 -22,1%; WIFUSDT 2024-10-12 -21,9% |
| C | AAVEUSDT 2024-02-23 -157,1%; MAVUSDT 2024-02-26 -152,4%; BAKEUSDT 2024-02-24 -148,0%; GALAUSDT 2024-02-22 -141,8%; CFXUSDT 2024-02-16 -137,5% |

### Controllo 1: ritardo di un'ora
Nella tabella sopra. Il ritardo peggiora A e B; C azzera comunque il conto.

### Controllo 2: il motivo (monete non ferme, regole della A)
Riferimento: netto composto -64,6% (per anno 2021 -11,2%, 2022 -46,4%, 2023 +7,3%, 2024 -30,7%), Sharpe -0,18, 969 entrate. Rende meno della A (-32,4%), quindi per il criterio scritto **il motivo regge**. Entrambi però perdono.

### Controllo 3: contro F5
| Gruppo (settimane) | media A | media B | media C |
|---|---|---|---|
| F5 sotto -5% (21) | +4,3% (positive 57%) | +2,6% (positive 38%) | -3,6% (positive 48%) |
| F5 fra -5% e 0 (57) | -0,3% (positive 33%) | +0,4% (positive 32%) | -1,0% (positive 25%) |
| F5 da 0 in su (130) | -0,5% (positive 38%) | -0,6% (positive 29%) | -1,4% (positive 28%) |

Per anno (numero di settimane: media A / B / C).

| Gruppo | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| F5 sotto -5% | 6: +9,4% / +6,8% / +5,3% | 5: +2,4% / -0,5% / +1,0% | 3: +1,2% / -1,3% / -5,4% | 7: +2,6% / +2,9% / -13,6% |
| F5 fra -5% e 0 | 9: -2,2% / +1,4% / -2,9% | 17: -0,1% / +0,3% / -1,0% | 21: -0,3% / -0,5% / -0,6% | 10: +1,2% / +1,5% / -0,0% |
| F5 da 0 in su | 37: +0,2% / -0,8% / +0,9% | 30: -2,6% / -1,1% / -1,7% | 28: +0,8% / +0,2% / -2,5% | 35: -0,3% / -0,4% / -2,7% |

### Controllo 4: casi
Entrate per anno nella tabella; nessun anno sotto 30 (C nel 2024 è a 32 per l'azzeramento del conto). Ordini con meno di 24 ore disponibili: A 3, B 7, C 1.

### Esame come compagna (80% base, 20% strategia)
| Variante, base | a: Sharpe +0,10 | b: discesa | c: anni negativi | d: meglio di base + Bitcoin | e: contro il caso | Sharpe base / base+Bitcoin / miscela | Discesa base / miscela | Passa |
|---|---|---|---|---|---|---|---|---|
| A, F5 | no | sì | sì | no | no | 2,04 / 2,20 / 2,04 | -40,5% / -30,9% | no |
| A, F5 con la tendenza | no | sì | sì | no | sì | 2,19 / 2,32 / 2,22 | -33,7% / -24,0% | no |
| A, G1 | no | sì | sì | no | no | 1,79 / 1,93 / 1,77 | -43,8% / -34,8% | no |
| B, F5 | no | sì | sì | no | sì | 2,04 / 2,20 / 2,09 | -40,5% / -30,6% | no |
| B, F5 con la tendenza | no | sì | sì | no | sì | 2,19 / 2,32 / 2,22 | -33,7% / -20,9% | no |
| B, G1 | no | sì | sì | no | sì | 1,79 / 1,93 / 1,81 | -43,8% / -34,6% | no |
| C, F5 | no | no | sì | no | no | 2,04 / 2,20 / 1,44 | -40,5% / -60,7% | no |
| C, F5 con la tendenza | no | sì | sì | no | no | 2,19 / 2,32 / 1,84 | -33,7% / -27,0% | no |
| C, G1 | no | no | no | no | no | 1,79 / 1,93 / 1,22 | -43,8% / -64,2% | no |

## Variante migliore e sua sensibilità alle varianti vicine
Nessuna è buona. A ha lo Sharpe più alto da sola (0,06), B perde meno in quattro anni. Fra A (livello a 7 giorni) e B (20 giorni) il segno per anno cambia nel 2023. La copertura con Bitcoin (C) peggiora molto il risultato. Con lo scarto del 2% sugli stop A e B perdono molto di più: il risultato dipende fortemente dal prezzo a cui si esce.

## Anomalie e possibili errori di motore o dati
* **C azzera il conto**: quando il conto scende, ogni posizione vale meno di 100 USDT ma la vendita di Bitcoin resta di 100 (regola «sotto 100 si arrotonda»). La copertura è stata arrotondata 439 volte; il venduto in Bitcoin (almeno 100 per posizione) diventa molto più grande sia del comprato sia del conto; con il conto ormai piccolo, alle 00:00 anche il comprato arriva a 5,26 volte il conto, e il rialzo di Bitcoin di quei giorni porta il conto a zero. È la regola applicata, non un errore di calcolo che io veda. Una borsa vera avrebbe liquidato prima: il motore della prova non modella la liquidazione (come la 325). Le percentuali per operazione della C, sotto -100%, includono la perdita della copertura rapportata al solo valore della moneta.
* Comprato massimo oltre il 100% anche in A (1,11) e B (1,04): il limite è applicato come 10 posti, senza ridurre le posizioni aperte.
* 4 ordini della C saltati perché sotto il minimo.
* Funding stimato: zero USDT nelle operazioni di tutte le varianti.
* Buco del 2022 (backlog P72): si è calcolato con il pannello com'è.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Sono tutte in «Chiuso prima del calcolo» (punti 1-7, che rimandano ai punti 3-11 della 325). In più, nel codice, senza effetto sulle scelte di entrata o uscita:
* La discesa ai prezzi peggiori per anno è misurata dal massimo dall'inizio del conto.
* Il lordo, le spese e il funding per anno sono raggruppati per anno dell'ordine.
* Il riferimento è confrontato con la A, anche quando il verdetto «il motivo regge» è scritto accanto a B e C.
* Cancello della C: giudicato sui segnali (uguali alla A); le entrate mancanti del 2024 vengono dal conto azzerato.
