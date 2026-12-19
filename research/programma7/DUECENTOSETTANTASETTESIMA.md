# Prova 277 (TO): G1 con la tendenza di ogni moneta, deciso a un'altra ora del giorno

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (19 dicembre 2026), dopo il periodo chiuso della prova 275: «poi prova ad entrare anche in altri orari 2, 3, 4, 5, 6, 7, 8
etc.». La revisione della 275 ha misurato che **entrare un'ora dopo** la decisione delle 00:00 toglie il 41% del vantaggio del filtro
(`audits/reports/2026-12-19-PROVA275.md`): il filtro guadagna soprattutto nelle prime ore dopo la decisione. Due domande diverse, scritte
separate:
* **A, decidere a un'altra ora**: tutto (segnale, tendenza, banda, pesi) con i dati fino all'ora `h`, e il ribilancio all'ora `h` (come la
  prova 276 per G1 senza filtro, che non ha trovato differenze fuori dal caso);
* **B, entrare in ritardo**: la decisione delle 00:00 eseguita all'ora `h` (quanto costa aspettare).

## Le varianti
* **A**: T1_s e T1_m (prova 275, `DUECENTOSETTANTACINQUESIMA.md`) decise e ribilanciate all'ora `h` UTC, `h` = 0 … 23, nel motore della prova
  276 (`research/programma7/duecentosettantaseiesima.py`, con le sue chiusure e la correzione apertura su apertura); e **T3**, **T6** (il conto
  in 3 o 6 parti a ore diverse, come la 276) per T1_s e T1_m. 24 × 2 + 2 × 2 = **52 varianti**. La base di ogni ora è G1 alla stessa ora della
  276 (le serie `risultati_duecentosettantaseiesima/giorni_H<h>.csv.gz`, non si rifanno).
* **B** (solo da mostrare, nessun criterio): G1, T1_s e T1_m decisi alle 00:00 con i pesi della prova 275 ed eseguiti all'apertura dell'ora
  `h` (`h` = 0 … 8), rendimento apertura su apertura da `h` a `h` del giorno dopo, tutto a mercato, senza stop (il metodo di `parte_orario` in
  `audits/repro/prova275_2026-12-19.py`). 27 serie.

## La tendenza all'ora h
La tendenza T1 all'ora `h` è il segno del prezzo all'inizio del periodo (chiusura dell'ora prima, `d·24 + h − 1`) meno la media dei 20 prezzi
alla stessa ora dei 20 giorni prima (`d·24 + h − 1 − 24·i`, `i` = 0 … 19), dalle candele a 1 ora (`vault.ore_sviluppo`); un prezzo mancante o il
segno zero valgono «d'accordo», come nella 275. A `h` = 0 è la tendenza della 275 (la chiusura delle 23 è la chiusura del giorno). I modi «s» e
«m», la regola dei 5 e i pesi come la 275 («Chiuso prima del calcolo» e `verifica_duecentosettantacinquesima.md`); volatilità, universo,
funding con i regolamenti veri, spese a limite all'ora d'inizio e stop come la 276.

**Il controllo del motore**: A a `h` = 0 **con il ripiego della 257 e tutte le monete** (come «H0 con il ripiego» della 276) deve ridare
`risultati_duecentosettantacinquesima/giorni_T1_s.csv.gz` e `giorni_T1_m.csv.gz`: capitale finale entro il 2% e stop negli stessi giorni. Se
non passa ci si ferma. Le varianti poi si calcolano come la 276, senza le 99 monete senza candele a 1 ora, a tutte le ore compresa la 0.

## Quando passa (A, sul 2021-2024)
Come la 276, per ognuno dei due filtri contro **il proprio H0** (T1_s a `h` contro T1_s a 0, T1_m contro T1_m): rendimento composto più alto e più
alto in almeno 3 dei 4 anni; differenza settimanale con il t (settimane efficaci) almeno 3; almeno un'ora vicina con il t almeno 2; esame in
vigore con le 52 varianti nel conto, nessun anno negativo. T3 e T6: Sharpe più alto del proprio H0, discesa non più profonda, composto almeno il
95%, esame e nessun anno negativo. Si scrive accanto, per ogni ora, la differenza contro G1 alla stessa ora (276).

## Il periodo chiuso
Solo lo sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Il periodo chiuso della 275 è già stato aperto per la sola prova 275.

## Cosa si consegna
`research/programma7/duecentosettantasettesima.py`, `RISULTATI_DUECENTOSETTANTASETTESIMA.md` (le curve delle 24 ore di A e i numeri di B
da mostrare al proprietario), `risultati_duecentosettantasettesima/` con `giorni_<filtro>_H<h>.csv.gz`, `giorni_<filtro>_T3.csv.gz`,
`giorni_<filtro>_T6.csv.gz` e, per B, `ritardo_<strategia>_<h>.csv.gz` (il nome non comincia con `giorni_`: non sono nel conto delle prove);
`research/trials/duecentosettantasettesima.csv`. A schermo al massimo 20 righe.

## Conto delle prove
52 varianti, una famiglia: «l'ora del ribilancio di G1 con la tendenza». B non entra nel conto.

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 14 proposte** di `verifica_duecentosettantasettesima.md`, così come sono scritte lì (quel file fa parte delle regole). Le
risposte alle tre domande aperte:
1. Nel controllo con il ripiego la tendenza delle 99 colonne senza candele a 1 ora viene dal pannello giornaliero, come nella 275 (proposta).
2. La parte B usa il funding giornaliero del pannello, **come la revisione**, così a `h` = 1 e 4 ridà alla lettera i numeri della revisione
   (`audits/repro/prova275_2026-12-19_esito_orario.json`); B è solo da mostrare.
3. Se il controllo di uno dei due filtri non passa, ci si ferma su tutto (anche B e l'altro filtro) e si scrive perché (proposta).
