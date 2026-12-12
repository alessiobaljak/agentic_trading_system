# Prova 202 — verifica delle regole (12 dicembre 2026, prima del calcolo dei rendimenti)

Regole: `research/programma7/DUECENTODUESIMA.md`, committate in b75b8d9. Esito: **eseguibili senza ambiguità che cambino il verdetto; cinque letture scelte.**
Misurato solo l'accordo fra liste e segnali (cancello0.json), mai i rendimenti dei lunedì.

| # | Punto | Lettura scelta | Alternativa | Effetto misurato |
|---|---|---|---|---|
| 1 | Inizio | lunedì 1° febbraio 2021 (28 giorni dopo il 4 gennaio 2021; «circa febbraio 2021», «il 2021 conta dal 1° febbraio») | partire dal primo lunedì con 40 monete (15 marzo 2021) | l'universo ha meno di 40 monete nei primi 6 lunedì: per regola la settimana salta (nessuna posizione, netto 0, resta nella serie) |
| 2 | «13:00-21:00 UTC» | candele che cominciano alle 13..20 (8 ore: da 13:00 a 21:00 escluso); rendimento orario assegnato alla candela dell'ora | includere la candela delle 21 (9 ore) | liste in comune 84% (stesso lato), rango 0,94 |
| 3 | Ora «valida» | rendimento valido se esistono la chiusura dell'ora e quella dell'ora prima; soglia 90% sul numero di ore della fascia in 28 giorni (A 160, B 192) | altre | non misurato |
| 4 | Fine settimana | sabato e domenica per giorno UTC di inizio candela, 4 settimane = 192 ore | — | — |
| 5 | Cancello 0 punti 2-3 | stesse definizioni della 189 (liste = monete con peso, stesso lato; rango di Spearman medio sui lunedì, segnale col segno di entrata contro -funding a 7 giorni di F5; momento = somma di tutti i rendimenti orari a 28 giorni) | — | — |
