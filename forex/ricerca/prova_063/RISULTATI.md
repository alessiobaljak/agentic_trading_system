# Prova 63: risultati (2016-2024)

Calcolo del 2 gennaio 2027, 09:44-09:51 UTC. Il 2025-2026 non è stato letto.

## Riepilogo
**Versione fissata A: esame intero: no.** Netto non positivo (-1,80% l'anno composto); anni in perdita 2017, 2019, 2020, 2022, 2023, 2024; t robusto -0,14 (serve 3); probabilità 0,31 (serve 0,80). Anche B e C non passano. Nessuna delle 48 coppie da sola passa.

## La prova come è scritta
Regole: `/home/user/agentic_trading_system/forex/ricerca/prova_063/REGOLE.md`. Valore di prospettiva su 60 movimenti mensili; ogni mese si comprano le valute con il valore più basso e si vendono quelle con il più alto. Scambio il primo giorno del mese alle 10:30 di New York, leva 4. Ambiguità chiuse prima dei rendimenti in `/home/user/agentic_trading_system/forex/ricerca/prova_063/AMBIGUITA.md` (con la tabella di dove sta ogni spesa).

## Implementazione
Nella cartella della prova: `segnale.py`, `schemi.py`, `motore.py`, `controllo_mano.py`, `calcolo.py`. Impronta del repository alla partenza: b2b0d5d4 (niente salvataggi miei). Nessun numero casuale nelle versioni; seme 63 solo per scegliere le tre operazioni del controllo. Dati in `forex/ricerca/dati/p063/` (5,9 MB).
Ordine: `python3 -m forex.ricerca.prova_063.segnale`, poi `.controllo_mano`, poi `.calcolo`.

## Controlli prima del calcolo
* Formula: 60 movimenti a +1% danno 0,01^0,88 x w+(1); una serie simmetrica dà un valore negativo. Passati.
* Cambi della Banca centrale europea: tagliati al 31/12/2024 prima di scriverli su disco; nessun buco dal dicembre 2009.
* Cambi di fine mese contro i minuti alle 14:15 di Francoforte: mediana peggiore 0,024%, massimo 0,21% (rand). Tabella `controllo_dati.csv`.
* Prezzi il primo del mese: 3 coppie-mese senza prezzo dalle 10:30 (EURTRY 1/6/2023, GBPCAD 2/1/2019, ZARJPY 1/9/2021), rimandate di un giorno.

## Controllo a mano (tre operazioni scelte a caso, dalla versione A)
Rifatte dai minuti con un programma separato dal motore; prezzi visti solo a schermo. Tutto in frazione del valore della posizione.

| Voce | USDSEK venduta | USDJPY comprata | EURUSD venduta |
|---|---|---|---|
| Entrata (10:30 New York) | 3/6/2019 14:30 UTC | 1/7/2020 14:30 UTC | 1/2/2024 15:30 UTC |
| Uscita | 1/7/2019 14:30 UTC | 3/8/2020 14:30 UTC | 1/3/2024 15:30 UTC |
| Movimento a favore | +1,656% | -1,041% | -0,076% |
| Differenza fra i prezzi (pagata quando si compra) | 0,024% all'uscita | 0,011% all'entrata | 0,010% all'uscita |
| Scarto, per ciascuno dei due ordini | 0,002% | 0,002% | 0,002% |
| Notti contate | 28 | 33 | 29 |
| Interessi | -0,263% | -0,048% | +0,050% |
| Netto a mano | +1,394% | -1,115% | -0,040% |
| Netto del motore | +1,394% | -1,115% | -0,040% |

Coincidono. Protezioni non ce ne sono. Al primo tentativo il confronto non tornava per un errore del mio programma di controllo (passava al motore i prezzi di tutto il periodo insieme a un calendario di un mese); corretto prima del calcolo intero, il motore delle versioni non è cambiato.

## Versioni provate
Tre (A, B, C), ognuna una volta; registro `varianti.csv` (anche le letture accanto e le 48 coppie da sole). Nessuna esecuzione fallita.

### Esame
| Lettura | Netto l'anno (composto) | Anni in perdita | t | Probabilità | Mesi in guadagno su 100 | Discesa massima | Sharpe | Esito |
|---|---|---|---|---|---|---|---|---|
| **A (fissata)** | -1,80% | 2017, 2019, 2020, 2022, 2023, 2024 | -0,14 | 0,31 | 51,9 | -43,6% | -0,05 | no |
| B | +0,27% | 2017, 2018, 2020, 2021, 2023 | 0,32 | 0,49 | 51,9 | -43,8% | 0,11 | no |
| C | -3,60% | 2018, 2020, 2022, 2023, 2024 | -0,50 | 0,20 | 51,9 | -47,0% | -0,17 | no |
| A, differenza doppia | -1,92% | come A | -0,17 | 0,30 | 51,9 | -44,1% | -0,06 | no |
| B, differenza doppia | +0,19% | come B | 0,30 | 0,48 | 51,9 | -44,0% | 0,10 | no |
| C, differenza doppia | -3,66% | come C | -0,51 | 0,20 | 51,9 | -47,2% | -0,17 | no |
| B, lira +20 punti a chi la vende | +0,27% | come B | 0,32 | 0,49 | 51,9 | -43,8% | 0,11 | no |

B non vende mai lire (le compra soltanto), quindi il conto con i 20 punti è identico. Lo stesso per USDTRY (-1,55% l'anno, t -0,29) ed EURTRY (-1,40%, t -0,20) da sole. Conto azzerato: mai.

### Per anno (rendimento composto)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | +32,41% | +23,48% | +22,32% |
| 2017 | -10,68% | -2,05% | +3,63% |
| 2018 | +1,86% | -13,59% | -12,78% |
| 2019 | -5,36% | +12,37% | +0,22% |
| 2020 | -3,71% | -21,96% | -1,46% |
| 2021 | +5,22% | -7,41% | +1,59% |
| 2022 | -3,92% | +6,27% | -9,84% |
| 2023 | -13,47% | -12,43% | -13,05% |
| 2024 | -11,53% | +29,69% | -17,30% |

Da gennaio 2016 a febbraio 2018 (dentro il campione dello studio): A +8,48% l'anno, B +11,42%, C +10,03%. Da marzo 2018: A -4,84%, B -3,02%, C -7,55%.

### Guadagno prima e dopo le spese, interessi e margine
Media dei nove anni della somma dei guadagni giornalieri sul conto della sera prima (non composto, per questo diversa dalla tabella sopra).

| Voce, per anno | A | B | C |
|---|---|---|---|
| Movimento dei prezzi | +0,40% | -9,50% | -0,44% |
| Differenza fra i tassi, incassata | +3,80% | +18,34% | +3,05% |
| Differenza fra i tassi, pagata | -1,72% | -0,17% | -2,04% |
| **Prima delle spese dell'intermediario** | **+2,48%** | **+8,67%** | **+0,57%** |
| Margine sugli interessi | -3,03% | -6,65% | -3,04% |
| Differenza fra i prezzi (commissione compresa) | -0,13% | -0,08% | -0,06% |
| Scarto | -0,03% | -0,04% | -0,01% |
| **Netto** | **-0,71%** | **+1,90%** | **-2,54%** |
| Notte, dopo il margine: incassata | +2,18% | +12,23% | +1,54% |
| Notte, dopo il margine: pagata | -3,14% | -0,71% | -3,57% |

Per posizione e per mese, A (4 posizioni x 108 mesi): +0,05% prima delle spese, -0,015% dopo.

### Operazioni e leva
| | A | B | C |
|---|---|---|---|
| Ordini (ritocchi mensili compresi) | 485 | 679 | 3.052 |
| Posizioni aperte (cambi di verso) | 53 | 31 | 128 |
| Ordini in finestra di notizie | 0 | 0 | 0 |
| Leva all'apertura | 4,0 | 4,0 | 4,0 |
| Leva massima alla sera | 4,55 | 5,11 | 4,66 |
| Giorno peggiore alla chiusura | -6,2% (18/3/2020) | -8,5% (10/8/2018) | -7,6% (18/3/2020) |
| Perdita peggiore dentro il giorno | -8,0% (9/3/2020) | -13,6% (9/3/2020) | -8,8% (18/3/2020) |

Le regole stimavano 1-2 sostituzioni al mese; in A le posizioni nuove sono 53 in 108 mesi.

### Giorni speciali (chiusura / peggiore dentro il giorno)
| Giorno | A | B | C |
|---|---|---|---|
| 15/1/2015, senza interessi | +1,76% / -1,94% | -4,05% / -4,53% | -0,71% / -2,71% |
| 7/10/2016 | -1,81% / -1,95% | -0,62% / -1,05% | -0,75% / -1,24% |
| 3/1/2019 | -0,77% / -4,28% | -1,07% / -4,65% | +0,23% / -3,17% |
| 5/8/2024 | +0,71% / -0,05% | -1,62% / -3,15% | +0,70% / -0,30% |

Il 15/1/2015 usa le differenze di gennaio 2016: quel giorno quelle vere erano molto più larghe.

### Per valuta ed esposizione netta
Somma sui nove anni dei contributi al conto. A: sterlina +26,7%, franco +7,7%, canadese +0,6%, australiano 0, neozelandese -1,8%, corona norvegese -3,7%, euro -4,3%, yen -12,8%, corona svedese -18,7%; totale negativo, quindi una quota di guadagno da una sola valuta non ha senso (l'unico contributo grande è la sterlina). B: totale +17,1%, peso messicano +20,8% (più di tutto il totale), sterlina +12,5%, franco +5,2%, lira -17,1%, corona norvegese -10,3%. C: positive solo sterlina +4,1% e canadese +2,4%; yen -13,1%.

Esposizione netta media (in volte il conto, + comprata): A franco -0,86, corona norvegese +0,73, euro -0,66, neozelandese +0,58, dollaro 0. B dollaro di Singapore -0,67, rand +0,67, lira +0,62, franco -0,57, peso +0,46, euro -0,43, dollaro 0. C dollaro -1,00, neozelandese +0,85, franco -0,58, australiano +0,56, euro -0,37. Massimo assoluto per valuta: 1,0 in A e C, 0,67 in B.

### Le 48 coppie da sole (posizione 1 volta il conto, verso di C)
10 su 48 chiudono in guadagno; nessuna passa; t più alto 2,40; probabilità più alta 0,65 (contando tutte le 48); nessuna ha meno di 2 anni in perdita.

| Prime cinque | % l'anno | Ultime cinque | % l'anno |
|---|---|---|---|
| GBPCAD | +6,83 | USDJPY | -5,67 |
| ZARJPY | +4,96 | SGDJPY | -5,39 |
| EURGBP | +3,44 | CHFJPY | -5,03 |
| GBPCHF | +1,71 | USDSEK | -5,01 |
| AUDNZD | +1,59 | EURJPY | -4,92 |

In A, contributo per coppia all'anno: GBPUSD +2,97%, USDCHF +0,85%, USDCAD +0,07%, AUDUSD 0,00%, NZDUSD -0,20%, USDNOK -0,41%, EURUSD -0,48%, USDJPY -1,43%, USDSEK -2,09%.

## Sensibilità alle versioni vicine
B (più valute) e C (tutti gli incroci) non passano nemmeno loro; il segno del netto cambia fra B (+) e A, C (-). La differenza fra i prezzi doppia sposta poco. In B il netto viene dalla differenza fra i tassi (il movimento dei prezzi è -9,50% l'anno).

## Anomalie e possibili errori
* I mesi in guadagno sono 56 su 108 in tutte e tre le versioni: controllato, sono mesi diversi (A e B concordano sul segno in 62 su 108).
* Leva alla sera fino a 5,11 in B dopo perdite (le regole non chiedono di tagliare).
* Primo prezzo dopo le 10:30 in ritardo fino a 150 minuti sulle coppie dei gruppi; sulle 48 coppie per 108 mesi, 145 coppie-mese hanno il primo prezzo dopo le 10:35.
* Nessun blocco scattato. Nessun probabile errore negli strumenti comuni.
* `riassunto.json`, `per_anno.csv`, `per_coppia.csv` tengono le tabelle complete.

## Fatti per la scheda
1. Cambi di fine mese della Banca centrale europea contro i minuti HistData alle 14:15 di Francoforte, 2016-2024: mediana peggiore fra le valute 0,024%, scarto massimo 0,21% (rand).
2. Il primo giorno di scambio del mese, 2016-2024: senza prezzi dalle 10:30 alle 17:00 di New York EURTRY 1/6/2023, GBPCAD 2/1/2019, ZARJPY 1/9/2021.

## Che cosa non è verificato
* Il tasso della lira fuori dalla Turchia e i tassi veri dell'intermediario: B incassa molto dalle valute ad alto tasso con il tasso ufficiale meno il margine.
* Nessuna seconda fonte di prezzi; i risultati dello studio sul 1985-2018 non sono stati rifatti.
* La perdita dentro il giorno usa il prezzo di chiusura di ogni minuto, non massimo e minimo.
* Nessuna revisione indipendente del programma.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `/home/user/agentic_trading_system/forex/ricerca/prova_063/AMBIGUITA.md` (18 punti, scritti alle 09:43 UTC).
