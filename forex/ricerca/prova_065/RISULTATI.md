# Prova 065: contro la folla degli speculatori dopo una notizia fallita. Risultati 2016-2024

Calcolo del 2 gennaio 2027, con le ore della banca del Giappone corrette. Solo 2016-2024. Il 2025-2026 non è stato aperto.

**Il primo calcolo** (stesso giorno) dava per A: esame no, 1,20% l'anno, t robusto 0,48, probabilità 0,44, 207 operazioni. È stato rifatto perché la tabella comune metteva tutte le riunioni giapponesi alle 11:00 di Tokyo, prima dell'annuncio. Ora 57 ore sono misurate sul dollaro-yen e 15 stimate alle 11:50 (`ricerca/ora_giappone.py`). Nient'altro è cambiato. Sotto valgono i numeri nuovi.

## Riepilogo

**Versione fissata (A): esame intero: no.** Guadagno netto positivo (sì, 1,13% l'anno). Quattro anni in perdita (2019, 2021, 2022, 2024). t robusto 0,47 (servono 3). Probabilità che non sia fortuna 0,43 (serve 0,80). Discesa 17,8%, Sharpe 0,16, 210 operazioni.

**Il guadagno viene da una sola valuta per oltre il 60%**: le operazioni con lo yen valgono 2,57 volte il guadagno netto totale, quelle col dollaro neozelandese 1,98 volte (ogni operazione è attribuita a tutte e due le sue valute). Senza le cinque operazioni migliori il totale è in perdita (le cinque sommano 0,51 del conto, tutte le operazioni insieme 0,15).

## La prova come è scritta

`forex/ricerca/prova_065/REGOLE.md`, salvata nel commit b76926a4. Le letture scelte stanno in `AMBIGUITA.md` e in fondo.

## Implementazione

Tutto in `forex/ricerca/prova_065/`; nessun commit fatto da chi calcola. Seme 65.

| File | Cosa fa |
|---|---|
| `prepara.py` | scarica le posizioni (fino al 31/12/2024) e le controlla |
| `segnali.py` | affollamento, notizia fallita, percorso di ogni possibile operazione |
| `conto.py` | quote, leva, interessi, dollari, serie, esame, file dei risultati |
| `controllo_mano.py` | tre operazioni a caso rifatte per un'altra strada |

Risultati: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `operazioni_A/B/C.csv.gz`, `esiti.json`, `varianti.csv`. Dati e file con i prezzi in `forex/ricerca/dati/p065/` (il primo calcolo è conservato in `dati/p065/primo/`). Per il secondo calcolo il programma è lo stesso; in `conto.py` è cambiata solo l'etichetta scritta nel registro ("ore del Giappone corrette").

### Controllo dei dati
Posizioni: 679 rapporti per ognuna delle 8 valute dal 3 gennaio 2012 al 31 dicembre 2024, passo da 6 a 8 giorni, nessun doppione, nessun vuoto; 7 rapporti portano la data del lunedì.

### Controllo a mano
Fatto prima del conto nel primo calcolo e ripetuto sul secondo. Rifatti a parte: ora e prezzo d'entrata, movimento delle finestre e loro soglia, indice delle posizioni dalle righe grezze, livello di protezione, primo tocco, interessi con la formula scritta a mano. Tutto coincide. La funzione delle differenze è la stessa del programma: quella non è controllata per un'altra strada. Prezzi non riportati (repository pubblico).

| Operazione (secondo calcolo) | Notizia che conferma | Protezione e uscita | Interessi |
|---|---|---|---|
| euro-franco, comprata, 2 marzo 2020 | 8:30: 0,094% contro soglia 0,062% | distanza 0,632%, toccata il 3 marzo alle 8:39 | 1 notte, -0,0014% |
| australiano-franco, venduta, 17 novembre 2016 | 8:30: 0,300% contro 0,172% | distanza 0,589%, toccata il 22 novembre alle 20:56 sul prezzo d'acquisto | 4 notti, -0,0333% |
| dollaro-canadese, venduta, 27 gennaio 2016 | 8:30, 10:00 e annuncio americano delle 14:00 | uscita per posizioni il 21 marzo alle 16:00 | 38 giorni, -0,0938% |

## Versioni provate

Tre, quelle delle regole, registrate in `varianti.csv` (le righe del primo calcolo restano; le nuove portano "ore del Giappone corrette"). Accanto, segnate "non conta come versione": 8 coppie col dollaro, 21 incroci, spese doppie. In più, ogni coppia da sola (solo A). Nessuna versione fuori elenco.

## Prima e dopo la correzione

| | A prima | A dopo | B prima | B dopo | C prima | C dopo |
|---|---|---|---|---|---|---|
| Esame intero | no | no | no | no | no | no |
| Rendimento l'anno | 1,20% | 1,13% | 4,63% | 4,63% | -1,39% | -1,35% |
| Discesa | 18,4% | 17,8% | 17,7% | 17,8% | 40,6% | 40,7% |
| Sharpe | 0,16 | 0,16 | 0,49 | 0,49 | 0,00 | 0,00 |
| t robusto | 0,48 | 0,47 | 1,26 | 1,26 | 0,00 | 0,01 |
| Probabilità | 0,44 | 0,43 | 0,77 | 0,77 | 0,26 | 0,27 |
| Operazioni | 207 | 210 | 105 | 105 | 399 | 399 |

Operazioni cambiate: A 4 nuove e 1 sparita; B nessuna nuova né sparita, 1 con l'uscita diversa; C 2 nuove e 2 sparite.

## Risultati per versione (secondo calcolo)

| | A (fissata) | B (rottura di 20 giorni) | C (soglie 80/20) |
|---|---|---|---|
| Guadagno netto positivo | sì | sì | **no** |
| Anni in perdita | 2019, 2021, 2022, 2024 | 2019, 2020, 2022, 2023 | 2016, 2017, 2022, 2023, 2024 |
| Peggior perdita dentro un giorno | 4,8% (9 nov 2016) | 5,1% (7 ago 2024) | 10,2% (24 giu 2016) |
| Mesi in guadagno su 100 | 44 | 35 | 46 |
| Comprate / vendute | 100 / 110 | 42 / 63 | 200 / 199 |
| Uscite per protezione / posizioni / fine | 181 / 27 / 2 | 85 / 20 / 0 | 341 / 55 / 3 |
| Vinte su 100 (dopo le spese) | 13 | 18 | 15 |
| Vincita media / perdita media (sul conto) | 4,67% / 0,61% | 5,64% / 0,70% | 3,69% / 0,63% |
| Guadagno medio a operazione sul conto, prima e dopo le spese (interessi compresi) | 0,168% e 0,070% | 0,757% e 0,445% | 0,095% e 0,002% |
| Guadagno medio sul valore della posizione, prima e dopo differenza e scarto (senza interessi) | 0,295% e 0,264% | 0,913% e 0,884% | 0,274% e 0,239% |
| Differenza fra i prezzi, l'anno | 0,49% | 0,23% | 0,99% |
| Differenza più scarto e notizie forti, l'anno | 0,66% | 0,30% | 1,35% |
| Interessi pagati / incassati, l'anno | 2,18% / 0,55% | 3,47% / 0,13% | 3,76% / 0,97% |
| Notti medie tenute | 20 | 30 | 22 |
| Leva massima all'apertura | 4,97 | 4,99 | 5,00 |
| Entrate saltate (coppia già aperta / leva) | 103 / 16 | 9 / 16 | 294 / 160 |
| Candidati prima dei salti | 329 | 130 | 853 |

**B**: 105 operazioni, meno di 150: per la regola "cosa la fa fallire" è **non decidibile**, e comunque non passa.

### Per anno (conto composto, %)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 4,35 | 3,94 | 0,93 | -4,21 | 9,79 | -0,93 | -6,26 | 4,12 | -0,66 |
| B | 1,45 | 19,38 | 17,19 | -3,84 | -7,28 | 6,63 | -1,62 | -3,79 | 17,56 |
| C | -19,22 | -17,44 | 6,88 | 9,22 | 43,25 | 6,62 | -1,41 | -4,75 | -20,75 |
| A, operazioni (per anno d'entrata) | 36 | 38 | 28 | 11 | 26 | 17 | 5 | 7 | 42 |
| A, giorni-coppia affollati | 695 | 1137 | 707 | 210 | 414 | 395 | 120 | 405 | 1014 |
| A, notizie fallite | 55 | 65 | 45 | 20 | 42 | 23 | 9 | 13 | 65 |

### Accanto (versione A, senza decidere)
| | 8 col dollaro | 21 incroci | spese doppie |
|---|---|---|---|
| Rendimento l'anno | -0,13% | 2,80% | 0,64% |
| Discesa | 18,8% | 17,6% | 19,1% |
| Sharpe | 0,02 | 0,41 | 0,11 |
| t robusto / probabilità | 0,07 / 0,29 | 0,82 / 0,66 | 0,34 / 0,38 |
| Anni in perdita | 2018, 2019, 2021, 2022, 2024 | 2016, 2017, 2022, 2023 (nel 2023 nessuna operazione) | 2019, 2021, 2022, 2024 |
| Operazioni | 147 | 73 | 210 |
| Mesi in guadagno su 100 | 43 | 28 | 43 |

### Coppie da sole (versione A)
Su 29: 11 in guadagno, 13 in perdita, 5 senza operazioni (canadese-franco, franco-yen, euro-canadese, sterlina-neozelandese, neozelandese-canadese). Nessuna passa l'esame.

| Prime cinque | l'anno | operazioni | Ultime cinque | l'anno | operazioni |
|---|---|---|---|---|---|
| NZDJPY | 1,90% | 4 | AUDUSD | -0,99% | 21 |
| USDCAD | 1,35% | 15 | USDCHF | -0,89% | 19 |
| AUDJPY | 1,34% | 2 | AUDCHF | -0,63% | 6 |
| USDJPY | 1,17% | 27 | EURUSD | -0,58% | 19 |
| GBPJPY | 1,12% | 10 | USDMXN | -0,55% | 18 |

### Valute (versione A, quota del guadagno netto; ogni operazione conta per le due valute)
Yen 2,57; neozelandese 1,98; canadese 0,59; dollaro -0,06; sterlina -0,27; australiano -0,45; peso -0,49; euro -0,63; franco -1,24.
Massimo netto raggiunto su una valuta, in volte il conto: australiano 3,95; dollaro 3,92; sterlina 3,61; yen 3,07; euro 2,99; franco 2,12; neozelandese 2,0; canadese 1,89; peso 1,0.
Per B: dollaro 0,68; yen 0,47; neozelandese 0,40. Per C il totale è negativo.

### Giorni da ricordare (versione A: perdita dentro il giorno, risultato alle 17:00)
| Giorno | Dentro | Chiusura | Posizioni |
|---|---|---|---|
| 15 gennaio 2015 | nessuna | nessuna | fuori dal periodo: si scambia dal 2016 (`tassi.csv` parte dal 28 dicembre 2015) |
| 7 ottobre 2016 | -1,35% | -1,34% | peso venduto, dollaro-yen comprato |
| 3 gennaio 2019 | 0,00% | +0,38% | euro-yen venduto |
| 5 agosto 2024 | -0,12% | +4,55% | sette posizioni |

## Sensibilità alle versioni vicine
Cambiando le soglie da 90/10 a 80/20 (C) il risultato passa da poco sopra lo zero a sotto, con una discesa più che doppia. Cambiando il segnale (B) il risultato sale ma con metà delle operazioni. Tutte e tre hanno almeno quattro anni in perdita, fra cui il 2022. La correzione delle ore giapponesi cambia pochissimo.

## Anomalie e possibili errori
1. L'ora della banca del Giappone era sbagliata nella tabella comune: corretta da chi la possiede, calcolo rifatto.
2. Le perdite medie (0,61% del conto) sono più piccole dello 0,75% di disegno perché la quantità è al massimo 1 volta il conto.
3. Gli interessi pagati (2,2% l'anno in A) sono molto sopra lo 0,3-1% del conto a mente delle regole.
4. 27 candidati di A su 329 hanno la protezione a meno dello 0,25%: il limite dello 0,25% riguarda solo la quantità (confermato) e non ne cambia nessuna per via del tetto di 1 volta il conto.
5. Nel 2023 mancano molti minuti: una protezione toccata in un buco non si vede.
6. Entrate mancate per prezzo assente alle 16:00: A 0, B 2, C 2. Uscite slittate: A 0, B 0, C 1.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna. Le due del primo calcolo sono chiuse: l'ora del Giappone è stata corretta; il minimo di 0,25% riguarda solo la quantità.

## Che cosa non è verificato
Nessun secondo motore indipendente: solo il controllo a mano. Le posizioni sono i valori di oggi, non quelli pubblicati allora. Le ore giapponesi sono ricavate dall'ampiezza del dollaro-yen dello stesso giorno (non dal verso) e 15 sono stimate: non c'è una fonte ufficiale dell'ora. Canada, Nuova Zelanda e Messico non hanno calendario delle banche centrali. La differenza fra i prezzi è misurata su un mese per anno. Il prezzo d'acquisto per le protezioni di chi vende è ricostruito dalla tabella. "Spese doppie" usa le stesse uscite. Il 2025-2026 non è stato guardato.

## Fatti per la scheda
1. La banca del Giappone non ha un'ora fissa di annuncio: nelle riunioni 2016-2024 il movimento del dollaro-yen arriva fra le 11:25 e le 13:18 di Tokyo (ore misurate o stimate in `banche_centrali.csv`).
2. Posizioni della commissione americana sui contratti a termine, 2012-2024: 679 rapporti per ognuna di 8 valute (peso messicano compreso), senza vuoti né doppioni.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md`. Le principali: dato usabile dal lunedì dopo il venerdì di pubblicazione; ritardi dal 1° dicembre 2018 all'8 marzo 2019 e dal 31 gennaio al 21 marzo 2023; 2015 usato solo come storia per percentile e massimi; differenza all'ora d'entrata; notizie forti solo sulle protezioni; conto e leva misurati sulla sera prima; coppia da sola con la quantità della prova.

Nessun comando è stato fermato dal blocco. Non ho aperto file di altre prove.
