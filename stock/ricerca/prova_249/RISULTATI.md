# Prova 249: risultati

### Riepilogo
**La prova non passa: si è fermata al primo passo.** Il dato del debito in scadenza c'è in media per **325,5 delle 1.000 società** (minimo 290, massimo 369); le regole ne chiedono almeno 500.
Nessun rendimento è stato calcolato. **Esame intero: non eseguito**, quindi nessun anno in perdita, t o probabilità da riportare. Il 2025-2026 non è stato toccato.

### La prova come è scritta, e scala di tempo
`REGOLE.md`: «**La fa fallire**: punteggio disponibile per meno di 500 delle 1.000 società in media (si ferma)». Segnale ogni mese, dal 29 aprile 2016 al 29 novembre 2024 (104 segnali).

### Primo passo: copertura e luce del credito
| Media al mese, su 1.000 società | Numero |
|---|---|
| con numero SEC riconosciuto dal legame | 852,8 |
| con l'attivo depositato e recente | 844,0 |
| che hanno depositato almeno una volta `LongTermDebtCurrent` prima del segnale | 543,1 |
| con la voce di bilancio entro 400 giorni (solo per capire) | 371,1 |
| **con il punteggio (voce entro 200 giorni)** | **325,5** |
| con punteggio maggiore di zero | 289,3 |

Per anno: 308 (2016), 316, 312, 315, 331, 328, 341, 334, 341 (2024). La voce manca perché molte società non la scrivono con quel nome; non basta allungare la scadenza del dato.

**Luce del credito accesa in 31 mesi su 104** (per anno del segnale: 2016 nessuno, 2017 1, 2018 4, 2019 8, 2020 6, 2021 3, 2022 5, 2023 2, 2024 2).
File: `copertura.csv`, `copertura_diagnosi.csv`.

### Implementazione
`scarica.py` (dati), `prepara.py` (universo, punteggio, luce), `diagnosi.py` (conteggi). `prova.py` (versioni, rimescolamento, esame) è scritto ma **mai eseguito né provato**. Niente è salvato in git.
Dati in `stock/ricerca/dati/p249/` (circa 330 MB, sotto il limite). L'elenco mensile dei 40 titoli non è stato prodotto.
I file di passaggio (`conti_parti/`, le matrici `m_*.parquet`, tre registri `.log`) **non sono stati cancellati**: il blocco delle aree ha fermato il comando (percorsi corti letti come cartelle delle crypto) e non è stato rifatto.

### Versioni provate
Nessuna eseguita. Le tre versioni sono segnate come «non eseguita» in `varianti.csv`.

### Anomalie e possibili errori dei dati o dei caricatori
* **Alto (riguarda anche altre prove):** `elenco_titoli()` non ha le borse ARCA e BATS: partendo da `simboli_noti()`, fondi come EEM, HYG o GLD non si riconoscono dal nome e finiscono fra le società.
* **Alto (riguarda anche altre prove):** `simboli_noti()` contiene nome vecchio e nuovo della stessa serie (FB e META, BK e BNY): la stessa società può entrare due volte, e il nome vecchio di una banca sfugge all'esclusione per settore.
* Medio: il filtro sul nome di `dati_comuni.universo_mensile` toglie anche società vere (parole «Ultra» e «Fund»).
* Medio: in media 147 delle 1.000 non hanno numero SEC: soprattutto società estere, ma anche americane (FOXA, TEAM, NXPI).
* Nessun errore corretto nel codice comune.

### Cosa non è verificato
* Che le regole fossero salvate in git (l'incarico vieta di leggere la storia).
* La voce della SEC contro i documenti originali, se non per il controllo di plausibilità su Apple; 3 punteggi oltre 1 non controllati.
* La società legata a ogni serie; i simboli riusati (Alpaca rende la società di oggi).

### Varianti non previste che proporrei (non eseguite, sarebbero una prova nuova)
Misurare il debito in scadenza sommando più voci di bilancio (quota corrente del debito e debito corrente totale, compresi i leasing), oppure abbassare l'universo alle sole società che hanno il dato, con il minimo di copertura scritto prima.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Vedi `AMBIGUITA.md`.
