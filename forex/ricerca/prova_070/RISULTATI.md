# Prova 070: il tono dei discorsi dei banchieri centrali. Risultati 2016-2024

Calcolato il 2 gennaio 2027. Regole al commit 1674ed5f, letture in `AMBIGUITA.md`. Nessun dato del 2025-2026.

## Riepilogo
**Esame intero: no** per tutte e tre le versioni. Anni in perdita della fissata (A): 2016, 2017, 2018, 2019, 2020, 2023, 2024. La versione A perde il 4,62% l'anno; anche prima di ogni spesa perde l'1,79% l'anno.

| Condizione dell'esame (versione A) | Numero | Esito |
|---|---|---|
| Netto positivo dopo tutte le spese | -4,62% l'anno; da 10.000 a 6.539 $ | no |
| Nessun anno in perdita | 7 anni su 9 in perdita | no |
| t robusto da 3 | -1,70 | no |
| Probabilità che non sia fortuna da 0,80 (3 versioni) | 0,02 | no |

## La prova come è scritta
`REGOLE.md`: ogni lunedì alle 11:00 di New York si comprano le tre valute il cui tono è salito di più e si vendono le tre in cui è sceso di più (A e B), oppure si confrontano le valute a due a due su 32 coppie (C).

## Controlli sui dati (prima di ogni rendimento): passati
| Controllo | Soglia | Trovato |
|---|---|---|
| 1. Data nell'indirizzo, discorsi 2015-2024 delle dieci banche (3.639) | almeno 99% | 99,86% |
| 2. Discorsi con almeno 3 punti | almeno 65% | 71,56% |
| 3. Lunedì 2016-2024 con almeno 6 valute valide in A (470) | almeno 95% | 100% (in B 65,96%) |
| 4. Tono medio 2022 sopra il 2020: dollaro, euro, sterlina | tutte e tre | -0,32 / 0,27; -0,27 / 0,44; -0,22 / 0,19 |
| 5. 20 punti letti a mano (seme 70) | almeno 14 | 17 (vedi sotto) |

**Il controllo 5 dipende da come si legge "verso giusto".** Parola di verso riferita a quel nome e nella direzione contata: 17 su 20 (la lettura usata). Togliendo due frasi che esprimono un obiettivo e una didascalia: 14. Contando solo i fatti affermati, senza ipotesi, obiettivi e didascalia: 11, e con questa lettura il controllo non passerebbe. La lettura è stata precisata dopo aver letto i punti e prima di qualunque prezzo. I 3 sbagliati sono parole riferite a un'altra cosa.

## Controllo a mano di tre operazioni (prima del calcolo intero)
Rifatte dai file grezzi, senza il motore; prezzi solo in `forex/ricerca/dati/p070/tmp/controllo_mano.csv`. Segnale identico, tutte le voci identiche (differenza sotto 1e-19). Frazioni del conto, una settimana.

| Lunedì | Coppia | Peso | S | Notti contate | Lordo | Spese | Interessi | Margine |
|---|---|---|---|---|---|---|---|---|
| 18 ott 2021 | EURUSD | +0,5 | +0,4109 (euro) | 7 | +0,048% | -0,007% | -0,006% | -0,007% |
| 22 apr 2019 | USDCAD | -0,5 | -0,0455 | 7 | -0,369% | -0,010% | -0,006% | -0,007% |
| 22 ott 2018 | NZDUSD | -0,5 | -0,2571 | 7 | +0,182% | -0,013% | +0,004% | -0,007% |

Orari: ordini alle 15:00 di Greenwich (11:00 di New York). Fra le tre c'è un acquisto, due vendite, interessi pagati e incassati; protezioni non ce ne sono.

## Implementazione
`toni.py` (tono e controlli 1, 2, 4, 5), `segnale.py` (punteggi, pesi, controllo 3), `motore.py` (prezzi, conto, dentro il giorno), `mano.py`, `calcolo.py`. Non salvati in git (nessun salvataggio da parte mia).

