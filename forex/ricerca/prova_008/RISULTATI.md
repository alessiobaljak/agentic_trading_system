# Prova 008: la tendenza di inflazione e disoccupazione fra dieci valute. Risultati 2016-2024

Calcolo del 1° gennaio 2027. Solo dati fino al 31 dicembre 2024. Il periodo 2025-2026 non è stato aperto.

## Riepilogo
Versione A (quella che decide): **esame intero: no** (netto non positivo; anni in perdita 2016, 2017, 2018, 2019, 2023, 2024; t robusto -0,63 sotto 3; probabilità 0,13 sotto 0,80).

| Condizione scritta prima | Richiesto | Misurato (A) | Esito |
|---|---|---|---|
| Guadagno netto dopo le spese | positivo | -27,3% in nove anni (-3,48% l'anno); 10.000 $ diventano 7.273 $ | no |
| Nessun anno in perdita | 0 anni | 6 anni: 2016, 2017, 2018, 2019, 2023, 2024 | no |
| t robusto | almeno 3 | -0,63 | no |
| Probabilità che non sia fortuna (tre versioni) | almeno 0,80 | 0,13 | no |

## La prova come è scritta
Vedi `REGOLE.md` (non modificato). Nove valute contro il dollaro, segnale mensile da inflazione e disoccupazione (finestre di 1, 3, 6, 12 mesi), scambio il primo giorno del mese alle 10:00 di New York, posizioni per 4 volte il conto.

## Implementazione
Programmi (non ancora salvati in git; regole al commit 5f9017c0): `scarica_macro.py` (dati economici; rifatto due volte dà file identici), `calcola.py` (segnale, conto, registro), `controllo_mano.py`. Dati in `forex/ricerca/dati/p008/` (4 MB). Letture chiuse prima dei rendimenti: `AMBIGUITA.md`. Seme 8 (serve solo a scegliere le tre operazioni del controllo).

## Controllo a mano di tre operazioni (fatto prima del calcolo intero)
Scelte a caso; rifatte dai file grezzi dei prezzi e dalla tabella dei tassi, poi confrontate col conto partendo da 10.000 $. I prezzi letti sono in `dati/p008/controllo_mano.csv` (fuori dal repository).

| Coppia, lato | Entrata e uscita (ora di Greenwich) | Quota del conto | Variazione della coppia | Differenza intera e scarto | Costo di entrata (per 3) a mano / conto | Notti | Cambio a mano / conto | Interessi a mano / conto |
|---|---|---|---|---|---|---|---|---|
| dollaro-yen comprata | 2 mag 2022 14:00 - 1 giu 2022 14:00 | 0,636 | -0,60% | 0,0155% e 0,002% | 1,861 / 1,861 $ | 30 | -38,24 / -38,24 $ | 0,67 / 0,67 $ |
| dollaro-corona norvegese comprata | 1 feb 2018 15:00 - 1 mar 2018 15:00 | 0,621 | +2,91% | 0,0320% e 0,002% | 3,357 / 3,357 $ | 28 | 175,39 / 175,39 $ | 0,59 / 0,59 $ |
| dollaro-yen comprata | 3 lug 2017 14:00 - 1 ago 2017 14:00 | 0,358 | -2,58% | 0,0152% e 0,002% | 1,028 / 1,028 $ | 29 | -94,61 / -94,61 $ | 1,38 / 1,38 $ |

Rifatto a mano anche un dato del segnale (luglio 2017 usa aprile 2017: inflazione e disoccupazione di Giappone e Stati Uniti coincidono).

## Versioni provate
Tre dichiarate (A, B, C), più le stesse con differenza doppia (richiesta dalle regole) e un controllo di lettura (`A_alla_lettera`, disoccupazione britannica col ritardo m+3 scritto nelle regole). Sette righe in `varianti.csv`, nessun errore. La probabilità conta le tre versioni A, B, C.

| Versione | Netto in 9 anni | L'anno | Sharpe | t robusto | Probabilità | Discesa più grande | Ordini | Anni in perdita |
|---|---|---|---|---|---|---|---|---|
| **A insieme (decide)** | -27,3% | -3,48% | -0,21 | -0,63 | 0,13 | -35,1% | 955 | 6 |
| B solo inflazione | -45,0% | -6,44% | -0,45 | -1,34 | 0,03 | -51,5% | 954 | 6 |
| C solo disoccupazione | -10,6% | -1,24% | -0,07 | -0,20 | 0,25 | -26,0% | 955 | 6 |
| A, differenza doppia | -37,3% | -5,07% | -0,34 | -1,01 | 0,07 | -43,3% | 955 | 6 |
| B, differenza doppia | -51,5% | -7,74% | -0,55 | -1,65 | 0,02 | -56,8% | 954 | 7 |
| C, differenza doppia | -23,6% | -2,95% | -0,23 | -0,69 | 0,12 | -31,9% | 955 | 6 |
| A alla lettera (controllo) | -25,2% | -3,18% | -0,19 | -0,56 | 0,15 | -33,3% | 955 | 6 |

## Risultati per anno (conto composto, %)
| Versione | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | -17,80 | -5,32 | -1,77 | -6,79 | 3,00 | 2,26 | 24,96 | -16,37 | -7,27 |
| B | -18,03 | -4,89 | 0,84 | -12,86 | -8,32 | 10,36 | 13,65 | -23,76 | -8,49 |
| C | -6,17 | -8,11 | -8,12 | -3,38 | 10,05 | -7,44 | 18,05 | -4,45 | 1,65 |
| A alla lettera | -13,75 | -5,25 | -1,41 | -8,65 | 2,24 | 2,66 | 25,97 | -17,42 | -6,88 |

## Da dove vengono il guadagno e la perdita (somma dei giorni, in percento del conto)
| Versione | Cambio | Interessi incassati | Interessi pagati | Differenza fra i prezzi | Scarto | Netto |
|---|---|---|---|---|---|---|
| A | +29,47 | +7,22 | -43,86 | -14,83 | -2,34 | -24,34 |
| B | -1,14 | +6,85 | -43,48 | -12,42 | -2,02 | -52,21 |
| C | +43,68 | +8,45 | -40,35 | -15,66 | -2,36 | -6,24 |

Gli interessi sono netti per coppia e per notte (incassata o pagata); il margine dell'intermediario è dentro (circa 3% l'anno a leva 4, stima 4 x 0,75%).

