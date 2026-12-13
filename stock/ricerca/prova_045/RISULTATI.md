# Prova 45: ribilanciamento di fine mese e di fine trimestre (13 dicembre 2026; periodo 2003-2024; regole 96a0c2f; codice non committato)
**Esito: NON promettente. Nessuna delle 8 varianti passa l'esame** (Sharpe dello SPY 0,65; la migliore, mensile A forma 1, 0,44). Registro: `varianti.csv` (8 righe calcolate, 0 fallite). Letture e ambiguità: `VERIFICA.md`. Codice: `motore.py`, `prova.py`, test `test_prova045_motore.py` (un trimestre a mano, 3 test verdi). Dettagli: `risultati/`.
Eventi: A mensile 264, trimestrale 88; B 263 e 87 (la B dell'ultimo evento, 31/12/2024, cade nel periodo chiuso e non si calcola). Cambi di posizione mai sopra 24 (8) all'anno: controllato nel codice. Costo medio: 4,3-4,4 punti base per evento (andata e ritorno).
| variante | Sharpe | rend. annuo composto | discesa max | t robusto | anni non positivi | prob. con sconto N=8 | prob. di battere lo SPY |
|---|---|---|---|---|---|---|---|
| mensile A forma 1 | 0,44 | 2,67% | -15,0% | 2,26 | 6 | 0,55 | 0,15 |
| mensile A forma 2 | 0,36 | 1,24% | -9,0% | 1,86 | 9 | 0,38 | 0,06 |
| mensile B forma 1 | -0,68 | -4,00% | -60,7% | -3,42 | 17 | 0,00 | 0,00 |
| mensile B forma 2 | -0,84 | -2,97% | -48,5% | -4,25 | 18 | 0,00 | 0,00 |
| trimestrale A forma 1 | -0,09 | -0,43% | -13,1% | -0,51 | 12 | 0,00 | 0,00 |
| trimestrale A forma 2 | -0,15 | -0,37% | -9,2% | -0,80 | 12 | 0,00 | 0,00 |
| trimestrale B forma 1 | -0,16 | -0,58% | -26,9% | -0,75 | 12 | 0,00 | 0,00 |
| trimestrale B forma 2 | -0,18 | -0,36% | -17,5% | -0,83 | 13 | 0,00 | 0,00 |
**Variante migliore**: mensile A forma 1 (2,67% l'anno composto, Sharpe 0,44, t robusto 2,26: sotto 3; sei anni non positivi; sconto 0,55 sotto 0,80). La vicina in forma 2 è peggio (0,36); le finestre B e il calendario trimestrale sono negativi: il risultato non è stabile fra varianti vicine.
**Conti accanto** (netto per evento, punti base; A mensile forma 1): azioni sopra peso (corto) 163 eventi, +2,8 (errore ±10), quota positiva 47%; azioni sotto peso (lungo) 101 eventi, +57 (±21), quota 69%. Quasi tutto viene dal lato lungo (dopo che le obbligazioni hanno battuto le azioni), non dalla vendita sotto pressione.
Finestra B: il corto dopo azioni sopra peso perde (mensile -49 punti base per evento, 162 eventi, 31% positivi): dopo la fine del mese lo SPY sale, come nel giro del mese (prova 2), cioè il contrario di quanto dice lo studio. Dunque l'effetto dello studio (-17 punti base il giorno dopo) qui non c'è; c'è il rialzo di inizio mese.
**Correlazione con la prova 20** (solo trimestrale, 2016-2024; la prova 20 non ha le finestre (-3,0) né (0,+2): uso (-2,0) e (0,+1)): A forma 1 con (-2,0) lungo -0,13 (corto +0,13); B forma 1 con (0,+1) lungo +0,16 (corto -0,15); forma 2 simile (-0,10 / +0,21). Correlazioni basse. Con la mia ricostruzione «SPY lungo, stessa finestra e calendario» (tutto il periodo): 0,11-0,37.
Beta sullo SPY fra 0,00 e 0,03 (in pari). Sharpe senza costi e V di tutte le 8: in `risultati.json` (V simmetrica ha escluso 2 varianti con |t| sopra 3: `v_simmetrica_usata`).
**Anomalie**: nessun errore di motore o di dati (date uguali fra SPY e IEF, nessun salto sopra 15%/5%, nessun buco). La differenza fra B e lo studio è un risultato, non un errore noto. Il commit delle regole l'ho letto dallo stato di git (file pulito), non dal registro (`git log` bloccato dall'area).
**Letture scelte** (sempre in `VERIFICA.md`): file SPY come da regole (uguale a quello delle prove 28/40); prestito 0,3% anche sulla gamba corta di IEF (prudente); B non calcolata per l'ultimo evento; correlazione con la prova 20 su finestre vicine; sconto con V simmetrica (come prova 28).
**Varianti non previste che propongo (non eseguite)**: segno opposto nella finestra B (comprare SPY dopo azioni sopra peso: nei dati è il lato che sale), cioè «solo il rialzo di inizio mese condizionato dalla deriva»; la sola finestra A lunga dopo azioni sotto peso (+57 punti base per evento, 101 eventi). Sono idee nate dai risultati: prova nuova con regole scritte prima e sconto proprio, non un ritocco di questa.
**Domande aperte**: (1) il prestito 0,3% su IEF corto va bene? (2) escludere la B dell'ultimo evento è la lettura giusta? (3) serve una correlazione con la prova 20 su finestre identiche (per esempio rifacendo la sua famiglia con (-3,0) e (0,+2))?
