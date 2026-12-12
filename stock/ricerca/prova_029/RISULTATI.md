# Prova 29: risultati (12 dicembre 2026)

### Riepilogo
Candidate: **nessuna** (0 su 6). Tutte e sei le varianti perdono anche prima dei costi (Sharpe senza costi fra −0,14 e −0,30) e hanno un Sharpe netto fra −0,65 e −1,37. Esame scritto prima: **non promettente**. Periodo: dal 4 giugno 2018 al 31 dicembre 2024 (periodo chiuso non toccato). Non giudico la credibilità.

### La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_029/REGOLE.md` (3 modelli × 2 controlli dei cambi = 6 varianti, una famiglia), con la correzione del 12 dicembre (settore da `dati/sec_sic.csv`, commit c297a56). Scala di tempo: giorni di borsa; entrata alla chiusura di t, guadagno dal giorno t+1; bersaglio a 21 giorni di borsa; ricalcolo il primo giorno di borsa di ogni mese con addestramento fino al giorno R−22.

### Implementazione
`stock/ricerca/prova_029/combinazione.py` (modelli, portafoglio), `prova.py` (6 varianti, registro, esame), `test_prova29.py` (5 controlli sullo sguardo nel futuro, tutti passati, su dati finti). Segnali e motore della prova 18 non modificati; esame `prova_001/esame.py` non modificato. Commit del codice: non ancora committato (lo fa la sessione principale); partenza da HEAD indicato nel registro. Seme 29.

### Varianti provate
6 (tutte e sole quelle scritte), nessuna fallita. Registro: `stock/ricerca/prova_029/varianti.csv`. Serie: `risultati/serie_nette.csv.gz`, dettagli: `risultati/risultati.json`, correlazione: `risultati/correlazione_varianti.csv`.

### Risultati (periodo dal 2018-06-04, 1.656 giorni; Sharpe su 252 giorni; sconto con N = 117, V = 6 varianti + 111 della prova 18)

| variante | Sharpe netto | senza costi | rendimento annuo composto | discesa max | t robusto | anni non positivi | prob. con sconto N=117 | prob. senza sconto N=6 | rotazione al giorno | costo bp/giorno | beta | titoli medi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a ridge | ribilancio ogni giorno | -0.96 | -0.16 | -10.1% | -51.1% | -2.80 | 2018,2019,2020,2021,2022,2023,2024 | 0.00 | 0.00 | 0.63 | 3.4 | 0.07 | 89 |
| a ridge | banda 20% | -0.66 | -0.14 | -6.3% | -35.5% | -1.94 | 2018,2019,2020,2021,2023,2024 | 0.00 | 0.00 | 0.30 | 1.9 | 0.06 | 126 |
| b media dei segni | ribilancio ogni giorno | -0.84 | -0.29 | -9.8% | -50.3% | -2.38 | 2018,2019,2020,2021,2023,2024 | 0.00 | 0.00 | 0.44 | 2.5 | -0.20 | 88 |
| b media dei segni | banda 20% | -0.65 | -0.30 | -6.8% | -38.4% | -1.85 | 2018,2019,2020,2021,2023,2024 | 0.00 | 0.00 | 0.19 | 1.4 | -0.19 | 126 |
| c alberi | ribilancio ogni giorno | -1.37 | -0.22 | -11.1% | -54.8% | -3.65 | 2018,2019,2020,2021,2022,2023,2024 | 0.00 | 0.00 | 0.73 | 3.9 | 0.02 | 78 |
| c alberi | banda 20% | -0.97 | -0.16 | -7.2% | -39.8% | -2.62 | 2018,2019,2020,2021,2022,2023,2024 | 0.00 | 0.00 | 0.41 | 2.4 | 0.04 | 106 |

Sharpe dello SPY sugli stessi giorni: 0.78. Rotazione = valore scambiato al giorno / capitale. Sensibilità senza salti oltre 100% in un giorno: Sharpe -0.97, -0.66, -0.84, -0.65, -1.37, -0.97 (quasi uguale, i salti non spiegano il risultato).

Settori: l'esposizione netta per settore è zero (media del valore assoluto 0,00); il settore con più peso lordo vale in media 22-28% del lordo, i primi cinque 0,24/0,13/0,07/0,07/0,05 (esempio ridge, ribilancio). Titoli per giorno 78-126.

I 5 segnali con il peso medio più alto (per capire): ridge: notte meno giorno K252 (0,017), notte meno giorno K21, notte K252, giorno K252, tendenza K252 S21. Media dei segni: asimmetria K252 (0,079), notte K63, notte meno giorno K63, asimmetria K63, notte K252. Alberi: non definito.

### Variante migliore e sensibilità
Nessuna è buona: la meno peggio è la media dei segni con banda (Sharpe −0,65; senza costi −0,30) e il ridge con banda (−0,66; senza costi −0,14). La banda migliora sempre (rotazione dimezzata, costi più bassi) ma non cambia il segno. Le sei varianti sono tutte negative: non c'è una variante vicina positiva.

### Anomalie e possibili errori di motore o dati
1. Il segno negativo anche senza costi con modelli addestrati sul passato è inatteso. Il test con un segnale finto uguale al futuro dà Sharpe enorme (il motore non perde segno) e il futuro non cambia il passato (punteggi e pesi identici tagliando i dati), quindi non vedo un errore di codice, ma non ho una prova che non ce ne sia: la sessione principale/il revisore può controllare. Una spiegazione possibile (non provata): i bersagli non tagliati contengono salti assurdi (per esempio +52.600% su GPOR) che dominano ridge e alberi; la media dei segni, meno sensibile, perde comunque.
2. L'inizio è giugno 2018, non febbraio 2018: i segnali a finestra lunga (252 giorni) e i 63 giorni di storia ritardano i primi giorni con righe valide; ho contato 504 giorni di addestramento con almeno 50 titoli. Letto così (VERIFICA punto 5/15).
3. Neutralità di settore alla lettera: molti settori hanno un solo lato, la parte tolta è grande; restano 78-126 titoli per giorno su 480 ammessi.
4. Settore di oggi usato sul passato (limite dichiarato). Avvisi di calcolo benigni (media di righe vuote, divisione per dev. std zero scartata).

### Varianti non previste che proporrei (non eseguite)
Tagliare i bersagli ai percentili 1-99 prima di addestrare; neutralità di settore parziale (non togliere i settori a un lato solo); bersaglio a 5 giorni; modello con i soli segnali che erano positivi da soli.

### Domande aperte
1. Il Sharpe negativo anche senza costi è reale o dovuto ai bersagli con salti assurdi? Serve la variante con il taglio ai percentili? 2. La neutralità per settore letta alla lettera toglie troppo: va bene o va riscritta? 3. L'inizio a giugno 2018 invece di febbraio va bene?

### Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (punti 2-22).
