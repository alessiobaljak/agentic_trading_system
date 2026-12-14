# Prova 56: l'incertezza dai giornali per decidere lo SPY (risultati, 14 dicembre 2026)

## Riepilogo
**Esito secondo l'esame scritto prima: NON promettente.** Nessuna delle 8 varianti passa. La migliore (variante 4, via per quattro settimane dopo un salto dell'incertezza)
ha Sharpe netto 0,87 contro 0,88 dello SPY, t robusto 3,04, probabilità con sconto N = 8 di 0,74 (sotto 0,80), probabilità di battere lo SPY 0,49 (sotto 0,80), un anno
negativo (2022: -15,9%). Le altre sette hanno Sharpe fra -0,59 e 0,64 e t robusto sotto 2,2. Il segnale rende meno dello SPY e non protegge nel 2022; nel 2018 e nel 2020
le varianti «via quando l'incertezza è alta» (1, 6, 8) perdono o guadagnano poco, e la direzione opposta (variante 2, premio per il rischio) guadagna nel 2020 (+33,5%)
ma perde nel 2018 e nel 2023.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `stock/ricerca/prova_056/REGOLE.md` (commit d18befc dato dal brief). Citazioni: «`E5(t)` = media dell'indice sugli ultimi 5 giorni del calendario fino al giovedì t. `z(t)` = (log E5(t) − media di log E5 sulle ultime
156 settimane) / deviazione standard, solo settimane già note. Decisione ogni venerdì con il dato fino al **giovedì**; ordine all'**asta di chiusura del venerdì**, posizione tenuta fino alla chiusura del venerdì dopo»;
«Costi: 0,01% per lato sulla variazione di `p`, tassa SEC sulle vendite, prestito 0 (SPY); mai leva sopra 1»; «Varianti (8, tutte e sole queste)».
Scala di tempo: settimane (52 decisioni l'anno), conto sui giorni di borsa (252 l'anno, Sharpe su 252 giorni). Periodo 08/01/2016 (primo ordine) - 31/12/2024, 2.260 giorni, 469 decisioni.

## Implementazione (file, commit)
Cartella `stock/ricerca/prova_056/`: `scarica.py` (FRED USEPUINDXD e Yahoo ^VIX, righe fino al 31/12/2024), `prova.py`, `test_prova056_calendario.py` (8 test passati),
`VERIFICA.md` (14 letture, scritta prima di ogni rendimento), `risultati/` (`varianti.csv`, `varianti.json`, `rendimenti_giornalieri.csv`, `pesi_per_ordine.csv`, `segnali_per_decisione.csv`).
Commit: nessuno (il brief vieta di committare); il registro riporta il commit corrente con la nota «codice non ancora committato» e le regole d18befc. Seme: nessuno (nessun caso casuale).
Esame: `prova_001/esame.py`; sconto: `prova_018/conto.py` (N = 8, V senza le serie con |t| sopra 3: resta la variante 4 fuori da V, le altre sette dentro).

