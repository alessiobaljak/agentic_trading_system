# Prova 113: la paura delle obbligazioni e delle altre volatilità (MOVE, OVX, GVZ) come luce di rischio per lo SPY, regole scritte prima del calcolo, 19 dicembre 2026

## Perché
Dato mai usato nella ricerca (cercato nel registro «MOVE», «OVX», «GVZ», «VXN»: nessuna riga; la 34 e la 50 usano VIX, VIX3M, VVIX, SKEW, VIX9D, COR3M, put/call). Fonti: Brunnermeier e Pedersen, «Market Liquidity and Funding Liquidity», *Review of Financial Studies* 2009 (la volatilità alza i margini e stringe la leva di chi finanzia le posizioni); Adrian, Etula e Muir, «Financial Intermediaries and the Cross-Section of Asset Returns», *Journal of Finance* 2014 (la leva degli intermediari prezza i rendimenti); Bekaert, Engstrom e Xing 2009, *Journal of Financial Economics* (incertezza e rischio nei prezzi; titoli e anni dai riassunti, da verificare). Video (solo titoli, commenti senza prova, non ascoltati): «Bond VIX New Highs - NOT Good For Equities» https://www.youtube.com/watch?v=m5vfyc9HfRM; «The MOVE Index - Bond Market Volatility and Its "Collateral" Effects» https://www.youtube.com/watch?v=H86DLuio7P8 (autori e date da verificare; non danno regole né numeri).
Idea economica: nelle obbligazioni lo stato dei margini e dei fondi con leva si vede nel MOVE (volatilità attesa dei titoli di Stato a 1 mese); quando sale, chi ha leva deve ridurre anche le azioni. Il VIX guarda solo le azioni: la discesa lenta del 2022, guidata dai tassi, ha avuto il MOVE ai massimi dal 2009 (fatto noto dalla storia). Il motivo di provarla viene anche dal registro: la prova 96 (soglia di volatilità sullo SPY, V4) ha 2022 come unico anno negativo; **le regole di questa prova sono fissate qui, senza risultati davanti**, ma la scelta del tema nasce da quel fatto e si dichiara.
Chi paga dall'altra parte: chi tiene azioni con leva finanziata a breve e vende per forza quando i margini salgono.
**Guadagna quando lo SPY scende?** Sta fuori (contanti) quando il segnale è acceso: non guadagna dai ribassi, li evita.
Stima nostra, non misura: se funziona, +2-4 punti l'anno sullo SPY con discesa dimezzata, probabilità 0,08 (la 96 e la 34 mostrano che le regole di volatilità sullo SPY sono le uniche che reggono, ma la nuova deve dare qualcosa oltre la 96-V4, già in paper); **guadagno atteso circa 0,3**.

## Dati e data di uscita
Yahoo, chiusura giornaliera (`dati_comuni.giornalieri_yahoo(["^VIX", "^MOVE", "^OVX", "^GVZ"], inizio="2002-01-01")`; ^MOVE parte il 12 novembre 2002 e ha circa 100 giorni vuoti su 5.570; ^OVX dal 2007, ^GVZ dal 2008; disponibilità controllata il 19 dicembre senza guardare i valori). I giorni vuoti si riempiono con l'ultimo valore al massimo per 3 giorni di borsa; con più di 5 giorni vuoti di fila nel periodo giudicato la prova si ferma e lo scrive. SPY `dati/SPY.csv` (AdjClose, AdjOpen). Contanti come sempre. **Ritardo prudente**: il valore del giorno t si usa per l'ordine all'apertura di **t+2** (il MOVE esce a fine giornata e l'ora esatta nei dati di Yahoo non è certa). Tutto passa da `vault.taglia`: niente dal 2 gennaio 2025 (nemmeno per le soglie).

## Segnale e tempi
Percentile mobile: P80(x, t) = 80° percentile dei 1.000 valori di x da t−1000 a t−1 (t escluso). Un indicatore è «alto» se x(t) > P80(x, t). Posizione dal giorno t+2 all'apertura: SPY se lo stato è «calmo», contanti se «agitato», secondo la variante. Un cambio sono due gambe (vendita e acquisto) con costo su ciascuna.

## Varianti (7, tutte e sole queste)
1. Fuori se MOVE alto (sopra P80).
2. Fuori se MOVE sopra la **mediana** dei 1.000 giorni prima (soglia più bassa).
3. Fuori se MOVE/VIX alto (sopra P80 del rapporto): la paura delle obbligazioni non ancora vista dalle azioni.
4. Fuori se MOVE sta sopra la sua media a 63 giorni e la media a 21 giorni sta sopra quella a 63 (tendenza al rialzo del MOVE).
5. Fuori se **almeno 2 su 4** fra VIX, MOVE, OVX, GVZ sono alti (sopra il loro P80).
6. **Tre luci**: quota di SPY = (numero di segnali spenti su 3)/3, con i tre segnali: MOVE alto (V1), volatilità a 21 giorni dello SPY sopra P80 dei 1.000 giorni prima (la regola della prova 96, V4), SPY sotto la media semplice a 200 giorni; ordine di riequilibrio solo se la quota cambia.
7. **Controllo a caso**: come la 1 con la sequenza dello stato sfasata (1.000 sfasamenti di almeno 63 giorni, seme 113); la V1 deve stare sopra il 95° percentile dei loro Sharpe.
Accanto, senza giudicare: SPY tenuto e la regola della 96 (V4) con gli stessi giorni; correlazione dello stato con quello della 96-V4; l'«unione» (fuori se la V1 o la 96-V4 sono accese) solo riportata; cambi l'anno; anni 2018, 2020, 2022; la V1 su 2008-2015 come seconda storia (solo riportata); ritardo t+1 invece di t+2 (sensibilità).

## Costi
Commissione 0,05% a mercato (0,02% a limite) per gamba; scarto 0,01% su SPY; niente prestito (solo lunghi); la quota intermedia della V6 usa lo stesso costo sul valore cambiato.

## Esame
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; giudizio 2016-2024; t robusto da 3; probabilità non fortuna con sconto (N = 7; accanto N = 7 + vicine 34, 36, 50, 96 e 108, e N = tutte) almeno 0,80; **ogni anno positivo**; batte lo SPY tenuto con probabilità almeno 0,80. Promozione: Sharpe oltre i contanti più alto dello SPY (0,73) nel 2016-2024 e nel 2025-2026 (0,46), rendimento positivo in entrambi; il 2025-2026 si apre una volta sola per chi passa (`stock/ricerca/vault.py`).
**Non passa** se: un anno non positivo; t robusto sotto 3; Sharpe oltre i contanti sotto 0,73 (anche solo la V1); V1 sotto il 95° percentile del controllo (V7); i cambi sono più di 12 l'anno; la V1 non è diversa dalla 96-V4 (correlazione degli stati sopra 0,90: è la stessa idea e non aggiunge, si scrive); più del 5% dei giorni con dato mancante in un indicatore nel 2016-2024.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (7 righe, solo aggiunta), test: il percentile non usa il giorno t; l'ordine è all'apertura di t+2; nessun riempimento oltre 3 giorni; nessun dato dal 2025; seme 113; la V6 usa quote fra 0 e 1.
