# Prova 50: risultati (2016-2024), calcolati il 2 gennaio 2027

## Riepilogo
**Esame intero: no** (versione A fissata, 28 coppie): netto non positivo; anni in perdita 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024; t robusto -13,47 (serve 3);
probabilità 0,00 (serve 0,80). Rendimento -26,0% l'anno, discesa -93,4%, Sharpe -4,68, mesi in guadagno 6,5 su 100.
Anche B, C, le altre 20, tutte le 48 e le coppie da sole non passano.
Prima delle spese il guadagno medio di A è 0,0033% a operazione; le spese sono circa 0,027% a operazione.

## La prova come è scritta
Vedi il file delle regole nella stessa cartella (congelato). Fascia di apertura di Londra (8:00 locali) e di New York (8:00 locali), si segue l'uscita, protezione al bordo opposto,
uscita alle 16:00 di Londra e alle 15:00 di New York. Quota 5/56 sul gruppo delle 28.

## Implementazione
`motore.py` (regole e spese), `calcola.py` (calcolo e tabelle), `controllo.py` (controllo a mano), `gennaio2015.py`. Commit di partenza `bac5fcf4`; i file nuovi non sono salvati in git.
Nessun numero a caso nel calcolo; il seme 50 serve solo a scegliere le operazioni del controllo.
Uscite: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `operazioni_A/B/C.csv.gz` (7,8 MB in tutto, nessun prezzo), `saltate.csv`,
`controllo_conteggi.csv`, `gennaio2015.csv`, `riassunto.json`, `varianti.csv`.

## Controlli prima del calcolo
**Tre operazioni scelte a caso (seme 50), rifatte minuto per minuto con un conto separato dal motore.** Ora, prezzi, spese e interessi uguali in tutte e tre.
1. Acquisto, USDHKD, Londra, 28 febbraio 2023: fascia con 59 minuti; primo superamento alle 9:06 di Londra, entrata al massimo della fascia; uscita a tempo alle 16:00.
   Differenza 0,0106%, scarto 0,01% per ordine, netto -0,0297%. Nessuna notte.
