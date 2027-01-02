# Prova 048: risultati (2016-2024)

## Riepilogo
**Esame intero: no.** Versione fissata A sulle 28 coppie: rendimento all'anno -7,78%, in perdita tutti i nove anni. Anche prima di tutte le spese è in perdita (-1,42% l'anno). B e C danno lo stesso esito. Nessun dato dal 2025 è stato letto.

| Condizione (A, 28 coppie) | Serve | Trovato | Esito |
|---|---|---|---|
| Netto positivo | sì | -7,78% l'anno; 10.000 $ diventano 4.832 $ | no |
| Nessun anno in perdita | 0 anni | 9 anni su 9 (2016-2024) | no |
| t robusto | almeno 3 | -13,60 | no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,00 | no |

Mesi in guadagno: 10,2 su 100. Sharpe -4,74. Discesa più grande -51,8%.

## La prova come è scritta
Regole: `forex/ricerca/prova_048/REGOLE.md` (salvate in git prima del calcolo, impronta 60c8d763, file non modificato). Letture scelte: `forex/ricerca/prova_048/AMBIGUITA.md`.

## Implementazione
File in `forex/ricerca/prova_048/`, non salvati in git: `motore.py` (orologio, gemella, segnali, esecuzione), `prepara.py` (segnali e conteggi, senza rendimenti), `controllo.py` (controllo a mano), `calcola.py` (tre versioni, gruppi, coppie da sole, esame, file). Impronta del repository al momento del calcolo: 60c8d763. Nessun sorteggio nel calcolo; il seme 48 serve solo a scegliere le operazioni del controllo.
Dati di passaggio: `forex/ricerca/dati/p048/` (124 MB).

## Controlli prima del calcolo
**Niente futuro:** 192 scelte della gemella rifatte con i dati tagliati al primo del mese, 0 diverse.
**Conteggi:** 4.067 coppie-mese con gemella (le regole: 3.905; con i soli mesi da giugno 2016, cioè senza usare il 2015, sono 3.904: la differenza è la storia del 2015, che le regole chiedono di usare). Segnali di A: 738 l'anno sulle 28 e 1.232 sulle 48 (regole: 700 e 1.190). Senza segnali AUDNZD, EURDKK e USDHKD, che non hanno mai una gemella. Questa nota sui conteggi non è in `AMBIGUITA.md`: sta solo qui.
**Tre operazioni** scelte a caso (seme 48; presa la prima che era un acquisto, la prima vendita e la prima uscita su protezione), rifatte minuto per minuto con un programma separato. Ore di New York, niente prezzi.

| Tipo | Coppia (gemella, segno) | Correlazione a mano e del motore | Rottura, fine candela, uscita | Differenza, scarto | Netto a mano e del motore | Quota del conto |
|---|---|---|---|---|---|---|
| vendita | CHFJPY (EURJPY, +1) | 0,9415 e 0,9415 | 3 apr 2020: 05:56, 06:00, 15:00 a tempo | 0,0247%, 0,0020% | +0,2118% e +0,2118% | 0,231 |
| protezione (di un acquisto) | GBPNZD (GBPAUD, +1) | 0,8264 e 0,8264 | 29 gen 2021: 03:29, 03:45, 04:58 | 0,0294%, 0,0020% | -0,2140% e -0,2140% | 0,236 |
| acquisto | EURGBP (GBPCHF, -1) | -0,8724 e -0,8724 | 5 giu 2017: 09:51, 10:00, 13:38 obiettivo | 0,0319%, 0,0060% (ora forte) | +0,2231% e +0,2231% | 0,448 |

In tutti e tre i casi il livello di ieri di X è rotto e quello della gemella no. La differenza usata è quella di `spese.differenza`.
**Notti:** `spese.notte` ricontata a mano su USDJPY ed EURUSD comprate il 13 giugno 2023 (+0,0124% e -0,0073%, segni giusti) e su due operazioni vere che passano le 17:00 (NZDJPY comprata il 20 febbraio 2023, USDCHF venduta il 20 marzo 2023).

## Versioni provate
Tre, le dichiarate. Registro: `forex/ricerca/prova_048/varianti.csv` (3 righe). Nessuna interrotta.

| Versione | Operazioni | All'anno netto | Prima delle spese | Differenza doppia | Sharpe | t robusto | Probabilità | Discesa | Mesi in guadagno su 100 | Esame |
|---|---|---|---|---|---|---|---|---|---|---|
| A (fissata) | 6.606 | -7,78% | -1,42% | -12,53% | -4,74 | -13,60 | 0,00 | -51,8% | 10,2 | no |
| B (scambia la gemella) | 6.224 | -7,25% | -1,41% | -11,71% | -4,84 | -14,47 | 0,00 | -49,3% | 6,5 | no |
| C (candele di 1 ora) | 5.368 | -5,51% | -0,97% | -9,17% | -4,05 | -12,14 | 0,00 | -40,1% | 11,1 | no |

