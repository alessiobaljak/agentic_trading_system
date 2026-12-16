# Risultati della prova 234 (BS): l'interesse allo scoperto di Bitfinex fra le monete

Stato del 16 dicembre 2026: **calcolata sullo sviluppo (29 marzo 2021 - 23 dicembre 2024, 196 settimane). Esito: NON PROMETTENTE per A, B e C.**
Prima fermata dal controllo (c) dell'Ether (32,6% contro 1%-20%); chiusa dalla sessione principale (commit 8446a43: Ether 1%-50%, Bitcoin 1%-20%), poi rieseguita.

### Riepilogo
* Controlli di dati a-d passati; cancello 0 ufficiale passato per A, B, C (tabella sotto).
* **A**: Sharpe 0,49, +13,1% l'anno composto, discesa -39,1%, 2022 negativo (-27,8%), t robusto 1,02, probabilità 0,00; sopra il 95° percentile del caso? no (85°). **B**: Sharpe 0,06, discesa -84%. **C**: Sharpe -0,18, netto negativo.
* F5 (300%) sugli stessi lunedì: Sharpe 2,08; F5 ristretta alle 23 monete: 0,90. Nessuna variante si avvicina; la regola delle compagne non passa per nessuna.
* Punti dell'esame «promettente»: A, B, C falliscono 1, 2 e 4; passa solo il 3 (correlazione con F5 sotto 0,5).

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOTRENTAQUATTRESIMA.md` (commit 6a5ba18). Scala di tempo: settimana (decisione ogni lunedì 00:00 UTC), periodo di sviluppo fino al 31 dicembre 2024.
Citazione del punto che ferma: «(c) per BTC e ETH nel febbraio 2021 q fra 1% e 20% (mi aspetto circa 5% per BTC); [...] se falliscono la prova si ferma e si scrive».

### Implementazione (file, commit)
* `research/programma7/scarico_bitfinex.py` (scarico, riprende da dove si è fermato; stato in `research/data/bitfinex/stato.json`).
* `research/programma7/duecentotrentaquattresima.py` (`fase1` = controlli di dati e cancello 0; `calcolo` = varianti, controlli, esame; **`calcolo` non è stato eseguito**).
* Nessun commit (richiesto così). Il codice del calcolo non è stato provato sui rendimenti.

### Lo scarico
* **393 richieste in tutto** (rispetto a 6,2 secondi l'una; comprese 5 richieste fallite con codice 500 del primo tentativo sul prestito), 47 file in `research/data/bitfinex/` (fuori da git): 23 monete x 2 lati + `fUSD_funding.pkl`. Nessuna moneta mancante. Impronte (sha256, righe, primo e ultimo istante, richieste): `risultati_duecentotrentaquattresima/impronte_bitfinex.json`.
* **Storia dei corti e lunghi**: la prima riga è del **22 febbraio 2021 17:00 UTC** (non del 24: `start` 1614013200000 è il 22; le regole dicono 24, i numeri non cambiano). Fino al 31 dicembre 2024 23:00: 33.787 righe per le monete con storia intera (Bitcoin, Ether, Litecoin, Ripple, Cardano, Chainlink, Polkadot, Uniswap, Tron, Stellar, Filecoin, Monero, Ethereum Classic, Zcash, Bitcoin Cash, IOTA, Algorand, Dash). Più tardi: Dogecoin dal 4 maggio 2021 (32.090 righe), Solana dal 31 maggio 2021 (31.442), Avalanche dal 5 agosto 2021 (29.850), Shiba dal 9 novembre 2021 (27.552 lunghi, 25.926 corti), Aptos dal 31 gennaio 2023 (16.807 lunghi, 14.992 corti).
* Ore mancanti per anno: in `controllo_a_righe_ore_mancanti.csv`. Eccezioni grandi: Shiba corti 589 ore nel 2023 e 1.014 nel 2024; Aptos corti 1.825 ore nel 2024 (le altre sono 0-29 per anno).
* **Prestito in dollari (fUSD)**: 52.589 righe, dal 1° gennaio 2019 00:05 al 31 dicembre 2024 23:05. **Controllo della prova 236 passato**: posizione 7 (offerta) ≥ posizione 8 (usata) in tutte le 52.589 righe; nessuna riga con offerta ≤ 0 o vuota; utilizzo massimo 0,99996. Righe non su ore piene (minuti diversi da zero) e 12 buchi oltre 2 ore: da guardare nella 236.
* **Differenze dalle regole di scarico (non cambiano i numeri)**: (1) ogni richiesta porta anche `end=1735689599999`, così nessuna riga del periodo chiuso arriva; (2) l'indirizzo del prestito ignora `sort=1` e `start`, risponde dal più recente e accetta al massimo **250 righe** per richiesta (con 300 o più risponde 500), quindi si pagina all'indietro con `end` (217 richieste); (3) la prima pagina di prova dell'indirizzo del prestito, senza `end`, ha restituito 2 righe del 2026: non sono state salvate né usate.

### Varianti provate (numero totale, elenco, percorso del registro)
3 varianti (A, B, C) più i riferimenti F5 (300%) e F5 ristretta e i controlli (a caso 3 x 200 giri, semi 301+i; senza Bitcoin ed Ether; senza le 3 monete che pesano di più; verso opposto di ciascuna). Registro: `research/trials/duecentotrentaquattresima.csv`. Serie settimanali (colonna `netto`, indice in giorni dall'epoca): `risultati_duecentotrentaquattresima/settimane_{A,B,C,F5,F5_ristretta,G1}.csv.gz`; tutte le misure in `risultati.json`.

### Risultati
196 settimane operative, nessuna saltata dopo la prima; valide in media 21,6 per lunedì; monete per lato circa 8. Controllo del codice delle spese a limite: differenza 0.

| serie | Sharpe 52 | composto/anno | discesa | 2021 / 2022 / 2023 / 2024 (media x52) | spese/anno | funding/anno | giro | costo per giro |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| A | 0,49 | +13,1% | -39,1% | +63,6 / -27,8 / +16,4 / +68,6 % | 1,4% | +4,3% | 0,87 | 0,031% |
| B | 0,06 | -18,0% | -84,0% | -106,5 / -19,6 / +55,6 / +61,0 % | 4,0% | +2,9% | 2,16 | 0,036% |
| C | -0,18 | -33,0% | -91,3% | +98,6 / +12,9 / -61,8 / -74,1 % | 4,5% | -2,9% | 2,20 | 0,039% |
| F5 300% | 2,08 | +123% | -38,5% | +181 / +50 / +48 / +102 % | 4,5% | -28,5% | 2,07 | |
| F5 ristretta | 0,90 | +43% | -71,7% | +139 / +17 / +34 / +66 % | 2,9% | -17,6% | 1,82 | |
| G1 (200%) | 1,74 | +58,5% | -28,8% | | | | | |

(Per il funding, un segno negativo è un incasso.) Correlazioni: con F5 A -0,12, B -0,15, C +0,14; con G1 -0,03, -0,11, +0,10; con F5 ristretta -0,20, -0,23, +0,23; con il Bitcoin +0,20, +0,13, -0,13. Guadagno lato per lato (media x52): A long +0,68, short -0,41; B +0,66 / -0,64; C +0,57 / -0,72.
**Esame in vigore** (`asticella.esame`): A t robusto 1,02 (221 settimane efficaci), B 0,11, C -0,33; probabilità che non sia fortuna 0,00 per tutte; non promettenti.
**Controlli**: a caso, Sharpe della variante al percentile 85 (A), 59 (B), 52 (C) del caso, p95 0,86 / 0,71 / 0,80. Senza Bitcoin ed Ether Sharpe 0,70 / 0,37 / -0,49 (A migliora: il peso di quei due non è il guadagno). Senza le 3 monete migliori (A: ETC, DOT, XRP) 0,15; B 
-0,34; C -0,46. Verso opposto: A -0,57, B -0,18, C +0,06.
**Regola delle compagne** (F5 + quota 10/20/30% della variante; base F5 Sharpe 2,08 discesa -38%; F5 + 20% Bitcoin Sharpe 2,21 discesa -24%): A misto Sharpe 2,16 / 2,21 / 2,16 (supera F5 ma non F5 + Bitcoin: 2,21 alla pari al 20%, sotto al 10 e 30%); discesa -31 / -25 / -22%. B 2,11 / 2,06 / 1,88; C 1,96 / 1,77 / 1,51. **Non passa per nessuna variante in nessuna quota** (nemmeno A: al 20% il suo 2,21 non supera il 2,21 di F5 + Bitcoin e al 10% e 30% resta sotto).

### Variante migliore e sua sensibilità alle varianti vicine
A (livello dei corti, corti informati), Sharpe 0,49, ma con il 2022 negativo e al 85° percentile del caso; B e C (cambio) sono peggiori e opposte fra loro come atteso (B e C sono lo specchio, entrambe sotto zero a meno dei costi).

### Anomalie e possibili errori di motore o dati
* Controllo (c) fallito per l'Ether (sopra). Non sembra un errore di dati ma una soglia scritta a memoria: la quota di Bitcoin coincide con l'attesa.
* La data di inizio dichiarata (24 febbraio) non corrisponde all'`start` indicato (22 febbraio).
* Prestito: `sort=1`, `start` ignorati, limite 250 (sopra).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Il controllo (c) ferma la prova. Opzioni: (a) tenerlo com'è scritto: 234 e 235 (che richiama gli stessi controlli a-c con Bitcoin ed Ether) restano ferme; (b) correggere l'intervallo per l'Ether (per esempio 1%-40%) con un commit prima di ogni rendimento, motivato dal dato (non basato sul rendimento: nessuno è stato calcolato) e rieseguire; (c) togliere l'Ether dal controllo e tenere solo il Bitcoin (5,1%). La scelta non cambia il segnale, solo se la prova parte. La 236 (prestito) non dipende da (c).
2. Sia nella 234 sia nella 235 il pavimento 0,0001: letto come «escludi la moneta se q7 o q28 sono sotto 0,0001» (condizione di validità scritta per prima); l'altra lettura (non escludere, solo pavimento nel logaritmo) cambierebbe 4 coppie moneta-lunedì su tutto il periodo.

### Letture delle regole che ho dovuto scegliere (per ora, senza effetto sui numeri finché la prova è ferma)
1. Moneta «valida»: oltre alle condizioni su Bitfinex, richiesto che il perpetuo di Binance abbia l'apertura del lunedì, la chiusura del giorno prima e la volatilità a 30 giorni (come F5).
2. Soglia 0,0001: esclusione (sopra).
3. Quarto = int(n/4 + 0,5), almeno 3; entra nel primo quarto per punteggio (parità: ordine del simbolo), resta finché il rango dall'alto (long) o dal basso (short) non supera il 50% di n; sotto le 12 valide la settimana è saltata e si chiude tutto.
4. Cancello 0, restrizione alle monete anche nell'universo di F5: i numeri dichiarati usano le liste come sarebbero scambiate, contando solo i membri nell'universo di F5 (almeno 10 monete in comune per lunedì); la lettura alternativa (liste rifatte dentro le sole monete in comune) è nel file `cancello0_informativo.json` accanto (`..._lettura_ii`).
5. F5 a 300%: F5 con i pesi ×1,5 e tetto 90%, con le spese a limite come le prove 231-233 (non il file `controllo_parita`, che è a 200%).
