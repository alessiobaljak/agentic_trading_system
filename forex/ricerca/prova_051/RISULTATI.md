# Prova 51: dopo una scossa della borsa americana, yen e franco si muovono in ritardo

Calcolata il 2 gennaio 2027 sul 2016-2024. Il 2025-2026 non è stato guardato.

## Riepilogo
**Versione A (fissata), gruppo delle 12: esame intero: no.**

| Condizione | Soglia | Numero | Esito |
|---|---|---|---|
| Guadagno netto dopo le spese | positivo | -7,85% l'anno (10.000 $ diventano 4.796 $) | no |
| Nessun anno in perdita | 0 anni | 9 anni su 9 in perdita (2016-2024) | no |
| t robusto | almeno 3 | -6,67 | no |
| Probabilità che non sia fortuna | almeno 0,80 | 0,0000 | no |

Mesi in guadagno: 18,5 su 100. Discesa più grande: -52,4%. Sharpe: -2,23.

Prima delle spese il guadagno medio per operazione è positivo e molto piccolo (+0,0050%), contro spese per 0,028% a operazione (differenza fra i prezzi 0,0237%, scarto 0,0046%).

## La prova come è scritta
File `forex/ricerca/prova_051/REGOLE.md`. Scossa: blocco di 15 minuti dell'indice americano fra le 9:30 e le 15:00 di New York con mossa di almeno 4 volte quella tipica; indice giù si vende la coppia, indice su si compra; entrata alla fine del blocco; uscita dopo 60 minuti (A), alle 16:00 (B), o solo le coppie in ritardo con uscita dopo 60 minuti (C). Quota 0,25 del conto per coppia.

