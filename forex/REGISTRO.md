# Il registro delle prove del forex

Ogni prova ha una riga, numerata da 1, scritta **prima** del calcolo insieme al file delle sue regole. Ogni versione si registra, anche fallita, in `ricerca/prova_NNN/varianti.csv`. Questo file non si tronca, non si archivia e non si riassume.
Gli autori dello studio stanno sempre nella riga: chi cerca idee vede solo i nomi. Nell'esito si scrive «esame intero: passa» o «esame intero: no», poi «2025-2026: passa» o «2025-2026: non passa»: il codice legge queste parole.

| N. | Data | Idea | Tipo | Famiglia | Regole | Stato | Esito |
|---|---|---|---|---|---|---|---|
| 1 | 2027-01-01 | I giorni delle scadenze giapponesi: dollaro contro yen comprato prima del cambio di riferimento di Tokyo delle 9:55 | in giornata | cambio di riferimento di Tokyo, flussi degli importatori; autori: Ito, Yamada, Bessho, Sugimoto, Suzuki | `ricerca/prova_001/REGOLE.md` (salvate in 89f8792e) | in calcolo dal 1° gennaio | — |
| 2 | 2027-01-01 | Le valute di economie gemelle che si allontanano e tornano: cinque incroci, ogni giorno | a settimana | ritorno alla media fra valute parenti; fonte: Robot Wealth, idea nostra | `ricerca/prova_002/REGOLE.md` (salvate in 89f8792e) | in calcolo dal 1° gennaio | — |