## Varianti provate (numero totale, elenco, percorso del registro)
8 su 8 previste, nessuna fallita, nessuna aggiunta. Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_056/risultati/varianti.csv` (8 righe).
1 via se z>+1 · 2 dentro se z>+1 · 3 dentro se z<0 · 4 via se DZ4>+1 · 5 calo dal picco · 6 continuo 1−z/2 · 7 continuo con corto · 8 parte non spiegata dal VIX.

## Risultati (SPY: Sharpe 0,88, annuo composto 15,1%, discesa -33,7%)
| Var | Rend. annuo composto | Discesa | Sharpe | t robusto | Prob. sconto N=8 | Prob. battere SPY | Anni non positivi | Beta | Cambi | Costo annuo |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 7,7% | -24% | 0,60 | 2,07 | 0,39 | 0,18 | 2020, 2022 | 0,59 | 71 | 0,089% |
| 2 | 6,8% | -25% | 0,64 | 2,18 | 0,44 | 0,22 | 2018, 2022 (a zero), 2023 | 0,41 | 71 | 0,087% |
| 3 | 4,0% | -22% | 0,41 | 1,26 | 0,20 | 0,08 | 2020, 2022 | 0,39 | 136 | 0,167% |
| 4 | 12,3% | -24% | 0,87 | 3,04 | 0,74 | 0,49 | 2022 | 0,66 | 86 | 0,107% |
| 5 | -0,4% | -17% | -0,03 | -0,09 | 0,01 | 0,00 | 2018, 2020, 2021, 2022 (a zero) | 0,15 | 92 | 0,113% |
| 6 | 7,4% | -25% | 0,61 | 2,02 | 0,40 | 0,19 | 2018, 2020, 2022 | 0,60 | 285 | 0,092% |
| 7 | -7,0% | -53% | -0,59 | -2,02 | 0,00 | 0,00 | 2016, 2017, 2019-2022 | -0,29 | 446 | 0,183% |
| 8 | 7,3% | -27% | 0,55 | 1,80 | 0,33 | 0,14 | 2018, 2020, 2022 | 0,70 | 93 | 0,116% |
In nessuna variante lo Sharpe supera quello dello SPY (quindi nemmeno l'alternativa «Sharpe più alto»). Il «costo annuo» è la somma dei costi di scambio per anno (percentuale del capitale).
Nota: nelle varianti 2 e 5 il 2022 è tutto a zero (nessuna posizione): il programma non lo conta fra i negativi, ma un anno a zero non è un anno positivo; non cambia l'esito.
Accanto, senza giudicare:
- Composto 2018 / 2020 / 2022 (SPY -4,6 / +18,3 / -18,2): V1 +1,1 / -11,4 / -18,2; V2 -5,8 / +33,3 / 0,0; V3 +9,1 / -11,2 / -15,7; V4 +2,5 / +20,6 / -17,0; V5 -12,5 / -8,6 / 0,0; V6 -2,6 / -6,5 / -18,3; V7 +4,4 / -28,8 / -9,6; V8 -4,3 / -8,5 / -17,2 (percentuali).
- Senza il 2020 (Sharpe, SPY 1,00): V1 0,77; V2 0,83; V3 0,57; V4 0,85; V5 0,13; V6 0,73; V7 -0,60; V8 0,73. Anche senza il 2020 nessuna batte lo SPY.
- Correlazione giornaliera più alta: la variante 4 con la prova 36 (media dei voti) 0,88 e con la prova 34 (curva a termine del VIX) 0,86; con la regola «via quando il VIX9D supera il VIX» della prova 50: V1 0,59, V4 0,70, V6 0,62, V8 0,56, V2 0,29, V3 0,50, V5 0,32, V7 -0,14. Cioè la variante 4 si comporta in buona parte come le uscite basate sul VIX già provate (correlazioni di 0,7-0,9), non è un dato indipendente. Tutte le correlazioni: `varianti.json`, chiave `correlazioni`.
- Probabilità senza sconto (N = 1, non ufficiale): V1 0,98; V2 0,98; V3 0,89; V4 1,00; V6 0,98; V8 0,96 (solo il fatto che sono positive; non battono lo SPY).

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: la 4 (0,87). Le varianti vicine (1, 6, 8, tutte «via quando l'incertezza è alta») stanno a 0,55-0,61; la 4 si distingue per aver usato la variazione in 4 settimane
invece del livello, e solo lei ha t sopra 3: non è una soglia ritoccata (nessuna è stata ritoccata), ma una sola variante su 8 che si stacca è proprio il caso che lo sconto N = 8 punisce
(0,74 sotto 0,80). Per il motivo dello 0,74: la sua unica uscita in vantaggio è il 2020 (+20,6%), un solo episodio; non batte lo SPY nemmeno senza il 2020.

## Anomalie e possibili errori di motore o dati
- Storia troppo corta all'inizio (VERIFICA.md 14): `DZ4` manca nelle prime 3 decisioni (8, 15, 22 gennaio 2016) e `z` del picco (variante 5) pure; usato il ramo «altrimenti». Impatto trascurabile (3 settimane su 469).
- Il valore dell'indice è quello di oggi (FRED), non la prima pubblicazione: non misurabile, già dichiarato. L'indice giornaliero viene ricalcolato: i risultati con ritardo di un solo giorno possono essere ottimistici.
- Nessun errore del motore trovato. Yahoo ha risposto con un avviso 429 sul «crumb» ma i dati sono arrivati (3.040 righe VIX).
- Il `Date` e il `Close` del VIX per le varianti 8: nessun vuoto.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: la sola che si staccava (4) è già correlata 0,7-0,9 con le uscite sul VIX.

## Domande aperte
1. Per le prime 3 decisioni del 2016 ho usato il ramo «altrimenti» dove la storia del 2013 non basta (varianti 4 e 5): va bene, o le regole vogliono i dati dal 2012?
2. Il ritardo scelto è «dato fino al giorno prima della decisione» (giovedì per il venerdì); le regole non dicono quando l'indice è davvero pubblicato: va bene come ipotesi?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (14 punti): ritardo di un giorno; E5 su 5 giorni di calendario; z con 156 punti a distanza di 7 giorni; variante 5 con z del giorno del massimo; variante 8 con la media VIX sugli stessi 5 giorni e residuo / deviazione dei 156 residui; soglie strette; costo di 1 punto base (non 1,5 come nella prova 53); primo ordine l'8 gennaio 2016; ultima posizione tenuta fino al 31/12/2024; storia corta all'inizio.