## Implementazione
Tutto in `forex/ricerca/prova_051/`, non ancora salvato in git.
* `calcola.py` (segnali, operazioni, spese, serie), `esegui.py` (letture, esame, file).
* `controllo.py` (conteggi, orologio, tre operazioni a mano), `orologio.py`, `gennaio2015.py`.
* Risultati: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_quindici.csv`, `serie_coppie_A.csv.gz` (ogni coppia a 1 volta il conto), `per_coppia.csv`, `operazioni_[versione].csv.gz`, `riepilogo.txt` (tutto il dettaglio per coppia, valuta, verso e anno), `saltate.csv`, `notti.csv`, `gennaio2015.csv`.
* Letture delle regole: `AMBIGUITA.md`, scritta prima di ogni rendimento.

## Controlli prima del calcolo
* Le 1.045 scosse del programma sono le stesse di `conta.py`, giorno e blocco.
* Orologio: legame al minuto fra indice e dollaro australiano contro yen più forte a zero minuti di ritardo in tutti gli anni (da 0,47 a 0,59; agli altri ritardi vicino a zero). Col dollaro-yen il legame a zero minuti vale 0,37-0,44 nel 2016-2019, 0,24 nel 2020, 0,00 nel 2021, -0,14 nel 2022, -0,20 nel 2023, 0,05 nel 2024: il primo controllo, che cercava il massimo col segno, segnava per questo ritardi diversi da zero nel 2021-2023.
* Tre operazioni scelte a caso (seme 51), rifatte leggendo i file dei minuti: ora, prezzi, spese e netto uguali al programma. Nessuna delle tre passa la notte.

| Giorno | Coppia | Lato | Ora del segnale (New York) | Entrata e uscita (Greenwich) | Differenza | Scarto per ordine | Prima delle spese | Dopo le spese |
|---|---|---|---|---|---|---|---|---|
| 3 settembre 2019 | CADCHF | comprata | 10:30 | 14:30, 15:30 | 0,0283% | 0,002% | -0,0014% | -0,0337% |
| 19 luglio 2024 | AUDJPY | comprata | 12:00 | 16:00, 17:00 | 0,0161% | 0,002% | -0,0646% | -0,0846% |
| 7 febbraio 2019 | GBPJPY | venduta | 11:00 | 16:00, 17:00 | 0,0176% | 0,002% | +0,0969% | +0,0753% |

* Interessi, controllati a mano su tre notti di `notti.csv` (differenza dei tassi meno 0,75%, diviso 360): dollaro-yen comprato il 7 marzo 2023 incassa 0,0110%; euro-yen venduto il 13 giugno 2023 paga 0,0114%; dollaro-franco venduto lo stesso giorno paga 0,0122%. Uguali al programma.
* Le finestre con la spesa per 3 non compaiono nelle tre operazioni estratte: quella parte non è stata rifatta a mano.

## Versioni provate
Tre (A, B, C), tutte in `varianti.csv`, con in più le letture che non decidono: il gruppo delle 15, le 15 coppie da sole e il 15 gennaio 2015.

## Risultati per versione

| | A (fissata) | B (uscita 16:00) | C (solo in ritardo) | Le 15 (come A) |
|---|---|---|---|---|
| Esame intero | no | no | no | no |
| Operazioni | 12.515 | 12.515 | 5.266 | 15.637 |
| Rendimento l'anno | -7,85% | -6,65% | -3,48% | -10,30% |
| Discesa più grande | -52,4% | -47,5% | -27,4% | -62,7% |
| Sharpe | -2,23 | -1,20 | -2,11 | -2,90 |
| t robusto | -6,67 | -3,59 | -6,33 | -8,69 |
| Probabilità | 0,00 | 0,00 | 0,00 | 0,00 |
| Anni in perdita | 9 su 9 | 9 su 9 | 9 su 9 | 9 su 9 |
| Mesi in guadagno su 100 | 18,5 | 32,4 | 22,2 | 15,7 |
| Medio per operazione prima delle spese | +0,0050% | +0,0120% | +0,0036% | +0,0049% |
| Medio per operazione dopo le spese | -0,0233% | -0,0193% | -0,0241% | -0,0310% |
| Operazioni vinte su 100 | 39 | 43 | 39 | 37 |
| Somma sul conto prima delle spese | +15,5% | +37,5% | +4,7% | +15,4% |
| Differenza fra i prezzi, somma | 74,0% | 84,0% | 30,4% | 90,4% |
| Scarto, somma | 14,4% | 14,0% | 6,1% | 22,0% |
| Interessi incassati | 0,002% | 0,026% | 0,000% | 0,001% |
| Interessi pagati | 0,013% | 0,088% | 0,003% | 0,016% |
| Operazioni con una notte (buchi) | 5 | 24 | 1 | 6 |
| Con differenza doppia, l'anno | -15,1% | -15,0% | -6,7% | -18,9% |
| Perdita peggiore dentro il giorno | -1,94% (7 agosto 2024) | -4,30% (19 marzo 2020) | -1,79% (19 marzo 2020) | -1,88% (7 agosto 2024) |
| Peggiore singola operazione, dentro | -1,57% | -3,62% | -1,57% | -2,27% |
| Leva massima | 3,0 | 3,0 | 3,0 | 3,0 |

## Per anno (conto composto)

| Anno | A | B | C | Le 15 | Scosse | di cui in giù |
|---|---|---|---|---|---|---|
| 2016 | -7,81% | -1,47% | -3,84% | -8,96% | 103 | 47 |
| 2017 | -11,05% | -12,79% | -3,47% | -12,76% | 103 | 64 |
| 2018 | -9,67% | -5,92% | -1,60% | -13,33% | 120 | 65 |
| 2019 | -7,31% | -8,33% | -4,79% | -8,88% | 109 | 67 |
| 2020 | -7,66% | -3,94% | -5,37% | -10,93% | 125 | 81 |
| 2021 | -4,24% | -2,03% | -1,89% | -6,84% | 126 | 65 |
| 2022 | -8,09% | -6,02% | -3,39% | -12,55% | 139 | 72 |
| 2023 | -4,36% | -7,68% | -2,32% | -5,40% | 72 | 40 |
| 2024 | -10,12% | -10,99% | -4,49% | -12,55% | 148 | 94 |

## Per verso e per rifugio (versione A)
| | Prima delle spese, per operazione | Dopo, per operazione | Somma sul conto |
|---|---|---|---|
| Borsa giù (si compra yen o franco) | +0,0071% | -0,0200% | -35,5% |
| Borsa su | +0,0021% | -0,0277% | -37,3% |
| Yen (6 coppie) | +0,0050% | -0,0180% | -28,1% |
| Franco (6 coppie) | +0,0049% | -0,0286% | -44,8% |

Nessun anno è in guadagno in nessuno dei due versi né in nessuno dei due rifugi. Non c'è un guadagno di cui attribuire una quota a una valuta.

## Coppie da sole (versione A, 1 volta il conto)
**Nessuna delle 15 chiude in guadagno.** Rendimento l'anno: USDJPY -1,63%, AUDJPY -1,64%, EURJPY -1,96%, GBPJPY -2,23%, EURCHF -2,42%, USDCHF -2,42%, NZDJPY -2,48%, CADJPY -2,55%, GBPCHF -2,81%, CHFJPY -2,89%, AUDCHF -3,58%, CADCHF -3,98%, NZDCHF -4,44%, SGDJPY -6,00%, ZARJPY -11,76%. Prima delle spese il medio per operazione è positivo per tutte (da +0,0002% a +0,0097%); dopo è negativo per tutte. Tutti i numeri dell'esame in `per_coppia.csv`.

## Giorni particolari (netto del gruppo, sul conto)
| Giorno | A | B | C | Le 15 |
|---|---|---|---|---|
| 7 ottobre 2016 | -0,29% | +0,43% | -0,20% | -0,26% |
| 3 gennaio 2019 | -0,43% | -1,09% | -0,01% | -0,46% |
| 5 agosto 2024 | +0,45% | +1,54% | 0,00% | +0,46% |
| 15 gennaio 2015 (a parte, spese di gennaio 2016) | -4,15% | +3,46% | -3,91% | non sommato |

Il 15 gennaio 2015 la scossa è nel primo blocco, indice giù, entrata alle 14:45 di Greenwich.

## Operazioni saltate (gruppo delle 12, prezzo di entrata mancante)
2020: 1; 2023: 19; 2024: 5. Nessuna negli altri anni.

## Sensibilità alle versioni vicine
Le tre versioni hanno lo stesso segno in tutti gli anni. Tenere fino alle 16:00 (B) alza il medio prima delle spese da +0,0050% a +0,0120%, sotto le spese. Filtrare le coppie in ritardo (C) non lo alza (+0,0036%); perde meno perché fa meno operazioni.

Conto in più, non previsto dalle regole e che non decide: media delle operazioni di ogni giorno prima delle spese, e suo t. A +0,0050% (t 1,44), B +0,0120% (t 2,23), C +0,0046% (t 1,32).

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni.
* All'inizio il blocco sulle prove indipendenti ha fermato un comando che leggeva i miei file e gli strumenti comuni con nomi abbreviati ed elencava la cartella comune della ricerca. L'ho riscritto col percorso intero, senza l'elenco; il comando fermato non ha mostrato niente.
* Il controllo dell'orologio cercava all'inizio il massimo col segno (vedi sopra); rifatto con i valori per intero, orologio giusto.
* Nel 2023 l'indice ha solo 140 giorni quasi pieni: 72 scosse contro 103-148 negli altri anni.
* La spesa media di un giro risulta 0,028% (le regole dicevano circa 0,024%, misurata alle 12 di New York).
* Di `banche_centrali.csv` nella finestra dalle 9:45 alle 16:00 cadono in pratica solo le riunioni americane delle 14:00, già coperte dalla finestra fissa.
* L'uscita per un buco oltre le 17:00 è rara (5 operazioni in A) e non cambia niente.

## Che cosa non è verificato
* L'indice non è confrontato con una seconda fonte, e i suoi minuti non sono ripuliti dai prezzi isolati (come dicono le regole).
* Scarto di 0,002%: stima. Differenza fra i prezzi: un mese a campione per anno.
* Spesa per 3 non rifatta a mano.
* Nessuna revisione indipendente del codice.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
* Indice americano (`SPXUSD` di HistData) e coppie di HistData hanno lo stesso orologio dal 2016 al 2024: al minuto, fra le 9 e le 16 di New York, il legame con il dollaro australiano contro yen è massimo a ritardo zero (0,47-0,59) in tutti gli anni.
* Il legame al minuto fra dollaro-yen e borsa americana cambia con gli anni: 0,37-0,44 nel 2016-2019, 0,24 nel 2020, zero nel 2021, negativo nel 2022-2023, 0,05 nel 2024.

## Letture scelte
Sono tutte in `AMBIGUITA.md` (14 punti, chiusi alle 09:08 di Greenwich, con il posto di ogni spesa).
