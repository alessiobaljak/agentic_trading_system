# Prova 039: il «vuoto» di tre candele, comprato o venduto al ritorno

Calcolata il 1° gennaio 2027, solo 2016-2024. Il 2025-2026 non è stato letto.

## Riepilogo

**Esame intero: no.** La versione fissata (A, gruppo delle 28 coppie) perde in tutti e nove gli anni. Perdono anche B e C, il secondo gruppo e il conto con differenza doppia.

Prima delle spese il guadagno medio per operazione è intorno a zero (da -0,019% a -0,004% sulle 28); le spese (circa 0,030-0,033% a operazione) fanno il resto.

| Condizione dell'esame (A, 28 coppie) | Richiesto | Trovato | Esito |
|---|---|---|---|
| Guadagno netto | positivo | -14,0% l'anno (somma dei giorni -135%) | no |
| Anni 2016-2024 in perdita | nessuno | 9 su 9 | no |
| t robusto | almeno 3 | -13,06 | no |
| Probabilità che non sia fortuna | almeno 0,80 | 0,00 | no |

## La prova come è scritta
`REGOLE.md` (commit e22e8561). Letture scelte prima di ogni rendimento in `AMBIGUITA.md` (17:50 UTC), con il posto di ogni spesa nel programma.

## Implementazione
Programmi non ancora salvati in git (niente commit da parte mia):
* `prova_039.py` (segnali, ordini, spese, interessi, conti), `primo_passo.py`, `conto.py`;
* `controllo_mano.py`, `controllo_futuro.py`.

Per rifare: `python3 -m forex.ricerca.prova_039.primo_passo`, poi `python3 -m forex.ricerca.prova_039.conto`. Nel calcolo non c'è niente di casuale; il seme 39 serve solo a scegliere le operazioni del controllo a mano.

### Controllo a mano (prima del calcolo intero)
Operazioni scelte a caso e rifatte dai minuti senza le funzioni del programma. Candele, media delle 20, metà della fascia, protezione, obiettivo, minuto di esecuzione e uscita tornano; il guadagno coincide fino alla settima cifra.

| Operazione | Fine segnale (New York) | Eseguita (Greenwich) | Uscita (New York) | Differenza | Netto | Interessi |
|---|---|---|---|---|---|---|
| EURUSD A, acquisto | 24/10/2024 05:00 | 12:30 | 13:14, obiettivo | 0,013% | +0,227% | nessuno |
| GBPJPY A, vendita | 19/06/2020 08:00 | 12:32 | 15:50, ora | 0,020% | +0,364% | nessuno |
| EURUSD A, protezione | 02/04/2018 05:00 | 13:46 | 10:58, protezione | 0,014% | -0,121% | nessuno |
| GBPJPY B, notte | 16/07/2020 13:00 | 17/07 07:49 | 20/07 07:40, obiettivo | 0,020% | +0,639% | -0,0015% (una notte: sterlina 0,10%, yen -0,10%, margine 0,75%) |

Nelle prime due la differenza mostrata è quella della tabella: l'esecuzione cade in una finestra di notizie, dove il programma la moltiplica per 3 per decidere se l'ordine è eseguito.

Altri controlli: tagliando i minuti a metà 2021 (AUDNZD) i segnali precedenti non cambiano; la somma delle serie coincide con la somma delle operazioni per A, B e C.

## Versioni provate
Tre (A, B, C), nessuna in più. Registro: `varianti.csv` (differenza normale e doppia, due gruppi, le 48 da sole). Un'interruzione per limite di tempo nel secondo passo è registrata: nessun risultato era stato letto, rieseguito senza cambiare regole (solo aggiunta una memoria dei prezzi per andare più veloce).

## Risultati per versione (2016-2024)

