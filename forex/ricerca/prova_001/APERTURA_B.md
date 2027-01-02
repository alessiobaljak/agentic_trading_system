# Prova 1, versione B: come si aprirebbe il 2025-2026

Scritto il 2 gennaio 2027, prima di qualsiasi dato del periodo chiuso. **Si apre solo se il proprietario risponde di sì** (`domande/forex.json`, `scadenze-giapponesi`); il PASS del revisore c'è.

* **Una volta sola, versione B, stesse regole** (`REGOLE.md`): scadenze giapponesi (5, 10, 15, 20, 25 e ultimo giorno lavorativo del mese, anticipate se festa); compra USDJPY alle 8:00 di Tokyo, alle 9:55 vende il doppio, alle 11:00 chiude; 5 volte il conto, ricalcolato ogni volta.
* **Periodo**: dal 1° gennaio 2025 al 30 ottobre 2026.
* **Giorni**: si parte dal calendario, non da operazioni già filtrate (è l'errore trovato dal revisore).
* **Prezzi che decidono**: FXCM, acquisto e vendita d'apertura del minuto dell'ordine. Se a FXCM manca il minuto, HistData con la tabella delle differenze. Se manca a tutti e due entro 5 minuti dalle 8:00, quel giorno non si entra. Il 25 dicembre vale come gli altri giorni.
* **Spese**: commissione 0,007% a giro (due giri al giorno), scarto 0,002% a ordine, per 3 alle 9:55 dell'ultimo giorno del mese. Interessi zero.
* **Passa se** (criterio delle regole del 1° gennaio, non toccato): guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte quella del 2016-2024 (8,3%, quindi al massimo 12,5%).
* **Accanto, senza decidere**: 2025 e 2026 separati, HistData da solo, scarto 0,001% e 0,004%, giorni di scadenza contro gli altri, i 5 giorni migliori.
* Chi apre: la sessione principale, con un programma scritto e salvato prima di scaricare. Il revisore controlla dopo.
* Se passa: conto finto da 10.000 dollari, dove si misura anche il secondo d'arrivo degli ordini delle 9:55 (il revisore: il prezzo dura 1-2 secondi; con 5 secondi di ritardo restano +6,0% l'anno invece di +7,9%). Se non passa: chiusa.
