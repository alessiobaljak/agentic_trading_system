# Prova 045: la valuta del paese la cui borsa è salita di più negli ultimi 12 mesi. Risultati 2016-2024

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni e con tutte e due le letture della conversione in dollari. Versione fissata A: -1,01% l'anno, anni in perdita 2017, 2020, 2021, 2023, 2024, t robusto -0,51, probabilità 0,25. Prima delle spese +0,44% l'anno, dopo -0,88% (medie semplici). Nessuna delle 42 coppie da sole passa. Il 2025-2026 non è stato guardato.

## La prova come è scritta
Regole: `forex/ricerca/prova_045/REGOLE.md` (salvate in git al commit `6a2dca11`, non toccate). Ogni mese si classificano le valute per rendimento a 12 mesi della loro borsa; si comprano le prime e si vendono le ultime contro dollaro, alle 11:00 di New York del primo giorno del mese; conto da 10.000 $.

## Implementazione
File nella cartella `forex/ricerca/prova_045/`, senza commit: `scarica_indici.py`, `controllo_indici.py` (e `.csv`), `calcolo.py`, `controllo_mano.py`, `esegui.py`, `altra_conversione.py`. Letture e spese: `AMBIGUITA.md`. Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py` (HEAD al momento del calcolo: `7cd69185`). Nessun numero a caso nel calcolo; il seme 45 serve solo a scegliere le tre operazioni del controllo a mano.

### Controllo dei dati
16 indici scaricati, da novembre 2014 (Danimarca dal 19 dicembre 2016) al 31 dicembre 2024: nessun giorno di sabato o domenica, buco più lungo 11 giorni di calendario (Giappone), ultima chiusura di fine mese vecchia al massimo di 4 giorni. Tre salti oltre l'8% che tornano indietro (marzo 2020 Stati Uniti e Canada, agosto 2024 Giappone): movimenti veri, lasciati. Non confrontati con una seconda fonte.
I cambi di posto contati dal calcolo sono 29,8 l'anno (A) e 38,9 (B), come quelli scritti nelle regole.

### Controllo a mano di tre operazioni (prima del calcolo intero, senza i prezzi)
| Operazione (versione A) | Ora di entrata e uscita (New York) | Differenza | Scarto per ordine | Notti | Interessi a mano / motore | Movimento nel verso |
|---|---|---|---|---|---|---|
| USDJPY venduta, marzo 2024 | 1/3 e 1/4, 11:00 | 0,0109% | 0,002% | 29 | -0,498% / -0,498% | -1,05% |
| NZDUSD comprata, febbraio 2016 | 1/2 e 1/3, 11:00 | 0,0224% | 0,002% | 29 | +0,111% / +0,111% | +1,27% |
| USDNOK venduta, marzo 2023 | 2/3 (il 1° manca il prezzo) e 3/4, 11:00 | 0,0310% | 0,002% | 30 | -0,219% / -0,219% | +1,19% |

Ore, prezzi e differenza coincidono con il motore. Nel file delle operazioni il guadagno prima delle spese è la somma dei giorni (conversione al cambio della sera prima): per le tre righe -1,06%, +1,27%, +1,11%.

## Versioni provate
Tre, quelle dichiarate (A fissata, B, C), più la lettura per coppia; ciascuna calcolata anche con la seconda lettura della conversione. Registro: `varianti.csv` (8 righe).

## Risultati per versione (lettura principale)
| | A (fissata) | B | C |
|---|---|---|---|
| Rendimento l'anno (composto) | -1,01% | -0,73% | -1,21% |
| Netto positivo | no | no | no |
| Anni in perdita | 2017, 2020, 2021, 2023, 2024 | 2017, 2019, 2021, 2023, 2024 | 2017, 2020, 2021, 2023, 2024 |
| t robusto (serve 3) | -0,51 | -0,32 | -0,72 |
| Probabilità (serve 0,80) | 0,25 | 0,31 | 0,19 |
| Sharpe (260 giorni) | -0,17 | -0,11 | -0,24 |
| Discesa più grande | -22,5% | -17,8% | -22,8% |
| Peggiore perdita dentro un giorno | -3,4% (9 nov 2016) | -4,7% (9 nov 2016) | -2,6% (9 nov 2016) |
| Mesi in guadagno su 100 | 52,8 | 44,4 | 50,0 |
| Operazioni / ordini | 574 / 696 | 781 / 946 | 972 / 981 |
| Conto finale da 10.000 $ | 9.131 $ | 9.366 $ | 8.964 $ |
| Con differenza doppia | -1,10% l'anno, no | -0,84%, no | -1,30%, no |

### Guadagno prima e dopo le spese (media all'anno, in frazione del conto)
| | A | B | C |
|---|---|---|---|
| Prima delle spese | +0,44% | +1,97% | +0,23% |
| Differenza fra i prezzi (con commissione) | -0,09% | -0,12% | -0,09% |
| Scarto | -0,02% | -0,04% | -0,02% |
| Interessi incassati | +0,61% | +0,64% | +0,58% |
| Interessi pagati | -1,82% | -3,03% | -1,81% |
| Netto | -0,88% | -0,58% | -1,11% |
| Media per operazione prima / dopo | +0,021% / -0,041% | +0,088% / -0,029% | +0,042% / -0,029% |
| Operazioni in guadagno su 100 | 50,5 | 49,4 | 50,3 |

### Per anno (netto composto)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | +4,47 | -3,32 | +5,44 | +1,26 | -6,75 | -4,99 | +3,50 | -7,49 | -0,19 |
| B | +0,20 | -1,32 | +2,53 | -0,86 | +4,21 | -2,67 | +0,21 | -7,09 | -1,32 |
| C | +5,55 | -1,68 | +3,73 | +0,88 | -4,48 | -4,79 | +2,56 | -8,80 | -2,94 |
| A, prima delle spese (somma) | +4,98 | -1,35 | +5,66 | +2,43 | -5,40 | -3,83 | +5,13 | -5,50 | +1,87 |
| A, interessi netti | -0,28 | -1,76 | -0,18 | -1,00 | -1,28 | -1,16 | -1,36 | -2,01 | -1,85 |

### Giorni da guardare (senza decidere)
| | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 | -1,06% | -0,92% | -0,99% |
| 3 gennaio 2019 | -0,30% | -0,08% | -0,18% |
| 5 agosto 2024 | +0,33% | +0,91% | +0,19% |

Il 15 gennaio 2015 è fuori dalla prova.

### Per coppia e per valuta (contributo netto medio all'anno al conto)
| Valuta (coppia) | A | B | C |
|---|---|---|---|
| Euro (EURUSD) | +0,54 | +0,52 | +0,35 |
| Sterlina (GBPUSD) | -0,14 | +0,16 | -0,01 |
| Yen (USDJPY) | +0,26 | +0,15 | -0,02 |
| Franco (USDCHF) | -0,14 | -0,01 | +0,13 |
| Australiano (AUDUSD) | -1,36 | -0,83 | -1,01 |
| Neozelandese (NZDUSD) | +0,51 | +0,01 | +0,40 |
| Canadese (USDCAD) | -0,70 | -0,43 | -0,76 |
| Corona svedese (USDSEK) | +0,56 | +0,43 | +0,43 |
| Corona norvegese (USDNOK) | -0,41 | +0,33 | -0,62 |
| Peso (USDMXN) | | -1,40 | |
| Singapore (USDSGD) | | -0,52 | |
| Rand (USDZAR) | | +1,01 | |

Il gruppo è in perdita: non c'è un guadagno che venga da una sola valuta. In A l'australiano da solo perde più di tutto il gruppo (146 su 100 della perdita).
Per lato della coppia, in A (media per operazione dopo le spese): coppie comprate +0,200% (254 operazioni), vendute -0,233% (320).

## Lettura per coppia (42, conto proprio, 1 volta il conto; non decide per il gruppo)
15 su 42 chiudono in guadagno; 25 hanno un guadagno prima delle spese; **0 passano l'esame**; rendimento mediano -1,30% l'anno; nessuna ha meno di 2 anni in perdita. Tutte in `per_coppia.csv`.

| Coppia | Rendimento l'anno | t robusto | Probabilità | Anni in perdita | Discesa |
|---|---|---|---|---|---|
| USDSEK | +5,08% | 1,61 | 0,38 | 2 | -22,4% |
| EURUSD | +4,63% | 1,96 | 0,52 | 2 | -13,7% |
| USDDKK | +3,95% | 1,93 | 0,50 | 4 | -9,4% |
| USDCHF | +2,84% | 1,25 | 0,25 | 4 | -11,7% |
| EURNZD | +2,46% | 1,00 | 0,18 | 4 | -14,0% |
| GBPCHF | -4,43% | -1,43 | 0,00 | 7 | -41,3% |
| AUDCHF | -4,60% | -1,38 | 0,00 | 8 | -38,5% |
| USDTRY | -4,88% | -0,51 | 0,01 | 6 | -58,7% |
| USDMXN | -5,13% | -0,98 | 0,00 | 6 | -51,9% |
| EURTRY | -11,90% | -1,73 | 0,00 | 6 | -70,7% |

Lira con 20 punti in più quando è venduta: USDTRY -13,2% l'anno, EURTRY -15,9%. L'esito non cambia.

## Sensibilità alle versioni vicine
Nessuna versione o lettura cambia l'esito: quote e numero di valute (A, B, C), differenza doppia, conversione. Seconda lettura (guadagno del giorno convertito al cambio della sera stessa, `altra_conversione.json`):

| | A | B | C |
|---|---|---|---|
| Rendimento l'anno | -1,01% | -0,77% | -1,19% |
| Anni in perdita | 2017, 2020, 2021, 2023 | 2017, 2019, 2021, 2023, 2024 | 2017, 2020, 2021, 2023, 2024 |
| t robusto / probabilità | -0,51 / 0,25 | -0,34 / 0,31 | -0,71 / 0,20 |

In A il 2024 passa da -0,19% a +0,06%. Per coppia: 0 passano, 15 in guadagno, mediana -1,33%.

## Anomalie e possibili errori
1. **Somma delle posizioni oltre 2 volte il conto.** La regola "se manca il prezzo resta la posizione vecchia" fa convivere per uno o più giorni posizioni vecchie e nuove: massimo 2,67 (A), 2,50 (B), 2,19 (C); giorni oltre 2,05: 43, 36, 2. Resta sotto le 5 volte. Eseguita la regola come scritta.
2. **Conversione in dollari** (scheda, "cambio del giorno prima"): applicata giorno per giorno alle coppie con il dollaro davanti non è esatta; sopravvaluta un poco le coppie comprate e sottovaluta le vendute. La seconda lettura lo misura. Da vedere per la scheda, non corretto da me.
3. Prezzo mancante entro 30 minuti al primo giorno del mese: da 0 a 5 mesi su 108 per coppia (`riassunto.json`). Nessun mese senza prezzo. Nessuno scambio entro 5 minuti da una notizia forte.
4. Gli indici non sono tutti dello stesso tipo: per quanto ne so alcuni comprendono i dividendi (Nuova Zelanda, Norvegia) e altri no. Non verificato; usati i simboli delle regole.
5. L'ora nel file delle ambiguità era sbagliata in prima stesura (09:25 invece di 09:17); corretta e detto nel file.
6. Nessun comando fermato dal blocco. Non ho aperto file di altre prove (ho solo elencato i nomi di due programmi in cartelle di altre prove, senza leggerli).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. La frase della scheda sul cambio del giorno prima va chiarita per il guadagno giornaliero delle coppie con il dollaro davanti (anomalia 2)?
2. Il limite di 2 volte il conto deve prevalere sulla regola del prezzo mancante (anomalia 1)? Per questa prova non cambia l'esito per quanto si vede dai margini dell'esame, ma non l'ho calcolato.

## Letture delle regole scelte
In `AMBIGUITA.md` (14 letture e le aggiunte con l'ora).

## Che cosa non è verificato
Gli indici con una seconda fonte; il riassunto dello studio (non riletto); il 2025-2026 (non aperto); il risultato con il limite di 2 volte imposto; la parte di interessi dovuta al solo margine (non separata).

## Fatti per la scheda
1. Con il primo prezzo entro 30 minuti dalle 11:00 di New York del primo giorno del mese, nel 2016-2024 una coppia resta senza prezzo in 0-5 mesi su 108.
2. Convertendo il guadagno di ogni giorno al cambio del giorno prima, sulle coppie con il dollaro davanti chi è comprato risulta avere un po' di più e chi è venduto un po' di meno del vero; lo scarto cresce con il quadrato dei movimenti giornalieri.
3. Yahoo dà per l'indice danese `^OMXC25` il fuso di New York; la data di calendario delle chiusure non cambia.
