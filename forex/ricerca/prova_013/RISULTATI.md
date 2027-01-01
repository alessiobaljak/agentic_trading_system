# Prova 013: il ritorno dopo il cambio di riferimento di Londra delle 16:00. Risultati (2016-2024)

## Riepilogo
**Esame intero: no**, in tutte e tre le letture. Tutte le versioni perdono dopo le spese in tutti i nove anni. Delle 48 coppie, nessuna chiude in guadagno. Prima delle spese il guadagno medio per operazione è circa zero, e la spesa media di un giro è molto più grande.

## La prova come è scritta
`REGOLE.md`. Si va contro la candela di un'ora 15:00-16:00 di Londra quando il corpo è almeno k volte la mediana dei 60 giorni precedenti; entrata alle 16:05, uscita alle 17:00, protezione lontana quanto il corpo. A: k = 3; B: k = 2; C: ultimo giorno del mese, k = 1. Gruppo che decide: le 28 principali e incroci.

## Implementazione
Programmi in `forex/ricerca/prova_013/`: `motore.py`, `esegui.py`, `analisi.py`, `controllo_dati.py`, `controllo_mano.py`, `controllo_extra.py`. Letture e posto di ogni spesa in `AMBIGUITA.md`, chiuse prima di ogni rendimento. Nessun caso fortuito nel calcolo; il seme 13 sceglie solo le operazioni controllate a mano. I programmi **non sono ancora salvati in git** (la colonna `commit` del registro indica lo stato di partenza).

## Controllo dei dati (senza rendimenti)
* 48 coppie, ultimo minuto il 31 dicembre 2024; la tabella delle differenze copre tutte le coppie e gli anni nelle ore usate.
* Candele valide sul totale: da 96% a 100% all'anno, **78% nel 2023** (buchi noti). Coppie sottili: EURDKK ha 38 candele valide nel 2016, USDHKD 149.
* Segnali delle 28 all'anno: A 553, B 1.388, C 207 (le regole ne contavano circa 560, 1.420, 220).
* Segnali di A senza entrata entro le 16:10 (tutte le 48, nove anni): 60.

## Controllo a mano (fatto prima del calcolo intero)
Tre operazioni di tre coppie diverse, rifatte dai file grezzi senza il motore (`controllo_mano.py`). Ore di Greenwich (ora legale britannica: 16:05 di Londra = 15:05).

| Coppia e giorno | Lato | Corpo / mediana | Entrata | Uscita | Spese | Interessi | Netto a mano e del motore |
|---|---|---|---|---|---|---|---|
| NZDCHF 3/10/2022 | venduta | 6,8 volte | 15:05 a 0,56641 | 16:00 a 0,56702 | differenza 0,047% sul riacquisto, scarto 0,002% due volte | nessuno | -0,10743% |
| GBPJPY 26/7/2024 | comprata | 4,5 volte | 15:05 a 197,55325 | 16:00 a 197,89004 | differenza 0,020% sull'acquisto, scarto 0,002% due volte | nessuno | +0,17048% |
| GBPCHF 12/10/2018 | comprata | 3,6 volte | 15:05 a 1,30585 | 16:00 a 1,30424 | differenza 0,024% sull'acquisto, scarto 0,002% due volte | nessuno | -0,12269% |

