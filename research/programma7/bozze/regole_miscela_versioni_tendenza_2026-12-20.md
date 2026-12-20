# Prova 284 (numero provvisorio) — MX: F5, G1 e G11 con la tendenza messe insieme per togliere la dipendenza da poche settimane

Bozza di strategy-scout del 20 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**: nessun rendimento, media o grafico guardato. La numera e la committa la sessione principale; la esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Fatto** (revisione della 282, 20 dicembre): l'82% del vantaggio di F5 con la tendenza sta in 5 settimane. Una strategia sola con pochi episodi grandi può non ripeterli.
* **Ragione economica**: F5 decide a settimana e guadagna con poche monete grosse; G1 e G11 decidono ogni giorno e guadagnano con molte piccole mosse (correlazione F5-G1 0,795 contro 1 della stessa serie, `docs/leve_di_profitto.md`). Le versioni con la tendenza (T1_s: prove 275, 278, 282-C) tagliano gli stessi tipi di perdita ma su calendari diversi: miscelarle spalma i guadagni su più settimane. Idea del portafoglio di Markowitz applicata alle sole strategie già promettenti (non a tutte, come la 240 e la 256).
* **Registro** (`--cerca miscela`, `metà e metà`, `F5T`): 239 (F5 e G11 senza tendenza), 240 (tutte le combinazioni), 256 (parità di rischio senza tendenza). **Nessuna prova ha miscelato le versioni con la tendenza** (nate il 19 dicembre).
* **Stima**: non aumenta il rendimento (F5T sola rende di più nel passato): vale come riduzione del rischio di un anno senza i 5 episodi. **Atteso circa 8 USDT l'anno** su 1.000 (probabilità 0,35 di passare × circa 25 USDT di rendimento atteso tenuto per non perdere gli episodi). Costo di calcolo quasi zero: nessun motore nuovo.

## 2. Dati e serie
Solo serie già prodotte dalle prove 275 (G1 T1_s), 278 (G11 T1_s) e 282 (F5 C), a **300%, con lo stop del conto vero** e la ripartenza giusta, con lo stesso motore orario: `risultati_duecentosettantacinquesima/giorni_T1_s.csv.gz`, `risultati_duecentosettantottesima/`, `risultati_duecentottantaduesima/`. Se una serie non c'è si rifà con il codice della sua prova senza cambiarlo (deve ridare il capitale finale entro lo 0,1%). Nessuna lettura di `research/data/` oltre a questo.

## 3. Le miscele (fissate, 4 varianti)
Quote **fisse** sul capitale e ribilanciate **ogni lunedì alle 00:00**, spese del ribilancio solo sulla parte scambiata (0,05% a mercato, scarto 0,01% su BTC, ETH, SOL e 0,02% altre, applicato alla differenza di peso, nessun funding in più perché già dentro le serie). Ogni strategia tiene **il suo stop** dentro la sua serie (un conto per strategia, quote del capitale totale).
* **A** F5T 70% + G1T 30%; **B** F5T 50% + G1T 50%; **C** F5T 50% + G1T 25% + G11T 25%; **D** un terzo ciascuna.
Riferimenti: F5T sola, e (solo da mostrare) F5 e G1 senza tendenza al 50/50.

## 4. Esame (sul periodo di sviluppo, 2021-2024; le serie di G1 e G11 vanno dal 2021)
Sulle settimane lunedì-lunedì, contro **F5T sola** (stesso motore):
1. Sharpe non più basso di F5T sola;
2. **concentrazione**: la quota del logaritmo del guadagno totale che sta nelle 5 settimane migliori (la misura della revisione della 282, scritta in `audits/reports/` per la 282; se non è scritta in modo preciso: somma dei log-rendimenti delle 5 migliori settimane diviso la somma di tutte) deve essere **più bassa di F5T sola di almeno 10 punti**;
3. discesa più grande non più profonda di F5T sola di oltre 3 punti; ogni anno positivo; nessun mese peggiore di −25%;
4. esame in vigore (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`) con le 4 varianti nel conto (una famiglia: «miscele delle versioni con la tendenza»);
5. si scrivono anche: le settimane di perdita, il peggior anno di ogni miscela e quante settimane servono per fare l'80% del guadagno.
La miscela **non** passa se il punto 2 riesce solo togliendo il guadagno (rendimento composto sotto metà di F5T con Sharpe più basso).

## 5. Periodo
Fino al 31 dicembre 2024 (`research/VAULT.md`). **Avviso**: il periodo chiuso è già stato aperto per ognuna delle tre serie (275, 278, 282); una miscela sul chiuso è una seconda apertura, la decide il proprietario.

## 6. Consegna e conto delle prove
`research/programma7/duecentottantaquattresima.py`, `RISULTATI_...`, `research/trials/duecentottantaquattresima.csv`, a schermo al massimo 20 righe. 4 varianti, una famiglia nuova.
