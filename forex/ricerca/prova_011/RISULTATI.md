# Prova 011: risultati (2016-2024)

## Riepilogo
**Esame intero: no**, in tutte e tre le letture.
| Lettura | Netto positivo | Anni in perdita | t robusto (soglia 3) | Probabilità (soglia 0,80) | Rendimento l'anno | Esito |
|---|---|---|---|---|---|---|
| 1. Gruppo delle 28, versione A (decide) | no | 9 su 9 | -24,73 | 0,00 | -42,8% | esame intero: no |
| 2. Gruppo delle altre 20, versione A | no | 9 su 9 | -30,21 | 0,00 | -63,9% | esame intero: no |
| 3. Ogni coppia da sola (48) | 0 coppie su 48 | 9 su 9 in tutte (EURDKK: nessuna operazione) | il più alto 0,00 (EURDKK); fra quelle con operazioni -2,42 (USDHKD) | 0,00 in tutte | la meno peggio con più di 100 operazioni: AUDNZD -2,8% | 0 passano |

## La prova come è scritta
`REGOLE.md` (commit 1a67284f): ordini a limite contro il movimento sulla cifra tonda sopra e sotto il prezzo delle 07:00 di Londra, protezione e obiettivo a 0,25 volte l'ampiezza, chiusura alle 16:00. Letture scelte in `AMBIGUITA.md`, scritte prima del calcolo.

