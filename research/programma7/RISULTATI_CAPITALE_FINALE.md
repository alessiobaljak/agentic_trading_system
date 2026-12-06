# Risultati: aggiunta capitale finale alle prove 158 (G1) e 174 (F5)

### Riepilogo
Capitale finale al centesimo per G1 e F5 a 200/300/400%, con e senza stop, da 1.000,00 e 10.000,00, dal 4 gennaio 2021 e dal 3 gennaio 2022, fino al 29 novembre 2026 compreso. Tabelle complete, stop, anno per anno, confronto con paper e demo e parità: `risultati_capitale_finale/PER_IL_PROPRIETARIO.md`. Nessun giudizio sui risultati.

### La prova come è scritta e scala di tempo
`AGGIUNTA_CAPITALE_FINALE.md` (regole 86513191, correzione 3cb55367). G1 giornaliera, F5 settimanale; stesso codice delle prove 158 e 174, cambia solo la fine.

### Implementazione
`research/programma7/capitale_finale.py` (due comandi: `calcola`, `tabelle`). F5 riusa le funzioni di centosettantaquattresima.py; per G1 copia fedele dei passi 1-3 di novantaseiesima.py (senza controllo contro prima.py e senza sensibilità). Commit di partenza 86513191 (modulo non ancora committato).

### Varianti provate
Nessuna variante nuova: 1 riga di controllo (parità) in `research/trials/aggiunta_capitale_finale.csv`.

### Risultati
Vedi PER_IL_PROPRIETARIO.md. Serie settimanali e stop in `risultati_capitale_finale/` (`stop_eventi.json`, `capitale_finale.csv`, `anno_per_anno_da_1000.csv`, `info_e_parita.json`).

### Variante migliore e sensibilità
Non applicabile (nessuna variante).

### Anomalie
- Parità F5: coincide (9,8e-17). Parità G1 con la 158: non coincide (57-58 settimane su 300, la prima il 27 febbraio 2023, la più grande 0,0170/0,0244/0,0312 il 1 giugno 2026); la 158 è anteriore alle correzioni del 27 novembre. Per decisione (3cb55367) vale la serie nuova. Capitale al 4 ottobre con 1.000: nuova 18.523,75 / 67.606,70 / 235.711,23, prova 158 18.581,17 / 67.991,22 / 245.432,80 (200/300/400%).
- Il pannello ha 598 giorni con funding stimato.
- Il paper e il demo hanno 6 giorni in più della ricerca (fino al 5 dicembre).

### Varianti non previste
Nessuna.

### Domande aperte e letture scelte
- Fine al 29 novembre per G1 e F5 (mancano le liste del lunedì dopo).
- Anno di un guadagno = anno del lunedì di inizio settimana.
- Stop prima/dopo espressi in multipli di 1.000,00 messi il 4 gennaio 2021.
- Confronto paper/demo: ricerca a 200% con stop dallo stesso giorno (inizio giornata).
