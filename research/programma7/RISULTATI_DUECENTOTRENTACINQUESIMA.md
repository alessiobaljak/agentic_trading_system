# Risultati della prova 235 (BT): i corti di Bitfinex su Bitcoin ed Ether come motore del rialzo

Stato del 16 dicembre 2026: calcolata sul solo periodo di sviluppo (dal 31 maggio 2021 al 23 dicembre 2024, 187 settimane). Nessun dato dopo il 31 dicembre 2024 letto o stampato.

### Riepilogo
* Controlli di dati (a), (b), (c): passati (Ether 1%-50% come chiuso nel commit 8446a43). Cancello 0: **passato per A, B, C** (correlazione con F5 a 300% fra -0,04 e +0,07, soglia 0,30; nessuna variante è «il Bitcoin con contanti»).
* **Esito secondo l'esame scritto prima: NESSUNA variante promettente.** A, B e C falliscono la condizione 1, la 2, la 5 e la 6; passano solo la 3 (posizione) e la 4 (discesa minore del tenuto).
* A e C perdono (Sharpe -0,46 e -0,78). B è positiva (Sharpe 0,62, +19,3% l'anno semplice) ma con il 2022 negativo, t robusto 1,00 e probabilità che non sia fortuna 0,02.
* 3 varianti provate, nessuna aggiunta dopo i risultati.

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOTRENTACINQUESIMA.md` (commit 8446a43, con «Chiuso prima del calcolo»). Scala di tempo: settimana, decisione ogni lunedì 00:00 UTC. Segnale: «**Z = media di z(BTC) e z(ETH)**» con z = (q7 − mu)/sd su 90 valori giornalieri da d−97 a d−8. A: «Z > +1», B: «Z < −1», C: «Z > 0»: comprare 50% BTC + 50% ETH (leva 1) per la settimana, altrimenti contanti. Esecuzione a limite (0,02%, scarto 0,01%), funding vero.

### Implementazione (file, commit)
* `research/programma7/duecentotrentacinquesima.py` (`fase1`: controlli, Z, serie, cancello 0; `calcolo`: condizioni 1-6). Nessun commit (richiesto così). Dati: file già scaricati, non riscaricati; letti solo fino al 31 dicembre 2024 (assert nel codice).
* Motore: lo stesso delle prove 231-234 (`duecentotrentunesima.conto`: spese a limite, funding, scarto di prezzo ufficiali). Controllo delle spese veloci contro `cinquantaseiesima.spese_a_limite`: differenza massima nulla. Il conto ristretto a BTC ed ETH usato per i 3.000 giri a caso è uguale al conto intero (verificato sulle serie vere, differenza sotto 1e-12).
* F5 di confronto: dal motore (300%: pesi ×1,5, tetto 90%, spese a limite), non dai file delle serie.

### Varianti provate (numero totale, elenco, percorso del registro)
3 varianti (A, B, C) più i riferimenti (F5, 50% BTC + 50% ETH tenuti). Registro: `research/trials/duecentotrentacinquesima.csv` (17 righe: controlli_dati, controllo_spese_veloci, F5, tenuto, A/B/C_cancello0, A/B/C, A/B/C_a_caso, A/B/C_esame; nessuna fallita).
Serie: `risultati_duecentotrentacinquesima/` con `serie_Z_per_settimana.csv`, `settimane_A|B|C|F5|G1|tenuto_50BTC_50ETH.csv.gz` (indice in giorni dall'epoca, colonna `netto`, controllate con `vault.controlla_serie`), `cancello0.json`, `risultati.json`, `controllo_a_righe_ore_mancanti.csv`.

### Risultati
**Controlli di dati**: (a) tabella nel csv (BTC ed ETH, primo giorno 22 febbraio 2021, ore mancanti per anno al massimo 7 nelle finestre usate); (b) nessuna ora con q fuori da 0-1 né quantità negative; (c) febbraio 2021 (24-28): Bitcoin 5,3%, Ether 32,5% (ok con 1%-50%). Primo lunedì con 97 giorni di dati: **31 maggio 2021** (le regole stimavano il 7 giugno: la storia comincia il 22 e non il 24 febbraio). Z mancante in nessuna settimana; 90 giorni validi su 90 sempre.

**Cancello 0** (rendimenti settimanali con gli zeri, 187 settimane):

| variante | in posizione | corr. F5 | corr. G1 | corr. Bitcoin tenuto | corr. 50/50 tenuti |
|---|---|---|---|---|---|
| A (Z>1) | 33 (17,6%) | +0,02 | -0,02 | 0,35 | 0,39 |
| B (Z<-1) | 44 (23,5%) | +0,07 | -0,06 | 0,51 | 0,54 |
| C (Z>0) | 76 (40,6%) | -0,04 | -0,10 | 0,56 | 0,59 |

**Misure** (netto con costi, funding e scarto del motore; Sharpe su 52 settimane):

| | settimane in posizione | annuo semplice | annuo composto | discesa max | Sharpe | spese annue | costo medio per giro |
|---|---|---|---|---|---|---|---|
| A | 33 | -10,0% | -11,8% | -39,3% | -0,46 | 0,1% | ~0,00% |
| B | 44 | +19,3% | +15,4% | -42,1% | 0,62 | 0,2% | ~0,00% |
| C | 76 | -25,7% | -26,9% | -70,7% | -0,78 | 0,1% | ~0,00% |
| 50/50 tenuti | 187 | +28,3% | +12,5% | -75,6% | 0,49 | 0,0% | |
| F5 (300%) | | +68,3% | +83,2% | -38,5% | 1,77 | 4,6% | |
| G1 | | +33,2% | +34,7% | -28,8% | 1,27 | 6,1% | |

Per anno (semplice annualizzato; settimane in posizione 2021/2022/2023/2024 fra parentesi): A -37,4% / -12,7% / +12,0% / -13,1% (7/9/7/10); B +25,8% / -26,2% / +31,2% / +49,2% (4/14/18/8); C -48,5% / -63,8% / +22,3% / -22,0% (10/24/19/23).

**Le sei condizioni** (tutte necessarie):

| condizione | A | B | C |
|---|---|---|---|
| 1 netto positivo, ogni anno positivo (≥8 settimane in posizione), t robusto 3, Sharpe corretto 0,80 | NO (netto negativo; 2021 e 2023 non misurabili: 7 settimane; t robusto -0,97; probabilità 0,00) | NO (2021 non misurabile: 4 settimane; 2022 negativo; t robusto 1,00; probabilità 0,02; settimane efficaci 134) | NO (netto negativo; 2021 e 2022 negativi; t robusto -1,59; probabilità 0,00) |
| 2 a mercato fermo, positivo con t robusto ≥2 | NO (-15,0% l'anno; t robusto -1,46) | NO (+12,7% l'anno; t robusto 0,65) | NO (-37,2% l'anno; t robusto -2,31) |
| 3 posizione 12%-80% e ≥25 settimane | sì | sì | sì |
| 4 discesa minore del tenuto (-75,6%) | sì (differenza +36,3 punti) | sì (+33,4) | sì (+4,8) |
| 5 sopra il 95° percentile del mescolato (1.000 giri, semi 401+i; annuo) | NO (reale -10,0%, p95 +23,1%, percentile 10) | NO (reale +19,3%, p95 +27,0%, percentile 83) | NO (reale -25,7%, p95 +35,2%, percentile 1) |
| 6 compagne (F5 80% + variante 20%) | NO (Sharpe 1,68 contro F5 1,77 e F5+20% Bitcoin 1,99; discesa -32,1% contro -23,7%) | NO (Sharpe 1,83 batte F5 1,77 ma non F5+20% Bitcoin 1,99; discesa -26,7%, non peggiora) | NO (Sharpe 1,58; discesa -31,4%) |

Esame in vigore (`asticella.esame`, famiglia nuova): A e C stesso gruppo di correlazione (insieme); B da solo. Regola di prima, non ufficiale, accanto: nessuna passa (numeri in `risultati.json`).

### Variante migliore e sua sensibilità alle varianti vicine
Per Sharpe la migliore è **B** (0,62; Z < −1: i corti calano). Non è promettente: 2022 a -26,2%, a mercato fermo vale +12,7% l'anno ma con t robusto 0,65, e sta all'83° percentile dei valori mescolati (sotto il 95°). Le varianti vicine (A e C, lato opposto della stessa Z) perdono: A -0,46, C -0,78; il verso positivo della Z (comprare quando i corti salgono, l'idea del video) non regge. Il segno della differenza fra B e A/C coincide con la lettura opposta (B: Boehmer-Jones-Zhang), ma il numero è debole e non basta.

### Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato: controllo spese veloci a zero, conto ristretto uguale al conto intero.
* Le regole stimavano il primo lunedì al 7 giugno 2021; il vero è il 31 maggio (primo giorno intero 23 febbraio). 187 settimane invece di circa 187: il numero stimato coincide.
* Il costo di trading è quasi nullo (tenuta in posizione senza giro oltre al riequilibrio): non spiega nulla del risultato.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. «Si resta in posizione ... (nessun costo)»: il motore ufficiale riequilibra ogni settimana a 50/50 e conta il costo del piccolo giro dovuto alla deriva dei prezzi (spese annue 0,1%-0,2%). Letto così; senza quel costo i numeri cambiano di meno di 0,2 punti l'anno e nessuna condizione cambia.
2. Condizione 1: l'esame in vigore (`asticella.esame`) dà in ogni caso NON PROMETTENTE; la mia regola degli anni con almeno 8 settimane rende «non misurabile» il 2021 di tutte e tre le varianti (4, 7 e 10 settimane: per C 10, ma negativo) e il 2023 di A. Nessuna variante sarebbe promettente anche senza quella regola.
3. Condizione 6, la discesa: letta contro F5 da sola e contro F5 + 20% Bitcoin (come nelle prove 233-234); contro F5 da sola B passa, contro F5 + 20% Bitcoin passa anch'essa; la 6 fallisce per B solo perché il Sharpe di F5 + 20% Bitcoin (1,99) supera quello di F5 + 20% B (1,83).

### Letture delle regole che ho dovuto scegliere (nessuna cambia l'esito)
1. Giorno valido: m(c,g) è la media delle ore presenti del giorno (almeno 1 ora); con almeno 12 ore le decisioni di A, B, C non cambiano in nessuna settimana (0 differenze). In nessuna finestra mancano giorni interi (90 giorni validi su 90).
2. q7 = media dei 7 valori giornalieri; la coin è fuori se nelle 168 ore mancano più di 12 ore (mai successo: massimo 7).
3. «50% BTC + 50% ETH tenuti» (condizioni 2 e 4 e correlazioni): conto del motore, sempre in posizione da subito, con costi e funding veri, stesse settimane.
4. Condizione 2: serie della variante meno (quota in posizione × media settimanale del tenuto), media positiva e t robusto con `rapporto_robusto` a `RITARDI` settimane.
5. Condizione 5: «rendimento» = netto medio annuo semplice; permutazione di Z fra le settimane operative, soglia riapplicata, semi 401+i. Controllo accanto (non ufficiale): lo Sharpe del 95° percentile è 0,97/0,99/0,98 (A/B/C), sopra quello reale anche di B (0,62).
6. Condizione 6: quota fissa 20%, rendimenti settimanali 0,8 F5 + 0,2 variante, F5 + 20% Bitcoin con `comp_ref` (Bitcoin solo, come nelle prove 232-234).
7. Regola «Bitcoin con contanti» (correlazione >0,85): mai scattata.
