# Prova 88: la differenza dei tassi pesata con i legami fra le valute, con il margine dentro il conto

Regole: `REGOLE.md` (salvataggio e081b256). Calcolo del 2 gennaio 2027, solo 2016-2024. Seme 88.

## Riepilogo
Si giudica la A: **esame intero: no** (anni in perdita 2017, 2020, 2021, 2023; t robusto 0,85 sotto 3; probabilità 0,68 sotto 0,80). Anche B e C: esame intero no. Il guadagno netto della A è positivo, ma viene tutto dal 2016: senza quell'anno il conto della A chiude a 0,95 del valore di partenza.

## La prova come è scritta
Una volta al mese, tredici valute contro dollaro su 39 coppie; guadagno atteso = differenza dei tassi + due segnali (cambio reale, tendenza) con pesi imparati sul passato; posizioni scelte contando legami, margine e costi; tetti per valuta, rischio 18%, leva 5; ordini alle 16:35 di Francoforte.

## Implementazione
| File | Cosa fa |
|---|---|
| `scarica.py` | dati del punto 4, tagliati al 31/12/2024 |
| `segnali.py` | guadagno atteso, rischio, legami, posizioni |
| `decidi.py` | posizioni di ogni mese |
| `conto.py` | prezzi d'ordine, spese, conto giornaliero, minuto per minuto |
| `controlli.py` | i sette controlli del punto 13 |
| `calcolo.py` | risultati e tabelle |

Ordine: `scarica.py bce fred prezzi`, `conto.prepara()`, `decidi.py`, `controlli.py uno due tre quattro cinque sei sette`, `calcolo.py principale duemilaquindici`. File di passaggio in `forex/ricerca/dati/p088/`. Nessun salvataggio in git fatto da me. Letture delle regole e controlli (tutti e sette riusciti) in `AMBIGUITA.md`.

## Versioni provate
Tre, più le coppie da sole come lettura accanto. Registro: `varianti.csv`.

| | A (fissata) | B (solo interesse) | C (con ceca, fiorino, lira) |
|---|---|---|---|
| Rendimento l'anno | 3,22% | 6,61% | 5,49% |
| Conto finale da 10.000 $ | 13.293 | 17.778 | 16.166 |
| Discesa più grande | -28,3% | -23,4% | -33,8% |
| Sharpe | 0,28 | 0,58 | 0,41 |
| t robusto (da 3) | 0,85 | 1,67 | 1,23 |
| Probabilità (da 0,80) | 0,68 | 0,90 | 0,80 (0,803) |
| Anni in perdita (nessuno) | 2017, 2020, 2021, 2023 | 2017, 2020 | 2017, 2020, 2021, 2022 |
| Guadagno netto positivo | sì | sì | sì |
| Mesi in guadagno su 100 | 59 | 58 | 60 |
| Ordini | 1.051 | 549 | 1.052 |
| Volte il conto scambiate l'anno | 13,3 | 5,4 | 12,0 |
| Leva media / massima | 3,79 / 5,57 | 2,16 / 4,20 | 3,44 / 5,37 |
| Leva massima all'apertura | 5,06 | 4,14 | 5,06 |
| Rischio atteso medio | 15,3% | 12,2% | 15,1% |

## Risultati per anno (%, conto composto)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | 39,8 | 12,8 | 40,1 |
| 2017 | -2,6 | -3,4 | -5,4 |
| 2018 | 10,1 | 4,9 | 11,2 |
| 2019 | 3,7 | 14,5 | 5,0 |
| 2020 | -14,0 | -13,3 | -15,9 |
| 2021 | -1,6 | 0,1 | -7,1 |
| 2022 | 2,1 | 8,7 | -6,2 |
| 2023 | -3,6 | 27,7 | 18,9 |
| 2024 | 2,5 | 12,8 | 19,9 |

## Da dove viene il guadagno (punti l'anno, somma semplice dei giorni)
| | A | B | C |
|---|---|---|---|
| Interessi incassati | +7,15 | +8,19 | +11,70 |
| Interessi pagati | -0,73 | -0,02 | -0,15 |
| Margine dell'intermediario | -3,83 | -2,70 | -4,19 |
| Cambi | +1,99 | +1,81 | -0,49 |
| Differenza fra i prezzi (commissione dentro) | -0,18 | -0,08 | -0,17 |
| Scarto | -0,06 | -0,03 | -0,06 |

