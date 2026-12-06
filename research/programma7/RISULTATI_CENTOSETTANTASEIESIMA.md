# Prova 176 — risultati (6 dicembre 2026)

### Riepilogo
La prova si ferma al cancello 1. Area sui conti nascosti 0,4935 (intervallo 0,4854-0,5007): meno del caso. Soglia richiesta: sopra 0,55 con estremo basso sopra 0,50. Le 4 varianti su Binance NON sono state eseguite. Nessun giudizio di credibilità (non spetta a me). Più 1 al conto delle prove (famiglia non entrata).

### La prova come è scritta e scala di tempo
`research/programma7/CENTOSETTANTASEIESIMA.md`, regole b3d54acc e correzione db2fa22f (punti 1-8). Scala di tempo del cancello: giorni (entrate e controlli per giorno intero); la prova su Binance sarebbe stata giornaliera e settimanale.

### Implementazione
`research/trader_copiati/regole_trader.py` (scarico, entrate, controlli, modello, cancello); scritto per la parte su Binance, ma non usato: `research/programma7/centosettantaseiesima.py`. Dati: `research/trader_copiati/operazioni_hl/` (770 file compressi, 35 MB, un ordine per riga). Risultati: `research/trader_copiati/regole_trader_risultati/cancello.json` e `scartati.json`. Commit di base 9746b01b (i file nuovi non sono committati).

### Varianti provate
0 su Binance. Registrata 1 riga (il cancello) in `research/trials/centosettantaseiesima.csv`.

### Risultati
- Conti: 770 scaricati (unione dei 3 file liquidazioni_conti e degli scelti_*). Scartati 609: 320 con meno di 40 entrate valide, 240 con meno di 30 giorni fra la prima e l'ultima operazione, 30 senza operazioni dal 1 settembre, 19 «troppo veloci» (oltre 100.000 operazioni). Tenuti 161.
- Entrate: 20.816 (mediana 92 per conto, da 39 a 766); controlli 103.519. Metà dei conti per ricavare (80), metà nascosta (81, 9.377 entrate).
- Area nascosta 0,4935, intervallo 2,5-97,5%: 0,4854-0,5007. Sui conti di ricavo (non vale) 0,504: quasi il caso anche dove il modello ha imparato.
- Pesi (metà ricavo, caratteristiche standardizzate): per entrambi i lati pesa soprattutto il rendimento a 30 giorni (negativo: comprano e vendono dopo un calo, -0,27 e -0,43) e la distanza dal minimo dei 30 giorni (positiva); il resto vicino a zero. È solo un po' di «ritorno alla media», e non regge sui conti nascosti.

### Variante migliore e sensibilità
Non applicabile.

### Anomalie
- Il limite delle 10.000 operazioni non c'era (verifica del mattino); l'ultimo giorno dei dati del pannello è il 4 dicembre.
- Nessun errore di motore o dati. Nessun file `pesi congelati` scritto (il cancello non è passato).

### Varianti non previste che proporrei (non eseguite)
Nessuna. Con 161 conti e le sole operazioni da settembre il campione è piccolo; un altro periodo di ricavo sarebbe un'altra prova.

### Domande aperte
Nessuna.

### Testo per il proprietario
Ho scaricato le operazioni vere di 770 conti di Hyperliquid e ho cercato una regola comune su quando comprano e quando vendono. Ne ho tenuti 161. Ho imparato la regola su metà dei conti e l'ho provata sull'altra metà, che non avevo guardato: non è meglio del caso. Quindi non c'è una regola da copiare, e la prova su Binance non è partita. Va notato che è una prova su soli 3 mesi (da settembre) e senza prezzi di Binance del passato.

### Letture delle regole che ho dovuto scegliere
1. Conti: unione di tutti i file liquidazioni_conti_* e scelti_* (770, non solo 600). 2. «Ultimo giorno dei dati» = ultima candela del pannello (4 dicembre); le entrate dopo non contano. 3. Entrata misurata sulla quantità, non sul valore. 4. Fine della posizione: ultimo pezzo dell'ordine che chiude; primo pezzo dell'ordine che gira. 5. Le 40 entrate si contano prima di togliere quelle con caratteristiche mancanti (per questo un conto ne ha 39). 6. Funding degli ultimi giorni: quello del pannello (parte stimata). 7. Rango = logaritmo della posizione per volume medio a 30 giorni. 8. Distanza dal massimo/minimo con massimo e minimo giornalieri. 9. Giorni diversi dalla finestra e dal giorno 0 per i controlli: giorno dell'entrata escluso perché ha un'entrata.
