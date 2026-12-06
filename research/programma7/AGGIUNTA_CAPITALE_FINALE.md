# Aggiunta alle prove 158 (G1) e 174 (F5): il capitale finale fino a oggi, al centesimo

Regole scritte il 6 dicembre 2026 dalla sessione principale, **prima di ogni calcolo**. Richiesta del proprietario (6 dicembre): «quale
sarebbe stato il capitale finale dall'inizio del back anni fa fino ad oggi sia per G1 che F5 [...] considera nei conti anche il paper
demo, e fai i conti al centesimo». Non è una prova nuova: sono le stesse regole delle prove 158 (`NOVANTASEIESIMA.md`) e 174
(`CENTOSETTANTAQUATTRESIMA.md`) con la fine spostata in avanti. Non cambia l'esito delle due prove, non tocca il bot.

## Cosa si calcola
1. **Le stesse serie, più lunghe.** `novantaseiesima.py` (G1, m = 1, 1,5, 2) e `centosettantaquattresima.py` (F5, m = 1, 1,5, 2) con lo
   stesso codice, lo stesso stop del conto vero e la stessa regola di ripartenza; cambia **solo la fine**: dal 4 ottobre 2026 all'ultimo
   giorno completo dei dati della ricerca (G1) e all'ultima settimana completa, da lunedì a domenica (F5). Le date esatte si scrivono nel
   rapporto. Lo stato dello stop (massimo, giorni fuori) continua senza ripartire da zero.
2. **Parità**: fino al 4 ottobre 2026 le serie nuove devono coincidere con quelle già committate (`risultati_novantaseiesima/settimane_*.csv.gz`,
   `risultati_centosettantaquattresima/settimane_*.csv.gz`) entro 1e-12 per settimana. Se non coincidono ci si ferma e lo si scrive.
3. **Il capitale finale al centesimo**, con lo stop (e accanto senza stop), per 200%, 300% e 400%, partendo da **1.000,00** e da
   **10.000,00** il **4 gennaio 2021** e il **3 gennaio 2022**: arrotondato al centesimo solo alla fine (si moltiplicano i rendimenti
   settimanali netti). Accanto: il guadagno anno per anno e l'elenco di **tutti gli stop** (data, valore prima e dopo), compresi quelli dopo il
   4 ottobre se ci sono.
4. **Il paper e il demo accanto, non nella catena** (la catena resta la ricerca, che arriva a ogni moneta e ogni giorno nello stesso modo):
   dalla lettura della macchina `ops/results/0811-5dic-stato-ribilancio.md` (5 dicembre 2026, 03:50-04:22 UTC): paper G1 del bot 10.000 →
   11.252,44 (dal 24 ottobre), paper F5 del bot 10.000 → 11.940,93 (dal 26 ottobre), G1 sul demo 1.000 → 1.074,80 (dal 9 novembre). Per
   ognuno il rendimento della ricerca a 200% sullo **stesso intervallo** (o il più vicino possibile con le date dei dati: scriverlo) e la
   differenza. Per 300% e 400% sul paper e sul demo non ci sono serie vere: si scrive «non misurato».
5. Uscita per il proprietario: `research/programma7/risultati_capitale_finale/PER_IL_PROPRIETARIO.md`, in parole semplici, con le due
   tabelle (da 1.000 e da 10.000), i numeri al centesimo, gli stop e il confronto con paper e demo. Avvertenza da scrivere: la ricerca non
   conta l'effetto dei nostri ordini sul prezzo con conti molto grandi.

## Vincoli
Commissioni e scarti in vigore (CLAUDE.md); nessun dato inventato; `research/data/` solo con gli script; a schermo al massimo 20 righe.

## Correzione del 6 dicembre (dopo la verifica, prima delle tabelle)
La parità di G1 con `risultati_novantaseiesima` (15 novembre) non regge: 57-58 settimane su 300 diverse dal 27 febbraio 2023 (al
massimo 1,7e-2 a 200%). Quella serie è anteriore alle correzioni del motore e del pannello del 27 novembre (732047e8: contratti che non
sono monete fuori dal pannello, simboli rilanciati divisi, funding vero); la parità di F5 contro le tabelle di ottobre falliva dallo stesso
lunedì per la stessa ragione, mentre contro i file della 174 (dopo il 27 novembre) coincide entro 1e-16. Decisione della sessione
principale: **per G1 la serie di riferimento è quella nuova, rifatta con lo stesso codice della 158 sui dati di oggi**; nel rapporto si
scrivono accanto le differenze con la 158 (settimane diverse, la prima, la più grande, e il capitale finale al 4 ottobre con le due serie).
**Fine**: l'ultima settimana intera è quella da lunedì 23 a domenica 29 novembre 2026 (le liste delle 100 monete esistono solo per le
settimane intere): G1 e F5 finiscono il 29 novembre 2026 compreso; i giorni dopo restano solo nel confronto con paper e demo.