**Prezzi usati: quelli nuovi**, con le ore del 2023 riempite dalla seconda fonte (`dati.py`, senza `FOREX_PREZZI`). Il cambio è arrivato dopo il controllo a mano e prima del calcolo intero; le tabelle dei prezzi sono state rifatte tutte e il controllo ripetuto (stesso esito). Non è stato fatto il calcolo con i prezzi vecchi.

## Versioni provate: 3, più le 48 coppie da sole (non decidono)
Registro: `varianti.csv`.

| | A (fissata) | B | C |
|---|---|---|---|
| Rendimento l'anno | -4,62% | -2,79% | -2,76% |
| Lordo l'anno (solo prezzo) | -1,79% | -0,75% | -0,26% |
| Sharpe | -0,57 | -0,39 | -0,34 |
| t robusto | -1,70 | -1,15 | -1,02 |
| Probabilità | 0,02 | 0,07 | 0,09 |
| Discesa più grande | -36,8% | -29,1% | -31,7% |
| Mesi in guadagno su 100 | 39,8 | 43,5 | 39,8 |
| Anni in perdita | 7 | 6 | 5 |
| Operazioni | 439 | 629 | 1.575 |
| Guadagno medio per operazione, lordo (sul conto) | -0,032% | -0,008% | -0,001% |
| Guadagno medio per operazione, netto | -0,091% | -0,038% | -0,015% |
| Operazioni in guadagno su 100 | 48 | 47 | 47 |
| Conto scambiato l'anno (volte) | 48,9 | 70,0 | 32,9 |
| Massima esposizione a un ordine (volte il conto) | 3,28 | 3,48 | 3,24 |
| Rendimento con differenza doppia | -5,06% | -3,35% | -3,12% |
| t / probabilità con differenza doppia | -1,88 / 0,02 | -1,41 / 0,05 | -1,16 / 0,07 |

### Voci, media l'anno (somma dei giorni, in % del conto)
| | A | B | C |
|---|---|---|---|
| Prezzo | -1,51 | -0,53 | +0,02 |
| Differenza del mercato | -0,29 | -0,33 | -0,26 |
| Commissione | -0,17 | -0,25 | -0,12 |
| Scarto | -0,10 | -0,14 | -0,07 |
| Interessi pagati | -1,64 | -1,04 | -1,62 |
| Interessi incassati | +1,33 | +0,96 | +1,42 |
| Margine | -2,04 | -1,28 | -1,90 |

### Per anno (netto composto; lordo = solo prezzo)
| Anno | A netto | A lordo | B netto | B lordo | C netto | C lordo |
|---|---|---|---|---|---|---|
| 2016 | -13,98 | -11,56 | -12,82 | -10,47 | -11,78 | -9,34 |
| 2017 | -0,14 | +2,70 | -11,09 | -9,23 | +1,32 | +4,25 |
| 2018 | -12,66 | -9,93 | -4,58 | -2,07 | -14,96 | -12,76 |
| 2019 | -7,59 | -5,07 | +0,71 | +2,80 | -5,43 | -3,06 |
| 2020 | -1,18 | +1,25 | +12,54 | +14,34 | +1,50 | +3,64 |
| 2021 | +6,30 | +8,69 | +3,34 | +4,51 | +8,20 | +10,17 |
| 2022 | +1,78 | +5,69 | -4,45 | -2,28 | -0,38 | +3,00 |
| 2023 | -6,27 | -3,73 | -1,38 | +0,39 | +2,21 | +4,40 |
| 2024 | -5,88 | -2,27 | -5,00 | -2,56 | -3,25 | -0,46 |

