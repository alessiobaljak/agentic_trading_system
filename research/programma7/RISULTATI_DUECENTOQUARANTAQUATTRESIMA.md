# Risultati prova 244 (HN: monete nuove di Hyperliquid senza perpetuo su Binance)

### Riepilogo
**Inconcludente: il cancello 0 ferma la prova.** Gli eventi sono 13 per la variante A e 13 per la B (soglia 40). Nessun rendimento è stato calcolato.
Il conto delle prove sale di 1, nessun giudizio (regole, sezione 7, punto 1).

### La prova come è scritta e scala di tempo
Regole in `research/programma7/DUECENTOQUARANTAQUATTRESIMA.md` (commit e2d079c). Scala di tempo: candele giornaliere, ingresso all'apertura del giorno 7 (A) o 2 (B), uscita a +30% o dopo 30 giorni.

### Implementazione
`research/programma7/duecentoquarantaquattresima.py` (passo «conteggio» eseguito; il passo «calcolo» non è scritto perché la prova si ferma). Non committato. Dati in `research/data/hyperliquid_quotazioni/` (fuori da git), impronte in `risultati_duecentoquarantaquattresima/impronte_dati.json`. Scaricato solo fino al 31 dicembre 2024.

### Varianti provate
2 (A, B), entrambe ferme al cancello 0. Registro: `research/trials/duecentoquarantaquattresima.csv`.

### Cancello 0
* Contratti in `meta`: 235 (56 tolti compresi). Senza candele 2023-2024: 59 (monete nate dopo il 2024). Prima candela 1 gennaio 2023: 54. Prima candela fuori dalla finestra 12 giugno 2023 - 30 novembre 2024: 31. Non monete/stabili: 0. Meno di 20 candele: 0. **Candidati: 91.**
* Esclusi perché la moneta esiste già su Binance al giorno d'ingresso: 78 (A e B uguali). **Eventi: A 13, B 13.** Anche senza nessuna esclusione Binance i candidati sarebbero 91: la mancanza di eventi viene dal fatto che quasi tutte le monete nuove di Hyperliquid erano già su Binance.
* Eventi (A): RLB, UNIBOT, FRIEND, SHIA, CANTO, REQ, NFTI, PANDORA, MNT, BLAST, kDOGS, kNEIRO, PURR (elenco in `elenco_eventi_A.csv`, `elenco_eventi_B.csv`).
* Contro F5, stesso lato: 0 su 0 valutabili (nessuna moneta evento ha una colonna in F5, come previsto per costruzione). Correlazione settimanale con F5: non calcolata (richiede rendimenti, la prova si ferma prima).
* Contro N3 (±30 giorni, stessa moneta, solo eventi N3 fino al 2024): A 2 su 13, B 3 su 13.

### Risultati, variante migliore, varianti non previste
Nessuno (nessun rendimento calcolato). Nessuna variante proposta: allargare la finestra o abbassare la soglia sarebbe cambiare le regole.

### Anomalie
Nessuna sul motore. Le monete con nome simile ma moltiplicate (es. `1000000MOG` di Binance) non sono nel mappaggio delle regole: anche se ne mancasse qualcuna, gli eventi non potrebbero arrivare a 40 (servirebbero 27 esclusioni sbagliate su 78).

### Chiuso prima del calcolo (letture delle regole)
1. «Esiste su Binance» valutato per variante (giorno 7 per A, giorno 2 per B): i conteggi sono uguali (13).
2. Il punto 4 del cancello 0 («rendimenti in un secondo passo») e la correlazione con F5 (che serve rendimenti) sono in tensione: ho fermato tutto dopo il conteggio.
3. F5 calcolato sul pannello di sviluppo (stesso codice di `robustezza_F5._f5`); funding e candele dopo il 2024 mai richiesti.
4. Il confronto con N3 usa solo le righe di `eventi_N3.csv` con data fino al 31 dicembre 2024 e abbina per sigla senza il prefisso 1000/k.

### Domande aperte
Nessuna che cambi i numeri.