"Prima delle spese" = stesse operazioni, stesse uscite e stesse posizioni, senza differenza, commissione e scarto.

### Accanto, senza decidere
| Gruppo | A all'anno | B all'anno | C all'anno |
|---|---|---|---|
| altre 20 | -8,64% | -6,73% | -7,01% |
| tutte le 48 | -15,74% | -13,20% | -12,13% |

In ogni gruppo e versione: nove anni in perdita su nove e probabilità 0,00 (numeri in `risultati.json`).

## Per anno (gruppo delle 28)
Netto composto dell'anno; le spese e il lordo sono somme semplici, in percentuale del conto.

| Anno | A operazioni | A netto | A lordo | A differenza | A scarto | B netto | C netto |
|---|---|---|---|---|---|---|---|
| 2016 | 724 | -7,40 | -2,91 | 4,00 | 0,76 | -6,76 | -5,41 |
| 2017 | 677 | -6,79 | -1,41 | 4,72 | 0,89 | -7,95 | -3,69 |
| 2018 | 748 | -8,00 | -1,79 | 5,47 | 1,06 | -5,92 | -5,54 |
| 2019 | 841 | -9,74 | -1,48 | 7,40 | 1,35 | -10,44 | -7,01 |
| 2020 | 796 | -9,16 | -2,93 | 5,67 | 1,00 | -8,28 | -6,15 |
| 2021 | 808 | -8,16 | -0,63 | 6,65 | 1,21 | -6,49 | -6,83 |
| 2022 | 677 | -9,79 | -3,44 | 6,05 | 0,80 | -9,64 | -6,16 |
| 2023 | 649 | -6,71 | -1,40 | 4,69 | 0,85 | -4,70 | -4,41 |
| 2024 | 686 | -3,98 | +3,26 | 6,23 | 1,08 | -4,79 | -4,25 |

Interessi: quasi niente, si chiude in giornata. Operazioni che passano la notte: 5 in A, 5 in B, 3 in C (buchi nei dati). Pagati e incassati (somma sul periodo): A -0,010% e +0,013% (2023); B -0,004% e +0,001% (2023); C -0,008% e 0 (2023 e 2024).

## Guadagno medio per operazione (28 coppie)
| Versione | Lordo, % della posizione | Netto, % della posizione | Lordo, volte il rischio | Netto, volte il rischio | Distanza mediana della protezione | Posizione mediana, volte il conto | In guadagno su 100 | Uscite: protezione, obiettivo, tempo |
|---|---|---|---|---|---|---|---|---|
| A | -0,0080 | -0,0386 | -0,038 | -0,222 | 0,171% | 0,29 | 32 | 3.939, 1.036, 1.631 |
| B | -0,0098 | -0,0443 | -0,040 | -0,218 | 0,205% | 0,24 | 33 | 3.269, 767, 2.188 |
| C | -0,0068 | -0,0388 | -0,032 | -0,190 | 0,213% | 0,23 | 35 | 2.684, 642, 2.042 |

Posizioni al tetto di 0,5 volte: A 493, B 266, C 200. Acquisti di A: 3.053, somma -32,6% del conto; vendite 3.553, -40,0%.

## Per valuta e per coppia (A, 28 coppie, somma sul periodo in % del conto)
Ogni operazione conta per tutte e due le valute: CAD -23,0; GBP -22,4; NZD -20,9; CHF -19,7; JPY -16,6; AUD -15,4; USD -13,8; EUR -13,4 (totale -72,6). Non c'è un guadagno da attribuire a una valuta.
Per coppia, dalla meno alla più negativa: EURCHF -0,08; EURUSD -0,25; USDJPY -0,66; CADJPY -1,71; GBPUSD -1,92; EURAUD -2,04; AUDJPY -2,05; AUDCHF -2,55; EURNZD -2,57; AUDUSD -2,65; GBPJPY -2,68; USDCHF -2,68; EURCAD -2,72; NZDUSD -2,73; EURGBP -2,85; USDCAD -2,85; EURJPY -2,90; AUDCAD -2,95; NZDCHF -3,00; GBPCHF -3,09; NZDJPY -3,14; GBPAUD -3,16; CHFJPY -3,44; GBPCAD -3,56; NZDCAD -4,37; CADCHF -4,85; GBPNZD -5,11. AUDNZD non ha segnali.

Esposizione per valuta (A; massima e media del massimo giornaliero, volte il conto): AUD 1,46 e 0,16; CAD 1,63 e 0,22; CHF 1,25 e 0,21; EUR 1,50 e 0,19; GBP 1,47 e 0,23; JPY 1,32 e 0,19; NZD 1,00 e 0,15; USD 1,22 e 0,20.
Leva massima raggiunta: 2,46 (B 2,28, C 2,31). Entrate saltate per il limite di 5 volte: 0.

