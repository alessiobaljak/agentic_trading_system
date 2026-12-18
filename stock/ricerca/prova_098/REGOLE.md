# Prova 98: la prova 91 senza sguardo nel futuro (uscita con la data dei conti del collega stimata solo dal passato) (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Stessa idea della 91 (Foster 1981; Hou 2007; Thomas e Zhang 2008): dopo un balzo di almeno il 5% ai conti di una società, i colleghi dello stesso settore (SIC a 3 cifre) che non hanno ancora presentato i conti seguono nello stesso verso, coperti con lo SPY. La 91 ha dato Sharpe 0,76, t robusto 1,87, 3 anni negativi (2019, 2023, 2024), 58% del lordo nei primi 3 giorni, beta −0,01; nel 2025-26 0,33. **Il suo difetto dichiarato**: l'uscita leggeva a posteriori la data vera dei conti del collega (ottimistica). La 98 toglie quel difetto: l'uscita usa solo date note o stimabili il giorno `R`.
**Cercato nel registro**: la 91 è l'unica vicina; la 5 usa la data dell'anno prima ma per la settimana dei conti della società stessa, non per i colleghi. Non è una ripetizione: è la 91 con un'uscita diversa, dichiarata.
**Guadagna anche quando la borsa scende?** Sì: in pari, beta e correlazione con lo SPY vicine a zero nella 91 (2018 +5,2%, 2022 +7,3% con SPY −6,4% e −19,8%).
Stima nostra, non misura: se regge, 2-4 punti l'anno in pari (la 91 dava 3,4% con uscita ottimistica; senza guardare il futuro si perde qualcosa); probabilità di passare l'esame 0,05; **guadagno atteso circa 0,15, ma decide se la 91 era vera o solo ottimistica**.

## Tutto come la 91 (REGOLE.md e VERIFICA.md della 91 valgono per intero) tranne l'uscita
Dati, universo, giorno di reazione `R`, selezione dei colleghi («non ancora usciti»: ultimo 2.02 a più di 40 giorni di calendario da `R`), soglia `|A| ≥ T`, entrata all'apertura di `R+1`, peso 5% del cesto, copertura SPY, tetti, costi (0,01% per lato + scarto 0,02% titoli / 0,01% SPY + tassa SEC; prestito 2% titoli, 1% SPY), ambiguità chiuse nella VERIFICA della 91: **identiche**. Periodo 2016-2024. Il codice della 91 si riusa cambiando solo la funzione dell'uscita.
**Uscita nuova** (ultimo giorno tenuto, alla chiusura): la minore fra la data stimata meno il margine e `R+25`. **La data vera del collega non si legge mai per decidere**: se il conto vero arriva prima dell'uscita stimata, il collega si tiene lo stesso e la reazione ai suoi conti si subisce (è il costo vero di non vedere il futuro). La data vera serve solo al rapporto «accanto».
Stime (tutte con dati fino a `R`): **S_anno** = giorno di reazione del 2.02 del collega che cade fra 425 e 305 giorni di calendario prima di `R` (se più di uno, il più vicino a `R−365`), più 365 giorni di calendario, portato al giorno di borsa successivo; se la stima cade prima di `R+1` è considerata mancante; **S_trim** = ultimo 2.02 del collega + 91 giorni di calendario, portato al giorno di borsa successivo. Se la stima manca: tenuta fissa `R+10` (salvo variante 5).

## Varianti (6, tutte e sole queste)
1. **S_anno, margine 2 giorni di borsa** (uscita alla chiusura di stima−2), `T = 5%`, ripiego 10 giorni.
2. **S_anno, margine 0** (uscita alla chiusura del giorno prima della stima), `T = 5%`, ripiego 10 giorni.
3. **S_trim**, margine 2, `T = 5%`, ripiego 10 giorni.
4. **Tenuta fissa 10 giorni** (nessuna data), `T = 5%` (la 91 V5 con 5 giorni dava 0,32).
5. Come la 1, ma **senza ripiego**: il collega senza stima non entra.
6. **Controllo a caso**: come la 1, colleghi pescati a caso da un altro settore SIC3 (1.000 estrazioni, seme 7, come la 91 V6); la 1 si confronta con la distribuzione.
Perché 6: i due margini (1, 2), l'altra stima (3), nessuna data (4), effetto del ripiego (5), caso (6). Il verso «contro», `T=3%` e la correlazione sono già bocciati nella 91: non si rifanno.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**, tipo E (in pari, come la 91). Sharpe, t robusto da 3, probabilità con sconto **N = 17** (6 + le 11 della 91: stessa famiglia; accanto, senza giudicare, N = 6 e N = 88) almeno 0,80; **ogni anno solare positivo**; la migliore fra 1-5 sopra il 95° percentile del controllo (6); batte lo SPY tenuto con probabilità almeno 0,80 **oppure** la base 20/80 accanto (la decide la sessione principale). Il periodo chiuso (dal 1/1/2025) non si legge.
Accanto, senza giudicare: confronto con la 91 V1 (Sharpe 0,76); quota di colleghi il cui conto vero arriva **prima** dell'uscita stimata e loro guadagno medio; errore medio della stima in giorni; eventi e colleghi per anno; lordo per evento contro costi; beta e correlazione con SPY; 2018, 2020, 2022; 2016-2019 contro 2020-2024.

## Cosa si consegna
`prova.py` (riusa la 91), `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: la data vera dei conti del collega non entra nella decisione di uscita (si cambia in un conto finto e le uscite non cambiano); S_anno usa solo 2.02 con reazione ≤ `R`; la 5 esclude chi non ha stima; entrata all'apertura di `R+1`; seme 7; nessun dato dal 2025.
