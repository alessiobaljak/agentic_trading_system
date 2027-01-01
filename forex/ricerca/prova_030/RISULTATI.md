# Prova 030: risultati (2016-2024)

Calcolo del 1° gennaio 2027, regole e impronta `ddd6a341`. Niente dal 2025 in poi.

## Riepilogo
**Versione fissata (A), gruppo di 9 coppie: esame intero: no** (netto non positivo; anni in perdita 2016, 2018, 2020, 2021, 2022, 2023; t robusto -1,65 sotto 3; probabilità 0,003 sotto 0,80).
10.000 $ diventano 8.494 $ (-1,80% l'anno). Il guadagno medio per operazione è negativo già prima delle spese (-0,008%): è una delle cause di fallimento scritte nelle regole ("guadagno lordo medio sotto la spesa"). Anche B e C non passano. Nessuna delle 42 coppie da sola passa.

| Condizione (A) | Valore | Passa |
|---|---|---|
| Netto positivo | -15,9% (somma dei giorni) | no |
| Nessun anno in perdita | 6 anni in perdita su 9 | no |
| t robusto almeno 3 | -1,65 | no |
| Probabilità almeno 0,80 | 0,003 | no |

## La prova come è scritta
`REGOLE.md`. Letture scelte e posto di ogni spesa: `AMBIGUITA.md` (scritto prima di leggere i prezzi dei cambi).

## Implementazione
| File | Cosa fa |
|---|---|
| `scarica_indici.py` | 16 indici di borsa fino al 31/12/2024, in `forex/ricerca/dati/p030/` (1,9 MB) |
| `segnale.py` | fine mese, rendimenti degli indici, lato e quota |
| `calcolo.py` | operazioni, spese, interessi, serie di una coppia |
| `controllo.py` | controllo a mano di tre operazioni (seme 30) |
| `esegui.py <impronta>` | tutte le coppie (2 processi), serie, esame, file |

File nuovi non ancora salvati in git (lo fa la sessione principale).

### Controlli dei dati
* Dagli indici: 108 mesi, 972 operazioni del gruppo, 17 mesi tutte nello stesso verso sul dollaro, distacco mediano 2,03%. Uguale a quanto scritto nelle regole.
* Indici: nessun buco oltre 11 giorni (Giappone, maggio 2019), nessun salto oltre il 12,4% (marzo 2020 e 5 agosto 2024). L'indice danese comincia il 19 dicembre 2016.

### Controllo a mano (prima del calcolo intero): i tre conti fatti a parte coincidono con il programma
| | A, compra EURUSD | A, vende USDJPY | C, vende USDCAD |
|---|---|---|---|
| Giorni | 31/07/2024 | 28/02/2017 | 24 - 28/02/2023 |
| Indici | chiusure lette (numeri tolti: repository pubblico) | idem | idem |
| S | +0,00643 | -0,03641 | -0,01212 |
| Entrata (Greenwich / Londra / New York) | 07:00 / 08:00 / 03:00 | 08:00 / 08:00 / 03:00 | 08:00 / 08:00 / 03:00 |
| Uscita | 15:00 / 16:00 / 11:00 | 16:00 / 16:00 / 11:00 | 16:00 / 16:00 / 11:00 |
| Differenza, scarto, per 3 | 0,0131%, 0,002%, sì (riunione americana e giapponese) | 0,0151%, 0,002%, no | 0,0189%, 0,002%, no |
| Lordo | -0,0333% | +0,3740% | -0,4010% |
| Spese | 0,0511% | 0,0190% | 0,0229% |
| Interessi | nessuno | nessuno | 2 notti, -0,00486% (tassi 4,62 e 4,50, margine 0,75%) |
| Netto | -0,0844% | +0,3550% | -0,4288% |

## Versioni provate: 3 (registro `varianti.csv`, 3 righe)
| | A (fissata) | B | C |
|---|---|---|---|
| Esito | no | no | no |
| Operazioni (gruppo) | 954 | 954 | 966 |
| 10.000 $ diventano | 8.494 | 9.451 | 10.954 |
| Rendimento l'anno | -1,80% | -0,63% | +1,02% |
| Sharpe | -0,55 | -0,36 | +0,19 |
| t robusto | -1,65 | -1,09 | +0,58 |
| Probabilità | 0,003 | 0,018 | 0,342 |
| Discesa più grande | -20,1% | -9,9% | -20,7% |
| Perdita peggiore dentro il giorno | -4,24% (29/07/2022) | -1,99% (29/07/2022) | -6,54% (28/09/2022) |
| Mesi in guadagno su 100 | 45 | 43 | 57 |
| Anni in perdita | 2016, 18, 20, 21, 22, 23 | 2016, 19, 21, 22, 23 | 2016, 21, 22, 23 |
| Lordo medio per operazione | -0,008% | -0,008% (senza quote) | +0,065% |
| Netto medio per operazione | -0,037% | -0,037% (senza quote) | +0,025% |
| Lordo mediano / netto mediano | +0,006% / -0,018% | come A | +0,076% / +0,036% |
| Operazioni vincenti su 100 | 47 | 47 | 52 |
| Lordo sul conto (somma) | -3,35% | -0,34% | +27,73% |
| Differenza fra i prezzi | -10,65% | -4,42% | -11,50% |
| Scarto | -1,87% | -0,76% | -1,99% |
| Interessi pagati / incassati | 0 / +0,005% | 0 / +0,002% | -4,25% / +0,92% |
| Netto (somma) | -15,86% | -5,52% | +10,92% |
| Leva massima | 4,0 | 3,4 | 4,0 |

Conto con differenza doppia (A): -2,96% l'anno, Sharpe -0,90, 7.634 $, anni in perdita tutti tranne il 2017.

## Rendimento per anno (conto composto)
| Anno | A | B | C | A lordo (somma) | C lordo (somma) |
|---|---|---|---|---|---|
| 2016 | -3,81% | -0,50% | -9,02% | -2,60% | -7,37% |
| 2017 | +5,31% | +1,65% | +7,84% | +6,48% | +9,26% |
| 2018 | -0,08% | +0,11% | +9,46% | +1,39% | +11,05% |
| 2019 | +0,19% | -0,17% | +5,13% | +1,63% | +6,89% |
| 2020 | -2,03% | +0,11% | +11,06% | -0,68% | +12,72% |
| 2021 | -9,08% | -4,78% | -0,95% | -8,30% | +1,16% |
| 2022 | -4,90% | -2,42% | -7,71% | -3,22% | -5,54% |
| 2023 | -2,19% | -0,26% | -5,07% | -0,82% | -3,29% |
| 2024 | +1,10% | +0,78% | +0,66% | +2,76% | +2,83% |

## Per coppia e per valuta (gruppo, somma del netto sul conto)
| Coppia | A | B | C |
|---|---|---|---|
| EURUSD | -2,00% | -0,91% | +4,95% |
| GBPUSD | -2,49% | -0,18% | +0,70% |
| USDJPY | -2,13% | -1,13% | -7,54% |
| USDCHF | -0,16% | +0,62% | +3,47% |
| AUDUSD | -1,21% | -0,33% | +1,30% |
| NZDUSD | -2,50% | -1,16% | +4,62% |
| USDCAD | -0,80% | +0,12% | +4,03% |
| USDSEK | -0,20% | +0,58% | -0,24% |
| USDNOK | -4,37% | -3,13% | -0,38% |

* A: tutte e 9 in perdita, quindi non c'è una quota di guadagno di una sola valuta.
* C (non fissata): l'euro fa il 45% del netto, lo yen toglie 7,5 punti; il 2020 da solo (+11,1%) vale quanto tutto il netto dei nove anni.

## Ogni coppia da sola (A, 1 volta il conto, `per_coppia.csv`)
42 coppie su 48 (le altre 6 non hanno l'indice). In guadagno: **10 su 42**; lorde positive in media: 25 su 42; nessuna passa (t più alto 1,26, probabilità più alta 0,28 contando le 42 coppie). In media sulle coppie: lordo +0,007% e netto -0,034% per operazione. In guadagno con la B: 15; con la C: 15.

| Prime cinque | L'anno | t | Anni in perdita |
|---|---|---|---|
| NZDJPY | +0,44% | 0,85 | 2 |
| EURCHF | +0,41% | 1,26 | 4 |
| CADJPY | +0,26% | 0,50 | 4 |
| USDZAR | +0,25% | 0,30 | 4 |
| EURNZD | +0,07% | 0,17 | 4 |

| Ultime cinque | L'anno | t | Anni in perdita |
|---|---|---|---|
| USDTRY | -1,03% | -1,56 | 8 |
| USDNOK | -1,11% | -1,57 | 7 |
| GBPCAD | -1,13% | -2,14 | 7 |
| EURTRY | -1,35% | -2,01 | 7 |
| ZARJPY | -2,12% | -2,14 | 8 |

(Ordinate per somma del netto.)

**Lira turca**: in A nessuna notte, il conto con 20 punti in più è uguale. In C chi compra USDTRY o EURTRY pagherebbe altri 11,1 e 11,7 punti (somma sui nove anni) su coppie già in forte perdita (-58,8% e -59,3%): l'esito non cambia.

## Sensibilità alle versioni vicine
* B (quote secondo la forza) riduce la posizione e la perdita, ma resta negativa.
* C (entrata due giorni prima) ha il lordo positivo, ma quattro anni in perdita e t 0,58. In 2016, 2022 e 2023 è negativa già prima delle spese.
* Quanto dipende dalle spese: A e B sono negative già lorde; in C tre anni sono negativi già lordi. L'esito non cambia con nessuna lettura delle spese.

## Il dollaro, mese per mese (`verso_dollaro.csv`)
* 17 mesi con tutte e 9 nello stesso verso, 46 con verso netto di 7 o più; verso netto medio in valore assoluto 5,2 su 9.
* Netto della A nei 17 mesi tutti nello stesso verso: -9,2%; negli altri 91: -6,7%.
* Mesi peggiori della A: aprile 2021 (-2,7%), luglio 2020 (-2,5%), ottobre 2021 (-2,1%). Migliori: gennaio 2017 (+2,5%), giugno 2023 (+1,8%), aprile 2020 (+1,8%).

## Giorni che informano
15 gennaio 2015 (fuori periodo), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024: nessuna posizione aperta in nessuna versione.

## Anomalie e possibili errori
* **Giorni saltati**: nel gruppo 18 operazioni della A e della B (9 il 30 novembre 2020, 9 il 31 maggio 2021, giorni quasi vuoti). La C non salta entrate nel gruppo, ma in quei due mesi esce il giorno dopo, con una notte in più.
* La C ha 6 operazioni in meno di 972 perché un indice non aveva una chiusura entro 5 giorni (Pasqua 2016, Natale 2018 e 2020). Le coppie con la corona danese perdono 13 mesi.
* **Uscite in ritardo nel 2023**: su tutte le 42 coppie 102 uscite della A oltre 5 minuti dopo le 16:00 di Londra (100 nel 2023), 20 nel gruppo, fino a 2 ore (buchi di HistData). Si è usato il primo prezzo dopo, come da regole. Una sola operazione della A ha una notte (USDJPY, 31/10/2024).
* Il blocco delle prove indipendenti ha fermato due comandi per lettura a vuoto: uno nominava i due file di testo di questa prova senza cartella, l'altro i miei file senza la parte `forex/ricerca/`. Nessuno apriva file di altri. Riscritti con lo stesso strumento, senza quei nomi o con il percorso completo. Per capire il primo blocco ho letto il codice del blocco.
* `forex/README.md` è stato cambiato su disco mentre lavoravo; il confronto con l'ultimo salvataggio non mostra differenze e gli strumenti comuni non risultano modificati.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Fatti per la scheda
* Dei 108 ultimi giorni del mese 2016-2024, 16 hanno una riunione di banca centrale (11 del Giappone, 4 americane): le spese alla fine del mese ne devono tenere conto.
* Nel 2023, all'ultimo giorno del mese, il prezzo delle 16:00 di Londra manca per oltre 5 minuti in circa 20 casi su 100 (42 coppie), fino a 2 ore.
* Gli indici di borsa giornalieri di Yahoo (indirizzo "chart", gratis) coprono 2015-2024 per 15 valute su 16; il danese `^OMXC25` parte dal 19 dicembre 2016.

## Che cosa non è verificato
* La differenza fra i prezzi proprio al cambio di Londra dell'ultimo giorno del mese (la tabella è una mediana per ora e giorno della settimana di un mese a campione).
* Gli indici non sono stati confrontati con una seconda fonte.
* Non ci sono le riunioni di Canada e Nuova Zelanda (non in tabella).
* Il calcolo intero non è stato rifatto da un secondo programma (solo le tre operazioni a mano).

## Letture delle regole
Le 14 di `AMBIGUITA.md`. La più larga: "nei giorni di banca centrale" letta come spesa per 3 su tutti gli ordini di quel giorno (95 ordini su 1.908 del gruppo A hanno spesa per 3, contando anche le ore fisse).
