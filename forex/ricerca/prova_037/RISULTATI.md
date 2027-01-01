# Prova 037: la tendenza dei due fattori delle valute. Risultati 2016-2024

Calcolo del 1° gennaio 2027. Solo prezzi fino al 31/12/2024.

## Riepilogo
**Esame intero: no** per la versione fissata A, e anche per B, C e la lettura con la lira. Il guadagno è negativo già prima del margine e della differenza fra i prezzi; le spese lo peggiorano.

| Condizione (A) | Voluto | Ottenuto | Esito |
|---|---|---|---|
| Netto dopo le spese | positivo | -8,4% l'anno (10.000 $ diventano 4.562 $) | no |
| Nessun anno in perdita | 0 anni | 6 anni: 2016, 2018, 2019, 2021, 2022, 2023 | no |
| t robusto | almeno 3 | -1,28 | no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,07 | no |

Mesi in guadagno su 100: 41,7.

## La prova come è scritta
Vedi `REGOLE.md` (salvate in git, commit fb2eff56) e `AMBIGUITA.md` (chiuse prima di ogni rendimento).

## Implementazione (non salvata in git)
- `motore.py`: prezzi, segnale, conto giorno per giorno. `esegui.py`: versioni, letture, file. `controllo.py`: controllo a mano. `tassi_storia.py`: tassi 2013-2015 in `forex/ricerca/dati/p037/` (sui giorni in comune con la tabella comune: 0 differenze).
- Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`.
- File: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `per_valuta.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz`, `varianti.csv`. In `operazioni_*` una riga per ordine: ora, coppia, quantità in frazione del conto e guadagni in frazione fino all'ordine dopo.

## Controllo a mano (tre ordini scelti a caso, seme 37)
Rifatti dai file grezzi dei prezzi e dei tassi, poi confrontati con il motore.

| Ordine | Segnale e peso | Ora di entrata | Prezzi di entrata e delle 17:00 | Differenza e scarto | Interesse della prima notte |
|---|---|---|---|---|---|
| Decisione 31/5/2017, vende NZDUSD | uguale | 1/6 alle 3:10 di New York (7:10 di Greenwich), uguale | uguali | differenza non pagata (è una vendita), scarto uguale | uguale (notte singola) |
| Decisione 31/8/2021, compra USDNOK | uguale | 1/9 alle 3:10, uguale | uguali | uguali | uguale (notte tripla del mercoledì) |
| Decisione 30/4/2018, compra USDCAD | uguale | 1/5 alle 3:10, uguale | uguali | uguali | uguale (notte singola) |

Anche il guadagno dal cambio del primo giorno coincide nei tre casi. Segno degli interessi controllato con il dollaro davanti e dietro.

Controllo in più sul guadagno prima delle spese: un conto semplificato dalle 16:00 alle 16:00, fatto solo col segnale, dà -26,6 punti in nove anni contro -27,3 del motore (somme dei rendimenti giornalieri).

## Versioni provate
Tre (il massimo): A un mese (fissata), B media dei segni a 1, 3 e 12 mesi, C settimanale su 21 giornate. Registro: `varianti.csv` (9 righe: 3 versioni e 6 letture informative). Il controllo a mano ha fatto girare il motore anche su tre singoli giorni di A, senza righe nel registro.

## Risultati per versione
| | A | B | C | A con la lira | A con la lira e 20 punti |
|---|---|---|---|---|---|
| Rendimento l'anno | -8,4% | -4,2% | -7,6% | -6,4% | -8,0% |
| Discesa più grande | -64,7% | -39,2% | -60,2% | -56,6% | -62,0% |
| Perdita peggiore dentro il giorno | -5,4% (9/11/2016) | -5,9% (9/11/2016) | -12,3% (24/6/2016) | -9,4% (10/8/2018) | -9,4% (10/8/2018) |
| Sharpe (260 giorni) | -0,43 | -0,29 | -0,38 | -0,29 | -0,39 |
| t robusto | -1,28 | -0,87 | -1,13 | -0,87 | -1,18 |
| Probabilità | 0,07 | 0,15 | 0,09 | 0,16 | 0,09 |
| Anni in perdita | 6 | 6 | 5 | 6 | 7 |
| Mesi in guadagno su 100 | 41,7 | 43,5 | 46,3 | 45,4 | 44,4 |
| Ordini | 1.620 | 1.620 | 7.045 | 1.728 | 1.728 |
| Esame | no | no | no | no | no |

Gli ordini contano ogni ritocco di quantità, anche piccolo. Leva massima all'apertura: 2,67 volte (il tetto di 4 non si raggiunge mai, perché i due fattori in parte si compensano).

## Prima e dopo le spese (somme in nove anni, in punti percentuali del conto)
| | Cambio | Differenza dei tassi | **Prima delle spese** | Margine | Differenza acquisto-vendita | Scarto | **Netto** | Interessi incassati | Interessi pagati |
|---|---|---|---|---|---|---|---|---|---|
| A | -33,8 | +6,5 | **-27,3** | -29,5 | -6,5 | -2,1 | **-65,4** | +13,6 | -36,7 |
| B | -21,0 | +14,1 | **-6,9** | -20,3 | -3,4 | -1,1 | **-31,7** | +12,8 | -19,0 |
| C | -19,7 | +8,9 | **-10,9** | -29,7 | -13,4 | -4,2 | **-58,2** | +14,1 | -35,0 |
| A con la lira | -11,8 | +8,9 | **-2,9** | -34,2 | -6,4 | -2,1 | **-45,5** | +23,8 | -49,1 |
| A con la lira e 20 punti | -11,6 | +8,9 | **-2,7** | -50,2 | -6,4 | -2,1 | **-61,4** | +23,8 | -65,2 |

Incassati e pagati sono il saldo della notte di ogni coppia, margine compreso.

## Per anno (rendimento netto, %)
| Anno | A | B | C | A con la lira | A lira e 20 punti | Solo dollaro | Solo interessi |
|---|---|---|---|---|---|---|---|
| 2016 | -5,8 | -2,4 | +0,7 | -5,3 | -7,9 | -6,6 | -1,4 |
| 2017 | +7,3 | +0,0 | +6,6 | +0,9 | -1,5 | +2,5 | +2,9 |
| 2018 | -25,3 | -15,9 | +2,6 | -27,1 | -28,4 | -13,9 | -14,0 |
| 2019 | -23,8 | -10,2 | -10,3 | -16,0 | -18,0 | -14,4 | -12,7 |
| 2020 | +23,1 | +13,1 | -0,0 | +21,1 | +18,0 | +17,2 | +4,3 |
| 2021 | -21,8 | -13,7 | -31,7 | -14,9 | -16,1 | -18,1 | -6,2 |
| 2022 | -13,3 | +6,2 | -15,9 | -7,2 | -8,5 | -1,3 | -13,5 |
| 2023 | -6,0 | -3,3 | +9,5 | -6,8 | -7,2 | -12,5 | +5,1 |
| 2024 | +1,0 | -7,7 | -21,2 | +6,4 | +5,4 | -1,8 | +0,7 |

A, voci per anno (punti percentuali):

| Anno | Prima delle spese | Margine | Differenza e scarto |
|---|---|---|---|
| 2016 | +0,6 | -3,3 | -1,0 |
| 2017 | +11,9 | -3,2 | -0,8 |
| 2018 | -23,3 | -3,4 | -1,0 |
| 2019 | -22,3 | -3,1 | -1,0 |
| 2020 | +26,7 | -3,2 | -0,7 |
| 2021 | -19,1 | -3,4 | -1,1 |
| 2022 | -6,7 | -3,7 | -1,4 |
| 2023 | -0,7 | -3,3 | -0,9 |
| 2024 | +5,6 | -2,9 | -0,7 |

## I due fattori separati (informativi; ognuno col suo conto e le sue spese)
| | Dollaro | Interessi |
|---|---|---|
| Rendimento l'anno | -6,0% | -4,2% |
| Discesa | -50,0% | -39,6% |
| Sharpe | -0,34 | -0,56 |
| t robusto | -1,02 | -1,67 |
| Anni in perdita | 7 | 5 |
| Prima delle spese (somma) | -19,4 | -8,1 |
| Netto (somma) | -45,6 | -35,9 |

## Per valuta (A, somma dei netti, punti percentuali)
ZAR -16,7; PLN -15,0; NZD -8,4; AUD -7,5; HUF -7,1; MXN -6,2; CAD -5,3; CHF -1,6; GBP -1,5; CZK -1,0; SGD -0,6; JPY +0,4; SEK +0,5; NOK +1,9; EUR +2,6.

Non c'è un guadagno di cui calcolare la quota. Della perdita (-65,4), rand e zloty insieme fanno circa la metà (31,7). Ogni coppia è una sola valuta, quindi il risultato per coppia è lo stesso. Il dettaglio di tutte le versioni è in `per_valuta.csv`.

Con la lira (A): TRY -6,3; con i 20 punti in più TRY -22,2.

## Giorni da ricordare (netto del giorno)
| Giorno | A | B | C |
|---|---|---|---|
| 7/10/2016 (sterlina) | -0,35% | -0,35% | -0,35% |
| 3/1/2019 (yen) | +0,83% | -0,27% | -1,08% |
| 5/8/2024 (yen) | +1,03% | +0,35% | -2,34% |

Il 15/1/2015 è fuori dal periodo. Giorno peggiore in chiusura di A: 9/3/2022, -4,6%.

## Sensibilità alle versioni vicine
A, B e C perdono tutte, prima e dopo le spese. Con la differenza doppia A fa -9,0% l'anno (discesa -66,0%). Con il cambio del momento invece di quello del giorno prima A fa -8,6% l'anno (la scelta contabile non cambia l'esito).

## Anomalie e possibili errori
- Nessun errore trovato nei motori o negli strumenti comuni.
- Il 30/11/2020 e il 31/5/2021 sono ultimi giorni del mese quasi senza prezzi: il segnale delle 16:00 usa per tutte le valute l'ultimo prezzo noto, vecchio di 16 ore o più (caso già descritto in `forex/README.md`).
- Nel 2023 altri fine mese hanno prezzi delle 16:00 vecchi di 1-3 ore per diverse valute (da marzo a giugno da 7 a 13 valute).
- Settimana del 20/2/2017 senza prezzi per rand, peso, zloty, fiorino, corona ceca (e lira).
- Entrate oltre 5 minuti dopo le 3:10: 2 in A e B, 66 in C (la più lunga 6,6 giorni, la settimana mancante).
- Nessun ordine è caduto in un orario con la spesa per 3.

## Che cosa non è verificato
- Nessun confronto dei prezzi con una seconda fonte.
- Quanto il prezzo vecchio dei due fine mese citati cambi il segno del segnale.
- Lo studio di partenza (rendimenti in cifre) non è stato letto.
- Gli orari e le differenze prima del 2016 non sono misurati (servono solo al segnale, dove la differenza di mezzo prende gennaio 2016).
- Il 2025-2026 non è stato aperto.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Le quindici di `AMBIGUITA.md`. In più, scritta qui perché decisa nel programma: nella probabilità di ogni lettura informativa lo Sharpe di A è sostituito da quello della lettura, con B e C invariate (3 versioni contate). Quanto pesa il modo di sommare il segnale: con la somma semplice invece del composto cambierebbe il segno di 1 decisione su 216 in A, 3 in B e 2 su 942 in C. Nessun segnale esattamente zero.

## Fatti per la scheda
- Il 30 novembre 2020 e il 31 maggio 2021 sono ultimi giorni del mese: alle 16:00 di New York l'ultimo prezzo delle coppie col dollaro è di 16 ore prima o più.
- Nel 2023, all'ultimo giorno di diversi mesi, il prezzo delle 16:00 di New York manca da 1 a 3 ore per molte coppie col dollaro.
