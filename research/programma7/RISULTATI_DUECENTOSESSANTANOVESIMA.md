# Prova 269: F5 su Bybit, risultati

### Riepilogo
* Esito secondo l'esame scritto prima: **NON PROMETTENTE**, sia con l'esposizione al 200% (A) sia al 300% (B): il 2022 è negativo, il t robusto è 0,69 (serve 3), la probabilità che non sia fortuna è 0,004 (serve 0,80).
* Controllo: il mio codice con i dati di Binance rida F5 della prova 24 **identico** (260 lunedì, differenza massima 1e-16) una volta spiegate 17 settimane (vedi sotto).
* Il guadagno viene dal funding (+25% l'anno in A), il prezzo perde (-4,5%): il segnale funziona nel verso giusto, ma su Bybit è molto più debole e con discese enormi (A -57%, B -73%).
* Giudicato dal 3 gennaio 2022: nel 2021 l'universo ha meno di 60 monete in 51 lunedì su 52.

### La prova come è scritta (citata) e scala di tempo
Regole: `research/programma7/DUECENTOSESSANTANOVESIMA.md` (commit e9da69f): «i 100 perpetui in USDT di Bybit con il controvalore scambiato più alto nei 30 giorni prima [...] con almeno 30 giorni di storia»; «Segnale, lati, banda (entrata al 20%, uscita al 40%), pesi e ribilancio del lunedì: come F5, con il funding di Bybit sommato per giorno UTC»; esposizione 200% (A) e 300% (B); costi di Bybit 0,055% a mercato, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Scala di tempo: settimanale (decisione il lunedì all'apertura 00:00 UTC, tenuta fino al lunedì dopo; segnale con i dati fino alla domenica). Dati: solo `ops/results/bybit/` 2020-2024, periodo di sviluppo fino al 31 dicembre 2024.

### Implementazione
`research/programma7/duecentosessantanovesima.py` (commit di base e9da69f; il file non è ancora committato). Costruisce un pannello di Bybit nello stesso formato di `seconda.pannello` e poi usa **le funzioni di F5 senza cambiarle**: `terza.pannello_settimane`, `ottava.sigma_30`, `sesta.funding_7`, `ventiquattresima.pesi_banda`, `terza.conto`. Variante B = pesi di A per 1,5. Esame con `asticella.esame` (parte `in_vigore`).

### Varianti provate
5 righe in `research/trials/duecentosessantanovesima.csv`: A, B (le due varianti della prova) e tre righe di controllo: C0 (due volte: la prima esecuzione si è interrotta dopo il controllo per un errore del mio codice, `te.esame` falliva sulla riga «dopo aprile 2025», vuota nel periodo di sviluppo; l'ho sostituita con le stesse misure senza quella riga) e C1 (controllo con i rilanci uniti). Nessuna variante nuova.

### Risultati (dal 3 gennaio 2022, 156 settimane)
| | A (200%) | B (300%) | F5 Binance stessi lunedì | miscela metà e metà (A+F5) | (B+F5) |
|---|---|---|---|---|---|
| guadagno l'anno (media settimanale per 52) | +14,9% | +22,2% | +42,9% | +28,9% | +32,6% |
| rendimento composto | +28,2% | +24,5% | +227% | +116% | +125% |
| Sharpe su 52 settimane | 0,41 | 0,41 | 1,68 | 1,15 | 0,97 |
| discesa più grande | -56,7% | -73,3% | -26,9% | -22,3% | -37,2% |
| 2022 / 2023 / 2024 (somma) | -1,8 / +23,9 / +22,5% | -2,7 / +35,9 / +33,5% | +31,7 / +30,7 / +66,3% | +15,0 / +27,3 / +44,4% | +14,5 / +33,3 / +49,9% |
| anni composti 2022/23/24 | -5,4 / +23,8 / +9,4% | -10,6 / +35,2 / +3,0% | | | |
* Costo medio: spese 5,6% l'anno in A (giro medio 1,44 a settimana), 8,4% in B; dal funding +25% (A) e +37% (B), dal prezzo -4,5% e -6,8%.
* Esame: t robusto 0,69, 148 settimane efficaci, probabilità 0,004 (identico per A e B).
* Correlazione settimana per settimana A con F5 su Binance: **0,31** (B uguale: stessa serie scalata).
* 2021 (da solo, calcolato non giudicato): A +38,2%, B +57,3%; il 2020 è fermo (0 posizioni).
* Universo medio per anno (monete per lunedì): 2020 1,2; 2021 16,2 (da 3 a 67); 2022 73,2 (54-93); 2023 96,6 (63-100); 2024 100,0. Le monete passate almeno una volta nell'universo: 358.
* Controllo di parità con Binance: `settimane_F5` della prova 24 contro il mio codice sul pannello di Binance fino al 2024: 260 lunedì in comune, 17 settimane diverse (27 febbraio-19 giugno 2023, differenza massima 0,6 punti), correlazione 0,99989. Spiegazione: `settimane_F5` è stato calcolato prima che il pannello separasse i rilanci (27 novembre); BNX (rilancio 22 febbraio 2023) e TLM (29 marzo 2023) oggi sono due colonne. Unendo in memoria le due colonne di BNX e TLM le differenze spariscono (0 settimane diverse, massimo 1e-16, riga C1).

### Variante migliore e sensibilità
Nessuna passa. A e B hanno lo stesso Sharpe (0,41): salire dal 200 al 300% aumenta guadagno e discesa nella stessa proporzione. L'idea regge solo a metà: il funding incassato è positivo ogni anno, ma i prezzi delle monete dal lato sbagliato (corte che salgono di colpo) cancellano il 2022 e creano code pesanti (curtosi 10,4; la settimana dell'11 novembre 2024 vale -23,9% e quella dopo +26,8%, con 45-53 monete in portafoglio).

### Anomalie e possibili errori di motore o dati
* Nessun errore di motore trovato. Le 17 settimane diverse del controllo sono dovute ai rilanci (sopra), non a un errore.
* `USDCUSDT` è nell'universo di Bybit (stablecoin); non è nei nomi di `ESCLUSI`, e ho lasciato come F5 (Binance ha lo stesso contratto non escluso). Nessun nome di azione, indice o materia prima nell'universo 2020-2024 (elenco in `risultati.json`, `nomi_universo`).
* Nel 2021 e all'inizio del 2022 l'universo è piccolo (3-67 monete nel 2021): lo dice la regola e il giudizio parte dal 2022.
* Funding mancante riempito (media dei 90 giorni prima) in 0,05% dei casi moneta-lunedì dell'universo.
* Differenza di struttura: Bybit ha 30 giorni di storia minima (come scritto nelle regole) contro i 200 di F5, quindi monete giovani e più volatili entrano prima.

### Varianti non previste che proporrei (non eseguite)
* Storia minima di 200 giorni (come F5 su Binance) invece di 30: toglie le monete giovani, il punto in cui la mia lettura si allontana di più da F5.
* Tetto al peso di una singola moneta (le due settimane da ±24-27%).

### Domande aperte
* La regola dice «almeno 30 giorni di storia» mentre F5 ne chiede 200 (`terza.STORIA_MIN`): ho seguito il testo scritto (30). Va bene, o si vuole 200 come F5?
* USDCUSDT va escluso?

### Letture delle regole che ho dovuto scegliere
1. Storia minima 30 giorni (testo esplicito) invece di 200 di F5; il controllo con Binance usa 200.
2. Soglia del volume mediano minimo di 2 milioni (`seconda.VOLUME_MIN`) tenuta come in F5 (le regole non la citano): è la lettura più vicina a F5.
3. Funding di Bybit: somma dei tassi per giorno di tenuta come Binance ((minuto - 1) // 1440); giorni coperti = dal primo all'ultimo regolamento; fuori da questi, media dei 90 giorni prima (funzione `seconda.riempi_funding`); volume zero = funding zero.
4. Rilanci e tipi di contratto non sono noti per Bybit: nessuna separazione dei rilanci; esclusi solo i nomi di `ESCLUSI`.
5. Costi: 0,055% a mercato su tutte le variazioni del lunedì (come la prova 24), più scarto per moneta; ordini a limite non usati.
6. B = pesi di A per 1,5 (200% -> 300%); nessuno stop del conto.
7. Periodo giudicato: dal 3 gennaio 2022 (nel 2021, 51 lunedì su 52 hanno meno di 60 monete); anni pieni 2022-2024. Il confronto con F5 su Binance e la miscela sono sulle stesse 156 settimane, F5 da `settimane_F5` (parità).
8. Il pannello di Bybit finisce il 31 dicembre 2024; l'ultimo lunedì con settimana completa è il 23 dicembre 2024.

File: `research/programma7/risultati_duecentosessantanovesima/` (`settimane_A.csv.gz`, `settimane_B.csv.gz`, `esame.json`, `risultati.json`, `controllo_rilanci_uniti.json`).

## Aggiunta del 19 dicembre: C e D (F5 vera su Bybit), dopo la correzione delle regole (c0e3015)
C = 200%, D = 300%; storia minima 200 giorni, volume minimo 2 milioni, fuori USDCUSDT, BUSDUSDT, FDUSDUSDT, USDEUSDT, USTUSDT (monete stabili) ed ETHBTCUSDT (rapporto fra due monete: lettura mia, non è una moneta). Codice: `python3 -m research.programma7.duecentosessantanovesima cd`. File: `settimane_C.csv.gz`, `settimane_D.csv.gz`, `esame_CD.json`, `risultati_CD.json`. Registro: due righe nuove (C, D). Giudicato dal 3 gennaio 2022 (nel 2021 tutti i 52 lunedì sotto 60 monete), 156 settimane.
* Monete nell'universo (media per lunedì): 2020 0,3; 2021 4,4; 2022 43,7; 2023 89,1; 2024 100.

| | C (200%) | D (300%) | F5 Binance stessi lunedì |
|---|---|---|---|
| guadagno l'anno | +16,0% | +23,9% | +42,9% |
| composto | +39,1% | +46,6% | +227% |
| Sharpe su 52 settimane | 0,50 | 0,50 | 1,68 |
| discesa più grande | -33,0% | -47,0% | -26,9% |
| 2022 / 2023 / 2024 | -24,2 / +5,4 / +66,7% | -36,3 / +8,0 / +100,1% | +31,7 / +30,7 / +66,3% |
| t robusto / probabilità | 0,73 / 0,015 | 0,73 / 0,015 | |
| esame | NON PROMETTENTE (2022 negativo, t sotto 3, probabilità sotto 0,80) | stesso | |
| correlazione con F5 Binance | 0,31 | 0,31 | |
| miscela metà e metà con F5 | +29,4% l'anno, Sharpe 1,26, discesa -18,5%, composto +123% | +33,4%, Sharpe 1,10, discesa -23,6%, composto +138% | |
* Spese 5,2% (C) e 7,8% (D) l'anno; dal funding +19,2% e +28,8%; dal prezzo +1,9% e +2,9%.
* Con la storia a 200 giorni l'universo del 2022 scende da 73 a 44 monete e il 2022 peggiora (-24%): la parte che regge è il 2024.
* Lettura mia: ETHBTCUSDT e USTUSDT tolti come non monete; il resto delle letture sopra invariato.
