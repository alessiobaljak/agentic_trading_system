# Prova 056: dopo una giornata molto forte di una valuta si segue per qualche giorno

Calcolata il 2 gennaio 2027, solo sul 2016-2024 (il 2015 serve da storia). Il 2025-2026 non è stato letto.

## Riepilogo
**Esame intero: no** per la versione fissata A (48 coppie, tenuta 5 giorni): netto non positivo, anni in perdita 2016, 2019, 2021, 2022, 2023, t robusto -0,74, probabilità 0,14. Non passa nessuna versione, nessun gruppo, nessuna coppia da sola.
Prima delle spese l'operazione media è positiva (+4,1 punti base), dopo le spese è negativa (-2,7).

## La prova come è scritta
Regole in `REGOLE.md`, letture in `AMBIGUITA.md` (chiuse alle 08:43 UTC, aggiunta alle 08:46, prima di ogni rendimento). Segnale alle 16:00 di New York sul confronto fra 19 valute, entrata il giorno di scambio dopo alle 9:00 di Londra, uscita dopo 5, 1 o 20 giorni di scambio.

## Implementazione
File in `forex/ricerca/prova_056/` (non salvati in git; il salvataggio presente durante il calcolo finale era e6ec4a2a): `motore.py` (segnale e conto), `calcolo.py` (letture, file, registro), `controllo_mano.py`, `controllo_copertura.py`, `controllo_minuti.py`.
Uso: `python3 -m forex.ricerca.prova_056.calcolo`. Il calcolo non ha parti a caso; il seme 56 serve solo a scegliere i casi del controllo a mano.

## Controllo a mano (prima del calcolo intero)
Casi scelti a caso e ricalcolati fuori dalle funzioni di conto (z con i soli prezzi fino al giorno del segnale). Tutti coincidono con il motore.

| Caso | z a mano (base / seconda) | Entrata e uscita (ora di Greenwich) | Spese | Prezzo, punti base | Interessi, punti base |
|---|---|---|---|---|---|
| NZDUSD comprata, segnale 9 ottobre 2020 | 1,682 / -2,029 | 12/10 08:00 (ora legale di Londra), 19/10 08:00 | differenza 2,33; scarto 0,20 + 0,20 | -59,31 | -1,22, mercoledì triplo |
| USDSEK venduta, segnale 11 dicembre 2019 | -1,916 / 2,906 | 12/12 09:00, 19/12 09:00 | differenza 6,01 all'uscita (notizia: banca di Norvegia alle 10:00 di Oslo); scarto 0,20 + 0,60 | -18,90 | -5,10, mercoledì triplo |
| USDMXN comprata, segnale 13 marzo 2023 | -1,952 / -5,994 | 14/3 09:00, 21/3 09:00 | differenza 3,90; scarto 1,00 + 1,00 | -174,50 | -16,28 |

Spostamento di scadenza: AUDUSD venduta, segnali il 17 e il 19 agosto 2021, entrata il 18, uscita il 27 (senza spostamento il 25).
In più: il conto minuto per minuto alle 17:00 coincide con il conto del giorno senza interessi (scarto massimo 0,002% del conto).

## Copertura dei dati
* Giorni di scambio 2.336. Paniere incompleto (meno di 10 valute) in 150 giorni, nessuna valuta in 19.
* Segnali di coppia per anno: 842, 786, 814, 839, 920, 833, 928, **402 (2023)**, 876. Segnali 7.239 in tutto, 2 saltati perché mancava il prezzo delle 9:00; giorni con almeno un segnale 43 su 100.
* **2023**: per il buco noto, il prezzo nella mezz'ora prima delle 16:00 di New York manca spesso; 17 delle 18 valute diverse dal dollaro restano senza z fra 132 e 155 giorni (`copertura_z.csv`). USDTRY resta senza z 136 giorni anche nel 2021.
* EURDKK e USDHKD non hanno nessuna operazione (serie a zero).

## Versioni provate
Tre (A fissata, B, C), su tre gruppi (48, 28, 20), più la A su ogni coppia da sola. Registro `varianti.csv`: 97 righe. Il primo lancio si è interrotto (coppia senza operazioni) dopo aver scritto 24 righe dei gruppi; corretto il solo programma e rilanciato tutto, senza cambiare letture (per questo le righe dei gruppi sono doppie, con una riga «interrotta» in mezzo).

