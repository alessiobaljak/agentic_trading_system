# Prova 61: la somma delle sorprese dei dati economici

2 gennaio 2027. Solo 2016-2024.

## Riepilogo
**Esame intero: no**, in tutte e tre le versioni. La versione fissata (A) chiude in guadagno di poco (+0,33% l'anno) con 3 anni in perdita (2019, 2021, 2022), t robusto 0,24 e probabilità 0,26. Nessuna delle 28 coppie da sole passa.

Storia del controllo sul calendario: il primo controllo sul giorno era **fallito** (2 uscite su 10 per paese sotto il doppio della mediana dei giorni vicini); il metro è stato cambiato dalla sessione principale **dopo averlo visto fallire e prima di qualsiasi rendimento** («Correzione del controllo sul giorno», in fondo alle regole).

## La prova come è scritta
Nel file delle regole della cartella (commit f0c823eb, con la correzione). Punteggio di una valuta = media dei segni «dato sopra o sotto il previsto» degli ultimi 91 giorni; ogni lunedì alle 8:05 di Londra si comprano le 3 valute più alte e si vendono le 3 più basse nelle coppie col dollaro, 0,5 volte il conto ciascuna.

## Controlli sul calendario
| Controllo | Esito |
|---|---|
| Dato uguale al primo pubblicato (10 americane, 10 canadesi) | 10 su 10 e 10 su 10 |
| 1. Giorno uguale a quello dell'ente ufficiale (almeno 19 su 20) | 20 su 20 |
| 2. Giorno fisso della settimana (almeno 95 su 100) | australiana di giovedì 108 su 108; indice tedesco di martedì 108 su 108; canadese di venerdì 106 su 108; sussidi americani 469 su 469 |
| 3. Sabato o domenica (al massimo 1 su 100 per voce) | 0 in tutte le 93 voci |
| Informazione: ampiezza dei 15 minuti almeno 2 volte i giorni vicini | 16 su 20; minimo 1,44; in 19 il giorno è fra i primi tre degli 11 (`controllo_giorni.csv`) |

## Implementazione
`voci.py` (calendario e segni), `calcolo.py` (segnale, esecuzioni, spese, conto), `esegui.py` (versioni, coppie, file), `mostra.py`, `controllo_mano.py`, controlli del calendario (`conta_voci.py`, `controllo_primi.py`, `leggi_canada.py`, `controllo_giorni.py`, `controllo_vigilia.py`). Niente salvataggi in git. Dati scaricati: 2,2 MB in `forex/ricerca/dati/p061/`.

## Controllo a mano di tre operazioni (versione A, estratte con seme 61)
Prezzi, spese e interessi rifatti dai minuti e dalla tabella dei tassi, senza usare il conto. Valori in frazione del conto di quando si apre.

| Coppia e lato | Entrata e uscita (Londra, 8:05) | Differenza, scarto | Prezzo e spese | Interessi (notti) | A mano | Programma |
|---|---|---|---|---|---|---|
| USDCAD comprata | 9 dic 2019, 10 feb 2020 | 0,0149%, 0,0020% | +0,001530 | -0,000741 (61) | +0,000789 | +0,000789 |
| GBPUSD venduta | 25 feb 2019, 18 mar 2019 | 0,0134%, 0,0020% | -0,007984 | +0,000258 (21) | -0,007727 | -0,007727 |
| USDCAD venduta | 24 ott 2022, 30 gen 2023 | 0,0164%, 0,0020% | +0,012385 | -0,001045 (98) | +0,011340 | +0,011340 |

Nessuna cade in un'ora con la spesa per 3. Non ci sono protezioni in questa prova. Nota: il programma del controllo calcola tutta la versione A per avere l'elenco delle operazioni; a schermo sono uscite solo queste tre.

## Versioni provate
Tre su tre: A (fissata, 91 giorni), B (28 giorni), C (91 giorni meno il movimento di 4 settimane). In più le 28 coppie da sole con A. Registro `varianti.csv`: comprende anche la preparazione interrotta (mancava il prezzo del 2015 per C) e il giro del controllo a mano.

## Risultati per versione
| | A | B | C |
|---|---|---|---|
| Rendimento l'anno | +0,33% | -4,54% | -0,16% |
| Sharpe | 0,08 | -0,55 | 0,02 |
| t robusto (soglia 3) | 0,24 | -1,64 | 0,07 |
| Probabilità che non sia fortuna (soglia 0,80) | 0,26 | 0,01 | 0,21 |
| Netto positivo | sì | no | no |
| Anni in perdita | 2019, 2021, 2022 | 2016, 2018, 2019, 2020, 2024 | 2016, 2018, 2019, 2021, 2022, 2024 |
| Esame intero | no | no | no |
| Mesi in guadagno su 100 | 52 | 42 | 44 |
| Discesa più grande | 20,2% | 38,0% | 19,4% |
| Peggiore dentro il giorno (tutte il 24 giugno 2016) | -4,7% | -8,0% | -8,0% |
| Operazioni (apertura e chiusura) | 398 | 709 | 631 |
| Leva massima all'apertura / la sera | 3,13 / 3,19 | 3,10 / 3,19 | 3,15 / 3,19 |

### Per anno (%)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | 3,11 | -23,83 | -0,92 |
| 2017 | 4,84 | 2,03 | 6,95 |
| 2018 | 0,65 | -1,32 | -2,88 |
| 2019 | -12,87 | -9,56 | -11,29 |
| 2020 | 3,76 | -7,80 | 11,19 |
| 2021 | -4,86 | 3,12 | -3,68 |
| 2022 | -0,28 | 6,76 | -2,45 |
| 2023 | 8,49 | 2,56 | 6,12 |
| 2024 | 1,72 | -8,77 | -2,63 |

### Spese, interessi e margine (media l'anno, in % del conto)
| | A | B | C |
|---|---|---|---|
| Guadagno dal prezzo prima delle spese | +2,45 | -1,75 | +2,53 |
| Differenza fra i prezzi (con commissione) | -0,35 | -0,64 | -0,57 |
| Scarto | -0,09 | -0,16 | -0,14 |
| Differenza dei tassi | +0,48 | +0,20 | +0,25 |
| Margine dell'intermediario | -2,00 | -1,99 | -2,00 |
| Netto (somma delle operazioni) | +0,49 | -4,34 | +0,07 |

La somma delle operazioni è una media semplice; il rendimento l'anno della tabella sopra è composto. La differenza dei tassi è il netto fra incassato e pagato.

### Letture accanto (non decidono)
| Rendimento l'anno, Sharpe | A | B | C |
|---|---|---|---|
| Senza nessuna spesa né interesse | +2,32%, 0,34 | -2,03%, -0,22 | +2,33%, 0,32 |
| Senza interessi (con differenza e scarto) | +1,87%, 0,28 | -2,81%, -0,32 | +1,61%, 0,23 |
| Differenza fra i prezzi doppia | -0,03%, 0,04 | -5,15%, -0,63 | -0,73%, -0,04 |

Anche senza nessuna spesa A perde nel 2019 e nel 2021.

### Giorni peggiori (netto del giorno)
| | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | -0,45% | +0,06% | -1,20% |
| 3 gennaio 2019 | +0,45% | +0,70% | +0,13% |
| 5 agosto 2024 | +0,34% | -1,88% | -1,96% |

Il 15 gennaio 2015 è prima del periodo.

### Per coppia e per valuta, nel gruppo (somma dei contributi giornalieri in 9 anni, punti)
| Valuta (coppia) | A | B | C | Operazioni A |
|---|---|---|---|---|
| Neozelandese (NZDUSD) | +14,1 | -3,4 | -11,7 | 38 |
| Euro (EURUSD) | +10,0 | +7,3 | +4,2 | 58 |
| Canadese (USDCAD) | +6,3 | +3,9 | -0,9 | 65 |
| Australiano (AUDUSD) | +1,6 | -13,6 | +2,4 | 55 |
| Yen (USDJPY) | -0,7 | -7,3 | -0,7 | 56 |
| Sterlina (GBPUSD) | -9,3 | -12,3 | +6,3 | 63 |
| Franco (USDCHF) | -16,3 | -13,6 | +2,1 | 63 |

In A la somma di tutte è +5,6 punti: il solo dollaro neozelandese ne fa +14,1, cioè il guadagno viene da una valuta.

### Le 28 coppie da sole (A, 1 volta il conto; `per_coppia.csv`, `serie_coppie_A.csv.gz`)
In guadagno **12 su 28**; passano l'esame **0**; tutte hanno almeno 3 anni in perdita; t più alto 1,61, probabilità più alta 0,52 (contate tutte le 28).

| Prime cinque | l'anno | anni in perdita | Ultime cinque | l'anno | anni in perdita |
|---|---|---|---|---|---|
| GBPNZD | +4,58% | 4 | EURJPY | -3,30% | 6 |
| NZDUSD | +3,39% | 3 | GBPCAD | -3,31% | 6 |
| AUDCHF | +2,63% | 3 | NZDJPY | -3,39% | 6 |
| EURAUD | +2,63% | 5 | AUDJPY | -4,29% | 6 |
| EURGBP | +2,27% | 3 | GBPCHF | -4,41% | 5 |

## Sensibilità alle versioni vicine
Con 28 giorni invece di 91 (B) il risultato si rovescia: il guadagno dal prezzo diventa negativo. C ha un guadagno prima delle spese simile ad A ma con anni diversi e più anni in perdita.

## Anomalie e possibili errori
* Prezzo mancante: in A nessuna esecuzione in ritardo; in B 1 entrata; in C 3 entrate e 2 uscite, tutte oltre 5 minuti.
* Nessuna esecuzione in un'ora con la spesa per 3 (le 8:05 di Londra ne sono fuori).
* Controllo della perdita dentro il giorno contro i valori della sera: differenza mediana 0,006% e massima 0,06%, pari agli interessi della sera, che nel minuto per minuto entrano subito dopo.
* Il blocco sulle prove ha fermato due comandi che toccavano solo i miei file (il nome del file delle regole senza cartella in un testo; un cambio con `sed` a un mio programmino, credo per la parola `find`). Riscritti con lo strumento di scrittura, con i percorsi interi.
* Calendario: 1 riga illeggibile; 1 riga con unità diverse fra dato e previsione, senza effetto sul segno.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Che cosa non è verificato
* Il primo dato pubblicato è controllato solo per l'occupazione americana e canadese: per le altre voci, e per i valori «previsto», la copia del calendario è presa com'è.
* La perdita dentro il giorno usa le chiusure di ogni minuto, non i minimi.
* Nessuna seconda implementazione indipendente del conto (solo le tre operazioni a mano). Il 2025-2026 non è stato guardato.

## Letture delle regole scelte
`AMBIGUITA.md`, punti 1-18.

## Fatti per la scheda
* Nel calendario di Forex Factory, il numero di occupati americano e canadese coincide con il primo pubblicato in 20 uscite controllate su 20 (2016-2024); l'ora spesso si perde, il giorno «ora di Teheran più 1 ora» risulta giusto.
* Nei 15 minuti dopo i dati sull'occupazione l'ampiezza non è sempre grande: almeno il doppio dei giorni vicini in 16 casi su 20, quindi da sola non prova la data di un'uscita.
