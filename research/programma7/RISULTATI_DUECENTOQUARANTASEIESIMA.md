# Risultati prova 246: la variabilità del volume fra le monete (VV), a settimana come F5

### Riepilogo
Cancello 0 superato da A e B. Esame in vigore: **non promettente** per entrambe. A: Sharpe -0,50, -23,6% l'anno, anni negativi 2021 e 2023; B: Sharpe -0,23, -14,6% l'anno, anni negativi 2021 e 2023. Sotto il 95° percentile del caso (A 0,62; B 0,73). Il verso (short la variabilità alta) è fissato nelle regole: non si ribalta. Periodo 5 aprile 2021 - 23 dicembre 2024 (195 lunedì); nulla dopo il 2024 letto né stampato.

### La prova come è scritta (citata) e scala di tempo
Regole: `DUECENTOQUARANTASEIESIMA.md` (commit dfc094e). «A coefficiente di variazione a 90 giorni (minimo 70 giorni validi), B deviazione standard di ln(quote_volume) a 30 giorni (minimo 25); short il 20% con il segnale più alto, long il 20% con il più basso; entrata nel 20%, uscita oltre il 40%, pesi come F5». Scala: settimanale, lunedì 00:00 UTC, ordini a limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024.

### Implementazione (file, commit)
`research/programma7/duecentoquarantaseiesima.py` (modi `cancello` e `prova`); importa `centonovantaseiesima` (contesto), `centottantanovesima` (pesi, pesi_g1, quota_comune), `duecentoventiquattresima` e `duecentocinquesima` (misure, F5 + 20% Bitcoin), senza modificarli. Non committato (commit di base dei registri: quello del repository al momento dell'esecuzione). Seme 246 (+i per i 200 giri del caso). F5 da `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (tagliata subito al periodo di sviluppo), G1 da `programma7/risultati_prima/settimane_G1.csv.gz`.

### Varianti provate
2 (A, B), più 4 combinazioni di compagne per variante (solo misure, non varianti). Registro: `research/trials/duecentoquarantaseiesima.csv` (2 righe + intestazione). Risultati: `research/programma7/risultati_duecentoquarantaseiesima/` (`cancello.json`, `settimane_A.csv.gz`, `settimane_B.csv.gz`, `conto_*.csv.gz`, `esame.json`, `risultati.json`).

**Cancello 0 (scritto prima dei rendimenti, dai conti del codice)**: monete con il segnale nell'universo: minimo 54, mediana 100 (nessun lunedì sotto 40, nessuno saltato). Stesso lato di F5: A 28%, B 27% (max 45-46%); di G1: A 30%, B 29%. Rango con F5 (funding a 7 giorni): A +0,04, B -0,02. Con il livello di ln(volume) a 30 giorni: A -0,16, B -0,01; con sigma_30: A +0,43, B +0,53; con il segnale della 196 A: A +0,46, B +0,66 (A con B +0,59). Nessuna delle soglie di fermata toccata.

### Risultati (195 settimane, 5 apr 2021 - 23 dic 2024)
| | A | B | F5 stessi lunedì |
|---|---|---|---|
| rendimento annuo composto | -23,6% | -14,6% | +67,4% |
| discesa più profonda | -60,5% | -53,9% | -26,9% |
| Sharpe su 52 settimane | -0,50 | -0,23 | 1,95 |
| per anno 2021/22/23/24 | -72,1/+31,7/-18,3/+22,1% | -61,6/+41,8/-0,6/+2,4% | |
| lordo / spese / funding l'anno (punti) | -13,4 / 1,8 / 3,5 | -0,7 / 2,7 / 5,0 | |
| giro medio settimana, monete aperte | 0,69; 55 | 1,09; 53 | |
| costo per unità di giro | 0,049% | 0,047% | |
| correlazione F5 / G1 | -0,13 / -0,07 | -0,16 / -0,07 | |
| Sharpe dopo F5 (alfa), t | -0,25; t -0,48 | +0,08; t 0,16 | |
| beta sul Bitcoin | -0,01 | +0,04 | |
| senza la settimana migliore / senza il 2021 | -67% / +31% | -53% / +44% (composti totali) | |
| 10 settimane peggiori di F5 (F5 somma -72,5%) | variante -10,0%, 5 positive | +7,9%, 5 positive | |
Esame in vigore: A t robusto -0,91, probabilità 0,00, settimane efficaci 175; B t robusto -0,46, probabilità 0,00, settimane efficaci 208; entrambe NON PROMETTENTE (netto non positivo, anni non positivi 2021 e 2023). Caso (200 giri): A p95 0,62, mediana -0,18, vero sotto il 27,5% dei giri; B p95 0,73, mediana -0,27, 51,5%. Il vero Sharpe è in mezzo ai giri a caso: nessun segnale distinguibile dal caso.
**Regola delle compagne** (variante 20% e 10%, F5 il resto): in nessuna delle 4 combinazioni per variante batte le due basi (come 224: F5 +586%, F5 + Bitcoin +443% composto; A 20%: +315%; B 20%: +349%; Sharpe 1,76-1,94 contro 1,95 e 2,00). Con F5 ×1,5 sull'80% idem (B 20%: +816% contro +1.499%). Compagna: no.

### Variante migliore e sensibilità alle varianti vicine
Migliore per Sharpe: B (-0,23), comunque negativa. Le due varianti (finestre diverse) danno lo stesso verdetto con la stessa direzione: negative nel 2021, positive nel 2022. Nessuna finestra vicina provata (non prevista).

### Anomalie e possibili errori di motore o dati
Nessuna. Nota: `buchi_archivio` ha riportato 3 monete con giorni mancanti non riempiti dal 1° settembre 2026 (fuori dal periodo di sviluppo). Nelle 195 settimane nessun lunedì con meno di 40 monete.

### Varianti non previste che proporrei (non eseguite)
Nessuna per questa prova. Il verso opposto non si prova per regola (sarebbe una prova nuova): si nota solo che il lordo di A è -13,4 punti l'anno e che il caso mediano è anch'esso negativo (-0,18 e -0,27), cioè il motore con queste liste perde già a caso: non è un segnale a favore del verso opposto.

### Domande aperte
1. Primo lunedì: le regole dicono «5 aprile 2021 (90 giorni dopo il 4 gennaio 2021: si controlla con la lettura 1 del pannello; se parte altrove si scrive e si prende il primo lunedì con 90 giorni)». Il pannello parte dal 1° gennaio 2020 (non dal 4 gennaio 2021): ho tenuto la data scritta (5 aprile 2021), come la 196, che contava la storia dal 4 gennaio 2021, inizio del motore. Con l'altra lettura la serie partirebbe prima (circa dal 4 gennaio 2021) e i numeri cambierebbero di poco (12 settimane in più); il verdetto con Sharpe negativo e anni negativi non cambierebbe a mio giudizio, ma non l'ho calcolato.
2. Regola delle compagne «F5 l'80% al 300%»: la variante a 20% resta a 200% (come le serie)? Ho riportato due letture: serie così come sono (come la 224) e F5 moltiplicata per 1,5. Nessuna delle due passa.

### Letture delle regole che ho dovuto scegliere
1. Minimo 40 monete: contate dentro l'universo con il segnale; nessuna settimana è scesa sotto.
2. «Stesso lato»: quota dei nomi della lista di VV che sono sullo stesso lato nella lista di F5 o di G1 (funzione `quota_comune` della 189), tenuta ferma al 40% su entrambe.
3. Livello del volume: media di ln(quote_volume) a 30 giorni (minimo 25 giorni validi), rango per lunedì dentro l'universo.
4. Compagna «batte tutte e due le basi»: composto e Sharpe più alti di F5 e di F5 + 20% Bitcoin, e discesa non peggiore di entrambe.
5. Il caso: 200 giri con il segnale rimescolato fra le monete valide dell'universo ogni lunedì, stesso motore e stesse spese a limite.
6. Esame sul mazzo tagliato all'ultimo lunedì di sviluppo (come le prove 184-196); F5 file di parità letto per intero in memoria ma tagliato subito (indici oltre il 2024 mai usati né stampati).