| A per anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Cambio | -12,05 | 0,04 | 3,02 | -1,59 | 10,33 | 6,89 | 27,66 | -7,24 | 2,39 |
| Interessi netti | -3,84 | -3,52 | -2,72 | -2,94 | -3,05 | -2,61 | -2,26 | -8,02 | -7,68 |
| Differenza e scarto | -2,19 | -1,55 | -1,78 | -2,08 | -2,67 | -1,60 | -2,12 | -1,62 | -1,55 |

## Per valuta (ogni valuta è una coppia contro il dollaro), versione A
| Valuta | Netto | Cambio | Interessi | Spese |
|---|---|---|---|---|
| euro | -5,04 | 3,22 | -7,36 | -0,91 |
| sterlina | -15,33 | -11,61 | -2,50 | -1,22 |
| yen | 4,89 | 14,43 | -8,35 | -1,19 |
| franco | -5,74 | -1,70 | -2,81 | -1,23 |
| dollaro australiano | -3,06 | 2,68 | -3,97 | -1,77 |
| dollaro neozelandese | 28,57 | 33,73 | -3,48 | -1,68 |
| dollaro canadese | -16,83 | -12,38 | -2,82 | -1,64 |
| corona svedese | -28,29 | -21,98 | -2,53 | -3,79 |
| corona norvegese | 16,49 | 23,08 | -2,84 | -3,75 |

Il totale è in perdita; senza il dollaro neozelandese la perdita sarebbe più grande.

## Altri numeri (versione A)
* Periodi coppia-mese: 971, in guadagno il 48,4%; cambi di lato 277; ordini 955 (circa 106 l'anno).
* Leva: massima all'apertura 4,22, massima raggiunta 4,57. Oscillazione annua 12,9%. Giorno peggiore -8,86% (24 giugno 2016).
* 7 ottobre 2016: -0,41%. 3 gennaio 2019: +0,77%. 5 agosto 2024: +2,27%. Il 15 gennaio 2015 è fuori dal periodo.

## Sensibilità alle versioni vicine
A, B e C sono tutte in perdita, con e senza differenza doppia. La lettura alla lettera del ritardo britannico non cambia nessuna condizione dell'esame.

## Anomalie e possibili errori
* **Ritardo della disoccupazione britannica**: la serie OCSE coincide al 100% con la media di tre mesi centrata dell'ufficio statistico britannico, pubblicata verso metà del mese m+3; il "primo giorno di m+3" delle regole la userebbe prima. Scelto m+4 prima dei rendimenti.
* **Australia e Nuova Zelanda**: i prezzi al consumo "mensili" della fonte sono valori trimestrali ripetuti; trattati come trimestrali. Disoccupazione svizzera solo trimestrale.
* **Prezzi mancanti alle 10:00**: 26 coppie-mese, tutte nel 2023 (buchi noti della fonte); la posizione resta com'era.
* Per quella regola la leva all'apertura può superare 4: B arriva a 5,59 (1 giugno 2023) e 5,11 (3 luglio 2023), oltre il limite di 5 del metodo. A non supera 4,22. B non decide; non è stato tagliato niente.
* Nessun errore trovato negli strumenti comuni.

## Non verificato
* Le date di pubblicazione delle altre serie, Norvegia compresa (anche lì media di tre mesi), non sono state controllate una per una.
* Disoccupazione e prezzi sono le serie di oggi, non quelle note allora.
* Tassi ufficiali e tabella delle differenze presi come sono.
* Nessuna revisione indipendente.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
Tutte in `AMBIGUITA.md` (dodici punti e la tabella delle spese).
