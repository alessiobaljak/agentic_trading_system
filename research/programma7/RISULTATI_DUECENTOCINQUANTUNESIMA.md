# Risultati prova 251 (VR, persistenza propria di ogni moneta): FERMATA AL CANCELLO 0

### Riepilogo
Il cancello 0 ferma tutte e due le varianti prima di ogni rendimento: la misura (rapporto di varianza) non dura nel tempo. Nessun rendimento calcolato, nessun esame, nessun controllo contro il caso.

### La prova come è scritta e scala di tempo
Regole `DUECENTOCINQUANTUNESIMA.md` (commit e913c2a). Cancello 0, punto 4: «correlazione per rango fra VR di 180 giorni e VR dei 180 giorni precedenti (k−360 … k−181) sopra 0,15 (altrimenti la persistenza di una moneta non dura: si ferma)». Scala: settimanale (lunedì), 2021-01-04 .. 2024-12-23, solo sviluppo.

### Implementazione
`research/programma7/duecentocinquantunesima.py` (modo `cancello` eseguito; modo `prova` scritto ma NON eseguito). Pesi, universo e funding da `centottantanovesima`/`duecentotrentunesima`. Non committato. Il rapporto di varianza è stato provato su rumore bianco (media 0,998) e su una serie con autocorrelazione positiva (VR sopra 1).

### Varianti provate
2 (A, B), entrambe ferme al cancello 0. Registro: `research/trials/duecentocinquantunesima.csv`. Risultati: `research/programma7/risultati_duecentocinquantunesima/cancello0.json`.

### Risultati (solo cancello 0, mediane sui 208 lunedì, tutti con posizioni, 23 lunghi e 22 corti)
- A (180, 7): stesso lato di F5 long 29% short 25%, di G1 29% e 27% (sotto 35%); rango con il punteggio di F5 e G1 -0,01; con z da solo -0,24; rendimento 30 giorni -0,07; ln volume -0,00; volatilità -0,02 (tutti passati). Stabilità del VR fra lunedì consecutivi 0,93 (passata). **VR contro VR dei 180 giorni prima: +0,03, serve sopra 0,15: FERMATA.**
- B (270, 14): stesso lato di F5 27% e 23%, di G1 27% e 25%; rango con F5 e G1 -0,03; z da solo -0,23; stabilità 0,96. **VR contro VR dei 270 giorni prima: +0,07: FERMATA.** Lettura letterale (VR a 180 giorni, q=7, contro i 180 prima, sulle liste di B): +0,03, stesso esito.
- Descrittivi: VR medio per anno A 0,90 / 0,93 / 0,92 / 1,01 (2021-2024), B 0,96 / 0,90 / 0,90 / 1,02; quota di monete con VR sopra 1: A 24% / 34% / 29% / 50%.

### Variante migliore e sensibilità
Non applicabile (nessuna calcolata).

### Anomalie e possibili errori di motore o dati
Nessuna. Nota: `buchi_archivio` ha riscritto `research/programma6/buchi_archivio.json` (è il suo comportamento normale), file modificato nell'albero, non committato.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
- Il punto 4 dice «180 giorni» anche per B (270): ho usato per B l'analogo (270 contro i 270 prima) e anche la lettura letterale; stesso esito, quindi non cambia il verdetto.
- «Almeno 20 monete per lato»: ho usato il minimo del motore di F5 (20 monete con segnale in tutto); non ha avuto effetto (mediana 96-100 monete, minimo 24-27, nessuna settimana saltata).

### Letture delle regole scelte
Stop sulla quota: per lato (lunghi e corti separati) contro F5 e contro G1 del lunedì. Punteggio di G1 il lunedì = quello di F5 (-funding a 7 giorni). Rendimenti logaritmici giorno k−N..k−1 con chiusura k−N−1; per B lo z usa q=14. Finestre dei rendimenti sovrapposte dentro la finestra N, m con n = giorni validi.
