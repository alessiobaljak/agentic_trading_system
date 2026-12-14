# Prova 58: la volatilità negoziata (SVXY in calma, UVXY in tempesta): risultati (14 dicembre 2026; non è un giudizio di credibilità)

## Riepilogo
**Nessuna delle 6 varianti passa l'esame scritto prima: esito non promettente.** La migliore per Sharpe è la 1 (SVXY al 25% quando VIX/VIX3M < 0,90): Sharpe 0,50 contro 0,84 dello SPY,
rendimento 3,7% l'anno, discesa massima -14,1%, t robusto 1,44, 5 anni negativi su 9 (2018, 2019, 2021, 2022, 2024), probabilità di battere lo SPY 0,17. La protezione con UVXY perde ogni anno tranne il 2020
(Sharpe -0,33 la 3, 0,00 la 4): guadagna davvero nei giorni in cui lo SPY perde più del 2% (+1,86% al giorno la 3, +1,21% la 4, contro -3,12% dello SPY) ma ne restituisce molto di più nei restanti giorni.
Le due miscele non rimediano (Sharpe -0,19 e 0,15). Periodo 4 gennaio 2016 - 31 dicembre 2024 (2.264 giorni). Dati e controlli: `risultati/controllo_dati.md`; letture delle regole: `VERIFICA.md`.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `REGOLE.md` (commit 98897e3, dato dal brief; il log di git è bloccato dal controllo dell'area, non verificato da me). Citazioni: «`S(t) = VIX(t) / VIX3M(t)` con le chiusure del giorno t [...] Ordine alla **chiusura di t+1** [...] posizione tenuta fino al cambio di segnale.
Costi: **0,05% per lato** [...] solo lunghi, nessun prestito, mai leva sopra 1, somma dei pesi mai sopra 1»; «acceso se `S(t) ≥ 1,00`, resta acceso finché `S(t) < 0,95`»; sei varianti, «tutte e sole queste»;
esame: «Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto **N = 12** [...] ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY. **Il 2018 si conta come viene**».
Scala di tempo: giorni di borsa (252 l'anno); segnale con le chiusure di t, ordine alla chiusura di t+1.

## Implementazione (file, commit)
`/home/user/agentic_trading_system/stock/ricerca/prova_058/`: `scarica.py`, `prova.py`, `test_prova058_motore.py` (7 test passati), `VERIFICA.md`, `risultati/` (`controllo_dati.md`, `varianti.csv`, `varianti.json`,
`rendimenti_giornalieri.csv`, `dettaglio_giornaliero.csv`, `segnali_per_giorno.csv`), dati in `stock/ricerca/dati/p58_yahoo_UVXY.csv` e `p58_yahoo_SVXY.csv`. Commit delle regole 98897e3; codice non committato (richiesta del brief). Nessun seme (nessun caso casuale).
Lancio: `python3 -m stock.ricerca.prova_058.prova`. Esame: `prova_001/esame.py`; sconto: `prova_018/conto.py` (N = 12, dispersione V delle 6 varianti più le 6 della parte A della prova 34 sugli stessi giorni; quelle con |t| oltre 3 escono dalla dispersione; il numero senza sconto si scrive accanto).

## Varianti provate (numero totale, elenco, percorso del registro)
6 provate, 0 fallite, nessuna extra. Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_058/risultati/varianti.csv` (6 righe, sola aggiunta).
1 SVXY 25% se S<0,90; 2 come la 1 ma fuori se VIX3g>+15%; 3 UVXY 20% in tempesta (1,00/0,95); 4 come la 3, si entra solo con SPY sotto la media a 200 giorni; 5 miscela 2+3; 6 miscela 2+4.

## Risultati (SPY comprato e tenuto sugli stessi giorni: Sharpe 0,84, 14,4% l'anno composto, discesa -33,7%)
| variante | Sharpe | annuo comp. | discesa max | t robusto | p sconto N=12 | p senza sconto | p batte SPY | anni non positivi | beta | cambi/anno | costo annuo | esito |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 SVXY calma | 0,50 | 3,7% | -14,1% | 1,44 | 0,35 | 0,92 | 0,17 | 2018 2019 2021 2022 2024 | 0,14 | 24,6 | 0,32% | no |
| 2 SVXY calma senza picco | 0,31 | 2,0% | -17,2% | 0,90 | 0,18 | 0,81 | 0,07 | 2018 2019 2020 2021 2022 2024 | 0,13 | 28,2 | 0,36% | no |
| 3 UVXY tempesta | -0,33 | -7,2% | -63,3% | -0,93 | 0,01 | 0,19 | 0,00 | 2016-19, 2021-24 (8 su 9) | -0,52 | 7,8 | 0,08% | no |
| 4 UVXY tempesta confermata | 0,00 | -0,9% | -42,5% | 0,00 | 0,03 | 0,50 | 0,01 | 2016 2017 2019 2021-24 | -0,37 | 3,1 | 0,03% | no |
| 5 miscela 2+3 | -0,19 | -5,3% | -66,5% | -0,52 | 0,01 | 0,31 | 0,00 | 2018 2019 2021 2022 2024 | -0,39 | 36,0 | 0,44% | no |
| 6 miscela 2+4 | 0,15 | 1,1% | -47,9% | 0,42 | 0,07 | 0,67 | 0,02 | 2019 2021 2022 2024 | -0,24 | 31,3 | 0,39% | no |
Costo medio (tutte le voci): da 0,01 a 0,17 punti base al giorno sul conto (0,03%-0,44% l'anno); Sharpe senza costi: 0,54 / 0,36 / -0,33 / 0,00 / -0,17 / 0,17: i costi non decidono nulla. «Anni non positivi» secondo `esame.py` (rendimento medio dell'anno ≤ 0);
un anno senza posizione conta come non positivo (V3: 2023; V4: 2017, 2021, 2023, 2024). Sconto N=12: soglia dello Sharpe di confronto 0,64 (V con le 12 prove: dispersione delle sole non bocciate).
Il numero senza sconto della variante 1 (0,92) supera 0,80 ma non conta: l'esame chiede lo sconto e anche il t robusto (1,44), gli anni e lo SPY, tutti non passati.

Per anno, composto netto (lordo tra parentesi per la variante 1, differenza di 0,3 punti l'anno): variante 1: 2016 +21,8, 2017 +26,2, 2018 -1,4, 2019 -2,8, 2020 +1,3, 2021 -2,1, 2022 -5,8, 2023 +9,6, 2024 -8,0 (%).
Tutte le altre per anno, lordo e netto, in `risultati/varianti.json`.
Senza il 2020: V1 Sharpe 0,52 (3,7→4,0%), V3 -1,07 (il 2020 è l'unico anno buono della protezione, +21,8%), V4 -0,55, V5 -0,62, V6 -0,03.
Giorni (2016-2024): tempesta 268, calma (S<0,90) 1.368, intermedi 628. SVXY in portafoglio 1.368 giorni (V1), UVXY 268 (V3) e 163 (V4); peso medio nel conto 15,2% (V1), 2,4% (V3), 1,6% (V4).
Rendimento medio nei 82 giorni in cui lo SPY perde più del 2% (SPY -3,12%): V1 -0,36%, V2 -0,35%, V3 +1,86%, V4 +1,21%, V5 +1,51%, V6 +0,87%. La tesi «guadagna anche in discesa» è vera solo per UVXY e la copertura costa troppo nel resto dei giorni.
Correlazione con la prova 34 parte A (le 6 serie: soglia 0,90/0,95/1,00 × lungo o fuori / lungo o corto) e con la 36 (media dei voti, maggioranza 9 su 17), più la B3 della 50:
| variante | 34A 0,90 fuori | 34A 0,95 fuori | 34A 1,00 fuori | 34A corto (0,90/0,95/1,00) | 36 media dei voti | 36 maggioranza | 50 B3 |
|---|---|---|---|---|---|---|---|
| 1 | 0,66 | 0,47 | 0,40 | 0,31 / 0,31 / 0,31 | 0,37 | 0,36 | 0,45 |
| 2 | 0,66 | 0,48 | 0,40 | 0,32 / 0,31 / 0,31 | 0,37 | 0,36 | 0,45 |
| 3 | 0,00 | 0,00 | -0,08 | 0,52 / 0,52 / 0,40 | -0,30 | -0,21 | -0,07 |
| 4 | 0,00 | 0,00 | -0,07 | 0,47 / 0,47 / 0,36 | -0,22 | -0,11 | -0,07 |
| 5 | 0,25 | 0,18 | 0,08 | 0,60 / 0,60 / 0,49 | -0,14 | -0,06 | 0,10 |
| 6 | 0,31 | 0,22 | 0,12 | 0,56 / 0,56 / 0,46 | -0,02 | 0,06 | 0,14 |
Il premio (1, 2) sta dalla stessa parte delle prove 34 e 36 (è lo stesso segnale, correlazione 0,40-0,66 con «SPY quando la struttura a termine è in contango»): non è un'idea nuova rispetto alla 34. La protezione (3, 4) è non correlata con lo «SPY o fuori» e correlata 0,4-0,5 con lo «SPY o corto» perché sono lo stesso rovescio.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: la 1 (0,50), che non passa. Vicine: la 2 (stessa idea con l'uscita rapida sul picco) fa 0,31: l'uscita sul picco **peggiora** (esce dopo il rialzo del VIX e perde il rimbalzo del premio: 2020 da +1,3% a -1,2%).
Con la protezione aggiunta la variante 1 non migliora: 5 (-0,19) e 6 (0,15). Tutte e 6 sono sotto lo Sharpe dello SPY (0,84). Nessuna soglia ritoccata, nessun peso diverso.

## Anomalie e possibili errori di motore o dati
* **Il 5 febbraio 2018 nei dati**: SVXY -32,0% il 5/2 e -83,0% il 6/2 (Yahoo registra la perdita del dopo-borsa nella chiusura del 6/2); UVXY +66,2% il 5/2. Prezzi già corretti: nessun salto da raggruppamento non aggiustato (massimo salto in su di UVXY +66,2%, nessun giorno oltre -83%).
  Nel 2018 la variante 1 perde -1,4% (non -20%): la posizione era già fuori dal 30 gennaio (S sopra 0,90 dal 29 gennaio); la protezione, accesa dal segnale del 2 febbraio (S 1,016), compra alla chiusura del 5 e perde il rialzo del 5 febbraio (+66% di UVXY): il ritardo di un giorno costa proprio nel giorno chiave; la perdita del premio c'è in altri momenti (2022 -5,8%, 2024 -8,0%).
* Le regole attendevano salti oltre il 60% anche il 9-12 marzo 2020: nei dati non ci sono (massimo +57,5% UVXY il 16/3). Le regole dicono «83 aperture vuote» del VIX nel 2016-2024: nel file ne trovo 0. Nessun effetto (si usa solo `Close`).
* `Close` di UVXY ha livelli di 5e11 (storia ricalcolata dopo ogni raggruppamento): nessun problema per i rapporti, ma non vanno letti come prezzi veri.
* Nessun errore del motore né dei caricatori; il codice `esame.py` e `conto.py` usati come sono (il confronto con lo SPY: probabilità oppure Sharpe sopra lo SPY, come scritto nelle regole; la prova 56 usava in più il requisito «con parte fuori»).

## Varianti non previste che proporrei (non eseguite)
* SVXY con peso 50% o 100% solo in calma profonda (S<0,85): la variante 1 ha t 1,44 e Sharpe 0,50 con il 15% di peso medio; un peso maggiore alza il rendimento ma anche l'eventualità del 2018 senza correggere il segno degli anni 2019, 2021, 2022 e 2024. Non la considero promettente.
* La protezione solo con tempesta «fresca» (prime 5 giorni dopo l'accensione): il rendimento della protezione sta nei primi giorni (2020: +21,8%) e il resto del tempo perde il decadimento.
* Un segnale diverso: VIX9D/VIX come segnale della protezione (già un segnale della prova 50). Nessuna delle tre sarebbe nuova rispetto a ciò che già si sa: il premio c'è poco (Sharpe 0,5) e la copertura costa.

## Domande aperte
1. Il 5 febbraio 2018 è nei dati con la perdita registrata il 6 febbraio: va bene la lettura «come i dati lo mostrano»? (Non cambia l'esito.)
2. Lo stato iniziale spento è stato applicato al 4/10/2011 (primo giorno comune), non al 4/1/2016: confermato come lettura (VERIFICA.md punto 3).
3. «Ogni anno solare positivo» con un anno senza posizione (V3, V4): contato come non positivo, scritto a parte. Non cambia l'esito (tutte falliscono comunque su t e probabilità).
4. Il registro condiviso (`stock/REGISTRO.md`) non è toccato: serve la riga della prova 58 scritta dalla sessione principale (esito: non promettente, 6 varianti).