## Implementazione
`motore.py` (regole), `esegui.py` (versioni, file, esame), `controllo.py` (tre operazioni rifatte a parte). Non ancora salvati in git (niente commit da parte mia). Riepilogo completo in `forex/ricerca/dati/p011/riepilogo.json`.
Da rifare: `python3 -m forex.ricerca.prova_011.esegui` (nessuna parte casuale; seme 11 solo per scegliere le operazioni controllate).
File: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_A_doppia.csv`, `serie_A20.csv`, `serie_coppie_A.csv.gz` (coppia da sola, posizione pari al conto), `per_coppia.csv`, `operazioni_*.csv.gz`.

## Controllo a mano di tre operazioni (prima del calcolo intero)
Coppie e operazioni scelte a caso, rifatte con pandas dai minuti senza usare il motore per prezzi e spese. Netto a mano e netto del motore coincidono in tutte e tre. Ora di Greenwich; tutte vendite sul livello alto.
| | CADJPY 22/3/2022 | USDHUF 6/10/2022 | USDZAR 6/4/2016 |
|---|---|---|---|
| Primo prezzo, ampiezza | 95,590; 0,876% | 425,004; 2,035% | 15,02097; 1,907% |
| Livello, protezione, obiettivo | 96,00; 96,210; 95,790 | 427,00; 429,172; 424,828 | 15,10; 15,172; 15,028 |
| Entrata (massimo del minuto, differenza) | 10:20 (96,031; 0,0244%) | 08:03 (427,586; 0,0697%) | 08:02 (15,12419; 0,0633%) |
| Uscita | 12:55 obiettivo, 95,790 | 12:27 protezione, 429,215 | 08:06 protezione, 15,1735 |
| Spese in più, interessi | 0, 0 (scarto 0) | scarto 0,01%, 0 | scarto 0,01%, 0 |
| Netto sulla posizione | +0,2191% | -0,5187% | -0,4868% |
In tutte e tre il livello non era stato passato prima. Le versioni B e C non sono state controllate a mano.

## Versioni provate
Tre (A, B, C), più la riga "differenza doppia" richiesta dalle regole accanto. Registro: `varianti.csv` (anche il controllo a mano, annotato dopo). Nessuna versione non dichiarata.

## Risultati per versione
Guadagni medi per operazione in percento della posizione. "Prima delle spese" = netto più le spese contate: stesse operazioni, con la regola di esecuzione prudente ancora dentro.
| | A (28) | B (28) | C (28) | A differenza doppia | A (altre 20) |
|---|---|---|---|---|---|
| Operazioni (l'anno) | 22.324 (2.480) | 37.938 (4.215) | 21.904 (2.434) | 19.335 (2.148) | 20.732 (2.304) |
| Medio prima delle spese | -0,039% | -0,038% | -0,011% | -0,061% | -0,069% |
| Medio dopo le spese | -0,075% | -0,075% | -0,051% | -0,131% | -0,147% |
| Quota riuscita (netto positivo) | 31,6% | 31,2% | 32,7% | 18,7% | 22,4% |
| Obiettivo / (obiettivo + protezione) | 29,4% | 28,9% | 32,0% | 15,8% | 20,0% |
| Obiettivo / protezione / fine giornata | 26/63/10% | 26/64/10% | 30/63/8% | 14/77/8% | 18/73/9% |
| Rendimento l'anno | -42,8% | -61,2% | -31,3% | -57,3% | -63,9% |
| Discesa più grande | -99,3% | -99,98% | -96,6% | -99,95% | -99,99% |
| Sharpe (260 giorni) | -12,9 | -16,3 | -11,9 | -17,3 | -18,6 |
| t robusto; probabilità | -24,7; 0,00 | -32,3; 0,00 | -24,4; 0,00 | -26,7; 0,00 | -30,2; 0,00 |
| Differenza, scarto e supplementi, % del conto l'anno | 27% | 46% | 29% | 45% | 53% |
| Notte pagata / incassata (totale, % conto) | 0,004 / 0,008 (3 notti) | 0,005 / 0,009 (5) | 0,004 / 0,003 (4) | 0,004 / 0 (2) | 0 / 0 |
| Posizioni insieme al massimo (volte il conto) | 15 (4,5) | 16 (4,8) | 16 (4,8) | 14 (4,2) | 10 (3,0) |
| Saltate per i tetti | 3 | 40 | 0 | 3 | 6 |
| Coppie in guadagno nel gruppo | 0 | 0 | 0 | 0 | 0 |

Le spese contate superano la stima delle regole (circa 21% l'anno per A) per lo scarto e i supplementi (4.056 esecuzioni "per 3").

### Per anno
| Anno | A | B | C | A doppia | A altre 20 | Operazioni A | A medio prima / dopo | A riuscite |
|---|---|---|---|---|---|---|---|---|
| 2016 | -46,2% | -61,9% | -34,7% | -65,5% | -61,9% | 3.138 | -0,032 / -0,066% | 37% |
| 2017 | -41,5% | -59,8% | -31,6% | -56,9% | -55,0% | 2.582 | -0,033 / -0,069% | 34% |
| 2018 | -39,8% | -57,1% | -26,8% | -53,1% | -69,2% | 2.364 | -0,039 / -0,071% | 31% |
| 2019 | -33,3% | -50,7% | -22,7% | -45,3% | -43,3% | 1.949 | -0,036 / -0,069% | 29% |
| 2020 | -51,2% | -68,8% | -41,5% | -63,0% | -73,5% | 2.543 | -0,053 / -0,094% | 28% |
| 2021 | -32,8% | -53,0% | -24,5% | -44,0% | -56,2% | 2.032 | -0,034 / -0,065% | 30% |
| 2022 | -51,8% | -71,2% | -40,1% | -69,0% | -76,1% | 3.020 | -0,040 / -0,080% | 33% |
| 2023 | -43,6% | -63,1% | -29,9% | -57,7% | -67,9% | 2.473 | -0,038 / -0,077% | 31% |
| 2024 | -41,7% | -60,0% | -26,9% | -53,6% | -59,9% | 2.223 | -0,043 / -0,081% | 27% |

### Giorni particolari e valute (accanto, senza decidere)
| | A | B | C | A altre 20 |
|---|---|---|---|---|
| 7 ottobre 2016 | +0,09% | -0,48% | -0,21% | -0,10% |
| 3 gennaio 2019 | -0,57% | -0,75% | -0,59% | -0,42% |
| 5 agosto 2024 | -1,64% | -1,66% | +2,41% | -1,19% |

Nessuna valuta dà guadagno: tutte sono in perdita in tutti i gruppi. Nel gruppo A la sterlina è nel 36% della perdita (GBP -1,80 su -5,01, somma dei guadagni giornalieri; ogni coppia conta per le sue due valute); poi NZD -1,32, CAD -1,28, JPY -1,26, EUR -1,23, AUD -1,14, USD -1,00, CHF -0,97. Nelle altre 20 il dollaro (-5,41 su -9,12) e l'euro (-2,88). Il 15 gennaio 2015 è fuori dai dati.

### Ogni coppia da sola (posizione pari al conto; tabella intera in `per_coppia.csv`)
0 coppie su 48 in guadagno, nemmeno prima delle spese. Le "prime" sono quelle che perdono meno.
| | Coppia | Operazioni | Medio prima | Medio dopo | Riuscite | L'anno |
|---|---|---|---|---|---|---|
| Prime cinque | EURDKK | 0 | - | - | - | 0,0% |
| | USDHKD | 14 | -0,010% | -0,041% | 0% | -0,1% |
| | AUDNZD | 388 | -0,029% | -0,065% | 21% | -2,8% |
| | EURCHF | 547 | -0,031% | -0,057% | 28% | -3,4% |
| | USDDKK | 483 | -0,029% | -0,066% | 36% | -3,5% |
| Ultime cinque | EURHUF | 1.484 | -0,076% | -0,161% | 8% | -23,3% |
| | USDPLN | 2.143 | -0,052% | -0,115% | 29% | -24,1% |
| | EURTRY | 1.284 | -0,111% | -0,236% | 17% | -28,7% |
| | USDZAR | 1.819 | -0,089% | -0,170% | 28% | -29,2% |
| | USDHUF | 1.906 | -0,093% | -0,184% | 18% | -32,3% |

## Sensibilità alle versioni vicine
Passo dimezzato (B): stesso guadagno medio per operazione di A, più operazioni e quindi perdita maggiore. Candela di rifiuto (C): perdita media più piccola ma sempre negativa, anche prima delle spese. Differenza doppia: peggio di molto. Nessuna versione vicina cambia l'esito.

## Anomalie e possibili errori
1. **La regola di esecuzione sposta le distanze vere.** Per vendere a limite il prezzo deve passare il livello di una differenza, l'obiettivo di un'altra ancora, e la protezione di chi è venduto scatta sul prezzo d'acquisto. Partendo dal prezzo del momento dell'entrata, la protezione è più vicina di 0,25 ampiezze e l'obiettivo più lontano di circa due-tre differenze. Per questo la quota sull'obiettivo è molto sotto 50% anche "prima delle spese". È la regola scritta, non un difetto trovato nel codice; però il 29% **non** è la frequenza di rimbalzo dello studio e non si può confrontare con essa, né con la soglia 58% del conto a mente (che supponeva distanze uguali).
2. Di conseguenza "medio prima delle spese" non misura il segnale senza costi: contiene ancora il costo della regola prudente (il riempimento al livello quando il prezzo è già oltre, l'obiettivo da passare).
3. Nel minuto di entrata conta solo la protezione (regola scritta): pesa contro.
4. Protezioni saltate (apertura del minuto già oltre): 197 in A, 320 in B, 217 in C, 1.009 nelle altre 20.
5. Giorni-coppia saltati nel gruppo delle 28: 364 senza primo prezzo entro le 07:15, 280 senza ampiezza (soprattutto i primi dieci giorni del 2016); altre 20: 429 e 290. Giorni-coppia con uscita oltre 15 minuti dopo le 16:00: 1.757 e 1.252 (non tutti con una posizione aperta). Buchi noti del 2023 non riempiti.
6. Con perdite così il conto composto finisce quasi a zero: le discese vicine al 100% vengono da qui.
7. Giorni efficaci di A: 959 su 2.336 (rendimenti legati fra giorni vicini).

## Versioni non previste che proporrei (non eseguite)
Solo come misura, non come strategia: gli stessi livelli senza differenza né scarto (nemmeno nella condizione di esecuzione), per sapere se la frenata sulle cifre tonde esiste nei dati prima di ogni costo. Servirebbe una prova nuova o il sì scritto della sessione principale.

## Domande aperte
Nessuna che blocchi l'esito. Da decidere: fare o no la misura qui sopra.

## Cosa non è verificato
Nessuna revisione indipendente. Controllate a mano solo tre operazioni della versione A (nessuna di B e C, nessuna con notte o supplemento "per 3"). Dentro il minuto l'ordine dei prezzi non si conosce. Le differenze sono misurate su mesi a campione; lo scarto è una stima. Il 2025-2026 non è stato aperto.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (17 punti e l'elenco di dove sta ogni spesa).
