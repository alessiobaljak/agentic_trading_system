# Risultati prova 262 (BF): G11 e F5 al 300% con la folla dei conti di Bybit

### Riepilogo
Esito secondo le regole: **non promettente** (4 varianti su 4). Copertura: 2021 non si calcola (27% delle monete con dato), 2022-2024 sì (90%, 97%, 92%).
Cancello 0 passato (correlazione per rango fra la quota di conti in acquisto e il segnale della base: circa -0,10, lontana da 0,6). Nessuna variante batte la base con t sulla differenza da 3 (massimo 1,35) né passa l'esame in vigore (probabilità massima 0,57).

### La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOSESSANTADUESIMA.md` (f16ecbd). Scala: giornaliera per G11 e settimanale per F5, conto seguito ora per ora con candele a 1 ora (motori della 257 e della 174, 300%, stop del conto vero, ripartenza giusta dopo lo stop). Giorni fino al 29 dicembre 2024.
Finestra giudicata: da lunedì 3 gennaio 2022 (156 settimane, 1092 giorni) a domenica 29 dicembre 2024; il 2021 non ha abbastanza dati Bybit e resta uguale alla base (stessi pesi), poi non si giudica.

### Implementazione
`research/programma7/duecentosessantaduesima.py` (importa `duecentocinquantasettesima.py` senza cambiarlo; commit di partenza 634e4fa, file non ancora committato). Dati Bybit: solo `rapporto_2020..2024.csv.gz`, abbinati per nome esatto del contratto; per la decisione delle 00:00 del giorno d vale la riga di d-1.

### Varianti provate
Totale 4 (G11 A, G11 B, F5 A, F5 B) più 2 riferimenti senza regola e 2 controlli. Registro: `research/trials/duecentosessantaduesima.csv` (8 righe).

### Risultati (finestra 2022-2024; variante / base)
| variante | composto | Sharpe 365 | discesa oraria | t differenza (efficaci) | esame |
|---|---|---|---|---|---|
| G11 A | +2,45 / +2,94 | 1,12 / 1,48 | -58,0% / -42,1% | 0,09 | t robusto 1,58, prob. 0,20 |
| G11 B | +3,66 / +2,94 | 1,55 / 1,48 | -44,2% / -42,1% | 1,20 | t robusto 2,13, prob. 0,38 |
| F5 A | +6,30 / +4,66 | 1,57 / 1,83 | -52,3% / -43,0% | 0,98 | t robusto 2,53, prob. 0,46 |
| F5 B | +5,78 / +4,66 | 1,85 / 1,83 | -48,9% / -43,0% | 1,35 | t robusto 2,57, prob. 0,57 |
Anni (2022, 2023, 2024): G11 base 0,85 / 0,08 / 0,97; G11 A 0,73 / 0,06 / 0,89; G11 B 1,12 / 0,11 / 0,98; F5 base 0,58 / 0,50 / 1,39; F5 A 0,71 / 1,15 / 0,99; F5 B 0,80 / 0,56 / 1,41. Nessun anno negativo.
Costo (spese di apertura e chiusura, punti l'anno sul periodo intero): G11 base 0,146, A 0,244, B 0,164; F5 base 0,049, A 0,058, B 0,050. Stop: G11 base 1, A 3, B 1; F5 base 2, A 3, B 2.
Differenza settimanale media contro la base: G11 A +0,03 punti, G11 B +0,13, F5 A +0,30, F5 B +0,15 (settimane efficaci circa 154-178 su 156).
Cancello 0 (media dei giorni): correlazione G11 -0,095, F5 -0,099. Quota delle monete della base che A tiene (lato giusto rispetto alla mediana di q): 2022 0,56, 2023 0,52, 2024 0,54 (G11; F5 uguale).
Controllo del motore (punto 15 della 257): F5 contro la 174 variante A tagliata, differenza finale 0,08%, stop negli stessi giorni: passa.
File: `risultati_duecentosessantaduesima/` (`giorni_{G11,F5}_{A,B,base}.csv.gz` su tutti i 1456 giorni, `cancello0.json`, `esame.json`, `tabella_varianti.json`).

### Variante migliore e sensibilità
Per Sharpe sulla differenza la migliore è F5 B (+0,02 Sharpe, +1,1 di composto), ma non è distinguibile dal caso (t 1,35). Le due regole (A taglia le monete, B cambia i pesi) hanno segni diversi su G11 (A peggiora, B migliora) e A su F5 migliora il composto ma peggiora Sharpe e discesa: nessuna coerenza fra varianti vicine.

### Anomalie e possibili errori
* Il pannello caricato ha modificato (non per mano mia) `research/programma6/buchi_archivio.json`, `scarico_giorni.json`, `tipi_contratto.json` (visti come modificati in git status): non toccati, non committati.
* G1 non è nella prova: il controllo del motore G1 della 257 non si è rifatto (G11 usa lo stesso codice); G11 non ha riferimento salvato.
* Il costo non si separa per anno (il motore dà il totale del periodo).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Letture delle regole che ho dovuto scegliere
1. «Monete del giorno» per mediana e rango di q = monete dell'universo del giorno (quello di G11, per F5 quello dei lunedì) con il dato Bybit del giorno prima.
2. Copertura: media sui giorni dell'anno della quota di monete dell'universo con dato; sotto 60% quell'anno non si calcola (2021: 27%). Non l'ho letta come arresto della prova, perché il 2022-2024 passa.
3. 2021 non calcolato: stessi pesi della base (così il motore con stop e capitale resta continuo), poi si giudica solo dal 3 gennaio 2022; base e varianti sulla stessa finestra.
4. A: il lato lungo tiene q sotto la mediana, il corto q sopra; monete senza dato restano; ogni lato riportato alla somma di prima. Lato che resterebbe vuoto: resta com'era (mai successo, 0 giorni).
5. B: fattore 1 ± rango centrato (da -0,5 a +0,5, rango medio sui pari), + per i corti, - per i lunghi; senza dato fattore 1; ogni lato riportato alla somma di prima.
6. Cancello 0: correlazione di Spearman giorno per giorno, poi media; soglia 0,6 sulla media. «Quota delle monete sullo stesso lato» letta come quota delle monete della base (con dato) che A tiene.
7. Verdetto: promettente solo se l'esame in vigore sulla serie della variante (4 serie nuove, famiglia nuova) dice PROMETTENTE e Sharpe e composto sono sopra la base e il t della differenza con le settimane efficaci è almeno 3 (letto «t da 3 … l'esame sulla differenza»). Con soglia 2 l'esito sarebbe lo stesso (massimo 1,35).
8. Il controllo del motore l'ho fatto solo per F5 (criterio del punto 15).

### Domande aperte
Nessuna che blocchi. Conferma richiesta alla sessione principale: va bene giudicare dal 2022 con il 2021 uguale alla base?