### Voci della fissata per anno (somma, % del conto)
| Anno | Prezzo | Differenza | Commissione | Scarto | Int. pagati | Int. incassati | Margine |
|---|---|---|---|---|---|---|---|
| 2016 | -11,89 | -0,22 | -0,14 | -0,08 | -1,19 | +0,97 | -2,11 |
| 2017 | +2,91 | -0,32 | -0,19 | -0,11 | -1,23 | +1,14 | -2,11 |
| 2018 | -10,18 | -0,32 | -0,20 | -0,11 | -1,85 | +1,54 | -2,14 |
| 2019 | -5,01 | -0,35 | -0,24 | -0,14 | -2,14 | +2,13 | -1,97 |
| 2020 | +1,78 | -0,17 | -0,14 | -0,08 | -0,55 | +0,51 | -2,00 |
| 2021 | +8,54 | -0,19 | -0,14 | -0,08 | -0,21 | +0,38 | -1,98 |
| 2022 | +5,88 | -0,44 | -0,17 | -0,10 | -1,87 | +0,77 | -1,97 |
| 2023 | -3,50 | -0,28 | -0,15 | -0,09 | -2,52 | +2,42 | -2,04 |
| 2024 | -2,09 | -0,33 | -0,18 | -0,10 | -3,15 | +2,04 | -2,06 |

### Per valuta (somma 2016-2024, % del conto, netto)
| | USD | EUR | GBP | JPY | CHF | AUD | NZD | CAD | SEK | NOK |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 0 | -12,2 | +18,3 | -15,6 | -7,5 | -16,7 | +12,5 | -2,5 | -4,1 | -12,0 |
| B | 0 | -12,8 | -8,7 | -16,3 | -4,7 | -4,6 | +11,0 | +7,9 | 0,0 | +4,8 |
| C | -0,2 | -6,0 | +1,2 | -6,8 | -3,6 | -7,8 | +2,5 | +1,9 | -1,5 | -2,4 |

In A e B il risultato di una coppia va alla valuta diversa dal dollaro (lettura 17). Il totale è negativo, quindi "quota del guadagno da una sola valuta" non si applica: la valuta che dà di più è la sterlina in A (+18,3 punti), lo zelandese in B, lo zelandese in C.

