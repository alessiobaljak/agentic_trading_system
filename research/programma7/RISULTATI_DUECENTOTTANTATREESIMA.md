# Risultati della prova 283 (parte dello sviluppo, 2021-2024)

Il periodo chiuso (2025-2026) NON è stato aperto né letto. Programma `research/programma7/duecentottantatreesima.py` (non ancora committato; i registri portano il commit
337ed2b, quello di quando l'ho lanciato). Nessuna decisione: i numeri vanno alla sessione principale.

### Riepilogo
* I controlli del motore: 5 su 7 passano. **G1, G1 T1_s, G1 T1_m** senza minimi ridanno il conto giornaliero delle prove entro 0,015% del capitale finale. **A 280 USDT
  contro la variante A della 148**: Sharpe 1,901 contro 1,916 (differenza 0,015, soglia 0,02), stessi giorni. La prova a secco del calcolo del chiuso (conti vuoti dal 1° gennaio 2024) gira.
* **Non passano: F5 (0,11%, soglia 0,1%) e F5 T1_s (5,3%)** nel controllo «senza minimi contro il conto delle prove». Causa trovata (non è un errore del motore, ma una
  differenza fra i due conti): il conto settimanale delle prove (`terza.conto`) calcola il funding sui pesi del lunedì, il motore giornaliero sulla posizione che deriva
  coi prezzi durante la settimana. Senza funding le due strade coincidono (F5 0,008%, F5 T1_s 0,017%). La differenza grande è nelle settimane di rialzo violento delle monete
  vendute (per esempio la settimana 139 di F5 T1_s: funding −11,9 punti sui pesi iniziali). Il motore giornaliero è il più vicino al conto vero; ma per le regole il controllo non passa:
  lo scrivo e non lo correggo.
* Con i minimi di Binance, nel 2021-2024 il guadagno con i minimi è praticamente uguale a quello senza (rapporto 0,99-1,02) a 10.000 e a 1.000 USDT, per tutte e cinque,
  con la regola del bot di oggi (la chiusura intera parte anche sotto il minimo). Gli ordini saltati sono il 5-8% a 10.000 e il 6-23% a 1.000 USDT (solo variazioni piccole).

### La prova come è scritta (citata, non riformulata) e scala di tempo
«G1, F5 e le versioni con la tendenza con 1.000 e con 10.000 USDT veri»: «5 strategie × {senza minimi, 10.000 USDT, 1.000 USDT} = 15 serie; le serie "senza minimi" sono i
riferimenti, le 10 con i minimi sono le varianti.» «Il controllo del motore: senza minimi, il motore deve ridare il conto giornaliero delle prove (`terza.conto` con le spese a limite)
entro lo 0,1% del capitale finale sul 2021-2024; e a capitale fisso con 280 USDT deve ridare la variante A della prova 148 sugli stessi giorni (Sharpe entro 0,02).»
Regole: `research/programma7/DUECENTOTTANTATREESIMA.md` (214050a). Scala di tempo: G1 e le sue tendenze giornaliera con candele a 1 ora; F5 settimanale (ordini il lunedì) con candele a 1 ora.

### Implementazione (file, commit)
`research/programma7/duecentottantatreesima.py` (opzioni `sviluppo` e `chiuso`); letture delle regole in `verifica_duecentottantatreesima.md`; serie in
`risultati_duecentottantatreesima/serie_<strategia>_<conto>_sviluppo.csv.gz` (nessun nome `giorni_*`), controlli in `controllo_sviluppo.json`, misure in `risultati_sviluppo.json`.
Il motore è il `conto_vero` della 148 con il capitale che cresce (obiettivo = peso × valore del conto, che si ricalcola ogni giorno), con le spese a limite calcolate giorno per giorno.
Pesi: G1, T1_s, T1_m da `duecentosettantacinquesima_chiuso.pesi_varianti`; F5 e F5 T1_s da `duecentosettantottesima_chiuso.prepara`. Filtri: listino del 6 novembre 2026. Commit al lancio: 337ed2b (il programma va committato dalla sessione principale).

### Varianti provate (numero totale, elenco, percorso del registro)
15 serie del 2021-2024 (5 strategie × senza minimi, 10.000, 1.000 USDT) + 7 controlli = 22 righe + 1 riga di intestazione in `research/trials/duecentottantatreesima.csv`
(una sola corsa registrata; una corsa precedente è finita in errore di programma prima di registrare: un indice sbagliato nel calcolo del passo, corretto nel file, nessuna riga scritta).
Fuori registro (solo per capire, scritto nel json dei controlli): G1 a 280 USDT con la regola del bot invece della A: Sharpe 1,98, +64,5% l'anno, discesa −26,8% (A: 1,90, +62,9%).

### Risultati (per variante: giorni, rendimento per anno, discesa più grande, Sharpe su 365 giorni, costo medio)
Saldo finale in USDT partendo da 1.000 e da 10.000; «fuori dai pesi» = somma delle differenze fra posizione e peso voluto nei giorni di decisione, media; costo l'anno in punti di capitale;
«guadagno con/senza» = rendimento con i minimi diviso rendimento senza.

| strategia | conto | giorni | saldo da 1.000 | saldo da 10.000 | 2021 | 2022 | 2023 | 2024 | Sharpe | discesa | ordini saltati | fuori dai pesi | costo l'anno | guadagno con/senza |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | senza minimi | 1456 | 18,077 | 180,773 | +336.1% | +50.3% | +6.9% | +158.0% | 1.89 | -42.2% | 0.0% | 0.0% | 9.6 | - |
| G1 | 10000 USDT | 1456 |  | 180,840 | +335.7% | +50.3% | +7.0% | +158.1% | 1.89 | -42.2% | 7.8% | 9.7% | 9.5 | 1.00 |
| G1 | 1000 USDT | 1456 | 18,477 |  | +341.4% | +51.3% | +6.8% | +158.9% | 1.90 | -42.1% | 22.7% | 11.1% | 9.4 | 1.02 |
| G1 T1_s | senza minimi | 1456 | 62,194 | 621,944 | +497.7% | +90.3% | +61.8% | +238.0% | 2.23 | -36.9% | 0.0% | 0.0% | 24.4 | - |
| G1 T1_s | 10000 USDT | 1456 |  | 622,982 | +496.8% | +90.7% | +62.0% | +238.0% | 2.24 | -36.9% | 7.7% | 9.4% | 24.4 | 1.00 |
| G1 T1_s | 1000 USDT | 1456 | 63,625 |  | +506.4% | +91.5% | +62.1% | +238.1% | 2.25 | -37.0% | 13.0% | 10.2% | 24.3 | 1.02 |
| G1 T1_m | senza minimi | 1456 | 26,063 | 260,633 | +382.5% | +58.8% | +18.4% | +187.4% | 2.08 | -39.0% | 0.0% | 0.0% | 12.8 | - |
| G1 T1_m | 10000 USDT | 1456 |  | 261,570 | +383.1% | +58.9% | +18.5% | +187.6% | 2.08 | -39.0% | 7.1% | 9.8% | 12.8 | 1.00 |
| G1 T1_m | 1000 USDT | 1456 | 26,103 |  | +379.6% | +59.3% | +18.5% | +188.3% | 2.08 | -38.9% | 17.0% | 11.1% | 12.6 | 1.00 |
| F5 | senza minimi | 1456 | 30,844 | 308,440 | +436.9% | +53.4% | +51.6% | +147.0% | 2.14 | -39.8% | 0.0% | 0.0% | 4.6 | - |
| F5 | 10000 USDT | 1456 |  | 311,918 | +435.3% | +55.4% | +51.7% | +147.0% | 2.15 | -39.9% | 5.6% | 7.8% | 4.6 | 1.01 |
| F5 | 1000 USDT | 1456 | 30,480 |  | +422.1% | +55.7% | +51.6% | +147.2% | 2.14 | -40.0% | 8.7% | 8.8% | 4.6 | 0.99 |
| F5 T1_s | senza minimi | 1456 | 103,147 | 1,031,469 | +292.3% | +140.2% | +203.4% | +260.8% | 2.35 | -34.6% | 0.0% | 0.0% | 6.8 | - |
| F5 T1_s | 10000 USDT | 1456 |  | 1,043,691 | +290.9% | +143.7% | +203.7% | +260.8% | 2.36 | -34.6% | 4.9% | 5.9% | 6.7 | 1.01 |
| F5 T1_s | 1000 USDT | 1456 | 104,292 |  | +288.6% | +145.0% | +203.6% | +260.8% | 2.36 | -34.6% | 6.2% | 6.6% | 6.7 | 1.01 |

Il saldo «senza minimi» da 1.000 e da 10.000 è lo stesso rendimento (il conto è proporzionale). Discesa su fine giorno. Il costo medio al giorno è il costo l'anno diviso 365.

### Variante migliore e sua sensibilità alle varianti vicine
Nessuna scelta di variante migliore: la prova misura l'esecuzione, non cerca una strategia. Fra le cinque, con i minimi e da 10.000 USDT il saldo più alto è F5 T1_s (1.043.691 USDT
da 10.000; 104.292 da 1.000). A 1.000 USDT la perdita rispetto al senza minimi è sempre entro ±2% del guadagno, in aumento o in calo: nel 2021-2024 il minimo di Binance non è un costo misurabile
con questa regola (il bot di oggi). Con la regola A della 148 (le chiusure sotto il minimo saltano) a 280 USDT la differenza con la lettura del bot è 0,08 di Sharpe.

