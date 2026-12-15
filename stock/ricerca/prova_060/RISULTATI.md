# Prova 60: lo SPY con la quota dosata dalla volatilita' degli ultimi giorni - risultati (15 dicembre 2026)

## Riepilogo
**Non promettente.** 5 varianti su 5 non passano l'esame (periodo 12 gennaio 2016 - 31 dicembre 2024, 2.258 giorni, nessun dato dal 2025). Tutte hanno **2018 e 2022 negativi** (come lo SPY: -4,0% e -17,9%)
e **nessuna batte lo SPY con probabilita' 0,80** (da 0,50 a 0,61). La variante migliore per Sharpe e' la 2 (senza leva): Sharpe netto 1,02 contro 0,93 dello SPY, ma rende il 13,0% l'anno contro 15,2%.
La migliore per rendimento e' la 5 (leva fino a 2): 18,4% l'anno, ma Sharpe 0,93 = SPY. La leva non aggiunge guadagno per unita' di rischio.

## La prova come e' scritta e scala di tempo
Regole: `REGOLE.md` (commit 096bedc dato dal brief; il log di git e' bloccato dall'area, non verificato da me). Decisione all'ultima chiusura di ogni settimana, ordine all'apertura del giorno dopo, quota
`E = clip(target/sigma, 0,25; tetto)`, banda 0,10, rendimento `E x (apertura-apertura SPY)`; costi 0,01% per lato + tassa SEC, prestito `DFF + 1,0%` sulla parte sopra 1, contanti a `DTB3`.
Scala: settimane per la decisione, giorni di borsa per il conto (252 l'anno).

## Implementazione
`prova.py`, `scarica.py` (solo lettura dei file della prova 61), `test_prova060_motore.py` (4 test passati: sigma senza i giorni dopo, ordine il giorno dopo, banda 0,10 e limiti 0,25-tetto, prestito solo sopra 1) in
`/home/user/agentic_trading_system/stock/ricerca/prova_060/`. Commit: non committato (come da brief). Letture in `VERIFICA.md`.

## Varianti provate
5 su 5 (nessuna fallita, nessuna aggiunta). Registro: `risultati/varianti.csv` (5 righe). Dettagli: `risultati/varianti.json`, `risultati/rendimenti_giornalieri.csv`, `risultati/controllo_dati.md`.
Una esecuzione di prova senza registrazione (`--prova`) e' stata fatta prima, con gli stessi numeri (dopo il test del codice, nessun parametro cambiato).

## Risultati (netto; SPY tenuto al 100% sugli stessi giorni: Sharpe 0,93, 15,2% l'anno composto, discesa -32%)
| Variante | Quota media | Sharpe netto (lordo) | Annuo composto | Discesa | t robusto | Prob. con sconto N=7 | Prob. batte SPY | Anni negativi | Rotazione annua (somma |dE|) | Costo medio (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 finestra 21, tetto 1,5 | 1,13 | 0,99 (1,03) | 15,0% | -22,6% | 3,15 | 1,00 | 0,58 | 2018, 2022 | 3,5 | 0,30 |
| 2 tetto 1,0 | 0,89 | 1,02 (1,00) | 13,0% | -21,3% | 3,20 | 1,00 | 0,61 | 2018, 2022 | 1,3 | 0,01 |
| 3 esponenziale | 1,09 | 0,93 (0,96) | 13,7% | -23,8% | 2,93 | 1,00 | 0,51 | 2018, 2022 | 2,9 | 0,26 |
| 4 max(21, 63) | 1,03 | 0,96 (0,98) | 13,4% | -22,6% | 3,00 | 1,00 | 0,54 | 2018, 2022 | 2,3 | 0,21 |
| 5 finestra 21, target 20%, tetto 2,0 | 1,51 | 0,93 (1,01) | 18,4% | -29,1% | 2,97 | 1,00 | 0,50 | 2018, 2022 | 4,8 | 0,69 |
Giorni con quota sopra 1: V1 1.431, V3 1.363, V4 1.138, V5 1.757 (su 2.258), V2 zero. La probabilita' con sconto vale 1,00 per tutte: l'esame calcola V sulla dispersione degli Sharpe delle 5 varianti,
che sono quasi uguali (0,93-1,02): lo sconto e' quasi nullo. Non e' una prova di bonta': conta il confronto con lo SPY, che resta sotto 0,80.
Per anno, rendimento medio annualizzato netto V1 (SPY): 2016 17,5 (18,5); 2017 29,0 (20,0); 2018 -3,9 (-4,0); 2019 25,2 (27,6); 2020 7,2 (21,0); 2021 26,9 (26,7); 2022 -15,2 (-17,9); 2023 25,6 (25,1); 2024 24,4 (23,4). Tutti gli anni di tutte
le varianti in `risultati/varianti.json`. Prestito (percento del capitale l'anno) V1: da 0 (2022) a 1,8% (2024); V5: da 0,05 a 4,3%.
2016-2019 contro 2020-2024 (Sharpe netto): V1 1,23 / 0,84; V2 1,27 / 0,88; V3 1,19 / 0,77; V4 1,23 / 0,78; V5 1,18 / 0,77.
Nei giorni con SPY sotto -2% (82 giorni): V1 -241 punti base al giorno, V2 -215, V3 -237, V4 -223, V5 -322 (lo SPY perde in media piu' di 2%; la quota ridotta non basta a evitarlo: la riduzione e' settimanale).
Quota tenuta il 14 febbraio 2020: V1 1,12; V2 1,00; V3 1,26; V4 1,12; V5 1,50: **in tutte la quota era piena o con leva quando e' arrivato il crollo di marzo**. Il 2020 e' l'anno che costa: 2,9-7,7% contro 21,0% dello SPY.
Correlazione con la prova 36 (media dei voti): 0,31-0,32.

## Variante migliore e sensibilita'
Per l'ordine dell'esame (Sharpe, t): V2 (1,02; t 3,20; p batte SPY 0,61). Ma non batte lo SPY in rendimento (13,0% contro 15,2%) e ha 2 anni negativi. Le varianti vicine: la 1 (stessa regola con tetto 1,5) fa 0,99; la 4 e la 3 (altri modi di stimare sigma) 0,96 e 0,93;
la 5 (leva 2) 0,93. Il risultato e' stabile e piatto: tutto fra 0,93 e 1,02 su 0,93 dello SPY. Il vantaggio viene dalla riduzione, non dalla leva: la leva alza il rendimento (18,4% con la 5) ma anche la discesa (-29,1%) e lo Sharpe resta 0,93.

## Anomalie e possibili errori di motore o dati
Nessun errore di dati o motore trovato. Note: (a) la probabilita' con sconto 1,00 per tutte e' dovuta alla dispersione minuscola fra le 5 varianti, non a un errore; (b) 2017 ha rotazione 0: sigma bassissima, quota ferma al tetto tutto l'anno (plausibile);
(c) DTB3 ha 202 vuoti riempiti col valore precedente.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perche' forte: il problema (crollo di marzo 2020 con la quota alta, riduzione settimanale in ritardo) richiederebbe una decisione giornaliera o un segnale della volatilita' implicita (VIX), gia' provato come dentro/fuori nelle prove 34-42.

## Domande aperte
Nessuna. Il N = 7 e' quello confermato. Credibilita' dopo l'esame: non dovuta (non promettente).

## Letture delle regole che ho dovuto scegliere
Le 17 voci di `VERIFICA.md` (sigma con i dati fino alla chiusura della decisione; prima quota dal primo venerdi' dal 2016 con almeno 63 rendimenti; costi addebitati nel giorno in cui la quota comincia a rendere; ricorsione V3 dal primo file;
prestito e interesse per giorni di calendario col tasso del giorno prima; giorni sotto -2% apertura-apertura; "batte lo SPY" solo come probabilita' >= 0,80).
