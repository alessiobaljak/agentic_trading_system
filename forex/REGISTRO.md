# Il registro delle prove del forex

Ogni prova ha una riga, numerata da 1, scritta **prima** del calcolo insieme al file delle sue regole. Ogni versione si registra, anche fallita, in `ricerca/prova_NNN/varianti.csv`. Questo file non si tronca, non si archivia e non si riassume.
Gli autori dello studio stanno sempre nella riga: chi cerca idee vede solo i nomi. Nell'esito si scrive «esame intero: passa» o «esame intero: no», poi «2025-2026: passa» o «2025-2026: non passa»: il codice legge queste parole.

| N. | Data | Idea | Tipo | Famiglia | Regole | Stato | Esito |
|---|---|---|---|---|---|---|---|
| 1 | 2027-01-01 | I giorni delle scadenze giapponesi: dollaro contro yen comprato prima del cambio di riferimento di Tokyo delle 9:55 | in giornata | cambio di riferimento di Tokyo, flussi degli importatori; autori: Ito, Yamada, Bessho, Sugimoto, Suzuki | `ricerca/prova_001/REGOLE.md` (salvate in 89f8792e) | eseguita il 1° gennaio (624 operazioni) | **non passa**; esame intero: no: +1,43% l'anno, in perdita 2016 e 2018, t robusto 0,70, probabilità 0,50. Lordo 3,0 punti base a operazione, spese 2,54. Versione B (con il ritorno dopo le 9:55) +4,25%, t 1,49, in perdita 2018. `ricerca/prova_001/RISULTATI.md` |
| 2 | 2027-01-01 | Le valute di economie gemelle che si allontanano e tornano: cinque incroci, ogni giorno | a settimana | ritorno alla media fra valute parenti; fonte: Robot Wealth, idea nostra | `ricerca/prova_002/REGOLE.md` (salvate in 89f8792e) | in calcolo dal 1° gennaio | — |
| 3 | 2027-01-01 | Il dollaro attorno ai cambi di riferimento europei: comprato contro euro e sterlina la mattina, venduto il pomeriggio | ogni giorno | cambi di riferimento di Francoforte e Londra, ore d'ufficio; autori: Krohn, Mueller, Whelan, Breedon, Ranaldo | `ricerca/prova_003/REGOLE.md` | regole salvate | — |
| 4 | 2027-01-01 | La differenza dei tassi fra quindici valute, con il freno sulla paura | a settimana | interessi fra valute; autori: Koijen, Moskowitz, Pedersen, Vrugt, Menkhoff, Sarno, Schmeling, Schrimpf | `ricerca/prova_004/REGOLE.md` | regole salvate | — |