### Anomalie e possibili errori di motore o dati
1. Controllo «senza minimi contro il conto delle prove» non passa per F5 (0,11%) e F5 T1_s (5,3%): vedi Riepilogo, è il funding sulla posizione che deriva. Da decidere se il controllo
   per F5 va riscritto (per esempio con il funding sulla posizione che deriva anche nel conto delle prove, o senza funding); non l'ho toccato.
2. Con 1.000 USDT il rapporto guadagno con/senza è sopra 1 per G1 (1,02) e F5 T1_s (1,01): i minimi saltando piccole variazioni possono ridurre i costi; è un effetto plausibile, non un errore, ma è bene saperlo.
3. 16 monete usate dai pesi non hanno candele a 1 ora nel periodo (spesa a mercato come nelle prove); 257 monete con peso in qualche giorno.
4. `research/programma6/buchi_archivio.json` (e altri tre file `programma5/*.json`) risultano modificati dal controllo dei dati che ho lanciato come richiesto; non li ho toccati a mano.
5. Nessuno stop (come da regole): G1 a 300% ha discesa −42% senza stop sul 2021-2024.

### Varianti non previste che proporrei (non eseguite)
* La lettura delle regole letterale (anche le chiusure sotto il minimo si saltano, variante A della 148) accanto a quella del bot, sul chiuso: a 1.000 USDT potrebbe contare di più.
* Il controllo di F5 con il conto settimanale che usa il funding sulla posizione che deriva.
* 100, 250 e 500 USDT (il conto vero parte da circa 250): lì i minimi pesano molto di più.

### Domande aperte
1. Il controllo di F5 e F5 T1_s (0,1%) non passa per la differenza di funding fra i due conti: si accetta il motore giornaliero (più vicino al conto vero) come riferimento, o si riscrive il controllo?
2. Chiusure sotto il valore minimo: ho adottato la lettura del bot di oggi (la chiusura intera parte), diversa dal testo delle regole («anche le chiusure» saltate). Conferma?
3. I conti del chiuso partono vuoti il 30 dicembre 2024 con 1.000 e 10.000 USDT (non portano le posizioni del 2024): conferma.

### Letture delle regole che ho dovuto scegliere
Vedi `verifica_duecentottantatreesima.md`, punti 1-14 (le principali: chiusure come il bot, valore del conto = capitale a fine giorno prima, F5 ordini solo il lunedì, conti vuoti all'inizio di ogni periodo,
ultimo giorno del chiuso come nelle prove 275 e 278, definizione di «fuori dai pesi», confronto con la 148 sui giorni tagliati al 29 dicembre 2024 dal suo file).