In più, dopo il calcolo (`controllo_extra.py`): la protezione di EURUSD del 31/7/2017 (venduta, -0,34821%, livello toccato sul prezzo d'acquisto alle 15:59) e l'unica notte della versione A (CADJPY 31/10/2024, prezzo mancante fino alle 22:00, interessi incassati 0,0076%, uguali al conto a mano sui tassi).

## Versioni provate
Tre (A, B, C). `varianti.csv`: 108 righe, cioè sei letture di gruppo e 48 coppie, ognuna con differenza normale e doppia. Nessuna versione in più.

## Risultati
Conto composto, differenza normale. Sharpe su 260 giorni. "Doppia" = differenza fra i prezzi raddoppiata.

| Lettura | Operazioni | L'anno | Discesa | Sharpe | t robusto | Probabilità | Anni in perdita | L'anno, doppia | Esame |
|---|---|---|---|---|---|---|---|---|---|
| 28, A (decide) | 4.946 | -7,19% | -49,2% | -2,18 | -6,50 | 0,00 | 9 su 9 | -12,71% | no |
| 28, B | 12.419 | -16,51% | -80,3% | -4,47 | -12,88 | 0,00 | 9 su 9 | -27,25% | no |
| 28, C | 1.855 | -1,19% | -10,3% | -1,42 | -4,24 | 0,00 | 9 su 9 | -2,24% | no |
| altre 20, A | 3.751 | -12,92% | -71,2% | -4,27 | -9,30 | 0,00 (con una o tre versioni) | 9 su 9 | -21,57% | no |
| tutte 48, A (solo riporto) | 8.697 | -16,49% | -80,2% | -4,27 | -11,33 | 0,00 | 9 su 9 | -27,31% | nessuno |
| ogni coppia da sola, A | 140-292 | da -0,17% a -3,53% | | tutte sotto zero | massimo -0,47 | massimo 0,00 | | | 0 su 48 passano |

Ogni esame fallisce su tutte e quattro le condizioni: netto non positivo, tutti gli anni 2016-2024 in perdita, t sotto 3, probabilità sotto 0,80.

### Rendimento per anno (conto composto)
| Anno | 28 A | 28 B | 28 C | altre 20 A | tutte 48 A |
|---|---|---|---|---|---|
| 2016 | -1,53% | -9,36% | -1,84% | -6,53% | -7,10% |
| 2017 | -12,95% | -18,37% | -1,52% | -11,81% | -19,22% |
| 2018 | -10,85% | -19,25% | -1,10% | -16,53% | -23,44% |
| 2019 | -5,48% | -20,66% | -1,18% | -13,28% | -15,52% |
| 2020 | -5,77% | -16,77% | -0,79% | -14,40% | -14,68% |
| 2021 | -2,93% | -13,35% | -1,68% | -15,76% | -16,42% |
| 2022 | -14,04% | -24,50% | -0,78% | -15,59% | -24,83% |
| 2023 | -5,60% | -11,11% | -0,49% | -9,49% | -11,86% |
| 2024 | -4,57% | -13,81% | -1,33% | -12,21% | -13,60% |

### Guadagno medio per operazione (in frazione del valore della posizione)
| Lettura | Prima delle spese | Differenza | Scarto | Interessi | Dopo |
|---|---|---|---|---|---|
| 28, A | +0,0019% | 0,0257% | 0,0040% | 0 | -0,0278% |
| 28, B | -0,0015% | 0,0256% | 0,0040% | 0 | -0,0311% |
| 28, C | +0,0044% | 0,0256% | 0,0040% | 0 | -0,0251% |
| altre 20, A | +0,0040% | 0,0549% | 0,0173% | 0 | -0,0682% |

### Totali sul conto (somma dei giorni, nove anni)
| Lettura | Prima delle spese | Differenza | Scarto | Interessi incassati / pagati | Netto |
|---|---|---|---|---|---|
| 28, A | -2,7% | -55,1% | -8,7% | +0,004% / 0 | -66,5% |
| 28, B | -18,5% | -123,3% | -19,4% | +0,002% / 0 | -161,3% |
| 28, C | +0,7% | -9,9% | -1,6% | +0,002% / 0 | -10,8% |
| altre 20, A | +4,1% | -97,0% | -30,9% | 0 / 0 | -123,8% |

Nella versione A delle 28 il totale prima delle spese sul conto è negativo anche se la media per operazione è appena positiva: le quote cambiano da un giorno all'altro.

Lira turca: nessuna notte con lire vendute, quindi il conto con l'interesse più alto di 20 punti è uguale.

### Per anno, versione A delle 28: media per operazione prima / dopo
2016 +0,021% / -0,006%; 2017 -0,025% / -0,053%; 2018 -0,018% / -0,045%; 2019 +0,006% / -0,021%; 2020 +0,024% / -0,012%; 2021 +0,021% / -0,006%; 2022 -0,015% / -0,049%; 2023 -0,012% / -0,040%; 2024 +0,006% / -0,021%.

### Coppie (posizione pari a 1 volta il conto; tutte in `per_coppia.csv`)
0 su 48 chiudono in guadagno dopo le spese; 29 su 48 hanno la media per operazione positiva prima delle spese. Con la differenza doppia: 0 in guadagno.

| Le prime cinque | L'anno | Le ultime cinque | L'anno |
|---|---|---|---|
| AUDJPY | -0,17% | EURTRY | -3,53% |
| NZDJPY | -0,20% | USDTRY | -2,36% |
| GBPAUD | -0,23% | EURHUF | -1,89% |
| CHFJPY | -0,26% | EURCZK | -1,76% |
| AUDUSD | -0,27% | ZARJPY | -1,76% |

### Valute (non c'è guadagno: è la quota della perdita; ogni operazione conta per due valute)
* 28, A: GBP 31%, CAD 28%, NZD 28%, USD 24%, EUR 23%, JPY 23%, CHF 23%, AUD 20%.
* altre 20, A: USD 49%, EUR 40%, TRY 21%, le altre sotto il 13%.

### Esposizione e giorni particolari
* 28, A: leva totale media 1,95 nei giorni con operazioni, massima 4,0. Esposizione netta per valuta media fra 0,69 e 0,90 volte il conto, massima 3,5.
* B: leva media 2,64, massima 4,0, valuta massima 3,5. C: leva media 3,85, massima 4,0, valuta massima 2,8.
* altre 20, A: leva media 1,36, massima 4,0; il dollaro arriva a 4,0.

| Giorno (netto sul conto) | 28 A | 28 B | 28 C | altre 20 A |
|---|---|---|---|---|
| 7/10/2016 | -0,59% (11) | -0,52% (17) | nessuna | nessuna |
| 3/1/2019 | +0,22% (2) | -0,08% (8) | nessuna | -0,59% (7) |
| 5/8/2024 | +0,82% (12) | +0,77% (17) | nessuna | -0,28% (4) |

## Sensibilità alle versioni vicine
Con k più basso (B) ci sono più operazioni, la media prima delle spese scende a circa zero e la perdita cresce. C ha poche operazioni e perde meno solo per questo. Nessuna delle tre si avvicina alla spesa.

## Anomalie e possibili errori
* **Protezione già superata all'entrata** nelle coppie dove il corpo è più piccolo della differenza fra i prezzi: 298 operazioni delle altre 20 escono nello stesso minuto (USDHKD 133, EURDKK 124, EURCZK 21, USDTRY 17) e costano solo le spese. Succede perché le regole misurano la protezione dal prezzo pagato. Senza di esse le altre 20 restano a -0,070% per operazione, e le 28 non ne hanno nessuna.
* **Uscite in ritardo**: nelle 28, versione A, una sola uscita a tempo dopo le 17:00 di Londra, con una notte di interessi.
* **Spesa per 3**: nelle ore usate non scatta quasi mai (0 operazioni in A sulle 28, 3 sulle altre 20). Il corso delle 16:05 e l'uscita delle 17:00 di Londra sono lontani dagli orari dei dati.
* **2023**: meno operazioni per i buchi dei prezzi.
* Non ho trovato errori negli strumenti comuni né nei dati oltre ai difetti già scritti nella scheda.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Il guadagno prima delle spese è troppo piccolo perché un ritocco di soglia o di orario abbia un motivo.

## Domande aperte
Nessuna.

## Cosa non è verificato
* Nessuna revisione indipendente del programma.
* Lo scarto di ogni ordine è una stima; le differenze sono un mese a campione per anno.
* La spesa per 3 è applicata a orari fissi di tutti i giorni, senza un calendario delle notizie.
* Il 2025-2026 non è stato aperto.
* Non ho calcolato un t del guadagno prima delle spese: "circa zero" è la media, non una prova statistica.

## Letture delle regole che ho dovuto scegliere
Le 18 letture in `AMBIGUITA.md`. Quelle che pesano di più: differenza pagata tutta sull'ordine di acquisto; spesa per 3 a orari fissi di tutti i giorni; per le altre 20 la probabilità contata con tre versioni (con una l'esito è lo stesso).
