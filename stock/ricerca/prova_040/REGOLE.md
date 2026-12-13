# Prova 40: il premio della varianza con obbligazioni e oro quando lo SPY è fuori (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
La prova 36 (famiglia del premio della varianza, V1: peso = media di 17 voti) ha Sharpe 0,78, discesa −29,7%, ma anni negativi 2008, 2018, 2022 e
tiene il 15% del tempo in contanti a zero. Due difetti di una strategia «lungo o fuori»: (a) il capitale fuori non guadagna; (b) quando il premio
diventa negativo (la paura sale, la borsa scende) la strategia si limita a non perdere, mentre le obbligazioni lunghe e l'oro di solito salgono
nelle crisi di paura (2008, 2011, 2020). Così la strategia può **guadagnare anche quando la borsa scende** (priorità 2). Ragione economica: il
denaro che scappa dalle azioni va nei titoli di Stato e nell'oro; chi ci sta già dentro per regola incassa il rialzo.
Fonti: Faber 2007, «A Quantitative Approach to Tactical Asset Allocation», Journal of Wealth Management 9(4) (fuori dalle azioni → titoli di Stato);
Antonacci 2014, *Dual Momentum Investing* (McGraw-Hill: quando le azioni sono fuori, le obbligazioni); Baur e Lucey 2010, «Is Gold a Hedge or a Safe
Haven?», Financial Review 45 (oro nei crolli); nostra prova 28 (miscele SPY-obbligazioni-oro con pesi fissi: non è la stessa regola).
**Cercato nel registro** (nome, autore, titolo): nessuna prova ha usato il peso della 36 per riempire il resto con altre classi. Stessa famiglia della 34 e 36.

## Dati (già in casa, tranne un indice)
`dati/p34_yahoo_VIX.csv`, `dati/SPY.csv` (come la 36); `dati/p28_yahoo_IEF.csv`, `p28_yahoo_TLT.csv`, `p28_yahoo_GLD.csv` (AdjClose, interessi e dividendi
compresi); **da scaricare**: `^IRX` (Yahoo, buono a 13 settimane, solo per il confronto accanto). Periodo 2 gennaio 2008 – 31 dicembre 2024 (`vault.py`).

## Segnale e operatività
Peso SPY w(t) = V1 della prova 36 (media dei 17 voti, R da 5 a 21), stessi tempi: deciso con la chiusura di t, vale dal rendimento di t+2.
Il resto, 1 − w(t), va in un fondo X secondo la variante. Costi: 0,02% per lato sul valore cambiato in ogni fondo (`stock/README.md`), tassa SEC sulle
vendite. Nessuna leva, nessun corto.

## Varianti (tutte e sole queste, 4)
1. X = IEF (titoli di Stato 7-10 anni). 2. X = TLT (20+ anni). 3. X = GLD (oro). 4. X = metà IEF, metà GLD.
**Conti accanto, non varianti**: la V1 della 36 con la cassa pagata al tasso `^IRX` (separa «l'interesse» dal guadagno vero: IEF e TLT pagano interessi, la
cassa a zero no); IEF, TLT, GLD tenuti da soli; correlazione di ogni variante con la V1 della 36.

## L'esame
Come la 36: `prova_001/esame.py` (batte lo SPY con probabilità ≥ 0,80), sconto **N = 32** (20 della famiglia 34+36 più le 12 varianti delle prove 40, 41, 42),
ogni anno 2008-2024 positivo, t robusto ≥ 3, discesa massima minore di quella dello SPY. Il beta non è condizione. Accanto: Sharpe senza costi, anni 2008,
2018, 2022 uno per uno, cambi all'anno, giorni in cui X guadagna mentre lo SPY perde.
Candidate → backtest-auditor → periodo chiuso (`stock/VAULT.md`): 2025-2026 con rendimento netto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte.

## Cosa si consegna
`prova.py`, `scarica.py` (solo `^IRX`), `RISULTATI.md`, `varianti.csv`, test del motore. Il codice della 36 si riusa senza cambiare il segnale.