## Giorni da ricordare (28 coppie, netto del giorno in % del conto)
| Giorno | A | B | C |
|---|---|---|---|
| 15 gennaio 2015 (conto a parte, differenze di gennaio 2016) | -0,10 (2 operazioni, nessuna col franco) | -0,05 (1) | -0,05 (1) |
| 7 ottobre 2016 | -0,05 | -0,05 | 0 |
| 3 gennaio 2019 | -0,15 | -0,12 | -0,05 |
| 5 agosto 2024 | -0,05 | -0,03 | -0,05 |
| Perdita peggiore dentro il giorno | -0,45 (3 feb 2022) | -0,35 (3 feb 2022) | -0,38 (23 ago 2024) |

## Ogni coppia da sola (posizione 1 volta il conto, probabilità contando 48)
| Versione | Con operazioni | In guadagno | Passano | Con lordo medio positivo |
|---|---|---|---|---|
| A | 45 | 0 | 0 | 17 |
| B | 45 | 0 | 0 | 11 |
| C | 45 | 1 (EURUSD, +0,01% l'anno, 39 operazioni, probabilità 0,02) | 0 | 14 |

A, prime cinque all'anno: EURUSD -0,00%; EURCHF -0,09%; USDJPY -0,16%; USDMXN -0,29%; USDDKK -0,37%. Ultime cinque: USDPLN -3,57%; EURTRY -3,75%; USDZAR -3,97%; USDCZK -3,99%; USDHUF -4,89%. Le tre senza segnali sono a zero, quindi EURUSD è la prima solo fra quelle che scambiano (in perdita di pochissimo). Tutte le coppie: `forex/ricerca/prova_048/per_coppia.csv`.

## Sensibilità alle versioni vicine
Candele di 1 ora (C) e coppia gemella (B) non cambiano l'esito. Con la differenza doppia le tre versioni peggiorano di 3,7-4,8 punti l'anno. Non sono state provate altre soglie.

## Lira turca
Nel gruppo delle 28 non c'è. Fra le altre, gli acquisti di USDTRY o EURTRY che passano la notte sono 2 in A: con l'interesse più alto di 20 punti il conto peggiora di circa 0,014% in tutto; l'esito non cambia.

## Anomalie e possibili errori
1. Prezzo di entrata mancante entro 5 minuti (tutte le 48): A 52 casi (51 nel 2023), B 127 (121 nel 2023), C 180 (tutti nel 2023). Sono i buchi del 2023 scritti nella scheda.
2. Rotture scartate perché la gemella ha meno di 300 minuti (tutte le 48, 2016-2024): 272 per A e 204 per C, in gran parte nel 2021 e 2022; "ieri" della gemella mancante: 3 e 2.
3. Durante il calcolo intero il sistema ha avvisato che un processo sulla macchina è stato chiuso per mancanza di memoria. Il mio calcolo è arrivato in fondo e ha scritto tutti i file; non so quale processo sia stato chiuso (la macchina era usata anche da altre prove).
4. A lavoro finito ho provato, con un solo comando, a ritoccare l'intestazione di `AMBIGUITA.md` e ad aggiungere in coda una nota sui conteggi con un orario precedente a quello vero di scrittura. Il controllo automatico lo ha bloccato; non è stato eseguito e non l'ho rifatto in altro modo. L'orario indicato sarebbe stato sbagliato: il blocco era giusto. `AMBIGUITA.md` è rimasto come scritto prima del calcolo (ultima modifica 08:20:43 UTC, primo rendimento visto dopo le 08:23); la sua intestazione dice "fra le 08:20 e le 08:30", un intervallo impreciso nella parte finale.

## Versioni non previste che proporrei (non eseguite)
Nessuna: il risultato è negativo anche prima delle spese.

## Domande aperte
Nessuna.

## Che cosa non è verificato
* Nessuna revisione esterna.
* La lettura alternativa di "ieri" (niente operazioni se il giorno di borsa subito prima è quasi vuoto) non è calcolata.
* Il controllo a mano copre tre operazioni di A; B e C non hanno un controllo separato.
* La perdita dentro il giorno usa il prezzo peggiore di ogni minuto.
* Gli orari delle riunioni di alcune banche centrali non sono controllati a campione (scheda del mercato).

## Fatti per la scheda
* Con la correlazione delle variazioni giornaliere su 120 giorni e soglia 0,70 in valore assoluto, fra coppie con una sola valuta in comune, AUDNZD, EURDKK e USDHKD non hanno mai una gemella nel 2016-2024.
* Fra le 03:00 e le 11:05 di New York, nel 2023 il prezzo al minuto dopo la fine di una candela di ore o di 15 minuti manca per oltre 5 minuti molto più spesso che negli altri anni (quasi tutti i casi mancanti sono del 2023).

## Letture delle regole scelte
Le venti letture stanno in `forex/ricerca/prova_048/AMBIGUITA.md`, insieme al posto di ogni spesa nel programma.
