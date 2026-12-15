# Prova 65: fondi di fattore coperti con lo SPY (esecuzione del 15 dicembre 2026; 2016-2024)

### Riepilogo
Nessuna delle 6 varianti e' promettente. La migliore per Sharpe e' la 4 (tendenza dei fattori a 6 mesi): Sharpe netto 0,22, 0,9% l'anno, t robusto 0,73, probabilita' con sconto 0,31, probabilita' di battere la gamba lunga tenuta 0,05; 2018 +0,7%, 2022 -3,6%; 4 anni negativi su 9.
La gamba A (SPLV contro SPHB) perde: pari beta Sharpe -0,12 (-2,7% l'anno, discesa -48,6%), pari dollari -0,36. Il segno nel 2018 e nel 2022 e' quello previsto (+7,7% e +1,5% pari beta) ma il 2020 (-34%) e gli altri anni di rialzo lo cancellano. Esito: **non promettente** (nessuna variante).

### La prova come e' scritta e scala di tempo
Regole: `REGOLE.md` (commit 386da2f dato dal brief; non verificato da me, il log di git e' bloccato dal controllo dell'area). Decisione l'ultimo giorno di borsa del mese alla chiusura, ordine all'apertura del giorno dopo, beta su 252 giorni fino a t tagliato 0,3-2,0.
Varianti: 1 SPLV/SPHB pari beta, 2 pari dollari, 3 tendenza a 12 mesi (5 fondi al 20%, copertura SPY), 4 come 3 a 6 mesi, 5 classifica a 12 mesi (2 lunghi, 2 corti al 50%), 6 miscela 50/50 di 1 e 3. Scala: mensile, 252 giorni l'anno, giudizio 2016-2024. Letture dichiarate prima del calcolo: `VERIFICA.md`.

### Implementazione
`scarica.py`, `prova.py`, `test_prova065_motore.py` (5 test passati: beta senza il futuro, ordine all'apertura del giorno dopo, pari beta, banda 0,05, prestito solo sul corto), `VERIFICA.md`, `risultati/` (`controllo_dati.md`, `varianti.csv`, `varianti.json`, `rendimenti_giornalieri.csv`, `ordini_di_fine_mese.csv`).
Commit: nessuno (non committato, come chiesto; le righe del registro riportano il commit di partenza). Nessun seme: nessun caso.

### Varianti provate
6, tutte e sole quelle delle regole, nessuna fallita. Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_065/risultati/varianti.csv` (6 righe, sola aggiunta).

### Risultati (netto di costi, 2016-01-04 / 2024-12-31, 2.264 giorni; SPY: Sharpe 0,84, 14,4% l'anno)
| Variante | Sharpe | annuo | discesa | t rob. | prob. con sconto N=10 | prob. di battere gamba lunga | Sharpe gamba lunga | annuo gamba lunga | 2018 | 2022 | anni negativi | costo (punti base l'anno) | rotazione l'anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 pari beta | -0,12 | -2,7% | -48,6% | -0,37 | 0,06 | 0,01 | 0,64 | 9,1% | +7,7% | +1,5% | 2016, 2020, 2021, 2023 | 25 | 0,2 |
| 2 pari dollari | -0,36 | -10,0% | -68,8% | -1,12 | 0,01 | 0,00 | 0,64 | 9,1% | +14,0% | +8,6% | 2016, 2017, 2019, 2020, 2021, 2023 | 50 | 0,0 |
| 3 tendenza 12 mesi | 0,14 | 0,5% | -10,1% | 0,47 | 0,23 | 0,02 | 0,74 | 11,5% | -1,3% | +1,1% | 2016, 2017, 2018, 2021 | 49 | 4,9 |
| 4 tendenza 6 mesi | 0,22 | 0,9% | -14,0% | 0,73 | 0,31 | 0,05 | 0,74 | 11,5% | +0,7% | -3,6% | 2017, 2021, 2022, 2023 | 57 | 6,8 |
| 5 classifica 12 mesi | -0,02 | -0,6% | -18,3% | -0,07 | 0,10 | 0,00 | 0,83 | 13,2% | -0,5% | -0,9% | 2016, 2017, 2018, 2021, 2022, 2024 | 129 | 8,6 |
| 6 miscela 1 + 3 | -0,07 | -0,9% | -27,2% | -0,21 | 0,08 | 0,01 | 0,71 | 10,4% | +3,2% | +1,4% | 2016, 2020, 2021, 2023 | 37 | 2,6 |

Rendimenti annui composti. Anni negativi = anni con media netta non positiva. Il costo include scambi, tassa, prestito 0,5% (24-54 punti base) e contanti mancanti; i contanti rendono DTB3 (variante 3: +71 punti base, variante 4: +65, dentro la serie netta).
Accanto, senza giudicare: 2020 composto: 1 -34,4%, 2 -31,1%, 3 +5,3%, 4 +7,5%, 5 +11,2%, 6 -16,3% (SPY +18,3%). Correlazione con lo SPY: 0,06 / -0,54 / 0,27 / -0,11 / 0,23 / 0,12 (la 1 e' vicina a zero come voluto; la 2 no, per costruzione).
Correlazione con le varianti 1-3 della prova 11: fra 0,07 e 0,45. Mesi con almeno una posizione: 108 su 108 per tutte. Probabilita' di battere lo SPY: 0,00-0,02 per tutte. Sconto alternativo: con N=6 le probabilita' vanno da 0,02 a 0,39; con N=16 da 0,01 a 0,26 (nessuna arriva a 0,80).
Esame (netto positivo, t da 3, ogni anno positivo, probabilita' 0,80, batte la gamba lunga): nessuna variante lo passa; le varianti 1, 2, 5 e 6 hanno anche il netto negativo.

### Variante migliore e sua sensibilita'
Migliore: la 4 (Sharpe 0,22). Le vicine: la 3 (stessa regola a 12 mesi) 0,14, la 5 (classifica) -0,02, la 6 -0,07: stanno tutte fra -0,12 e 0,22 e nessuna e' distinguibile da zero (t robusto da -1,1 a 0,7). Nessun segno di tendenza dei fattori su 2016-2024 con questi 5 fondi: lo Sharpe lordo c'e' appena (0,09 per la 3, 0,21 per la 4)
e i costi (49-57 punti base, di cui il prestito 32) lo mangiano. La gamba A pari beta ha correlazione 0,06 con lo SPY (come voluto) ma rende in negativo su 2016-2024.

### Anomalie e possibili errori di motore o dati
* Nessun errore trovato nei dati: nessun giorno mancante, nessun prezzo vuoto; SPLV e SPHB partono il 5 maggio 2011 nel file giornaliero (le regole dicevano giugno, dal grafico mensile).
* **Variante 5**: la copertura SPY lunga fa superare 1 la somma dei lunghi in 1.422 giorni (massimo 0,62 sopra 1); la parte sopra 1 e' stata pagata a DFF (non scritto nelle regole; costo incluso nei 129 punti base). Nelle altre varianti mai.
* Il conto tiene le frazioni costanti fra un ordine e l'altro (come la prova 61): la parita' di beta e' esatta solo agli ordini; con la banda 0,05 la variante 1 si muove 0,2 volte l'anno, quindi il corto SPHB segue poco il beta che cambia.
* Il 2020 e' l'anno del rimbalzo dell'alto beta previsto dalle regole: la 1 perde 34% in quell'anno.

### Varianti non previste che proporrei (non eseguite)
1. Gamba A con beta e peso ricalcolati ogni settimana o quando il rapporto si allontana di piu' del 10% (nella variante 1 la banda blocca i ritocchi).
2. Gamba B senza la copertura SPY, con solo il corto sul fondo piu' debole (il prestito dei corti vale 32 punti base).
Nessuna delle due ha un perche' forte: il segno lordo e' quasi zero.

### Domande aperte
1. N dello sconto: ho preso 10 (6 + le famiglie 46, 47, 11 e 28, una ciascuna); le regole dicono solo «famiglie gia' contate». Non cambia l'esito (N=6 e N=16 non passano nemmeno).
2. La tassa SEC l'ho applicata a ogni vendita (le regole la scrivono con lo SPY); il prestito 0,5% anche al corto dello SPY di copertura. Non cambia l'esito.
3. Confronto della variante 5: ho letto «i 2 migliori ai pesi fissi» come i due lunghi della variante 5 (50%, senza costi e senza copertura); se si voleva il paniere uguale (Sharpe 0,74) l'esito e' lo stesso.
4. Il commit delle regole non l'ho verificato (log di git bloccato per l'area).

### Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (11 punti): tempi del beta e del segnale; `x_i` da fine mese a fine mese; pesi come frazione del capitale e copertura SPY in piu' dei fondi; partenza delle varianti; banda per strumento; costi, tassa e prestito; contanti e mancanza di contanti; gamba lunga di confronto; esame con ogni anno positivo
sulla serie senza lo SPY; N = 10; miscela 50/50 sui rendimenti.
