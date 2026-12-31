# Il conto insieme nel paper (prova 224, versione A): decisioni scritte prima di partire, 31 dicembre 2026

Percorso: 2016-2024 (7 condizioni su 8), eccezione del proprietario per aprire il 2025-2026 («Sì, apri il 2025-2026 per il conto insieme delle azioni», 30 dicembre 2026; la domanda diceva «se anche il 2025-2026 va bene, entra nel paper»),
2025-2026 passato (tre condizioni su tre), revisione PASS su numeri e codice (`../revisioni/2026-12-31-prova-224-apertura.md`). Il paper lo decide la sessione principale. **Entra accanto alle altre: nessuna si spegne e nessuna cambia.**

1. **Solo la versione A**, la sola provata. Le parti uguali (U) si calcolano accanto, nello stesso file, come confronto: non sono una strategia del paper, perché nel 2016-2024 non passavano l'esame.
2. **La 56 resta nel conto**, com'era nella prova: togliere o sostituire un pezzo dopo aver visto i risultati cambierebbe la strategia. Usa l'indice dei giornali com'è il giorno in cui si decide, salvato quel giorno; con i valori di allora il 2025-2026 fa 17,2-17,3% invece di 17,5% (revisione, Medio 1).
3. **Partenza**: 10.000 $, ingresso alla chiusura del **31 dicembre 2026** nelle posizioni che le undici strategie hanno in quel momento, finestre già aperte comprese (come l'ingresso del calcolo); primo rendimento il 4 gennaio 2027.
4. **Codice**: lo stesso motore (`calcolo_224.py`) e le stesse posizioni (`posizioni.py`), con tutta la storia dal 2016: la 60 e la 61 seguono la storia del calcolo e non ripartono da zero. Le posizioni si sommano per fondo prima delle spese; mai i rendimenti delle righe singole.
5. **Prezzi e ore**: apertura e chiusura ufficiali di Yahoo, come nel calcolo. VIX e VIX3M da Yahoo, VIX a 9 giorni dal Cboe, tassi e indice dei giornali da FRED, DIX da SqueezeMetrics.
6. **Se una fonte non arriva**: la riga si ferma all'ultimo giorno in cui tutte le fonti necessarie ci sono e riprende da sola quando arrivano; nessun valore inventato. Il giorno di ritardo si scrive nello stato.
7. **Righe scritte una volta sola**: rendimento, posizioni per fondo, moltiplicatore e i dati del giorno (indice dei giornali, DIX, GEX) non si riscrivono; se il ricalcolo dà un valore diverso di oltre un milionesimo si scrive un avviso.
8. **Prova d'ammissione**: il codice del paper deve ridare i 479 giorni di `risultati_224/apertura/serie.csv.gz` entro un milionesimo, e le posizioni calcolate «come se fosse quel giorno» devono essere uguali a quelle calcolate con tutti i dati.
9. **Quando si guarda**: confronto con lo SPY degli stessi giorni ogni lunedì, con gate2-reconciler. Per dire che batte lo SPY con sicurezza servirebbero anni (revisione): il paper controlla che il conto si comporti come nel calcolo.
