# Prova 41: il premio della varianza più la struttura a termine del VIX, e l'ordine all'apertura (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
La 36 (V1) ha anni negativi 2008, 2018, 2022. Il premio della varianza guarda la distanza fra la paura attesa (VIX) e la volatilità già vista; la struttura a
termine (VIX / VIX3M) guarda se la paura di oggi è più alta di quella a tre mesi (inversione = stress acuto, come febbraio 2018 e autunno 2008). Due letture
diverse della stessa assicurazione. **Onestà**: vengono dallo stesso indice, non sono indipendenti; si misura la correlazione dei voti e si dichiara. Nella 34 la
struttura da sola (soglia 0,95, lungo o fuori) ha dato Sharpe 0,82 con anni negativi 2008, 2015, 2022, diversi da quelli del premio (2008, 2018): una combinazione
può correggere, non è detto.
Fonti: Bollerslev, Tauchen e Zhou 2009 (RFS 22); Simon e Campasano 2014 (Journal of Derivatives 21(3), estremi da ricontrollare); video «Variance Risk Premium
in SPX Options» (`youtube.com/watch?v=LT-kavoC_2g`, autore e data non letti) e «The VIX Term Structure: What Contango Quietly Pays and When It Breaks»
(`youtube.com/watch?v=s3tah_THQbU`): solo il tema, nessuna regola misurata (i guadagni dei video non contano).
**Cercato nel registro**: la 34 prova A e B separati, mai insieme; la 36 solo il premio. La combinazione è nuova. Stessa famiglia (VIX).

## Dati (niente da scaricare)
`dati/p34_yahoo_VIX.csv`, `p34_yahoo_VIX3M.csv`, `dati/SPY.csv` (Yahoo: apertura e chiusura aggiustata). Periodo 2 gennaio 2008 – 31 dicembre 2024.

## Segnale
w36(t) = V1 della 36. S(t) = VIX(t)/VIX3M(t); voto_S(t) = 1 se S(t) < soglia, altrimenti 0, soglia ∈ {0,95; 1,00} (le due della 34 non troppo severe; 0,90 non si ripete).
Media: w = (w36 + voto_S)/2. Prodotto: w = w36 × voto_S. Tempi come la 36 (deciso con la chiusura di t, vale dal rendimento di t+2). Il resto in contanti a zero.
Costi 0,02% per lato, tassa SEC.

## Varianti (tutte e sole queste, 5)
1. media, soglia 0,95. 2. media, soglia 1,00. 3. prodotto, soglia 0,95. 4. prodotto, soglia 1,00.
5. **Ordine all'apertura**: il peso w36 (V1 intatta) vale dall'apertura di t+2 invece che dalla chiusura di t+1 (rendimenti apertura-apertura aggiustati:
apertura × AdjClose/Close); costo 0,02% per lato anche all'apertura. Serve a vedere se il momento dell'ordine conta; non è un segnale nuovo.
**Conti accanto**: correlazione fra voto_S e voto della 36; la 34 (A 0,95) e la 36 V1 ricalcolate nello stesso periodo.

## L'esame
Come la 36: `prova_001/esame.py`, **N = 32** (stesso conto della 40), ogni anno positivo, t robusto ≥ 3, probabilità di battere lo SPY ≥ 0,80, discesa massima minore
di quella dello SPY. Accanto: anni negativi, Sharpe senza costi, cambi all'anno. Periodo chiuso come la 40 se passa.

## Cosa si consegna
`prova.py`, `RISULTATI.md`, `varianti.csv`, test.
