# Prova 42: il premio della varianza più il segnale del credito (alto rendimento contro titoli di Stato) (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Un segnale **davvero indipendente** dal VIX per correggere gli anni negativi 2008, 2018 e 2022 della 36. Ragione economica: le imprese deboli si finanziano con
obbligazioni ad alto rendimento; quando i prestatori chiedono più premio, il rapporto HYG/IEF scende, spesso prima che le azioni se ne accorgano. Chi tiene azioni
mentre il credito si ritira è dall'altra parte di chi ha già capito.
Fonti: Gilchrist e Zakrajšek 2012, «Credit Spreads and Business Cycle Fluctuations», American Economic Review 102(4); Norden e Weber 2009, «The Co-movement of Credit
Default Swap, Bond and Stock Markets», European Financial Management 15(3); Faber 2007 (media mobile come filtro); video «Jack Tacher - Credit spread between IEI/HYG»
(`youtube.com/watch?v=lnwBTLfneOc`, data non letta) e «Why the Bond Market Death Cross Is a Warning for Stock Investors» (`youtube.com/watch?v=DUt2IOUGjso`): solo il
tema, nessuna regola misurata. **Cercato nel registro** («credito», «HYG», «spread», «alto rendimento»): mai usato; dato nuovo nell'area. Famiglia nuova (credito).

## Dati
**Da scaricare**: HYG da Yahoo (`scarica.py`, 1 chiamata, quotato dall'11 aprile 2007; per la media a 100 giorni il primo voto è di agosto 2007, prima del 2 gennaio 2008 serve
solo a scaldare). Già in casa: `dati/p28_yahoo_IEF.csv` (AdjClose), VIX e SPY della 36. Controllo di buchi e giorni in `risultati/controllo_dati.md`. Periodo 2 gennaio 2008 – 31 dicembre 2024.

## Segnale
C(t) = AdjClose HYG(t) / AdjClose IEF(t). voto_C(t) = 1 se C(t) è sopra la media semplice di C sugli ultimi M giorni (t compreso), altrimenti 0; M ∈ {50, 100}.
Media: w = (w36 + voto_C)/2. Prodotto: w = w36 × voto_C. Tempi, costi e contanti come la 36 (vale dal rendimento di t+2; 0,02% per lato; tassa SEC; contanti a zero).

## Varianti (tutte e sole queste, 4)
1. media, M=50. 2. media, M=100. 3. prodotto, M=50. 4. prodotto, M=100.
**Conti accanto, non varianti**: voto_C da solo su SPY (lungo o fuori) per M=50 e 100; correlazione di voto_C con il voto della 36 e con voto_S della 41 (vicina a zero = indipendente,
come promesso); anni 2008, 2018, 2022 uno per uno.

## L'esame
Come la 36: `prova_001/esame.py`, **N = 32**, ogni anno positivo, t robusto ≥ 3, probabilità di battere lo SPY ≥ 0,80, discesa massima minore di quella dello SPY. Periodo chiuso
come la 40 se passa; il 2025-2026 non si guarda prima.

## Cosa si consegna
`scarica.py` (HYG), `prova.py`, `RISULTATI.md`, `varianti.csv`, `controllo_dati.md`, test.