## Risultati per versione (48 coppie, spese di base)
| | A (5 giorni) | B (1 giorno) | C (20 giorni) |
|---|---|---|---|
| Esame | no | no | no |
| Rendimento l'anno | -4,00% | -9,09% | -2,18% |
| Sharpe | -0,27 | -0,56 | -0,34 |
| t robusto | -0,74 | -1,69 | -0,98 |
| Probabilità | 0,14 | 0,02 | 0,09 |
| Discesa più grande | -45,8% | -63,5% | -26,2% |
| Mesi in guadagno su 100 | 40,7 | 34,3 | 38,9 |
| Anni in perdita | 2016, 2019, 2021, 2022, 2023 | 2017-2024 | 2016-2019, 2021-2023 |
| Operazioni (l'anno) | 5.642 (628) | 6.746 (751) | 4.311 (480) |
| Medio per operazione prima delle spese, punti base | +4,14 | +0,93 | +3,87 |
| Medio dopo le spese | -2,65 | -3,67 | -8,46 |
| di cui differenza / scarto / interessi | 3,13 / 0,88 / -2,77 | 3,16 / 0,87 / -0,57 | 3,12 / 0,89 / -8,32 |
| Differenza fra i prezzi, % del conto l'anno | 2,75 | 7,42 | 0,75 |
| Scarto, % l'anno | 0,78 | 2,03 | 0,21 |
| Interessi incassati / pagati, % l'anno | +0,90 / -3,33 | +0,49 / -1,78 | +0,82 / -2,81 |
| Volume, volte il conto l'anno | 88 | 238 | 24 |
| Operazioni ridotte dal limite 4 | 22,6% (2 azzerate) | 54,4% | 0% |
| Segnali che spostano la scadenza | 1.593 | 491 | 2.926 |
| Leva massima all'apertura / alle 17:00 | 4,00 / 4,17 | 4,00 / 4,41 | 2,33 / 2,36 |
| Con differenza doppia: rendimento l'anno | -6,60% | -15,60% | -2,91% |
| Con lira +20 punti: rendimento l'anno | -4,76% | -9,50% | -2,81% |
| Giorno peggiore (alle 17:00) | 5/5/2022 -3,86% | 20/3/2020 -9,66% | 20/3/2020 -2,06% |
| Perdita peggiore dentro il giorno | 9/11/2016 -8,00% | 9/11/2016 -16,98% | 9/11/2016 -3,19% |

La lira non cambia l'esito.

### Gli altri gruppi (accanto)
| Gruppo e versione | Rendimento l'anno | Sharpe | t | Probabilità | Discesa | Mesi su 100 | Anni in perdita | Medio prima / dopo, punti base |
|---|---|---|---|---|---|---|---|---|
| 28 A | -2,61% | -0,25 | -0,67 | 0,18 | -38,8% | 38,0 | 2019, 2021, 2022, 2023 | +1,0 / -3,6 |
| 28 B | -6,34% | -0,48 | -1,44 | 0,04 | -53,8% | 37,0 | 2017-2024 | -0,7 / -3,8 |
| 28 C | -1,61% | -0,39 | -1,16 | 0,08 | -20,2% | 39,8 | 2016, 2017, 2019, 2021-2023 | -1,6 / -10,0 |
| 20 A | -0,58% | -0,05 | -0,13 | 0,31 | -18,9% | 41,7 | 2016, 2018, 2019, 2021, 2023, 2024 | +9,8 / -0,9 |
| 20 B | -4,27% | -0,33 | -0,99 | 0,09 | -34,9% | 32,4 | 2016-2019, 2021, 2023, 2024 | +3,9 / -3,4 |
| 20 C | -0,53% | -0,15 | -0,46 | 0,21 | -10,0% | 39,8 | 2016, 2018, 2019, 2021, 2023, 2024 | +13,8 / -5,6 |

## Per anno (rendimento del conto, %)
| Anno | 48 A | 48 B | 48 C | 28 A | 20 A |
|---|---|---|---|---|---|
| 2016 | -4,59 | +13,68 | -3,77 | +1,20 | -5,12 |
| 2017 | +2,03 | -9,80 | -0,61 | +1,16 | +2,77 |
| 2018 | +3,57 | -10,28 | -2,02 | +5,27 | -1,35 |
| 2019 | -19,68 | -13,67 | -6,41 | -15,28 | -5,67 |
| 2020 | +12,13 | -3,48 | +5,11 | +7,53 | +12,13 |
| 2021 | -14,68 | -12,17 | -5,37 | -8,33 | -6,13 |
| 2022 | -13,06 | -14,75 | -3,79 | -18,58 | +8,54 |
| 2023 | -6,75 | -14,60 | -4,65 | -3,63 | -4,91 |
| 2024 | +10,36 | -13,38 | +2,54 | +11,70 | -3,71 |

## Accanto, senza decidere (48 A)
* Giorni noti: 7 ottobre 2016 +0,81%, 3 gennaio 2019 +0,03%, 5 agosto 2024 +2,05%. Il 15 gennaio 2015 è fuori dal periodo: nessuna posizione.
* Per valuta (punti di conto sommati in 9 anni; ogni coppia conta per tutte e due le sue valute; totale -30,0): JPY +14,8, SEK +1,8, CZK +0,7, SGD +0,5, HKD 0, PLN -0,7, TRY -0,8, AUD -1,2, ZAR -1,2, HUF -1,2, MXN -1,4, DKK -1,6, NOK -3,7, CAD -6,5, CHF -7,8, USD -8,7, NZD -12,9, GBP -14,2, EUR -16,0. Il totale è negativo: la «quota del guadagno da una sola valuta» non si può dare.
* Coppie con una valuta emergente: -4,5 dei -30,0 punti.
* Esposizione netta massima per valuta, in volte il conto: USD 2,57; EUR 1,81; JPY 1,40; AUD, CAD, CHF, GBP, NZD circa 1,1; le altre fino a 0,33.

## Ogni coppia da sola (versione A, 1 volta il conto)
In guadagno 19 su 48 (2 senza operazioni); positiva prima delle spese in media per operazione in 27. Nessuna passa: il minimo di anni in perdita è 2, il t più alto 1,54. Tutte in `per_coppia.csv`.

| Prime cinque | Rendimento l'anno | Ultime cinque | Rendimento l'anno |
|---|---|---|---|
| AUDJPY | +4,03% | EURNOK | -3,47% |
| CADJPY | +1,80% | GBPNZD | -3,44% |
| ZARJPY | +1,69% | NZDCHF | -2,75% |
| USDTRY | +1,48% | GBPAUD | -2,69% |
| AUDCHF | +1,41% | NZDUSD | -2,25% |

## Sensibilità alle versioni vicine
Le tre durate e i tre gruppi perdono tutti. La durata più corta paga più differenza, la più lunga più interessi.

## Anomalie e possibili errori
* 2023 con circa metà dei segnali per il buco dei prezzi (sopra). Gli anni in perdita della A sono anche 2016, 2019, 2021 e 2022.
* Il primo lancio interrotto (sopra).
* Nessun errore trovato negli strumenti comuni. Nessun comando fermato dal blocco.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Che cosa non è verificato
* Nessuna revisione indipendente del programma.
* Prezzi non confrontati con una seconda fonte; nel 2023 i buchi pesano su segnale e valutazione.
* La perdita dentro il giorno usa le chiusure dei minuti (non massimi e minimi) e il prezzo di vendita anche per chi è venduto.
* Il controllo a mano legge la differenza fra i prezzi e lo scarto dalle funzioni comuni.
* L'ora della banca del Giappone in `banche_centrali.csv` è convenzionale (11:00 di Tokyo).
* Nessuna prova con prezzi mescolati o segnale a caso.

## Fatti per la scheda
1. Nel 2023 la variazione fra le 16:00 di New York di due giorni di fila (prezzo nella mezz'ora prima) manca per 17 delle 18 valute contro dollaro in 132-155 giorni: chi ha un segnale a quell'ora nel 2023 ha circa metà dei casi.
2. La decisione della banca di Norvegia (10:00 di Oslo) cade alle 9:00 di Londra: in quei giorni chi scambia a quell'ora paga la spesa delle notizie forti.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-19). Le più pesanti: le durate sono in giorni di scambio; senza prezzo alle 9:00 il segnale è ignorato per intero; lo spostamento di scadenza vale anche nel giorno della scadenza; il paniere è la media delle valute presenti.
