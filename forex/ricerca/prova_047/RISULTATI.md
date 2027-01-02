# Prova 047: la rottura del campo della notte all'apertura di Londra, seguita (2016-2024)

## Riepilogo
**Esame intero: no** (versione B, la fissata, 28 coppie). Dopo le spese perde in tutti e nove gli anni. Prima delle spese il guadagno medio è appena sopra zero, circa un terzo di quello che serve per coprire differenza e scarto. Anche A e C perdono in tutti gli anni. Nessuna delle 48 coppie da sola passa.

| Condizione (B, 28 coppie) | Valore | Esito |
|---|---|---|
| Guadagno netto positivo | -12,2% l'anno composto | no |
| Nessun anno in perdita | in perdita 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024 | no |
| t robusto da 3 | -8,85 | no |
| Probabilità che non sia fortuna da 0,80 (tre versioni) | 0,00 | no |

Accanto: mesi in guadagno 22 su 100; discesa più grande -69,8%; Sharpe -3,08.

## La prova come è scritta
`forex/ricerca/prova_047/REGOLE.md` (salvata prima dei calcoli, ultimo salvataggio 60c8d763). Letture scelte e posto di ogni spesa: `forex/ricerca/prova_047/AMBIGUITA.md` (chiuse alle 08:20 UTC del 2 gennaio, prima di ogni rendimento).

## Controlli prima del calcolo
Tre operazioni di B scelte a caso (seme 20270102) nelle settimane in cui l'ora legale di Londra e di New York non coincide, rifatte dai minuti con un programma a parte (`controllo_mano.py`): livelli, notte, filtro, mediana, ora, prezzi, spese, dimensione. Tutte e tre uguali al motore.

| Caso | Coppia e giorno | Entrata (Londra / New York) | Uscita (Londra) | Differenza / scarto | Notte, ampiezza, minuti |
|---|---|---|---|---|---|
| Acquisto | GBPUSD 19 marzo 2018 | 08:45 / 04:45 | 10:03, obiettivo | 0,0134% / 0,0020% | W/A 0,295; 480 minuti |
| Vendita | EURUSD 20 marzo 2024 | 08:05 / 04:05 | 16:00, a tempo | 0,0098% / 0,0020% | W/A 0,285; 478 minuti |
| Protezione | USDCHF 13 marzo 2019 | 08:00 / 04:00 | 08:25, protezione | 0,0162% / 0,0020% | W/A 0,202; 477 minuti |

Interessi: le tre operazioni sono in giornata (nessuno). Controllati a parte USDJPY ed EURUSD, mercoledì 8 maggio 2019, nei due versi: segno e notte tripla uguali al conto a mano.

