# Prova 024: ogni valuta scende nelle ore di lavoro di casa sua (2016-2024)

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni: netto non positivo e tutti gli anni dal 2016 al 2024 in perdita.

| Condizione (versione fissata A) | Richiesto | Risultato | Passa |
|---|---|---|---|
| Guadagno netto dopo le spese | positivo | -21,03% l'anno; 10.000 $ diventano 1.199 $ | no |
| Anni in perdita | nessuno | 9 su 9 | no |
| t robusto | almeno 3 | -8,82 | no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,00 | no |

Mesi in guadagno: 16,7 su 100. Prima delle spese il tratto europeo vale 1,56% del conto l'anno; la differenza fra i prezzi ne costa 21,66 e lo scarto 3,18.
Quel poco di lordo viene dalle coppie con il dollaro (1,82% l'anno); le dodici senza dollaro fanno -0,27%: è una delle cose che le regole indicano come fallimento.

## La prova come è scritta
`REGOLE.md` (salvataggio 516e847f, invariato). Letture scelte e posto di ogni spesa: `AMBIGUITA.md`, scritto prima del primo rendimento.

## Implementazione
`motore.py` (operazioni, spese, valore minuto per minuto), `conti.py` (calcolo intero), `controllo_mano.py` e `controllo_notte.py`. Nessun commit. Seme 0, niente di casuale.
Per rifare: `python3 -m forex.ricerca.prova_024.conti` (circa 70 secondi). Tabelle grezze: `forex/ricerca/dati/p024/tabelle.txt`.
File: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_A.csv.gz` (coppia da sola a 1 volta il conto), `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz`, `varianti.csv`.

## Controllo a mano (prima del calcolo intero)
Rifatto senza il motore, dai minuti: ora di entrata e uscita, lato, differenza, scarto e netto coincidono in tutti i casi.

| Coppia | Giorno | Lato | Entrata (Greenwich / New York) | Uscita (Greenwich / Londra) | Differenza | Scarto |
|---|---|---|---|---|---|---|
| USDCHF | 12 giugno 2018 | compra | 06:10 / 02:10 | 10:50 / 11:50 | 0,0193% | 0,002% |
| GBPJPY | 15 novembre 2017 | vende | 07:10 / 02:10 | 11:50 / 11:50 | 0,0203% | 0,002% |
| EURCAD (ore legali non coincidenti) | 16 marzo 2021 | compra | 15:10 / 11:10 | 20:40 / 20:40 | 0,0220% | 0,002% |
| NZDCHF (tratto di Tokyo) | 12 luglio 2022 | vende | 00:10 / 20:10 del giorno prima | 06:00 / 07:00 | 0,1477% (già per 3) | 0,002%, per 3 all'uscita |

Notte (controllo fatto dopo il calcolo, sulla prima operazione con notte di euro-dollaro): 20 febbraio 2023, comprata alle 11:10 di New York, uscita alle 17:00 perché mancano i prezzi dalle 16:00; interessi -0,00799%, coincide. Segno controllato (giugno 2023): dollaro-franco comprata incassa, euro-dollaro comprata paga. Protezioni: non ce ne sono.

## Versioni provate
Tre, quelle dichiarate (A fissata, B, C), più le coppie da sole (58 serie; in `varianti.csv` una riga riassuntiva, i numeri in `per_coppia.csv`). Una sola corsa, nessun errore. La differenza doppia e il conto senza i mesi con i buchi sono controlli richiesti o dichiarati, non versioni.

## Risultati per versione e per anno
| | A (europeo) | B (europeo e altra valuta) | C (altra valuta) |
|---|---|---|---|
| Operazioni | 39.623 | 78.785 | 39.162 |
| Netto l'anno | -21,03% | -41,36% | -25,72% |
| Discesa più grande | -88,74% | -99,24% | -93,37% |
| Sharpe | -2,94 | -5,35 | -5,20 |
| t robusto | -8,82 | -16,04 | -15,32 |
| Probabilità | 0,00 | 0,00 | 0,00 |
| Mesi in guadagno su 100 | 16,7 | 4,6 | 6,5 |
| Anni in perdita | 9 | 9 | 9 |
| Perdita peggiore dentro il giorno | -4,07% | -8,67% | -6,78% |
| Giorno della perdita peggiore | 24 giugno 2016 | 24 giugno 2016 | 24 giugno 2016 |
| Leva massima aperta | 3,0 | 3,0 | 1,59 |

Conto medio l'anno (percentuale del conto, somma dei giorni):

| | Prima delle spese | Differenza | Scarto | Interessi incassati | Interessi pagati | Netto |
|---|---|---|---|---|---|---|
| A | +1,56 | 21,66 | 3,18 | 0,0001 | 0,0000 | -23,28 |
| B | +2,79 | 48,78 | 6,80 | 0,0001 | 0,0568 | -52,84 |
| C | +1,23 | 27,12 | 3,62 | 0,0000 | 0,0568 | -29,55 |

| Anno | A netto | A prima delle spese | B netto | B prima delle spese | C netto | C prima delle spese |
|---|---|---|---|---|---|---|
| 2016 | -13,48 | +8,89 | -33,74 | +9,05 | -23,39 | +0,16 |
| 2017 | -12,48 | +9,77 | -27,73 | +16,82 | -17,42 | +7,05 |
| 2018 | -14,23 | +7,77 | -34,75 | +6,54 | -23,91 | -1,23 |
| 2019 | -17,80 | +3,54 | -39,54 | -0,64 | -26,42 | -4,19 |
| 2020 | -22,57 | +0,66 | -47,38 | -3,09 | -32,00 | -3,75 |
| 2021 | -24,96 | -5,60 | -45,01 | -5,23 | -26,70 | +0,37 |
| 2022 | -30,54 | -5,49 | -56,10 | -10,60 | -36,73 | -5,12 |
| 2023 | -31,04 | -7,94 | -46,36 | +0,65 | -22,19 | +8,59 |
| 2024 | -19,28 | +2,40 | -35,81 | +11,58 | -20,44 | +9,18 |

(Netto: conto composto, in percentuale. Prima delle spese: somma dei giorni.)

### Giro medio (percentuale della posizione)
| Tratto | Giri | Prima delle spese | Differenza | Scarto | Dopo le spese | Giri positivi su 100, prima / dopo |
|---|---|---|---|---|---|---|
| europeo | 39.623 | +0,0020% | 0,0278% | 0,0041% | -0,0299% | 49,9 / 44,9 |
| America | 18.172 | +0,0046% | 0,0347% | 0,0040% | -0,0342% | 50,5 / 42,7 |
| Asia e Oceania | 20.990 | -0,0010% | 0,0358% | 0,0053% | -0,0421% | 49,3 / 41,1 |

### Per coppia nel gruppo (percentuale del conto l'anno, quota 3/17)
| Coppia | A prima | A netto | B prima | B netto | C prima | C netto |
|---|---|---|---|---|---|---|
| AUDCHF | -0,23 | -2,05 | -0,35 | -5,20 | -0,12 | -3,16 |
| CADCHF | -0,03 | -1,75 | -0,05 | -3,92 | -0,02 | -2,17 |
| CHFJPY | -0,10 | -1,33 | -0,24 | -2,86 | -0,14 | -1,53 |
| EURAUD | -0,08 | -1,37 | +0,08 | -2,59 | +0,16 | -1,22 |
| EURCAD | +0,11 | -1,11 | -0,11 | -2,48 | -0,22 | -1,37 |
| EURJPY | +0,16 | -0,80 | +0,24 | -1,80 | +0,07 | -1,00 |
| EURNZD | +0,13 | -1,39 | +0,35 | -2,84 | +0,22 | -1,45 |
| EURUSD | +0,43 | -0,40 | +0,67 | -0,94 | +0,24 | -0,54 |
| GBPAUD | -0,22 | -1,64 | -0,41 | -3,43 | -0,19 | -1,79 |
| GBPCAD | -0,03 | -1,60 | -0,30 | -3,32 | -0,27 | -1,72 |
| GBPJPY | -0,00 | -1,21 | -0,27 | -2,82 | -0,26 | -1,61 |
| GBPNZD | -0,01 | -1,80 | -0,13 | -3,95 | -0,12 | -2,15 |
| GBPUSD | +0,24 | -0,75 | +0,41 | -1,52 | +0,17 | -0,77 |
| NZDCHF | +0,01 | -2,03 | -0,02 | -5,47 | -0,04 | -3,44 |
| USDCHF | +0,22 | -0,91 | +0,36 | -2,09 | +0,14 | -1,18 |
| USDNOK | +0,39 | -1,77 | +1,20 | -4,30 | +0,82 | -2,54 |
| USDSEK | +0,55 | -1,39 | +1,35 | -3,30 | +0,80 | -1,91 |

### Per valuta (somma delle coppie che la contengono, percentuale del conto l'anno)
| Valuta | A prima | A netto | B prima | B netto | C prima | C netto |
|---|---|---|---|---|---|---|
| AUD | -0,53 | -5,05 | -0,68 | -11,22 | -0,15 | -6,17 |
| CAD | +0,06 | -4,46 | -0,46 | -9,71 | -0,52 | -5,26 |
| CHF | -0,12 | -8,07 | -0,30 | -19,53 | -0,18 | -11,47 |
| EUR | +0,75 | -5,06 | +1,22 | -10,65 | +0,47 | -5,59 |
| GBP | -0,01 | -7,00 | -0,69 | -15,04 | -0,68 | -8,04 |
| JPY | +0,06 | -3,34 | -0,27 | -7,48 | -0,33 | -4,14 |
| NOK | +0,39 | -1,77 | +1,20 | -4,30 | +0,82 | -2,54 |
| NZD | +0,14 | -5,22 | +0,20 | -12,26 | +0,06 | -7,04 |
| SEK | +0,55 | -1,39 | +1,35 | -3,30 | +0,80 | -1,91 |
| USD | +1,82 | -5,21 | +3,99 | -12,16 | +2,17 | -6,95 |

Nessuna valuta ha un guadagno netto.

### Esposizione netta su ogni valuta (multipli del conto, tutte le coppie presenti)
| Tratto | AUD | CAD | CHF | EUR | GBP | JPY | NOK | NZD | SEK | USD |
|---|---|---|---|---|---|---|---|---|---|---|
| europeo | +0,53 | +0,53 | -0,88 | -0,88 | -0,88 | +0,53 | -0,18 | +0,53 | -0,18 | +0,88 |
| America | | -0,53 | +0,35 | +0,35 | +0,35 | | +0,18 | | +0,18 | -0,88 |
| Asia e Oceania | -0,53 | | +0,53 | +0,53 | +0,53 | -0,53 | | -0,53 | | |

Non sono 17 scommesse diverse: è quasi una scommessa sola, le europee contro le altre.

### Giorni da guardare
15 gennaio 2015: fuori dal periodo.

| Giorno | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | +0,45% | +0,69% | +0,24% |
| 3 gennaio 2019 | +0,50% | +0,45% | -0,05% |
| 5 agosto 2024 | +0,55% | +0,49% | -0,07% |

## Coppie da sole (versione A, 1 volta il conto, all'anno)
Nessuna delle 58 serie passa. In versione A 0 coppie in guadagno su 24; prima delle spese sono positive 9 su 17 del gruppo e 6 su 7 di quelle a parte. In B e C 0 in guadagno su 17.

| Coppia | Gruppo | Netto | Prima delle spese | Differenza | t robusto | Anni in perdita |
|---|---|---|---|---|---|---|
| EURUSD | gruppo | -2,30% | +2,43% | 3,63% | -1,78 | 8 |
| GBPUSD | gruppo | -4,27% | +1,39% | 4,57% | -2,61 | 9 |
| EURJPY | gruppo | -4,53% | +0,92% | 4,39% | -2,86 | 8 |
| USDCHF | gruppo | -5,09% | +1,22% | 5,30% | -3,92 | 8 |
| EURCAD | gruppo | -6,15% | +0,65% | 5,87% | -5,39 | 9 |
| GBPJPY | gruppo | -6,77% | -0,01% | 5,77% | -3,54 | 8 |
| USDDKK | a parte | -6,92% | +2,73% | 4,52% | -5,60 | 9 |
| CHFJPY | gruppo | -7,37% | -0,55% | 5,94% | -5,19 | 9 |
| EURAUD | gruppo | -7,55% | -0,47% | 6,23% | -5,65 | 9 |
| EURNZD | gruppo | -7,64% | +0,75% | 7,55% | -5,62 | 9 |
| USDSEK | gruppo | -7,72% | +3,11% | 9,93% | -4,14 | 9 |
| GBPCAD | gruppo | -8,77% | -0,16% | 7,86% | -6,18 | 9 |
| GBPAUD | gruppo | -8,97% | -1,24% | 6,98% | -5,86 | 9 |
| USDPLN | a parte | -8,99% | +8,56% | 12,53% | -4,62 | 9 |
| USDTRY | a parte | -9,16% | +11,65% | 15,58% | -2,69 | 9 |
| CADCHF | gruppo | -9,50% | -0,14% | 8,70% | -7,38 | 9 |
| USDNOK | gruppo | -9,72% | +2,19% | 11,13% | -4,58 | 9 |
| GBPNZD | gruppo | -9,82% | -0,04% | 9,11% | -6,41 | 9 |
| NZDCHF | gruppo | -10,98% | +0,07% | 10,53% | -7,32 | 9 |
| AUDCHF | gruppo | -11,05% | -1,28% | 9,25% | -7,29 | 9 |
| USDHUF | a parte | -13,90% | +10,11% | 19,55% | -6,20 | 9 |
| USDCZK | a parte | -17,55% | +3,43% | 17,30% | -11,21 | 9 |
| USDZAR | a parte | -17,96% | +2,66% | 16,76% | -6,25 | 9 |
| ZARJPY | a parte | -26,18% | -3,72% | 20,89% | -9,51 | 9 |

Nessuna operazione della versione A sulla lira ha pagato notti: il conto con 20 punti in più è uguale. Le altre coppie delle 48 sono "non applicabile" (due europee, oppure nessuna europea né rand).

## Sensibilità alle versioni vicine
Le tre versioni vanno nella stessa direzione: ogni giro in più aggiunge circa la sua spesa. Con la differenza doppia A fa -36,42% l'anno, B -64,05%, C -43,39%.

## Anomalie e possibili errori
1. **L'orario di Tokyo non sta fuori dai minuti per 3**, al contrario di quanto scritto nelle regole: le 15:00 di Tokyo, con l'ora legale britannica, sono le 7:00 di Londra. Applicato il per 3 (dal 2020; 6.867 operazioni). Costa circa 2,95% del conto l'anno in B e C; non cambia l'esito (il tratto asiatico è negativo già prima delle spese). La versione A non ne è toccata.
2. **Buchi del 2023**: in A 842 uscite su 4.380 del 2023 trovano il primo prezzo alle 12:00 di Londra invece che alle 11:50, dentro i minuti per 3. In B e C 301 operazioni americane su 1.588 del 2023 escono dopo le 17:00 di New York e pagano una notte, in tutti i giorni della settimana. In A le uscite in ritardo di oltre 5 minuti sono 916 (908 nel 2023), con 2 notti.
3. Senza i giorni dal 20 febbraio al 28 luglio 2023: A -19,74% l'anno (il 2023 senza quei giorni -12,12%, solo quei giorni -21,53%). B -40,63%, C -25,99%. L'esito non dipende dai buchi.
4. **Giorni senza entrata** su 2.336: tratto europeo da 4 a 8 per coppia del gruppo (USDTRY 32, ZARJPY 23); tratto americano da 58 a 73; tratto asiatico da 2 a 6. Nessuna operazione scartata per mancanza del prezzo di uscita. Elenco in `tabelle.txt`.
5. **Due comandi miei fermati dal controllo sull'indipendenza delle prove.** Il primo: dopo il calcolo, la lettura di `tabelle.txt` e `varianti.csv` della prova 024 con percorsi relativi dalla cartella comune. L'ho rifatta una volta, con lo stesso strumento, nominando per intero il solo `dati/p024/tabelle.txt`. Il secondo: un comando che montava questo rapporto con un programma, leggendo i miei file, e chiedeva lo stato di git. Non l'ho rifatto: il rapporto è scritto a mano con i numeri già letti. `varianti.csv` non è stato riletto. Non ho letto file di altre prove né i loro risultati; per il riuso del programma avevo cercato con `--include=*.py` le righe che salvano le serie per coppia e il registro.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Non verificato
Nessun revisore; 2025-2026 non visto; la tabella delle differenze è un campione e non il prezzo di ogni giorno; lo scarto è una stima; la misura del guadagno negli studi citati non è stata controllata; serie e operazioni salvate non rilette da un secondo programma.

## Fatti per la scheda
1. Nel 2023 circa 19 uscite su 100 fissate alle 11:50 di Londra trovano il primo prezzo alle 12:00, dentro i 5 minuti in cui la spesa va per 3.
2. Nel 2023, anche dal lunedì al giovedì, spesso mancano i prezzi fra le 16:00 e le 17:00 di New York: un'uscita alle 16:40 scivola alle 17:00 e paga una notte (circa 19 su 100 sulle coppie con dollaro o dollaro canadese contro una europea).
3. Le 15:00 di Tokyo sono le 7:00 di Londra quando vige l'ora legale britannica: dal 2020 cadono nei minuti in cui la spesa va per 3.

## Letture delle regole scelte
Sono le 11 di `AMBIGUITA.md`, scritte prima del calcolo.
