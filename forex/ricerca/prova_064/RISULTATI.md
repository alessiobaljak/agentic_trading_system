# Prova 64: il giorno di un annuncio che segue un'asta del Tesoro, il dollaro scende

Calcolata il 2 gennaio 2027. Solo 2016-2024 (e il solo 15 gennaio 2015). Il 2025-2026 non è stato aperto. "pb" = punti base (centesimi di punto percentuale).

## Riepilogo
**Esame intero: no.** Versione A (fissata): netto negativo, 6 anni in perdita (2017, 2018, 2019, 2021, 2022, 2023), t robusto -0,26 (serve 3), probabilità 0,31 (serve 0,80). Anche B e C non passano.
Prima delle spese la media per operazione è +1,61 pb, le spese sono circa 2,27 pb (differenza 1,85, scarto 0,40, notti 0,02): resta -0,66 pb.

## La prova come è scritta
Regole: `/home/user/agentic_trading_system/forex/ricerca/prova_064/REGOLE.md` (commit `fe431596`). Ambiguità: `AMBIGUITA.md` nella stessa cartella.

## Controlli prima del calcolo
* Calendario: 282 giorni validi (27, 29, 26, 26, 30, 36, 37, 38, 33), 231 sussidi, 40 fiducia, 9 occupazione privata, 3 del governo: tornano con le regole. Per giorno: 40 martedì, 17 mercoledì, 222 giovedì, 3 venerdì, nessun lunedì (l'entrata della domenica non capita mai).
* Controllo a mano di tre operazioni a caso (seme 64), con un programma separato che legge i file dei minuti; coincide con il motore al centesimo di pb. Spese e interessi vengono dalle stesse funzioni comuni. Nessuna delle tre ha una notte. Ore di New York.

| Coppia, verso | Entrata | Uscita | Differenza (quando si compra) | Scarto | Prima | Dopo |
|---|---|---|---|---|---|---|
| EURUSD, compra | mer 25/10/2023 19:00 | gio 26/10/2023 16:00 | 1,08 pb (alle 19) | 0,20 x 2 | -8,23 pb | -9,71 pb |
| USDJPY, vende | mer 9/11/2022 19:00 | gio 10/11/2022 16:00 | 1,44 pb (alle 16) | 0,20 x 2 | +352,28 pb | +350,44 pb |
| GBPUSD, compra | mer 30/3/2016 19:00 | gio 31/3/2016 16:00 | 1,58 pb (alle 19) | 0,20 x 2 | -7,51 pb | -9,49 pb |

## Implementazione
Cartella `/home/user/agentic_trading_system/forex/ricerca/prova_064/`: `calendario.py`, `motore.py`, `controllo_mano.py`, `calcolo.py` (seme 64). Nessun salvataggio in git fatto da me. Dati in `forex/ricerca/dati/p064/` (1,5 MB).

## Versioni provate
Tre (A, B, C). Accanto, senza decidere: A sulle nove, A nei giorni senza asta, le 18 coppie col dollaro da sole, il 15 gennaio 2015. Registro `varianti.csv`: 26 righe, la prima è un giro interrotto (nessun prezzo d'uscita per USDHUF il 31 dicembre 2024; ambiguità 13). La differenza doppia è un ricalcolo delle stesse versioni, senza riga propria.

## Risultati per versione
| | A (fissata) | B (asta andata male) | C (uscita 8:20) |
|---|---|---|---|
| Giorni validi | 282 | 128 | 282 |
| Operazioni (saltate per prezzo mancante) | 1.913 (61) | 879 (17) | 1.913 (61) |
| Rendimento l'anno | -1,22% | -0,27% | -1,31% |
| Discesa più grande | -32,3% | -30,5% | -23,5% |
| Sharpe | -0,09 | -0,01 | -0,20 |
| t robusto | -0,26 | -0,02 | -0,59 |
| Probabilità che non sia fortuna | 0,31 | 0,40 | 0,20 |
| Anni in perdita | 2017, 2018, 2019, 2021, 2022, 2023 | 2017, 2018, 2019, 2020, 2021 | 2017, 2018, 2019, 2020, 2021, 2022 |
| Mesi in guadagno su 100 | 46 | 38 | 46 |
| Per operazione prima delle spese | +1,61 pb | +2,15 pb | +1,50 pb |
| Per operazione dopo | -0,66 pb | -0,09 pb | -0,94 pb |
| Differenza / scarto per operazione | 1,85 / 0,40 pb | 1,82 / 0,40 pb | 1,94 / 0,50 pb |
| Notti pagate (in tutto, sul conto) / incassate | 0,18% / 0 | 0,08% / 0 | 0,03% / 0 |
| Spese di differenza e scarto l'anno, sul conto | 2,74% | 1,24% | 2,97% |
| Con differenza doppia, l'anno | -3,42% | -1,28% | -3,61% |
| Peggiore dentro il giorno | -7,5% (12/3/2020) | -7,5% (12/3/2020) | -4,0% (17/11/2022) |
| Esame intero | no | no | no |

Nella versione C 491 uscite pagano la spesa per 3 (le 8:20 di New York cadono sul bordo della decisione della banca centrale europea, da luglio 2022).

## Per anno (conto composto)
| Anno | A | B | C | A sulle nove | A senza asta | A: pb per operazione, dopo |
|---|---|---|---|---|---|---|
| 2016 | +7,73% | +11,19% | +3,07% | +6,66% | +15,33% | +7,16 |
| 2017 | -5,73% | -8,59% | -0,65% | -8,13% | -9,73% | -4,79 |
| 2018 | -5,94% | -0,13% | -0,79% | -7,34% | -16,00% | -5,74 |
| 2019 | -7,10% | -2,45% | -4,06% | -8,08% | +5,29% | -6,94 |
| 2020 | +5,67% | -4,58% | -1,65% | +2,35% | -9,56% | +5,17 |
| 2021 | -1,32% | -8,67% | -0,30% | -4,38% | -10,30% | -0,66 |
| 2022 | -3,31% | +8,46% | -13,62% | -9,20% | -10,65% | -1,54 |
| 2023 | -3,87% | +3,99% | +0,38% | -6,55% | -0,34% | -2,99 |
| 2024 | +4,15% | +0,27% | +7,19% | +0,72% | -10,85% | +3,31 |

## Per coppia e per valuta
Contributo al conto nella versione A, somma dei nove anni: GBPUSD +2,09%, AUDUSD +0,77%, NZDUSD -1,09%, USDCHF -1,33%, EURUSD -1,46%, USDCAD -1,89%, USDJPY -4,26%. Totale -7,17%: il 59% della perdita viene dallo yen. Il guadagno totale è negativo, quindi la "quota del guadagno da una sola valuta" non si può dare.

Coppie da sole (A, 1 volta il conto, `per_coppia.csv`): **2 su 18 in guadagno**, GBPUSD +0,35% l'anno e AUDUSD +0,09% l'anno (probabilità 0,04 e 0,03). Nessuna passa. Le altre vanno da -0,27% (NZDUSD) a -5,77% l'anno (USDZAR).

## Accanto, senza decidere
* **A sulle nove** (4/9 ciascuna): -3,92% l'anno, discesa -44,0%, t -1,04, 2.459 operazioni, +0,19 pb prima e -2,88 dopo.
* **Giorni con e senza asta** (media delle sette per giorno di annuncio, pb della posizione): con +1,78 prima delle spese, senza +0,27; differenza +1,51, t 0,47 (281 e 502 giorni). Non distinguibile da zero. La serie senza asta rende -5,65% l'anno, t -1,13.
* **Giorni speciali**: 7 ottobre 2016, 3 gennaio 2019 e 5 agosto 2024 non sono giorni validi (zero).
* **15 gennaio 2015** (giorno valido, fuori dall'esame): A +10,66% del conto, di cui +9,86% dal franco (USDCHF venduto); C +11,79%. La differenza usata è quella di gennaio 2016: quel giorno la vera era molto più larga, il numero è ottimista.
* Giorni saltati: 61 coppie-giorno, tutte nel 2023; 14 giorni con meno di sette coppie, 1 senza nessuna (25/5/2023).

## Sensibilità alle versioni vicine
Uscita alle 8:20 invece che alle 16:00, filtro sull'asta debole, nove coppie, differenza doppia: nessuna cambia l'esito; tutte hanno rendimento negativo.

## Anomalie e possibili errori
* **Uscite slittate oltre le 17:00**: 42 in A (32 nel 2023, 7 il 25 dicembre 2018, 3 nel 2024), fino a 50 ore (venerdì 10 marzo 2023, uscita la domenica sera: salto del fine settimana, +3,1% del conto in quel giorno). In tutto valgono in A +1,28% (2023: +1,07%), in B +3,91% (2023: +4,23%), in C -0,32%. **Il 2023 in guadagno di B viene tutto da questo buco nei dati.**
* Il 24 dicembre 2018 alle 19:00 ci sono prezzi, quindi l'entrata di Natale è stata fatta (uscita il 25 alle 17:00, -0,32% del conto con le sette).
* Nel 2023 mancano prezzi per 61 entrate o uscite intere.
* 5 aste hanno la data dell'annuncio uguale a quella dell'asta; l'entrata è comunque dopo l'asta.
* Le date degli annunci sono calcolate, non vere (come dicono le regole).

## Versioni non previste (non eseguite)
Nessuna da proporre.

## Domande aperte
Nessuna.

## Cosa non è verificato
Date calcolate contro quelle vere; prezzi contro una seconda fonte; la differenza vera del 15 gennaio 2015; la perdita dentro il giorno usa le chiusure dei minuti; il controllo a mano condivide le funzioni delle spese; nessuna revisione indipendente.

## Blocchi
Nessun comando fermato. Un comando di lettura nominava `forex/ricerca/aperture.json` con l'uscita tagliata a zero caratteri: non ha mostrato niente.

## Letture delle regole scelte
Sono le 13 di `AMBIGUITA.md`.

## Fatti per la scheda
1. Il venerdì 10 marzo 2023 più coppie principali non hanno prezzi dalle 16:00 di New York fino alla domenica sera: un'uscita del venerdì pomeriggio può slittare oltre il fine settimana.
2. Calendario delle aste del Tesoro americano: `api.fiscaldata.treasury.gov`, `auctions_query`, gratis e senza chiave; 1.021 aste di Note e Bond nel 2015-2024.
3. Il 31 dicembre 2024 USDHUF non ha prezzi dalle 16:00 di New York in poi.
