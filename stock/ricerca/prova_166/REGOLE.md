# Prova 166: un modello che impara dentro la giornata sui fondi più scambiati (regole scritte prima del calcolo, 24/12/2026)

**Perché dovrebbe rendere**: su SPY, QQQ, IWM e simili entrare e uscire costa pochissimo (un centesimo su 200-700 $), quindi anche un vantaggio di 1-2 punti base a operazione basterebbe. Le prove 8, 14, 19, 89, 126 e 164
hanno provato regole fisse una alla volta: qui un modello usa insieme tutti gli indicatori, e solo il passato decide. **Attesa onesta**: probabile che non basti; è il posto dove l'attrito è più basso.
**Dati**: barre da 5 minuti Alpaca (`sip`, aggiustate), 4/1/2016-31/12/2024, seduta normale: SPY QQQ IWM DIA XLK XLF XLE XLV XLI XLY XLP XLU SMH TLT IEF HYG GLD SLV USO EEM EFA FXI. Sedute corte escluse.
**Decisione** ogni 30 minuti dalle 10:00 alle 15:30 (12 al giorno) per ogni fondo. **Bersagli**: rendimento dei 30 minuti dopo (B30) e fino alle 15:55 (BF), dal prezzo d'apertura della barra dopo la decisione, in unità di
oscillazione (media delle 21 sedute prima dello stesso fondo).
**Dati d'ingresso** (solo barre chiuse prima della decisione): rendimenti degli ultimi 5, 15, 30, 60, 120 minuti, dall'apertura, della notte, di ieri; distanza dal prezzo medio pesato per i volumi della giornata; posto nel massimo-minimo
della giornata; RSI a 14 barre; pendenza MACD (12-26-9) su barre da 5 minuti; bande di Bollinger a 20 barre (posto); volume degli ultimi 30 minuti contro la media a 21 sedute della stessa ora; oscillazione della giornata contro la media;
stesso orario di ieri; gli stessi rendimenti a 30 minuti e dall'apertura di SPY, TLT, HYG, GLD, SMH; differenza dal SPY; ora; giorno della settimana; ultimi 3 e primi 3 giorni del mese; numero del fondo.
**Modelli**: L = `Ridge(alpha=1000)` sui dati standardizzati; A = `HistGradientBoostingRegressor(max_iter=200, learning_rate=0.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, random_state=166)`; M = media delle due
previsioni standardizzate. Ogni anno Y dal 2018 impara su 2016…Y-1 (ultimi 5 giorni esclusi).
**Posizione**: segno della previsione solo se il suo valore assoluto supera il quantile q delle previsioni assolute sui dati di allenamento, q = 0 o 0,8; peso = traguardo di oscillazione uguale fra i fondi, somma delle esposizioni al massimo 2
(leva massima di giornata provata anche a 4). B30 si chiude dopo 30 minuti, BF alle 15:55. **Spese per lato**: mezzo centesimo diviso il prezzo più 0,2 punti base; seconda lettura il doppio.
**Versioni**: 3 modelli × 2 bersagli × 2 soglie = 12. **V0 fissata**: M, B30, q = 0,8. Scelta V1: la più regolare (più giorni buoni) fra quelle con t almeno 2 nello sviluppo.
**Lettura**: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`; accanto l'esame con `n_versioni=12`. Periodo chiuso: 2025-2026, una volta, per V0 e V1 se almeno una è positiva al netto con t almeno 2.
