# Prova 370: rapporto parziale (2 gennaio 2027), senza rendimenti

## Riepilogo
Immagini, universo, conto e controlli sono pronti. L'addestramento **non è partito**: con le regole come sono scritte servono almeno 110 ore su un processore, contro un tetto di 30. Nessun rendimento calcolato. Esame intero: **non eseguito** (né «passa» né «no»). Serve la decisione sulla riduzione (`SCARICO.md`).

## La prova come è scritta
`REGOLE.md` (non toccata). Le scelte di lettura sono in `AMBIGUITA.md`.

## Implementazione
Nessun salvataggio in git. Programmi in `stock/ricerca/prova_370/`: `comune.py` (un processore, 2,5 GB), `immagini.py`, `rete.py`, `conto.py`, `tempo.py`, `controllo.py`, `controllo_universo.py`, `controllo_immagini.py`, `controllo_barre.py`. Dati in `stock/ricerca/dati/p370/`. Il programma dei risultati (versioni, punteggi rimescolati, esame) non è ancora scritto.

## Versioni provate
Zero. A, B, C sono in `varianti.csv` come «non eseguita».

## Risultati per versione e per anno, sensibilità
Non ci sono: nessun modello addestrato.

## Controlli fatti
* Azioni: 461.000 immagini settimanali, 2.170 serie, 2.264 sedute; 1.000 a settimana dal 4 marzo 2016 al 27 dicembre 2024. Fondi: 127.268 immagini su 127.912 giorni-fondo 1999-2015. Salite nelle 5 sedute: azioni 53,0%, fondi 54,3%.
* Cinque immagini guardate contro un disegno fatto a parte da `p176d` (AAPL, MSFT, TSLA, XOM, NVDA): uguali; chiusure e volumi fuori posto 0.
* Sguardo in avanti, **un solo taglio** (prezzi, fondi e SPY cambiati dal 1/1/2019): 148.000 immagini di prima identiche (punti, data, scambi, posto, nome), etichette chiuse prima identiche, insieme di addestramento del modello 2019 identico (274.268), pesi dopo 5 gruppi identici, punteggi 2018 identici (52.000), posizioni di A, B e C identiche per 711 sere (con punteggi finti).
* Conto rifatto a mano su tre giornate per versione: differenza 0,00 $.
* Con punteggi finti: lordo massimo 2,02 (A), 2,08 (B), 1,94 (C) volte il conto; nessuna chiusura forzata; in C la gamba venduta è in media l'85% del conto (quote intere); 10 uscite senza barra.

## Anomalie e possibili errori
* **Probabile errore nei dati** (`dati/p176d_barre.parquet`): NVDA 10 giugno 2024, massimo 195,08 $ con apertura 119,84 e chiusura 121,25. Nella serie dell'universo 295 barre su 3,9 milioni hanno il massimo oltre il 30% sopra apertura e chiusura, 61 il minimo oltre il 30% sotto (non controllate una per una). Non corretto: entra nel disegno di quella settimana.
* Il blocco delle prove indipendenti ha fermato due comandi: la lettura del file di regole della 369 e un elenco dei processi con un filtro di parole. Non rifatti per altra via.
* Il controllo dello sguardo in avanti calcola anche punteggi di decisioni dopo il taglio che non servono: lento (circa 35 minuti).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Quale riduzione dell'addestramento? Proposta: tre modelli (2016, 2019, 2022) e un solo seme (10 ore con 3 giri, 28 con 8). In alternativa tre modelli e tre semi (31 ore con 3 giri su un processore; con due processori forse meno di 30, non misurato).
2. Il 2016: confermare la lettura di `AMBIGUITA.md` punto 1 (universo 2016 con la storia che c'è). Va deciso prima di addestrare i modelli dopo il 2016.

## Letture delle regole scelte
Vedi `AMBIGUITA.md`.

## Fatti per la scheda
* In `p176d_barre.parquet` qualche massimo è uno scambio sbagliato (NVDA 10/6/2024: 195 $ con chiusura 121 $): chi usa massimi e minimi lo controlli.
* Addestrare una rete di 0,7 milioni di pesi su immagini 64x60 costa su un processore circa 18 ms a immagine (2 gennaio 2027, macchina carica).
