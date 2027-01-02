# Prova 078. Risultati (2 gennaio 2027, solo 2016-2024)

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni. Versione fissata A: anni in perdita 2016, 2018, 2021, 2023; t robusto 0,81 (serve 3); probabilità 0,66 (serve 0,80). Netto positivo: 1,46% l'anno, da 10.000 $ a 11.394 $.

**Da scrivere in cima, come vogliono le regole**: A è positiva e C (senza attese) è negativa (−0,29% l'anno). Decide il revisore se il guadagno di A venga da attese cambiate all'ultimo; l'esame comunque non passa.

## La prova come è scritta
File delle regole: `forex/ricerca/prova_078/REGOLE.md` (salvataggio 0eebed9d, non modificato). Letture: `AMBIGUITA.md`.

## Controlli sui dati (prima dei rendimenti)
1. Casi di A per anno: identici (124; scarto 0, ammesso 4). Casi di C: identici (136).
2. Date di A contro il secondo elenco: 98,8 su 100 (serve 95). Un solo caso diverso: Banca d'Inghilterra 22 settembre 2022 (l'elenco comune ha il 15).
3. Tre operazioni a mano (`controllo_mano.py`, scelte con seme 78, rifatte dai file dei minuti): passano.

| Coppia e lato | Entrata e uscita (11:00 di New York) | Differenza e scarto a ordine | Notti | Prezzo netto | Interessi | Totale a mano / motore |
|---|---|---|---|---|---|---|
| NZDCHF comprata | 29 marzo - 4 aprile 2023 | 0,0375% e 0,002% | 4 giorni, 6 notti (mercoledì triplo) | −0,0156% | +0,0417% | 0,0260% / 0,0260% |
| AUDUSD venduta | 27 aprile - 3 maggio 2022 | 0,0253% e 0,002% | 4 giorni, 6 notti | +0,0833% | −0,0079% | 0,0754% / 0,0754% |
| NZDCAD venduta | 31 luglio - 6 agosto 2019 | 0,0335% e 0,002% | 4 giorni, 6 notti | +0,3066% | −0,0083% | 0,2983% / 0,2983% |

I prezzi non si riportano (repository pubblico). In più: il conto finale rifatto dalle operazioni coincide al centesimo con quello della serie, per le tre versioni (`riscontro.py`).

## Implementazione
`casi.py` (casi e controlli), `motore.py` (operazioni e conto), `calcolo.py` (versioni, letture, esame), `controllo_mano.py`, `riepilogo.py`, `riscontro.py`, tutti in `forex/ricerca/prova_078/`; non ancora salvati in git. Nessun passaggio casuale.

## Versioni provate
Tre (A, B, C), una sola esecuzione, registro `varianti.csv`.

## Risultati per versione
| | A (fissata) | B | C |
|---|---|---|---|
| Casi / operazioni | 124 / 863 | 124 / 868 | 136 / 952 |
| Rendimento l'anno | +1,46% | +1,95% | −0,29% |
| Conto finale | 11.394 $ | 11.899 $ | 9.741 $ |
| Sharpe | 0,27 | 0,29 | 0,01 |
| t robusto | 0,81 | 0,86 | 0,04 |
| Probabilità che non sia fortuna | 0,66 | 0,68 | 0,36 |
| Discesa più grande | −15,2% | −24,5% | −26,8% |
| Peggiore perdita dentro il giorno | −5,7% (30 set 2022) | −5,7% (30 set 2022) | −5,8% (20 mar 2020) |
| Mesi in guadagno su 100 (tutti i 108) | 33 | 33 | 34 |
| Mesi con posizioni / di cui in guadagno | 67 / 36 | 71 / 36 | 74 / 37 |
| Anni in perdita | 2016, 2018, 2021, 2023 | 2016, 2018, 2021, 2023 | 2017, 2018, 2021, 2023, 2024 |
| Spese doppie, l'anno | +0,73% (no) | +1,28% (no) | −1,00% (no) |
| Senza 2022-2023, l'anno e t | +0,89%, 0,61 | +3,41%, 1,59 | +0,20%, 0,17 |
| Senza il solo 2022, l'anno | +0,18% | +1,17% | −1,29% |
| Leva massima | 5,00 | 5,02 | 5,08 |
| Operazioni ridotte o non aperte per il tetto (casi) | 98 (14) | 203 (29), di cui 14 non aperte | 252 (36), di cui 21 non aperte |