A per anno, 2016-2024:

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Incassati | 5,45 | 7,84 | 8,37 | 9,63 | 4,49 | 2,57 | 8,56 | 10,49 | 6,80 |
| Pagati | -0,40 | -0,32 | -0,20 | -0,04 | -0,06 | -0,01 | -0,59 | -1,97 | -2,97 |
| Margine | -3,91 | -4,28 | -4,00 | -4,36 | -2,94 | -1,94 | -4,38 | -4,64 | -3,92 |
| Cambi | 35,02 | -4,49 | 6,41 | -0,61 | -13,81 | -1,83 | -0,07 | -6,31 | 3,59 |

Il margine si prende circa il 60% dell'interesse netto della A (3,83 su 6,42). Senza margine (lettura in più, stesse posizioni) gli anni negativi nella somma dei giorni sarebbero: A 2020; B 2020; C 2020 e 2021.

## Letture accanto (non decidono)
| | A | B | C |
|---|---|---|---|
| Differenza doppia: rendimento, Sharpe, t | 3,04%, 0,27, 0,81 | 6,53%, 0,57, 1,65 | 5,32%, 0,40, 1,20 |
| Margine dimezzato: rendimento, Sharpe, t | 5,20%, 0,41, 1,22 | 7,94%, 0,67, 1,94 | 7,81%, 0,55, 1,63 |
| Senza le coppie col peso: rendimento, Sharpe, t | 2,20%, 0,23, 0,67 | 5,17%, 0,53, 1,58 | 3,88%, 0,33, 0,98 |
| Anni in perdita senza peso | 2017, 2019-2023 | 2017, 2020 | 2017, 2019-2022 |

Tutte: esame intero no, con gli stessi anni in perdita della versione di partenza quando non scritto altro. C con 20 punti in più sulla lira venduta: identica (la C non ha mai venduto lire).

### Guadagno per valuta (somma 2016-2024 in punti; incroci metà e metà; dettaglio in `per_valuta.csv`, per coppia in `per_coppia.csv`)
| | GBP | ZAR | MXN | JPY | SGD | altre | totale |
|---|---|---|---|---|---|---|---|
| A | 20,9 | 18,3 | 10,8 | -3,9 | -10,4 | AUD 5,4; PLN 2,2; SEK 1,3; EUR 0,5; NOK -0,4; CHF -1,5; CAD -2,0; NZD -2,3 | 39,1 |
| B | 3,5 | 8,1 | 14,1 | 14,4 | -4,4 | SEK 8,3; EUR 7,3; AUD 5,4; CHF 3,0; PLN 2,4; NOK 2,2; NZD 0,9; CAD -0,7 | 64,5 |
| C | 20,8 | 15,9 | 15,3 | 16,0 | -6,5 | TRY -8,3; AUD 5,4; SEK 3,2; HUF 2,9; CHF 1,2; PLN 0,7; NOK 0; NZD -0,5; CZK -0,9; CAD -2,0; EUR -3,5 | 59,7 |

Nella A la sterlina da sola fa il 53% del totale.

### Giorni difficili (% sul conto della sera prima: chiusura, peggiore dentro il giorno)
| Giorno | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | +1,82 / -0,12 | -0,21 / -0,38 | +1,72 / -0,11 |
| 9 novembre 2016 | -2,21 / -3,58 | -0,89 / -4,39 | -2,13 / -4,41 |
| 3 gennaio 2019 | -1,71 / -2,46 | -0,68 / -1,86 | -2,08 / -2,95 |
| 5 agosto 2024 | -1,60 / -2,73 | -3,47 / -7,61 | -2,75 / -5,20 |
| Peggiore in tutto, chiusura | -8,20 (9/3/2020) | -5,71 (9/3/2020) | -7,49 (9/3/2020) |
| Peggiore dentro il giorno | -12,88 (9/3/2020) | -10,33 (9/3/2020) | -11,22 (9/3/2020) |

