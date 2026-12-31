# Prova 295: il primo dubbio del revisore sulla continuità aziendale (31 dicembre 2026)

## Riepilogo
**La prova si ferma: nel 2016-2024 ci sono 50 eventi nell'universo, meno dei 150 scritti nelle regole. Nessun rendimento è stato calcolato.**
Esame intero: no (non eseguito: la prova si è fermata prima). Il criterio del proprietario, le due probabilità, il segnale rimescolato, il t e gli anni in perdita non sono stati calcolati. Il periodo 2025-2026 non è stato toccato.

## La prova come è scritta
`REGOLE.md`: vendere allo scoperto il titolo due sedute dopo il primo 10-K in cui il revisore scrive «raise substantial doubt about», per 252 sedute, con lo stesso valore comprato su IWM; tre versioni. Soglia di arresto: meno di 150 eventi.

## Il conteggio
| Passo | Quanti |
|---|---|
| 10-K trovati dalla ricerca nel testo della SEC, 2014-2024 | 20.020 |
| di società nell'universo il giorno prima (3 $ e 1 milione al giorno), 2016-2024 | 1.077 |
| con il giudizio nella relazione del revisore | 193 |
| tolti: nessun 10-K prima | 15 |
| tolti: giudizio già in uno dei due 10-K prima | 103 |
| tolti: società veicolo | 25 |
| **eventi** | **50** |

Per anno: 2016 5, 2017 3, 2018 11, 2019 6, 2020 3, 2021 5, 2022 9, 2023 4, 2024 4. Elenco in `eventi.csv`. Di questi, 23 sono oggi facili da prestare su Alpaca e 35 sono nell'elenco di Alpaca di oggi.

Candidati per anno (prima della lettura dei testi): 2016 211, 2017 304, 2018 80, 2019 47, 2020 48, 2021 139, 2022 84, 2023 77, 2024 87.

### Il conto regge con letture diverse (`conteggio.py`)
* La formula «has stated that substantial doubt exists» (il revisore riporta il dubbio scritto dalla direzione) non è la frase delle regole: 38 documenti. Contandola: **78** eventi al massimo.
* Contandola e tenendo anche le società veicolo: **92**.
* Solo togliendo del tutto la richiesta di «primo giudizio» si arriva a 206: sarebbe un'altra domanda.

## Il controllo a mano su 100 documenti
Campione a caso fra i 1.206 documenti letti (`campione100.txt`, esiti in `campione100.csv`), letto dal ricercatore prima di ogni rendimento.
* 22 detti «sì»: tutti giusti, frase nella relazione del revisore (3 sono di società veicolo, poi tolte con la regola a parte).
* 78 detti «no»: **100 giusti su 100 in tutto** con la frase delle regole; 97 su 100 se si conta anche la formula «has stated». Sopra la soglia di 90.
* Limite: per i «no» a mano si è visto il primo punto in cui compare la frase; i documenti dei candidati sono stati poi riletti per intero con un filtro più largo (sotto). Il controllo non è di una seconda persona.

### Rilettura di tutti i candidati scartati (`controllo_negati.py`)
885 candidati detti «no», documenti riletti per intero: un errore vero della regola (una negazione lontana dalla frase), corretto, da 49 a 50 eventi.

## Implementazione
`stock/ricerca/prova_295/`: `dati.py` (prezzi, indice dei 10-K, ricerca, candidati), `testi.py` (lettura dei testi, eventi, campione), `controllo_negati.py`, `conteggio.py`. `conto.py` e `aste.py` sono scritti ma **mai eseguiti né provati**. Nessun commit (non di competenza del ricercatore).
Dati in `stock/ricerca/dati/p295/` (5 MB): indice, risultati della ricerca, pezzi letti. I testi interi non sono mai stati salvati. Il pannello dei prezzi (file di passaggio) è cancellato: si rifà con `dati.py pannello`.

## Versioni provate
Zero eseguite. V1, V2 e V3 sono registrate in `varianti.csv` come non eseguite.

## Risultati per versione e per anno; sensibilità alle versioni vicine
Nessuno: la prova si è fermata prima dei rendimenti.

## Anomalie e possibili errori
* Il codice del settore che la ricerca della SEC mostra è quello di oggi: 25 giudizi di società veicolo (poi fuse) passavano il filtro SIC 6770. Sono tolti riconoscendo la frase sulla fusione da completare (`AMBIGUITA.md`, punto 19).
* Dal 2017-2018 molti revisori scrivono il dubbio con parole diverse dalla frase cercata: chi riprovasse l'idea deve saperlo.
* La nota della sessione: nel 2016 servono 20 sedute di prezzi, quindi i depositi di gennaio 2016 sono esclusi.

## Versioni non previste che proporrei (non eseguite)
Nessuna da eseguire su questa prova. Allargare la frase o il periodo (prezzi prima del 2016) sarebbe una prova nuova con regole nuove; con la frase «has stated» gli eventi restano sotto 150.

## Domande aperte
Nessuna.

## Non verificato
* Completezza della ricerca nel testo della SEC (si è preso quello che rende).
* Quante società piccole dell'universo restano senza legame con la SEC (`attacca_serie`): sarebbero eventi persi. La copertura dichiarata (97,2%) è sulle 1.500 più scambiate.
* I documenti dei 10-K precedenti detti «no» non sono stati riletti: un giudizio sfuggito lì ridurrebbe ancora gli eventi.

## Letture delle regole scelte
In `AMBIGUITA.md`, punti 1-20, chiuse senza nessun rendimento.