Esame: «no» in tutte, per i motivi della tabella (anni in perdita, t, probabilità; C anche netto non positivo).

## Per anno (conto composto)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Casi di A | 8 | 5 | 8 | 9 | 3 | 3 | 43 | 27 | 18 |
| A | −5,46% | +4,00% | −0,61% | +0,15% | +6,83% | −2,84% | +12,35% | −4,65% | +4,71% |
| B | −0,24% | +10,08% | −1,06% | +5,74% | +8,15% | −4,53% | +8,44% | −13,16% | +6,52% |
| C | +3,17% | −8,03% | −3,38% | +9,19% | +9,65% | −1,26% | +8,07% | −11,11% | −6,44% |
| A, netto medio per caso sulla posizione | −0,34% | +0,40% | −0,04% | +0,01% | +1,13% | −0,47% | +0,16% | −0,08% | +0,13% |

## Quanto rende un caso, prima e dopo le spese
Media per caso, in percentuale della posizione del caso (le 7 coppie in parti uguali).

| | A | B | C |
|---|---|---|---|
| Lordo (solo prezzo) | +0,103% | +0,130% | +0,085% |
| Differenza fra i prezzi | −0,024% | −0,024% | −0,024% |
| Scarto | −0,004% | −0,004% | −0,004% |
| Interessi incassati | +0,011% | +0,025% | +0,027% |
| Interessi pagati | −0,009% | −0,021% | −0,022% |
| Margine dell'intermediario | −0,011% | −0,026% | −0,026% |
| Netto | +0,066% | +0,081% | +0,036% |
| Netto sul conto (con le quote e il tetto) | +0,116% | +0,164% | +0,002% |
| Casi in guadagno su 100, prima / dopo | 52 / 51 | 55 / 52 | 49 / 47 |

Sul conto, ogni anno in media (A / B / C): lordo +2,57 / +3,43 / +1,25%; differenza −0,62 / −0,57 / −0,61%; scarto −0,11 / −0,10 / −0,10%; incassati +0,28 / +0,60 / +0,70%; pagati −0,23 / −0,49 / −0,53%; margine −0,29 / −0,62 / −0,67%.

Netto per caso sulla posizione, 2022-2023 contro gli altri sette anni: A 0,069% e 0,062%; B −0,003% e 0,189%; C −0,022% e 0,106%.