Dati: le notti e le operazioni contate tornano con la «conta dei casi» delle regole (A 5.316 l'anno contro circa 5.300; B 3.167 contro circa 3.200; EURUSD in nove anni 2.017 in A e 1.120 in B contro 2.022 e 1.123).

## Implementazione
In `forex/ricerca/prova_047/`: `motore.py` (regole e spese), `calcola.py` (operazioni per coppia), `analisi.py` (tetto, serie, esame, tabelle), `controllo_mano.py`, `franco.py` (solo il 15 gennaio 2015), `registra.py`. Non salvati in git (niente salvataggi, come da incarico). Dati di passaggio in `forex/ricerca/dati/p047/` (50 MB).

Ordine: `calcola.py`, poi `analisi.py`. Non c'è nessuna parte a caso nel calcolo (il seme serve solo a scegliere le operazioni del controllo).

Uscite prodotte: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_B.csv.gz`, `serie_gruppi_accanto.csv.gz`, `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz`, `conteggi_giorni.csv`, `varianti.csv`.

## Versioni provate
Tre, quelle scritte: A, B (fissata), C. Più, solo accanto e senza decidere: B con differenza doppia, le altre 20 e le 48 insieme, le 48 coppie da sole (in B), il 15 gennaio 2015. Registro: `varianti.csv`. Il secondo passo si è fermato una volta per memoria (errore mio nel caricare i guadagni aperti): registrato come «interrotta», corretto il solo caricamento e rifatto; la riga di A scritta prima è uguale a quella rifatta.

## Risultati per versione (28 coppie)
| | A | **B (fissata)** | C | B, differenza doppia |
|---|---|---|---|---|
| Operazioni | 47.456 | **28.321** | 25.518 | 28.397 |
| Saltate per il tetto di 5 volte | 385 | **178** | 54 | non contate |
| Rendimento l'anno | -16,3% | **-12,2%** | -11,2% | -24,4% |
| Discesa più grande | -80,4% | **-69,8%** | -66,3% | -92,0% |
| Sharpe (260 giorni) | -3,07 | **-3,08** | -3,15 | -6,64 |
| t robusto | -8,74 | **-8,85** | -9,12 | -17,71 |
| Probabilità | 0,00 | **0,00** | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 21 | **22** | 21 | 3 |
| Esame | no | **no** | no | (solo accanto) |

Motivo del «no», uguale per A, B e C: guadagno netto non positivo, tutti i nove anni in perdita, t sotto 3, probabilità sotto 0,80.

Conto di un anno medio, in parti del conto (somma semplice, non composta):

| | A | B | C | B doppia |
|---|---|---|---|---|
| Prima delle spese | +6,0% | +3,8% | +2,0% | +3,7% |
| Differenza fra i prezzi | -20,1% | -14,2% | -11,7% | -29,1% |
| Scarto | -3,6% | -2,5% | -2,1% | -2,6% |
| Interessi incassati | 0,0001% | 0 | 0 | 0 |
| Interessi pagati | -0,0005% | -0,0003% | 0 | -0,0003% |
| Dopo le spese | -17,7% | -12,9% | -11,9% | -27,9% |

Guadagno medio per operazione, in parti della posizione (e in volte il rischio):

| | Prima delle spese | Dopo le spese | Vincenti |
|---|---|---|---|
| A | +0,0098% (+0,023) | -0,0175% (-0,067) | 44 su 100 |
| B | +0,0093% (+0,024) | -0,0183% (-0,082) | 43 su 100 |
| C | +0,0069% (+0,014) | -0,0213% (-0,084) | 43 su 100 |

Le regole dicevano che per guadagnare servivano almeno circa 0,09 volte il rischio prima delle spese.

B per tipo di uscita: a tempo 12.977 operazioni (prima +0,077%, dopo +0,050%), protezione 10.839 (-0,236%, -0,266%), obiettivo 4.505 (+0,404%, +0,381%). Per lato, prima delle spese: acquisti +0,0080%, vendite +0,0108%. Un solo caso di «tutti e due i livelli nello stesso minuto»; 2 operazioni chiuse nel minuto in cui nascono; 258 con la posizione al massimo di 0,5 volte il conto. Somma massima delle posizioni: 5,00 volte.

## Per anno (rendimento composto)
| Anno | A | B | C | B doppia | B altre 20 | B tutte le 48 |
|---|---|---|---|---|---|---|
| 2016 | -1,4% | -0,04% | -0,4% | -10,7% | -14,7% | -14,2% |
| 2017 | -18,1% | -9,6% | -11,7% | -22,1% | -19,0% | -26,5% |
| 2018 | -22,2% | -15,1% | -12,2% | -28,6% | -20,1% | -31,9% |
| 2019 | -16,9% | -11,5% | -10,5% | -25,8% | -21,8% | -26,9% |
| 2020 | -5,2% | -9,7% | -9,3% | -20,2% | -12,5% | -19,5% |
| 2021 | -21,1% | -15,2% | -14,7% | -27,5% | -18,6% | -28,6% |
| 2022 | -12,5% | -11,8% | -8,8% | -24,4% | -17,0% | -26,3% |
| 2023 | -22,9% | -16,5% | -13,2% | -27,4% | -16,1% | -29,1% |
| 2024 | -23,6% | -18,6% | -19,2% | -31,1% | -21,3% | -34,8% |

B, 28 coppie, guadagno prima delle spese e spese per anno (parti del conto): 2016 +11,5% / 11,5%; 2017 +6,6% / 16,5%; 2018 +0,5% / 16,8%; 2019 +7,3% / 19,5%; 2020 +5,8% / 15,9%; 2021 +2,1% / 18,5%; 2022 +3,7% / 16,1%; 2023 -1,2% / 16,8%; 2024 -1,9% / 18,6%.

## Gruppi accanto (senza decidere)
| | Operazioni | L'anno | Sharpe | t | Anni in perdita |
|---|---|---|---|---|---|
| Altre 20, A | 32.408 | -25,1% | -6,58 | -19,05 | 9 su 9 |
| Altre 20, B | 18.560 | -18,0% | -6,21 | -18,63 | 9 su 9 |
| Altre 20, C | 16.937 | -16,1% | -6,10 | -16,56 | 9 su 9 |
| Tutte le 48, A | 72.425 | -33,7% | -5,10 | -14,86 | 9 su 9 |
| Tutte le 48, B | 44.708 | -26,7% | -5,33 | -15,73 | 9 su 9 |
| Tutte le 48, C | 41.576 | -24,7% | -5,26 | -14,80 | 9 su 9 |

## Coppie da sole (B, 1 volta il conto, probabilità contando 48 coppie)
4 su 48 chiudono in guadagno (tutte del gruppo giudicato, tutte contro lo yen), nessuna passa. Prima delle spese il guadagno medio è positivo in 38 su 48.

| Prime cinque | L'anno | Anni in perdita | Ultime cinque | L'anno | Anni in perdita |
|---|---|---|---|---|---|
| EURJPY | +1,00% | 2 | USDCZK | -9,58% | 9 |
| USDJPY | +0,79% | 5 | ZARJPY | -8,27% | 8 |
| CADJPY | +0,76% | 4 | EURPLN | -7,66% | 9 |
| NZDJPY | +0,53% | 4 | USDMXN | -7,54% | 9 |
| AUDJPY | -0,10% | 5 | USDPLN | -6,83% | 9 |

## Valute, esposizione, giorni scelti (B, 28 coppie)
Contributo per valuta sui nove anni (metà a ciascuna delle due; parti del conto): CAD -24,0%, CHF -22,5%, GBP -14,6%, EUR -13,3%, AUD -13,2%, NZD -13,1%, USD -12,7%, JPY -2,5%. Il totale è negativo: non c'è una quota di guadagno da assegnare a una valuta.

Esposizione netta per valuta, massimo / media (volte il conto, fra le 08:00 e le 16:00 di Londra): EUR 2,30 / 0,31; JPY 2,21 / 0,25; CHF 2,14 / 0,31; GBP 2,11 / 0,29; USD 1,99 / 0,28; AUD 1,82 / 0,23; CAD 1,82 / 0,27; NZD 1,63 / 0,24.

| Giorno | Operazioni | Guadagno del conto |
|---|---|---|
| 15 gennaio 2015 (a parte, differenze di gennaio 2016) | 7 | -0,10% |
| 7 ottobre 2016 | 3 | -0,01% |
| 3 gennaio 2019 | 2 | -0,02% |
| 5 agosto 2024 | 0 | 0 |

Giorno peggiore -1,19% (10 maggio 2023), migliore +1,19% (9 marzo 2016). Perdita peggiore dentro il giorno, minuto per minuto alla chiusura di ogni minuto: -1,23% (10 maggio 2023).

## Giorni saltati (B, 28 coppie, somma delle coppie)
| Motivo | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Notte con meno di 300 minuti | 0 | 28 | 1 | 22 | 3 | 16 | 2 | 39 | 0 |
| Ampiezza non calcolabile | 560 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Filtro 0,10-0,80 | 523 | 541 | 585 | 593 | 643 | 473 | 588 | 677 | 798 |
| Notte non stretta | 2.600 | 2.989 | 3.072 | 2.881 | 2.946 | 3.062 | 3.146 | 2.814 | 2.754 |
| Nessuna rottura | 633 | 443 | 439 | 542 | 479 | 382 | 417 | 535 | 674 |
| Buco all'entrata | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| Operazioni candidate | 2.964 | 3.251 | 3.155 | 3.214 | 3.209 | 3.347 | 3.127 | 3.178 | 3.054 |

## Sensibilità alle versioni vicine
Le tre versioni (senza filtro di strettezza, con filtro, con conferma su 15 minuti) danno lo stesso segno in tutti gli anni. Togliere la commissione non basta a cambiare il segno: la differenza intera vale circa 14% l'anno in B contro 3,8% di guadagno prima delle spese. Nessuna altra soglia, ora o coppia è stata provata.

## Anomalie e possibili errori
* In B 324 uscite a tempo del 2023 cadono dopo le 16:00 di Londra per buchi nei prezzi (altre 2 nel 2022 e 2024); protezioni e obiettivi dentro un buco non si vedono. Una sola operazione di B passa le 17:00 di New York (AUDJPY, 11 gennaio 2024).
* EURDKK nel 2016 ha solo 3 notti con almeno 300 minuti: quella coppia quell'anno quasi non opera (difetto noto dei dati).
* Il 15 gennaio 2015 l'uscita a protezione in un crollo così rapido è probabilmente ottimista: si riempie al livello o all'apertura del minuto.
* `dati.pulisci` usa i cinque minuti prima e dopo per togliere i prezzi sbagliati (strumento comune, non toccato).
* Nessun errore trovato negli strumenti comuni. Nessun comando fermato dal blocco.
* Durante la lettura iniziale ho stampato l'inizio di `forex/ricerca/aperture.json` (indicato nelle mie istruzioni): contiene una riga su un'altra prova (versione aperta e il criterio che le mancava). Non l'ho usata; le letture di questa prova erano fissate dalle regole.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
* Solo le tre operazioni e i due casi di interessi sono stati rifatti a mano; C e la differenza doppia non hanno un controllo a parte.
* Le ore delle riunioni di alcune banche centrali non sono controllate (`forex/README.md`).
* Scarto di 0,002% e 0,01%: stima, da confermare nel paper.
* Nessun revisore indipendente. Il 2025-2026 non è stato aperto.

## Fatti per la scheda
* EURDKK nel 2016 ha quasi sempre meno di 300 minuti presenti fra le 00:00 e le 07:59 di Londra (3 giorni soli ne hanno abbastanza).

## Letture delle regole scelte
Sono i 23 punti di `forex/ricerca/prova_047/AMBIGUITA.md`; le principali: distanza e obiettivo dal prezzo davvero pagato; mediana sui 20 giorni con notte completa; nessuna storia del 2015 nello sviluppo; notizie per 3 su tutte le coppie; tetto guardato all'entrata; guadagno in dollari con lo stesso cambio (del giorno prima) in entrata e uscita.