**15 gennaio 2015** (posizioni della A decise a fine 2014 partendo da zero, solo movimento dei prezzi): franco venduto per 0,79 volte il conto, valore totale 4,6; **-12,7%** al cambio delle 14:15 di Francoforte, **-16,5%** alle 17:00 di New York, -16,7% il minuto peggiore presente nei dati.

### Coppie da sole (48, 1 volta il conto; `coppie_da_sole.csv`)
Chiudono in guadagno (somma dei giorni) **21 su 48**; nessuna supera l'esame contando 48 prove. Sharpe centrale -0,02, massimo 0,44 (EURCZK, con 7 anni in perdita). USDTRY ed EURTRY sono sempre dalla parte di chi compra lire: -15,3% e -13,7% l'anno; i 20 punti sulla lira venduta non le toccano.

## Sensibilità alle versioni vicine
Togliendo i due segnali (B) il risultato sale: il guadagno non viene da loro, e nel 2023-2024 la A resta molto sotto la B. Aggiungendo le tre emergenti (C) sale rispetto alla A ma con discesa più grande. Nessuna versione ha tutti gli anni in guadagno.

I due pesi imparati non cambiano mai segno (`pesi_imparati.csv`): cambio reale fra 0,0107 e 0,0126, tendenza fra 0,0075 e 0,0124.

## Anomalie e possibili errori
* La leva supera 5: all'apertura fino a 5,06 (posizioni ferme sotto la soglia di 0,02 restano fuori dal taglio), dopo le perdite fino a 5,57. Le regole permettono il secondo caso e si scrive.
* Il dollaro non ha tetto: nella A va da -1,2 a +2,7 volte il conto.
* Il tetto per valuta è servito spesso: rialzi del rischio A 234, B 60, C 663. Tagli per il rischio al 18%: 39, 8, 52; per la leva 5: 3, 0, 3.
* La A scambia il doppio di quanto stimato al punto 9 (13,3 volte il conto l'anno; il punto 9 era sulla sola B, che fa 5,4). Valore medio di B 2,17 contro 2,6.
* Il conto a mente del punto 9 è stato fatto (file `dati/p088/tmp/posizioni*.py`) con il tasso principale per l'euro (Banca dei regolamenti), non con il tasso sui depositi di `spese.tassi()`: fino a 0,5 punti di differenza. Non tocca il calcolo.
* Rendimenti medi lordi: l'interesse incassato è in linea con il punto 9; il resto è il movimento dei cambi.

## Che cosa non è verificato
* Nessuna seconda scrittura indipendente del calcolo; il revisore non ha guardato.
* Il controllo del massimo è sul primo giro di ogni mese scelto, non su quelli con il rischio alzato.
* Dentro il giorno si guardano le chiusure di ogni minuto, non minimi e massimi.
* Prezzi al consumo di oggi, non quelli pubblicati allora; margine dell'intermediario e scarto sono stime della scheda.
* I cambi prima del 1999 (FRED) non sono confrontati con una seconda fonte.

## Versioni non previste che proporrei (non eseguite)
Nessuna: scelte ora, dopo aver visto gli anni, non proverebbero niente.

## Domande aperte
Nessuna che blocchi. Da sapere per la sessione principale: le letture 8 (il rischio alzato del 20% è la radice, non il quadrato) e 10 (la «posizione di prima» nella scelta è quella decisa il mese prima) di `AMBIGUITA.md` sono scelte mie.

## Fatti per la scheda
* La Banca dei regolamenti internazionali dà per l'area euro il tasso principale; `spese.tassi()` usa quello sui depositi, fino a 0,5 punti più basso.
* FRED, cambi giornalieri prima del 1999: Singapore dal 1981, rand dal 1980 (due cambi fino a marzo 1995), peso messicano dal novembre 1993.
* Fra le 16:35 e le 17:35 di Francoforte manca il prezzo in 347 coppie-giorni su 112.128 (48 coppie, 2016-2024).

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-18, la tabella delle spese e le correzioni dopo il primo calcolo).