## Per banca
Contributo al conto di A (punti l'anno), e banca da sola (A).

| Banca | Casi | Lordo per caso | Netto per caso | Da sola, l'anno | t | Nel gruppo A | Nel gruppo B | Nel gruppo C |
|---|---|---|---|---|---|---|---|---|
| USD | 25 | +0,21% | +0,18% | +0,96% | 1,04 | +0,99 | +0,76 | −0,61 |
| EUR | 13 | +0,04% | +0,01% | +0,01% | 0,04 | −0,09 | +0,29 | +0,84 |
| GBP | 20 | −0,14% | −0,18% | −0,81% | −0,88 | −0,83 | +0,74 | +0,73 |
| JPY | 1 | −1,17% | −1,19% | −0,27% | −1,04 | −0,26 | −0,33 | −0,66 |
| AUD | 19 | +0,03% | −0,01% | −0,07% | −0,04 | −0,04 | −0,03 | −0,27 |
| NZD | 19 | +0,19% | +0,15% | +0,61% | 0,72 | +0,63 | +0,13 | +0,70 |
| CAD | 20 | +0,28% | +0,24% | +1,03% | 1,27 | +1,06 | +0,58 | −0,62 |
| CHF | 7 | +0,18% | +0,13% | +0,21% | 0,56 | +0,15 | +0,12 | −0,07 |

In A il totale è +1,60 punti l'anno (somma semplice): CAD e USD insieme fanno +2,05, le altre sei −0,45. Il 2022 da solo fa 12,4 dei 14,4 punti sommati in nove anni.

Per valuta dentro la coppia (A, punti l'anno; ogni operazione conta per tutte e due le sue valute): USD +1,36, CAD +1,00, JPY +0,90, CHF +0,50, NZD +0,37, AUD +0,22, EUR +0,07, GBP −1,21.

## Gruppi e coppie da sole
| | Principali (7), l'anno e t | Incroci (21), l'anno e t |
|---|---|---|
| A | +1,34%, 1,49 | +0,28%, 0,24 |
| B | −0,15%, −0,06 | +1,57%, 0,82 |
| C | −1,34%, −0,71 | +1,53%, 0,66 |

Coppie da sole (A, 1 volta il conto): **16 su 28** in guadagno, nessuna passa l'esame (probabilità contata su 28). Tutte in `per_coppia.csv`.

| Prime cinque | l'anno | t | Ultime cinque | l'anno | t |
|---|---|---|---|---|---|
| EURUSD | +1,45% | 1,93 | EURGBP | −1,06% | −2,06 |
| CADJPY | +1,33% | 1,79 | GBPAUD | −0,90% | −1,22 |
| CADCHF | +1,20% | 1,97 | GBPNZD | −0,78% | −0,88 |
| AUDUSD | +0,92% | 1,02 | GBPCAD | −0,56% | −0,75 |
| NZDJPY | +0,91% | 1,28 | GBPJPY | −0,55% | −0,57 |

## Giorni da ricordare
* 15 gennaio 2015: nessun caso di A, B o C sarebbe stato aperto, quindi nessuna posizione sul franco.
* 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024: nessuna posizione aperta in nessuna versione.

## Sensibilità alle versioni vicine
A e B (5 e 10 giorni) danno esito simile e debole; B ha discesa e 2023 peggiori. Il segnale senza attese (C) è circa zero.

## Anomalie e possibili errori
* **C guarda avanti a marzo 2020**: cinque casi su riunioni straordinarie (Canada 13 e 27, Stati Uniti 16, Inghilterra e Australia 19), impossibili da conoscere 10 giorni prima, portano insieme +6,4 punti al conto di C; il totale di C in nove anni è +0,3 punti. Senza di loro C sarebbe chiaramente negativa (conto non rifatto: non è una versione dichiarata). Anche il +9,65% di C nel 2020 ne dipende. A e B non hanno casi straordinari.
* `banche_centrali.csv` (strumento comune, non toccato): la riunione inglese di settembre 2022 è scritta al 15, fu il 22. Il caso usa il 22.
* A: 5 operazioni saltate per prezzo d'entrata mancante (12 luglio 2023, cinque coppie con il dollaro canadese o il franco).
* C: 11 operazioni con uscita slittata (1 dicembre 2020 e 3 luglio 2023), −1,47 punti al conto.
* La leva sale a 5,02 (B) e 5,08 (C) dopo perdite; non si taglia.
* Il blocco delle prove ha fermato un comando di riepilogo che riguardava i miei file con nomi abbreviati e l'elenco comune delle riunioni; riscritto come programma con i percorsi interi (`riepilogo.py`).

## Versioni non previste che proporrei (non eseguite)
Nessuna. Per la sola pulizia di C: togliere le riunioni straordinarie (correzione di uno sguardo avanti, non una ricerca di risultato).

## Domande aperte
Nessuna che blocchi. Per il revisore: quanto pesa il «previsto» aggiornato negli ultimi giorni prima della decisione, dato che A è positiva e C no.

## Che cosa non è verificato
* Quando il «previsto» del calendario era davvero noto (può essere cambiato dopo l'entrata).
* Le date di Nuova Zelanda e Canada (nessun secondo elenco).
* Le ore dei dati forti del calendario (un terzo delle righe senza ora); pesano solo sulla spesa per 3.
* La perdita dentro il giorno non ha un riscontro indipendente.
* Lo studio di partenza: letto solo il riassunto.

## Fatti per la scheda
1. Il calendario Forex Factory contiene anche le decisioni straordinarie sui tassi (per esempio marzo 2020): chi entra prima di una riunione con la sola data guarda avanti; `banche_centrali.csv` ha quelle programmate.
2. `banche_centrali.csv`: la decisione inglese di settembre 2022 fu il 22 (rinviata), il file dice 15.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`, chiuse prima di ogni rendimento.
