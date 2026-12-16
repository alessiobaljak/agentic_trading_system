# Prova 82: i settori che anticipano il mercato decidono lo SPY ogni mese (2016-2024, oltre i contanti, sconto N = 8)
**Cosa può sbagliare**: gli ETF dei settori sono i sopravvissuti (effetto piccolo); le chiusure aggiustate di Yahoo sono quelle di oggi; il ricavato del corto (V2) rende i contanti (scelta mia, vedi domande); il codice non è committato; il commit delle regole (0ec221d) non l'ho potuto verificare con git (blocco delle aree).
## Riepilogo
**Esito: non promettente.** Nessuna delle 4 varianti giudicate (V1-V4) passa; nessuna batte lo SPY (probabilità 0,00-0,29 contro 0,80). V5 e V6 sono controlli (non giudicati). Le regole sono in `REGOLE.md`, le letture in `VERIFICA.md` (scritto prima di ogni rendimento).
## Implementazione e varianti
`scarica.py`, `prova.py`, `test_prova082_regole.py` (6 test, passano) in `stock/ricerca/prova_082/`; commit HEAD con codice non committato. 6 varianti + sensibilità ai costi (non registrate) in `risultati/varianti.csv` (6 righe, nessuna fallita), `varianti.json`, `mesi.csv`, `settori_da_soli.csv`, `costi_accanto.csv`.
## Risultati 2016-2024 oltre i contanti (Sharpe | annuo composto | discesa | t robusto | prob. con N=8 | batte SPY | anni non positivi)
* V1 base: 0,54 | 4,8% | -25% | 1,82 | 0,63 | 0,25 | 2022. V4 (42 giorni, la migliore): 0,58 | 5,2% | -24% | 2,05 | 0,67 | 0,29 | 2022.
* V2 lungo e corto: -0,21 | -4,1% | -54% | -0,71 | 0,03 | 0,00 | 2019, 2022, 2023, 2024. V3 petrolio e metalli: 0,45 | 4,1% | -37% | 1,46 | 0,53 | 0,18 | 2022, 2023.
* Controlli: V5 difensivi 0,47 | 4,6% | -29% | 1,54 (anni neg. 2018, 2022); V6 placebo 0,29 | 3,2% | -34% | 0,95 (2018, 2022). SPY tenuto: Sharpe 0,73 | 12,2% | -34%.
* Contro i controlli (V4): batte il placebo con 0,80, il controllo difensivo con 0,62 (le altre meno). Con N=6 la V4 sale a 0,72; con N=79 0,35; con N=4.973 0,07.
* Anni (composto netto) 2008 / 2018 / 2020 / 2022: V1 -17,1% / +3,6% / +20,2% / -18,8%; V4 -18,5% / +5,3% / +13,2% / -20,0%; SPY -36,8% / -4,6% / +18,3% / -18,2%. Il 2022 non lo evita nessuna variante.
* 2007-2015: V4 Sharpe 0,39 e 3,9% l'anno contro SPY 0,37 e 5,9% (discesa -28% contro -56%); V1 0,23 contro 0,37.
* Cambi: V1/V2/V4 circa 10 l'anno, tenuta media 25 giorni, quota di giorni sotto 100% fra 74% e 77%; guadagno per cambio contro lo SPY -0,7 punti (V1, V4), -1,6 (V2). La lettura «Sharpe sopra lo SPY e discesa più bassa di 8 punti» è falsa per tutte (Sharpe sotto lo SPY).
* Costi accanto (scarto 0,01%, prestito 0% e 3%): cambiano lo Sharpe di meno di 0,05.
* Ogni settore da solo: il segno positivo predice un SPY più basso il mese dopo in 11 casi su 12 (6 su 6 nel 2016-2024; solo XME nel 2006-2015 +0,05 punti): quanti dei 6 predicono con segno positivo = 0 su 6 (2016-2024), 1 su 6 (2006-2015).
## Variante migliore e sensibilità
V4 (42 giorni) è un soffio sopra la V1 (21 giorni): differenza 0,04 di Sharpe, dentro il rumore; la V3 e la V2 peggiorano in modo netto. Dentro/fuori batte il suo placebo di poco (0,76-0,80) e batte appena il controllo difensivo (0,58-0,62): i settori «che guidano» non danno più dei settori che non guidano.
## Anomalie e possibili errori
Nessuno trovato nel motore o nei dati (nessun buco, nessun salto anomalo; V1 e V2 cambiano negli stessi giorni per costruzione). Il segno dei settori è contrario a quello dello studio (dopo un mese buono dei settori, lo SPY rende meno).
## Varianti non previste (non eseguite)
Usare il segno contrario (dopo un mese buono dei settori ridurre): sarebbe una scelta fatta guardando il risultato, quindi non si prova senza una nuova regola scritta prima.
## Domande aperte
1. Il ricavato dello scoperto (V2) rende i contanti: va bene? (senza interesse la V2 renderebbe ancora meno). 2. Il primo mese comune è il 31/7/2006 con i dati giornalieri (le regole dicevano agosto). 3. «N = tutte fino alla 79»: ho dato sia N=79 sia N=4.973 (righe dei registri).
