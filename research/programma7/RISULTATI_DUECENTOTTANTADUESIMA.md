# Risultati della prova 282 (F5 con la tendenza, stop al minuto, tetto per moneta) — sviluppo 2021-2024

### Riepilogo
Calcolata dopo la correzione dei limiti (450 giorni, 20.000 file; commit regole 28fe914). Secondo l'esame scritto prima, B (tetto 50%) e C (tetto 30%) risultano **promettenti** (5 punti su 5 ciascuna). Il verdetto di credibilità non è mio. Controlli delle basi: differenza 0,0 (R orario contro F5 della 257, A orario contro T1_s della 278, stessi giorni fermi).

### La prova come è scritta
`DUECENTOTTANTADUESIMA.md` e `verifica_duecentottantaduesima.md` (commit 02469a9) più la correzione dei limiti (28fe914). Scala: settimanale con candele a 1 ora, stop al minuto sul prezzo mark nei giorni a rischio.

### Implementazione
`research/programma7/duecentottantaduesima.py` (non committato). Tutto in `risultati_duecentottantaduesima/` (`tabella.json`, `esame.json`, `controlli.json`, `giorni_a_rischio.json`, `minuti_letti.json`, `log.txt`, `giorni_F5T_{A,B,C}.csv.gz`, `giorni_F5_R_minuto.csv.gz`, `giorni_F5_R_ora.csv.gz`, `giorni_F5T_A_ora.csv.gz`). Archivio minuti compatto: `mark_1m/` (190 MB, ignorata da git, uno `.npz` per moneta e giorno).

### Varianti provate
3 (A, B, C con stop al minuto) più i riferimenti R_minuto, R_ora, A_ora, B_ora, C_ora e i 2 controlli. Registro: `research/trials/duecentottantaduesima.csv`. **Nota**: contiene righe doppie e le tre righe «NON ESEGUITA» della fermata, perché il registro è in sola aggiunta e il calcolo è stato rilanciato tre volte (limiti alzati; riavvio dello scarico in parallelo; un riavvio dopo un processo morto senza errore prima dell'esame). Le righe valide sono le ultime di ogni id.

### Risultati (2021-2024 composto; 2022-2024 composto; Sharpe 2022-2024; discesa al minuto; stop)
| | orario 21-24 | minuto 21-24 | minuto 22-24 | Sharpe 22-24 | discesa | stop orario / minuto | peso max lunedì / settimana |
|---|---|---|---|---|---|---|---|
| R | +28,21 | +27,30 | +4,49 | 1,79 | -0,447 | 2 / 2 | |
| A | +90,56 | +88,69 | +23,61 | 2,41 | -0,380 | 2 / 3 | 0,768 / 0,856 |
| B | +86,23 | +87,22 | +23,21 | 2,40 | -0,380 | 3 / 3 | 0,50 / 0,678 |
| C | +85,00 | +85,00 | +25,50 | 2,43 | -0,380 | 2 / 2 | 0,30 / 0,633 |
Per anno (minuto): A 2021 +2,64, 2022 +1,41, 2023 +1,91, 2024 +2,51; B 2,64, 1,41, 1,91, 2,45; C 2,25, 1,52, 2,21, 2,27. Spese l'anno: circa 0,073 punti per tutte. Contanti medi di B e C: zero (nessuna riga con contanti: i lati hanno abbastanza monete).
I 5 punti, B e C: tutti passati. Vantaggio sul composto 22-24 (B-R)/(A-R) = 0,979 per B, 1,099 per C. Esame in vigore: B probabilità 0,862, t 3,88; C probabilità 0,845, t 3,81, entrambe PROMETTENTE, nessun anno negativo. Differenza settimanale contro R 2022-2024: A t 2,09 (media +1,10 punti), B t 2,08, C t 2,05.
Giorni letti al minuto: R 213, A 222, B 224, C 311; giorni distinti con file 399, file 17.596. Stop che cambiano rispetto all'orario: R 1 spostato (orario 19734, minuto 19722); A un stop in più al minuto (19872); B e C nessun cambio. Stop orari non confermati dal mark: 0. Giorni a rischio non letti per monete mancanti (oltre il 5% del peso): R 24, A 22, B 22, C 23; 3 file mancanti sotto il 5%.

### Variante migliore e sensibilità
C (tetto 30%) ha il composto 22-24 più alto e lo Sharpe più alto; B è fra A e C. Il tetto non toglie vantaggio (rapporto vicino o sopra 1), ma i risultati dipendono anche da quali stop cadono: A ha 3 stop al minuto, C 2, quindi la differenza fra A, B e C nel 2022-2024 è in parte la differenza di un solo stop (2024, 19872).

### Anomalie
Il peso in settimana arriva a 0,856 per A (sotto il 90% del bot), 0,678 per B, 0,633 per C. Un processo si è fermato senza errore prima dell'esame (nessun errore nei log; rilanciato con la cache, stessi numeri). Non si modellano ritardo dell'ordine, scarto del prezzo veloce, il mark del bot come foto ogni 60 secondi. Le stesse ipotesi del file di verifica, punto 17.

### Varianti non previste che proporrei (non eseguite)
Nessuna. (Eventuale lettura al minuto successivo, come da verifica punto 17.)

### Letture scelte
Valore al minuto con le spese di apertura sottratte (come il motore; accettato dalla sessione principale). Discesa 2022-2024 ripartendo il massimo dal 1° gennaio 2022. Nomi nell'esame: `F5T_{A,B,C}_282`. Scarico dei file in parallelo (12 fili) solo per accelerare, stessi file della prima passata.

### Domande aperte
Nessuna nuova.