### Per coppia
Da sole, a 1 volta il conto, col verso di C: **10 su 32 in guadagno** (17 su 32 prima delle spese); nessuna senza anni in perdita, nessuna passa l'esame; le altre 16 delle 48 restano a zero.
* Prime cinque (l'anno): GBPUSD +4,74% (t 1,62, probabilità 0,32, 3 anni in perdita), GBPCAD +3,26%, EURGBP +2,23%, USDCAD +1,67%, NZDCAD +1,30%.
* Ultime cinque: GBPJPY -7,84%, EURAUD -6,86%, AUDCHF -4,95%, EURNOK -4,14%, AUDJPY -3,93%.
Tutte in `per_coppia.csv` (anche i contributi di ogni coppia in A, B e C).

### Esposizione netta media per valuta, versione A (volte il conto)
| Anno | USD | EUR | GBP | JPY | CHF | AUD | NZD | CAD | SEK | NOK |
|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | -0,01 | +0,18 | -0,04 | -0,20 | +0,09 | +0,01 | -0,11 | +0,09 | -0,10 | +0,08 |
| 2017 | +0,09 | -0,04 | -0,07 | +0,16 | +0,11 | -0,06 | -0,05 | +0,05 | -0,14 | -0,05 |
| 2018 | +0,04 | +0,18 | -0,17 | -0,09 | -0,08 | -0,01 | -0,11 | -0,07 | +0,18 | +0,12 |
| 2019 | -0,12 | -0,11 | +0,11 | +0,09 | -0,04 | +0,13 | -0,01 | -0,03 | -0,05 | +0,02 |
| 2020 | +0,11 | +0,20 | +0,08 | -0,01 | +0,02 | +0,01 | -0,02 | -0,26 | -0,11 | -0,01 |
| 2021 | +0,26 | -0,13 | -0,07 | -0,18 | -0,10 | +0,08 | -0,14 | +0,16 | +0,12 | 0,00 |
| 2022 | -0,31 | +0,22 | -0,11 | +0,39 | -0,06 | +0,05 | -0,28 | +0,04 | +0,01 | +0,04 |
| 2023 | +0,02 | -0,11 | -0,01 | -0,06 | +0,22 | +0,02 | +0,24 | -0,11 | -0,10 | -0,12 |
| 2024 | -0,08 | +0,09 | +0,01 | +0,39 | -0,29 | +0,09 | -0,03 | -0,09 | +0,09 | -0,18 |

Esposizione media in valore assoluto e versioni B e C: `esposizione_A.csv`, `esposizione_B.csv`, `esposizione_C.csv`.

### Giorni da guardare (senza decidere)
| | A chiusura / dentro il giorno | B | C |
|---|---|---|---|
| 7 ottobre 2016 | +0,12 / -0,10% | +1,67 / -0,07% | +0,53 / -0,06% |
| 3 gennaio 2019 | -0,65 / -1,94% | +0,30 / -1,66% | -0,86 / -2,05% |
| 5 agosto 2024 | -0,68 / -1,50% | 0,00 / 0,00% | -0,16 / -0,95% |
| Peggiore dentro il giorno | -4,93% (24 giu 2016) | -3,05% (24 giu 2016) | -3,88% (19 mar 2020) |

"Dentro il giorno" = minimo minuto per minuto contro la chiusura del giorno prima.
**15 gennaio 2015** (fuori periodo, solo il movimento): le posizioni di A del 12 gennaio (comprati USDJPY e USDCHF, venduti NZDUSD, USDCAD, USDSEK, USDNOK) avrebbero fatto -9,87% sul conto in quel giorno, di cui -8,85% dal franco.

## Sensibilità alle versioni vicine
Finestre corte (B) e 32 coppie (C) danno lo stesso segno e lo stesso esito di A. La differenza fra i prezzi doppia non cambia l'esito.

## Anomalie e possibili errori
* Il controllo 5 passa con la lettura usata e non con la più severa (sopra).
* Ordini: 439 operazioni in A; ordini saltati per prezzo mancante A 4, B 9, C 10; 7 lunedì rinviati al giorno dopo per versione; 0 ordini in ore con la spesa per 3 (come atteso alle 11:00).
* B resta ferma in circa un lunedì su tre (meno di 6 valute valide).
* `dati.py` è cambiato durante il lavoro (vedi "Implementazione"); il calcolo non mescola i due insiemi di prezzi.
* Le ore scritte a mano nelle prime due intestazioni di `AMBIGUITA.md` sono approssimate al minuto.
* Nessun blocco ha fermato comandi. Nella cartella dei dati della prova c'erano i programmi di conteggio di chi ha scritto le regole: li ho letti (contano solo discorsi).

## Versioni non previste che proporrei
Nessuna.

## Non verificato
* Che le date degli indirizzi siano davvero il giorno in cui il discorso era leggibile (controllata la presenza, non il contenuto).
* Che il file pubblico contenga tutti i discorsi dell'archivio; i testi sono tagliati a 32.767 lettere.
* Il controllo a mano non copre un giovedì di USDCAD isolato, una coppia scandinava né il 2023.
* L'archivio per il 2025-2026 (non serve: l'esame non passa).
* Revisione indipendente non fatta.

## Domande aperte
Nessuna.

## Fatti per la scheda
* Discorsi delle banche centrali (file pubblico `tpark-bis/central_bank_speeches`, licenza non commerciale): nel 99,9% dei discorsi 2015-2024 di dieci banche l'indirizzo porta la data di pubblicazione della Banca dei regolamenti.
* 15 gennaio 2015: dollaro-franco, da chiusura a chiusura delle 17:00 di New York, circa -17,7%.

## Letture delle regole scelte
Sono tutte in `AMBIGUITA.md` (punti 1-21). Le più pesanti: età dei discorsi contata dal giorno di disponibilità (4); quantità ferma finché il peso non cambia (10); chiusura di tutto il 31 dicembre 2024 (13); controllo 5 (20).