### Gruppo principale, 28 coppie (si giudica A)
| | A (1 ora) | B (4 ore) | C (1 ora, con la tendenza) |
|---|---|---|---|
| Operazioni (l'anno) | 18.902 (2.104) | 7.792 (867) | 13.380 (1.489) |
| Rendimento l'anno | -14,0% | -9,8% | -10,7% |
| Discesa più grande | -74,6% | -60,6% | -63,7% |
| Sharpe | -4,36 | -1,86 | -3,80 |
| t robusto | -13,06 | -5,58 | -10,92 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 6 | 25 | 13 |
| Anni in perdita | 9 | 9 | 9 |
| Perdita peggiore dentro il giorno | -1,8% | -2,6% | -1,9% |
| Media per operazione prima delle spese | -0,0035% | -0,0191% | -0,0057% |
| Media per operazione dopo | -0,0358% | -0,0587% | -0,0377% |
| Differenza media per operazione | 0,030% | 0,033% | 0,030% |
| Prima delle spese, sul conto l'anno | -1,5% | -3,3% | -1,7% |
| Differenza fra i prezzi, l'anno | 12,6% | 5,7% | 8,8% |
| Scarto, l'anno | 0,96% | 0,35% | 0,68% |
| Interessi pagati / incassati, l'anno | 0,003% / 0,001% | 1,07% / 0,29% | 0,001% / 0,001% |
| Obiettivo / protezione / ora, su 100 | 9 / 45 / 46 | 26 / 67 / 7 | 9 / 45 / 47 |
| Operazioni in guadagno su 100 | 36 | 31 | 36 |
| Comprate / vendute (somma sul conto, 9 anni) | -55% / -81% | -30% / -62% | -44% / -57% |
| Ordini tolti per il tetto di 25 | 0 | 0 | 0 |
| Netto per valuta massimo (volte il conto) | 1,4 (yen) | 1,4 (sterlina) | 1,4 (yen) |
| Differenza doppia: l'anno / t | -25,8% / -25,5 | -16,7% / -10,2 | -19,4% / -20,5 |
| Senza il 2023: l'anno / Sharpe | -14,0% / -4,27 | -10,0% / -1,84 | -10,5% / -3,66 |

### Secondo gruppo, 20 coppie (informa)
| | A | B | C |
|---|---|---|---|
| Operazioni | 12.795 | 4.375 | 9.038 |
| Rendimento l'anno | -17,7% | -8,7% | -12,2% |
| Discesa più grande | -82,6% | -56,0% | -69,0% |
| Sharpe / t | -5,83 / -14,73 | -1,98 / -5,31 | -4,54 / -10,88 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 5 | 22 | 10 |
| Anni in perdita | 9 | 8 (guadagna il 2018) | 9 |
| Media per operazione prima / dopo | +0,005% / -0,068% | -0,001% / -0,092% | +0,009% / -0,064% |
| Differenza doppia: l'anno | -31,9% | -16,8% | -23,4% |
| Con 20 punti in più sulla lira: l'anno | -17,7% | -9,2% | -12,2% |

### Rendimento per anno, 28 coppie (secondo gruppo fra parentesi)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | -5,5% (-15,0) | -19,2% (-8,9) | -5,9% (-10,6) |
| 2017 | -14,4% (-10,6) | -4,6% (-16,7) | -11,2% (-8,9) |
| 2018 | -15,9% (-21,7) | -3,8% (+4,9) | -10,9% (-14,0) |
| 2019 | -13,0% (-18,4) | -10,9% (-8,9) | -8,5% (-13,6) |
| 2020 | -18,0% (-22,1) | -10,5% (-3,4) | -13,2% (-13,6) |
| 2021 | -10,3% (-12,2) | -12,7% (-8,0) | -7,9% (-5,6) |
| 2022 | -18,6% (-26,0) | -11,9% (-13,7) | -15,7% (-19,7) |
| 2023 | -14,2% (-14,8) | -8,3% (-14,1) | -12,1% (-11,9) |
| 2024 | -15,6% (-17,1) | -5,3% (-7,8) | -10,0% (-11,0) |

### Giorni da guardare (A, 28 coppie)
7 ottobre 2016: -0,43%. 3 gennaio 2019: +0,13%. 5 agosto 2024: -1,13%. 15 gennaio 2015: non calcolato (fuori periodo).

Quota del guadagno da una sola valuta: non definita, non c'è guadagno. Tutte le otto valute sono in perdita in A, B e C.

## Le 48 coppie da sole (1 volta il conto; `per_coppia.csv`)
| | A | B | C |
|---|---|---|---|
| Chiudono in guadagno | 0 | 2 | 0 |
| Passano l'esame (contando 48) | 0 | 0 | 0 |
| Guadagno medio prima delle spese positivo | 17 | 18 | 15 |
| Con differenza doppia in guadagno | 0 | 0 | 0 |

**A, prime cinque (l'anno)**: EURDKK -0,4%, USDHKD -0,5%, USDJPY -1,1%, CHFJPY -1,7%, CADJPY -1,7%.
**A, ultime cinque**: EURCZK -6,3%, EURTRY -6,9%, EURHUF -7,3%, USDCZK -8,4%, USDHUF -9,6%.
**B, prime cinque**: GBPCHF +0,3%, USDZAR +0,2%, EURCAD -0,0%, EURDKK -0,2%, USDPLN -0,2%. **Ultime cinque**: AUDUSD -3,8%, USDCZK -4,1%, EURNOK -4,8%, USDMXN -5,9%, ZARJPY -7,6%.
**C, prime cinque**: USDHKD -0,3%, EURDKK -0,3%, USDZAR -0,5%, CADJPY -0,8%, CHFJPY -0,9%. **Ultime cinque**: USDSEK -4,2%, EURCZK -4,7%, EURHUF -5,2%, USDCZK -6,0%, USDHUF -7,7%.

## Sensibilità alle versioni vicine
Candele più lunghe (B) e filtro di tendenza (C) non cambiano il segno, prima o dopo le spese sulle 28. B perde meno sul conto perché opera meno della metà.

## I casi
* Segnali per coppia e per anno (mediana): A 222, B 86 (regole: circa 230 e 95).
* A, su tutte le 48 prima della regola «uno per coppia»: 95.016 segnali; eseguiti 36.315, tolti per l'obiettivo 22.280, scaduti 32.372, prezzo già oltre 3.609, senza prezzo 440 (425 nel 2023).
* B: eseguiti 14.959, tolti 8.618, scaduti 7.728, già oltre 1.121, senza prezzo 2.798, di cui 2.436 con la candela 3 che finisce il venerdì alle 17:00.
* Operazioni di A sulle 28: circa 2.100 l'anno, sotto le circa 3.000 del conto a mente.

## Anomalie e cose da controllare
* A e C: poche operazioni (16 e 12 sulle 28) attraversano le 17:00 per buchi nei prezzi; 73 (A) e 58 (C) uscite per tempo dopo le 15:55.
* Nel minuto di entrata vale solo la protezione: riguarda l'1,4% delle operazioni di A. Senza di esse la media prima delle spese di A resta intorno a zero (-0,0016%).
* Nessun probabile errore trovato nei dati o negli strumenti comuni.

## Che cosa non è verificato
* Nessun revisore indipendente ha controllato il calcolo.
* Il controllo a mano non copre un'uscita a stop di chi ha venduto, né un'esecuzione in cui lo scarto per 3 cambi il prezzo di uscita.
* La perdita dentro il giorno usa le chiusure di ogni minuto, non minimi e massimi.
* Non è confrontato con una seconda fonte di prezzi.

## Fatti per la scheda
1. Con candele di 1 ora, fra le 3:00 e le 12:00 di New York, tre candele lasciano un «vuoto» con quella di mezzo forte (almeno 1,5 volte la media di 20) circa 220 volte l'anno per coppia; con candele di 4 ore, a tutte le ore, circa 85 (48 coppie, 2016-2024).
2. La candela di 4 ore che chiude il venerdì alle 17:00 di New York non ha prezzi nei 30 minuti dopo: chi entra alla fine delle candele deve prevederlo.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
Tutte in `AMBIGUITA.md` (punti 1-20). Quelle che contano di più: candele consecutive senza salti di tempo; protezione di chi ha venduto sul prezzo di acquisto; stesso minuto di esecuzione e obiettivo contato come eseguito salvo apertura già all'obiettivo; «differenza doppia» con le stesse versioni ricalcolate.
