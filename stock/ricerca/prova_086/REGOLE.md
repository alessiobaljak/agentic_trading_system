# Prova 86: lo SPY sempre tenuto, con più quota nella prima metà del mese e meno nella seconda (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
La prova 85 ha trovato che l'effetto c'è come direzione (prima metà del mese +8,8 punti base al giorno, seconda +3,1; nel 1993-2015 +5,4 e +2,8) ma che stare a mercato solo metà del tempo costa i rialzi: la prima metà da sola rende 9,5% l'anno contro 12,2% dello SPY, con lo stesso Sharpe (0,74 contro 0,73). La domanda lasciata in coda dalla 85: **non uscire mai dallo SPY, ma cambiare la quota**: più della borsa dove l'effetto c'è, meno dove non c'è, con la leva pagata. Chi perde dall'altra parte: chi vende azioni a fine mese per fare cassa e chi compra con i versamenti dopo (Etula e altri 2020, *Review of Financial Studies* 33(1); Ariel 1987, *Journal of Financial Economics* 18(1); Ogden 1990, *Journal of Finance* 45(4); già nelle regole della 85).
**Cercato nel registro** («quota», «prima metà», «Ariel», «Etula», «leva», 2, 45, 60, 85): la **2** (giro del mese, tutto o niente, bocciata), la **85** (dentro o fuori, lungo e corto) e la **60** (quota dosata dalla volatilità, non dal calendario). Mai provata la quota **fissa per calendario**, senza uscire. **Famiglia: «giorni di paga e metà mese», contata con la 85 e la 2.**
Stima nostra: con 1,5 nella prima metà e 0,5 nella seconda il guadagno per giorno atteso è circa 7,4 punti base contro 6,0 dello SPY (usando le medie della 85, non nostre per questa prova): +3,7 punti l'anno lordi, circa +2 netti del prestito; probabilità che regga 0,12; guadagno atteso circa 0,25. **Ordine: primo.** È la sola idea di calendario che non perde i rialzi per costruzione.

## Dati (verificati, nessun rendimento)
SPY giornaliero `stock/ricerca/dati/SPY.csv` (Yahoo, 1993-01-29 / 2024-12-31, 8.038 righe, 0 buchi: usato dalla 85); tassi `dati/p61_fred_DFF.csv` e `p61_fred_DTB3.csv` (2006-2024; DTB3 ha 202 righe vuote, le copre `contanti_giornalieri(indice)` come nella 85); la tassa e i costi come la 85. Nessun dato nuovo da scaricare. Solo fino al 31 dicembre 2024 (`vault.py`).

## Calendario e quote (scritti ora, come nella 85)
`T0` ultimo giorno di borsa del mese; `M` primo giorno di borsa con data di calendario uguale o dopo il 15. **Quota A** dalla chiusura di `T0` alla chiusura di `M` (la prima metà); **quota B** dalla chiusura di `M` alla chiusura del `T0` dopo (la seconda metà). La quota è il valore dello SPY diviso il capitale del conto. Ordine all'asta di chiusura, rendimento chiusura su chiusura; **la quota si riporta al valore scritto ogni sera** (scambio solo della differenza). **Leva al massimo 1,5.**

## Costi
0,01% per lato sulla quota scambiata `|ΔE|` più la tassa SEC sulle vendite (0,00206%). Sulla parte **sopra 1** il prestito costa `DFF + 1,0%` l'anno (ogni giorno di calendario, base 360, come la prova 60); la parte **sotto 1** è in contanti e rende `DTB3`. Accanto, senza giudicare: prestito `DFF + 0%` e `DFF + 2%`.

## Varianti (7, tutte e sole queste; quote A / B)
1. **1,5 / 0,5** (media 1,0).
2. **1,25 / 0,75** (media 1,0, la più prudente).
3. **1,5 / 1,0** (solo leva nella prima metà, mai sotto lo SPY; media 1,25).
4. **1,0 / 0,5** (niente leva, taglio la seconda metà; media 0,75).
5. **Placebo spostato**: come la 1 con tutte le date spostate di 10 giorni di borsa.
6. **Controllo a caso**: 1.000 calendari casuali (seme 7) con lo stesso numero di giorni a quota 1,5 per mese della 1; la 1 si confronta con la distribuzione.
7. **Contrario**: 0,5 / 1,5 (se l'effetto è vero deve fare peggio della 1).
Perché 7: le due quote equilibrate (1, 2), la leva sola (3), il taglio solo (4), il placebo (5), il caso (6), il contrario (7). Nessuna quota scelta dopo.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**. Tipo di serie: sul conto con gli interessi dentro (si tolgono una volta sola). Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 9** (7 varianti + le famiglie vicine 2 e 85; accanto, senza giudicare, N = 7 e N = tutte fino alla 85) almeno 0,80; **ogni anno solare positivo**; la variante 1 sopra il 90° percentile del controllo (6) e sopra il placebo (5) e sopra la 7; **batte lo SPY tenuto con probabilità almeno 0,80** (la prova 85 non ci è riuscita: qui il confronto è alla pari, con la stessa quota media).
Accanto, senza giudicare: la colonna 1993-2015 (stesso codice; contanti prima del 2006 mancanti, vale senza interessi); quota media e giorni con quota sopra 1; costo del prestito e delle operazioni per anno; anni 2018, 2020, 2022; discesa massima; rendimento in aprile 2020 e marzo 2020; correlazione con la 85 V1.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (7 righe), `risultati/controllo_dati.md`, test: `M` è il primo giorno di borsa dal 15 in poi; quota mai sopra 1,5; ordine alla chiusura del giorno scritto; il prestito solo sulla parte sopra 1; i contanti sotto 1 rendono DTB3; placebo spostato di 10 giorni; controllo a caso con seme 7 e stessi giorni per mese; nessun dato dopo il 31/12/2024.

## Nota della sessione principale (17 dicembre 2026, prima del calcolo)
Decidono l'esame comune (`prova_001/esame.py` con `contanti=`, «ogni anno positivo») e il confronto con lo SPY con probabilità 0,80. La
«regola delle compagne» (base 20/80) è una decisione dell'area crypto: qui si calcola e si scrive solo accanto, non decide. N come scritto sopra.
Tassi: i file già in `stock/ricerca/dati/` (p61_fred_DFF.csv, p61_fred_DTB3.csv), niente scarichi da FRED.
