# Prova 99: classi gemelle dello stesso titolo (risultati, 18 dicembre 2026)

**Cosa può sbagliare:** poche coppie (solo 7 su 13 hanno operazioni: BF.A, LEN.B, VIAB e le classi senza volume sopra 200.000 non passano il filtro; DISCA/DISCK e RDS non hanno corti vendibili); UA/UAA ha uno scambio di simboli nel dato (2016-12-07) e non scambia mai; prestito delle classi senza voto (2% scelto, con 0% e 5% accanto); il rapporto aggiustato o grezzo l'ho scelto con una regola mia (VERIFICA.md punto 1).

### Riepilogo
**Non promettente.** Nessuna variante passa. La migliore (V2, Z = 1,5): Sharpe oltre i contanti 0,66, 1,55% l'anno composto oltre i contanti (2,2% sul conto con i contanti), anni non positivi 2019, 2022, 2023, 2024, t robusto 1,88, probabilità con sconto N = 7 0,83 (N = 6: 0,85; N = 98: 0,55), probabilità di battere lo SPY 0,40 (con sconto 0,10), sotto il 2% richiesto. La V1 (la centrale) ha Sharpe 0,14: sotto il 95° percentile del placebo (0,59).

### La prova come è scritta e scala di tempo
`REGOLE.md` (18/12/2026, nessuna modifica non salvata), letture in `VERIFICA.md`. Giorni di borsa (righe di SPY), segnale alla chiusura di t, entrata all'apertura di t+1, 252 giorni l'anno, 2016-01-05 / 2024-12-31 (periodo chiuso mai letto).

### Implementazione
`prova.py`, `test_prova099_regole.py` (9 test passati), commit = HEAD con codice non ancora committato. Esame `prova_001/esame.py` con `contanti=`, sconto `prova_018/conto.py`.

### Varianti provate (6, tutte registrate)
V1 Z=2 finestra 60; V2 Z=1,5; V3 Z=2,5; V4 finestra 120; V5 uscita a z=0; V6 placebo (1.000 estrazioni, seme 7). Registro: `varianti.csv` (copia in `risultati/varianti.csv`).

### Risultati (oltre i contanti)
| var | operazioni | annuo | discesa | Sharpe | t robusto | prob. sconto N=7 | batte SPY | anni non positivi |
|---|---|---|---|---|---|---|---|---|
| V1 | 371 | 0,25% | -5,9% | 0,14 | 0,44 | 0,27 | 0,03 | 2016, 2018, 2019, 2022, 2023 |
| V2 | 702 | 1,55% | -4,5% | 0,66 | 1,88 | 0,83 | 0,40 | 2019, 2022, 2023, 2024 |
| V3 | 178 | 0,07% | -4,2% | 0,06 | 0,18 | 0,20 | 0,01 | 2016, 2017, 2019, 2020, 2023 |
| V4 | 308 | 0,47% | -3,6% | 0,25 | 0,84 | 0,39 | 0,04 | 2017, 2019, 2022, 2024 |
| V5 | 368 | 0,18% | -6,3% | 0,10 | 0,33 | 0,24 | 0,02 | 2016, 2018, 2019, 2022, 2023 |
SPY tenuto: Sharpe 0,74, 12,4% l'anno, discesa -34%. Costo medio per operazione 0,036-0,038% del conto contro lordo medio 0,044% (V1) e 0,056% (V2). Placebo: mediana 0,08, 5° 
percentile -0,54, 95° 0,59; V1 al rango 0,57, V2 (stesso conto) 0,97.

### Variante migliore e sensibilità alle vicine
V2 (Z = 1,5, 7 coppie, 702 operazioni, durata media 7,2 giorni). Scende molto con la soglia (V1 0,14, V3 0,06): il guadagno è nel numero di operazioni piccole, non è stabile. Prestito 0%: Sharpe 1,03 (2,5% l'anno); 5%: 0,09. Scarto 0,01%: 0,92. 2016-2019: Sharpe 0,41; 2020-2024: 0,80. 2018 +2,0%, 2020 +7,8%, 2022 -0,6% (SPY -6,4%, +17,9%, -19,8%). Quota del netto per coppia: Z/ZG 43%, NWS 38%, HEI 31% (nessuna sopra il 50%).

### Anomalie e possibili errori di motore o dati
UA/UAA: il 2016-12-07 i prezzi dei due simboli si scambiano (salto 0,37 in log in grezzo e aggiustato); non corretto. BF.A senza file aggiustato (fattore di BF.B). DISCA e CWEN.A assenti dall'elenco dei titoli vendibili (trattati non vendibili). Nessun errore di motore visto.

### Varianti non previste che proporrei (non eseguite)
Rapporto di UA/UAA ripartito dopo lo scambio dei simboli (8 anni di dati persi); soglia 1,0 (la tendenza V3 < V1 < V2 non è chiusa); coppie con volume più basso (BF, LEN.B) con filtro 100.000.

### Domande aperte
1. Per le classi che il fornitore dà come non vendibili oggi (DISCK, RDS, LEN.B, VIAB) il corto del passato era invece possibile: tenerle fuori è prudente ma toglie 2 coppie.
2. Il tetto di 5 coppie aperte toglie 6-12 operazioni, senza ricalcolare i segnali (semplificazione dichiarata).

### Letture scelte (elenco)
Rapporto aggiustato se max-meno-min dello scarto aggiustato-grezzo supera 0,01 (LEN, LBTY, VIA, CWEN, RDS); idoneità valutata a inizio mese; uscita a z=0 come toccare o passare lo zero; rendimenti sui prezzi aggiustati; prestito anche il giorno d'entrata; salto = coppia fuori per sempre; placebo con rapporto aggiustato e universo mensile al posto del volume; coppie del placebo saltate 1.374; 2016 conta come anno (le prime entrate sono a fine 2016).
