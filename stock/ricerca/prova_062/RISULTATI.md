# Prova 62: la posizione corta totale della borsa (FINRA) per dosare la leva sullo SPY. Risultati (15 dicembre 2026)

## Riepilogo
**Nessuna delle 4 varianti passa l'esame. Esito: non promettente.** Periodo: 14/1/2019 - 31/12/2024 (1.502 giorni di borsa; il 2019 è un anno di 11,5 mesi).
Migliore per Sharpe: variante 3 (`z ≤ 0 → 1,0; z > 0 → 0`, dentro o fuori), Sharpe 0,89 contro 0,87 dello SPY, ma rende il 13,9% l'anno contro il 16,5% dello SPY, t robusto 2,45 (sotto 3),
probabilità di battere lo SPY 0,52, nessun anno negativo. Le varianti con leva (1, 2, 4) rendono di più (18,6-21,5% l'anno) ma hanno il 2022 negativo e Sharpe uguale o più basso.
Il segnale non toglie la parte cattiva dello SPY: nei 62 giorni con lo SPY sotto -2% la variante 3 perde 2,1% contro 3,3% dello SPY, le varianti con leva perdono di più (3,5-4,3%).
Il dato (posizione corta totale) è nuovo nell'area, il campione è corto (6 anni) e questo è un limite scritto nelle regole: non basta per un giudizio forte né a favore né contro.

## La prova come è scritta (citata) e scala di tempo
«Per ogni data di liquidazione `k`: `S_k = Σ posizione corta / Σ volume medio giornaliero` [...] `x_k = ln(S_k)`; `z_k = x_k − media(x sulle 24 date prima di k)`. `z_k > 0` = posizioni corte alte rispetto al livello recente.
La quota resta quella dell'ultima data pubblicata fino alla successiva.» Varianti: 1 (`z ≤ 0 → 1,5; z > 0 → 0,5`), 2 (1,25 / 0,75), 3 (1,0 / 0), 4 (1,5 / 1,0); resto in contanti a `DTB3`, sopra 1 a prestito `DFF + 1,0%`;
costi 0,01% per lato più tassa SEC sulla quota scambiata. Pubblicazione: «solo dall'ordine all'apertura del giorno di borsa successivo all'ottavo giorno di borsa dopo la data di liquidazione».
Scala di tempo: una decisione due volte al mese (169 file FINRA), conto sui giorni di borsa (252 l'anno).

## Implementazione (file, commit)
`/home/user/agentic_trading_system/stock/ricerca/prova_062/`: `scarica.py`, `prova.py`, `test_prova062_motore.py` (7 test passati), `VERIFICA.md` (le letture, scritte prima dei rendimenti), `risultati/` (`varianti.csv`, `varianti.json`,
`rendimenti_giornalieri.csv`, `segnale.csv`, `controllo_dati.md`). Regole al commit 096bedc (dato dal brief; il log di git è bloccato dal controllo dell'area, non l'ho potuto verificare). Codice non committato
(base 6ce8f5a). Esame: `prova_001/esame.py`; sconto: `prova_018/conto.py` (come le prove 57-59). Nessun seme. Dati solo fino al 31/12/2024.

## Varianti provate
4 (tutte e sole quelle delle regole), nessuna fallita, nessuna aggiunta. Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_062/risultati/varianti.csv` (4 righe; la colonna `prob_sconto8` contiene la probabilità con N = 6, `ordini` = cambi di quota).

## Risultati (netto di costi e interessi; SPY: Sharpe 0,87, rendimento composto 16,5% l'anno, discesa -34%)
| Variante | Cambi di quota | Quota media | Rendimento composto | Discesa | Sharpe | t robusto | Prob. con sconto (N=6) | Prob. di battere lo SPY | Anni negativi | Costo annuo |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 (1,5 / 0,5) | 61 | 1,01 | 20,2% | -40% | 0,87 | 2,41 | 0,99 | 0,50 | 2022 | 0,12% |
| 2 (1,25 / 0,75) | 61 | 1,00 | 18,6% | -37% | 0,89 | 2,46 | 0,99 | 0,52 | 2022 | 0,06% |
| 3 (1,0 / 0) | 61 | 0,51 | 13,9% | -25% | 0,89 | 2,45 | 0,99 | 0,52 | nessuno | 0,12% |
| 4 (1,5 / 1,0) | 61 | 1,25 | 21,5% | -43% | 0,86 | 2,39 | 0,99 | 0,49 | 2022 | 0,06% |

Rendimento composto per anno (SPY: 2019 26,6%, 2020 18,3%, 2021 28,7%, 2022 -18,2%, 2023 26,2%, 2024 24,9%):
V1 37,6 / 24,4 / 37,5 / -10,4 / 17,7 / 20,9; V2 32,6 / 21,8 / 33,1 / -14,2 / 21,9 / 22,9; V3 23,4 / 18,2 / 21,7 / +1,9 / 7,8 / 11,3; V4 39,9 / 24,0 / 41,2 / -19,8 / 27,2 / 27,9 (percento).
2020: tutte le varianti sono a o sotto lo SPY tranne le due con leva alta nel rimbalzo (24,0-24,4 contro 18,3: il segnale non evita il crollo di marzo, la quota è quella di gennaio). 2022: la 3 è l'unica sopra zero (+1,9%).
Rendimento nei giorni con lo SPY sotto -2% (62 giorni): SPY -3,27%; V1 -3,77%; V2 -3,52%; V3 -2,13%; V4 -4,34%. Beta sullo SPY: 1,15; 1,08; 0,65; 1,33; correlazione con lo SPY: 0,92; 0,98; 0,81; 0,98.
Correlazione del segnale con il VIX (z attivo contro il VIX della chiusura prima): -0,57 (posizioni corte alte rispetto alla media quando il VIX è basso); la quota delle varianti contro il VIX: +0,28.
Giorni in cui z è sopra zero: 49%. Interessi netti per anno: da -0,76% (V4, prestito) a +1,41% (V3, contanti). Probabilità con sconto N = 18 e N = 621 (letture alternative): 0,99 anche loro.
Il «0,99» è un artefatto: V è la dispersione degli Sharpe di 4 varianti quasi uguali (un solo gruppo per correlazione, soglia di confronto 0,02): lo sconto qui non protegge. Il giudizio vero è dato da t robusto (2,39-2,46, sotto 3) e dalla probabilità di battere lo SPY (0,49-0,52, sotto 0,80).

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: la 3 (0,89), ma la 2 (0,89) e la 1 (0,87) sono praticamente uguali: Sharpe 0,86-0,89, t 2,39-2,46 in tutte le quattro. La graduatoria sta dentro il rumore (errore dello Sharpe su 6 anni circa 0,4).
La leva sposta solo il rendimento e la discesa, non la qualità: il segnale aggiunge 0,00-0,02 di Sharpe allo SPY intero. Motivi di bocciatura: V1: 2022 negativo, t 2,41, non batte lo SPY (Sharpe più basso, probabilità 0,50); V2: 2022, t 2,46; V3: solo t 2,45;
V4: 2022, t 2,39, non batte lo SPY. Nota: la regola di confronto con lo SPY è «probabilità almeno 0,80 oppure Sharpe più alto»: V2 e V3 la passano per lo Sharpe più alto (0,89 contro 0,87); con l'esame di `esame.py` che chiede entrambe (probabilità e Sharpe) nessuna la passa.

## Anomalie e possibili errori di motore o dati
Nessun errore di motore o di dati trovato. Punti da sapere: il rapporto posizione/volume è dell'elenco fisso di 500 titoli (difetto della sopravvivenza); i file FINRA hanno virgolette dentro i nomi (letti senza virgolette, si usano solo tre colonne);
la quota è riportata a quella voluta ogni giorno senza costo (le regole mettono il costo solo sul cambio di quota: la ricostruzione giornaliera di una quota con leva costerebbe un po' di più, ordine di 0,02-0,05% l'anno, non calcolato);
il 2019 è parziale. Il log di git è bloccato dal controllo dell'area: commit delle regole non verificato da me.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il segnale è quasi nullo sullo Sharpe in tutte le dimensioni provate. Una lettura diversa del dato (variazione del livello rispetto al mese prima, o su singoli settori) sarebbe un'idea nuova da scrivere prima, non una variante.

## Domande aperte
1. Elenco dei titoli: ho usato i 500 del mese di gennaio 2019 (non i 1.472 del file, che contiene titoli entrati dopo il 2018). Se si voleva l'insieme intero del file, le somme cambiano (non ricalcolato).
2. Conto dello sconto: N = 6 (4 + due famiglie vicine, 51 e 46) con V dalle sole 4 varianti; la lettura alternativa N = 18 o 621 dà lo stesso 0,99. Chi decide il N giusto per la «famiglia posizione corta totale»?
3. La serie parte il 14/1/2019, primo giorno con una quota; il 2019 conta come anno intero nel controllo «ogni anno positivo» (qui non cambia nulla: tutte le varianti sono positive nel 2019).
4. Interessi: tassi del giorno prima, base 360, sulla quota tenuta alla chiusura prima; le regole non dicevano la base.

## Letture delle regole che ho dovuto scegliere
Elenco dei 500 di gennaio 2019; date candidate (il 15 spostato al venerdì se weekend, un giorno prima se festa); «ottavo giorno di borsa dopo» = ordine all'apertura del 9° giorno di borsa dopo; primo `z` il 31/12/2018 (servono 24 date prima);
serie dal primo ordine (14/1/2019); cambio di quota all'apertura (notte a quota vecchia, giorno a quota nuova); interessi con base 360 e tassi del giorno prima; costo sul cambio di quota con tassa SEC solo sulle riduzioni; N = 6 e V dalle 4 varianti;
confronto con lo SPY secondo «oppure Sharpe più alto» (anche il criterio più severo di `esame.py` riportato); correlazione col VIX del giorno prima. Dettagli in `VERIFICA.md`.