2. Vendita con protezione, USDHKD, Londra, 7 marzo 2023: fascia con 56 minuti; entrata alle 9:34 (il minuto apre già sotto il minimo: si vende all'apertura); protezione
   toccata alle 11:13, ricomprato al massimo della fascia. Differenza 0,0109%, netto -0,0339%. Nessuna notte.
3. Operazione con la notte, EURHUF, New York, 28 giugno 2023: venduto alle 10:00 di New York (spesa per 3); nessun prezzo fino alle 2:00 del 29, uscita lì (7:00 di Londra,
   spesa per 3). Differenza 0,260%, interesse incassato 0,0625% (venduto euro contro fiorino, mercoledì, notte tripla), netto finale -0,3468% (con il cambio del giorno prima).

**Conteggi**: il numero di rotture di A e B sulle 28 coppie è uguale a quello di `conteggio.csv` in tutti i casi (coppia, sessione, versione), zero differenze.
Nessun prezzo fuori dal minimo e massimo del minuto, nessuna operazione senza prezzo di uscita.

## Versioni provate
Tre (A, B, C), più le letture che non decidono. 153 righe in `varianti.csv` (3 letture di gruppo e 48 coppie, per 3 versioni). Nessuna esecuzione interrotta.

## Risultati per versione
Gruppo che decide (28 coppie):
| | A (prima ora) | B (mezz'ora) | C (alla Fisher) |
|---|---|---|---|
| Operazioni | 124.832 | 128.543 | 81.414 |
| Rendimento l'anno | -26,0% | -31,7% | -20,1% |
| Discesa più grande | -93,4% | -96,8% | -86,8% |
| Sharpe (260 giorni) | -4,68 | -6,05 | -4,05 |
| t robusto | -13,47 | -18,12 | -11,94 |
| Probabilità che non sia fortuna | 0,00 | 0,00 | 0,00 |
| Anni in perdita | 9 su 9 | 9 su 9 | 9 su 9 |
| Mesi in guadagno su 100 | 6,5 | 0,9 | 8,3 |
| Lordo medio a operazione | +0,0033% | +0,0033% | -0,0005% |
| Netto medio a operazione | -0,0241% | -0,0297% | -0,0275% |
| di cui differenza fra i prezzi | 0,0230% | 0,0275% | 0,0227% |
| di cui scarto | 0,0043% | 0,0055% | 0,0042% |
| Operazioni che passano la notte | 126 | 69 | 93 |
| Perdita peggiore dentro il giorno | -2,74% (24 giugno 2016) | -1,93% (11 febbraio 2016) | -2,79% (24 giugno 2016) |
| Leva massima raggiunta | 4,64 | 4,64 | 4,11 |
| Con differenza doppia, l'anno | -44,4% | -51,9% | -33,5% |
| Solo Londra, l'anno | -12,1% | -11,4% | -8,0% |
| Solo New York, l'anno | -15,7% | -22,9% | -13,1% |

Altre letture (rendimento l'anno; Sharpe; t; tutte con 9 anni in perdita, probabilità 0,00):
| | A | B | C |
|---|---|---|---|
| Altre 20 | -49,8%; -9,11; -27,3 | -58,3%; -11,30; -33,0 | -39,0%; -7,43; -22,3 |
| Tutte le 48 | -37,0%; -7,87; -23,6 | -44,4%; -10,07; -30,1 | -28,5%; -6,57; -19,7 |
| Mesi su 100 (altre 20; 48) | 0,9; 0,0 | 0,9; 0,0 | 1,9; 2,8 |

Lira turca con 20 punti di interesse in più: 59, 41 e 45 notti interessate (A, B, C), esito invariato.

## Per anno (gruppo delle 28, conto composto)
| Anno | A | B | C | A: lordo | A: operazioni |
|---|---|---|---|---|---|
| 2016 | -35,2% | -40,7% | -25,0% | -10,2% | 14.027 |
| 2017 | -26,1% | -32,4% | -20,6% | +3,2% | 14.002 |
| 2018 | -23,6% | -26,7% | -19,6% | +6,1% | 14.084 |
| 2019 | -19,5% | -27,9% | -12,2% | +11,7% | 14.049 |
| 2020 | -24,7% | -30,4% | -23,4% | +6,6% | 14.198 |
| 2021 | -26,3% | -29,7% | -20,8% | +2,1% | 14.120 |
| 2022 | -21,8% | -33,1% | -19,1% | +16,3% | 14.073 |
| 2023 | -26,4% | -30,8% | -18,2% | +1,5% | 12.294 |
| 2024 | -28,9% | -32,3% | -20,9% | -0,7% | 13.985 |

"Lordo" è la somma dell'anno in frazione del conto senza alcuna spesa (non composto). Somme di A sui 9 anni, in % del conto: lordo +36,6; differenza -256,7; scarto -48,2;
interessi pagati -0,059, incassati +0,042. B: +38,2; -315,1; -63,6; -0,043; +0,013. C: -3,9; -165,2; -30,8; -0,050; +0,030.

## Giorni da ricordare (gruppo delle 28, in % del conto, A / B / C)
* 7 ottobre 2016: -0,40 / -1,01 / -0,78. 3 gennaio 2019: -0,49 / -0,67 / -0,06. 5 agosto 2024: -0,02 / -1,15 / -1,04.
* 15 gennaio 2015 (a parte, spese di gennaio 2016): +1,61 / -1,69 / -1,98; di cui le coppie con il franco +1,33 / -2,25 / -1,95. Le spese vere di quel giorno erano molto più alte.
* Senza i 10 giorni migliori la somma dei netti passa da -268% a -287% (A).

## Per valuta (A, 28 coppie, somma sui 9 anni in % del conto, metà netto a ciascuna valuta)
JPY -18, USD -19, EUR -24, GBP -30, AUD -38, CAD -42, CHF -45, NZD -51. Tutte in perdita: non c'è una quota di guadagno.

## Per coppia (ognuna da sola, 1 volta il conto quando tutte e due le sessioni sono aperte)
| Versione | Coppie in guadagno | Passano l'esame | Lordo medio positivo |
|---|---|---|---|
| A | 1 su 48 | 0 | 29 |
| B | 1 su 48 | 0 | 29 |
| C | 0 su 48 | 0 | 20 |

* A, prime cinque (rendimento l'anno, anni in perdita): USDJPY +0,89% (4), GBPUSD -1,18% (6), GBPJPY -1,52% (4), EURUSD -2,15% (7), EURJPY -2,38% (7).
* A, ultime cinque: EURPLN -15,92%, USDCZK -16,61%, EURCZK -16,86%, ZARJPY -21,16%, EURTRY -23,91% (tutte 9 anni in perdita).
* B: prime USDJPY +0,57%, GBPUSD -1,35%, EURUSD -2,52%, CADJPY -3,89%, EURJPY -4,02%; ultime USDHUF -19,48%, EURCZK -19,81%, USDCZK -21,19%, EURTRY -29,22%, ZARJPY -29,25%.
* C: prime USDJPY -1,02%, GBPUSD -1,70%, EURJPY -1,87%, EURUSD -2,12%, GBPJPY -2,76%; ultime USDCZK -12,73%, USDHUF -12,87%, ZARJPY -14,05%, EURHUF -14,08%, EURTRY -15,69%.

## Sensibilità alle versioni vicine
Fascia di 30 o di 60 minuti: lordo per operazione uguale (0,0033%), la mezz'ora fa più operazioni rotte e più spesa. Con distanza e conferma (C): meno operazioni, lordo circa zero.
Differenza doppia: tutte peggiorano.

## Sessioni saltate (fascia con pochi prezzi; tutte le 48 coppie, A)
2016: 721; 2017: 606; 2018: 551; 2019: 274; 2020: 311; 2021: 297; 2022: 88; 2023: 2.795; 2024: 198. Più colpite: EURDKK 1.172, USDHKD 376, EURCZK 211, ZARJPY 128.
In C nel 2016 sono 1.677, perché si saltano anche i primi 10 giorni. Dettaglio in `saltate.csv`.

## Anomalie e possibili errori
* La leva massima è 4,64 e non 5: le 56 posizioni non sono mai aperte tutte insieme.
* Le spese del 15 gennaio 2015 sono quelle di gennaio 2016: il risultato di quel giorno è poco credibile, soprattutto sul franco.
* Nessun errore trovato negli strumenti comuni o nei dati oltre ai difetti già scritti nella scheda del mercato.
* Nessun comando fermato dal blocco. Un `git status` finale ha mostrato i soli nomi di file nuovi di un'altra cartella di prova; non aperti.

## Cosa non è verificato
Il controllo a mano copre tre operazioni di A (nessuna di B o C). La perdita dentro il giorno usa le chiusure dei minuti, non massimi e minimi. Lo scarto è una stima da confermare nel paper.
Le ore di alcune riunioni di banca centrale non sono controllate. Il 2025-2026 non è stato guardato. Nessuna revisione indipendente.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. Sulle 28 coppie principali e incroci (2016-2024) la fascia della prima ora di Londra o di New York è larga in mediana 0,18-0,19%, quella della prima mezz'ora 0,12-0,13%.
2. Il prezzo esce da tutti e due i bordi entro le 12:00 del posto in 23 (Londra) e 34 (New York) giorni validi su 100 con la fascia di un'ora, in 42 e 60 con la mezz'ora.
3. EURDKK, USDHKD ed EURCZK hanno spesso meno di metà dei minuti fra le 8 e le 9 del posto.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (chiuse prima del calcolo). La più importante: alle ore con spesa per 3 scritte nelle regole si aggiungono le 14:00 di New York e l'ora della banca centrale europea, come nella scheda del mercato.
