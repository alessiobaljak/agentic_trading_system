# Prova 42: controllo dei dati (13 dicembre 2026, fatto prima di calcolare i rendimenti)

* HYG (`dati/p42_yahoo_HYG.csv`, scaricato con `scarica.py`, una chiamata Yahoo): 4463 giorni, 2007-04-11 – 2024-12-31, AdjClose senza valori mancanti, nessun giorno doppio, nessun giorno che non sia anche dello SPY. Salto giornaliero più grande 12,3% (crisi 2008, plausibile).
* IEF (`dati/p28_yahoo_IEF.csv`, già in casa): 2002-07-30 – 2024-12-31, nessun buco sui giorni dello SPY, salto più grande 3,4%.
* VIX (`p34_yahoo_VIX.csv`) e VIX3M (`p34_yahoo_VIX3M.csv`, solo per la correlazione con voto_S): nessun giorno mancante sui giorni dello SPY dal 2 gennaio 2008.
* SPY (`dati/SPY.csv`): 4530 giorni dal 2007 al 31 dicembre 2024; nessun dato dal 2025 (`vault.taglia` e `vault.controlla_serie`, in `scarica.py` e in `prova.py`).
* Primo voto del credito: M=50 a giugno 2007, M=100 a settembre 2007: prima del 2 gennaio 2008, nessun voto mancante nel periodo (il codice si ferma se ce n'è uno).
* Test: `test_prova042_motore.py` (3 passati).
