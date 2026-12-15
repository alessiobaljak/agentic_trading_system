# Archivio del registro degli audit

Voci chiuse e più vecchie delle ultime 10 di `AUDIT_LOG.md`, con un riepilogo.

Riepilogo: 2026-11-07, BTCORA, prova di collaudo dell'audit (sguardo nel futuro e funding assente trovati, FAIL); chiusa, nessuna correzione attesa. Rapporto `audits/reports/2026-11-07-BTCORA.md`.
Riepilogo (15 dic 2026): 2026-11-15, prova 157 (funding coperto senza ricambio), FAIL del calcolo per il margine senza le perdite chiuse; chiusa: rifatta come prova 161 (PASS tecnico).

| Data | Strategia | Commit | Verdetto | Rapporto | Stato |
|---|---|---|---|---|---|
| 2026-11-07 | BTCORA (`research/prova_finta_audit/`, prova di collaudo dell'audit) | nessuno (file locali non committati) | FAIL: sguardo nel futuro, funding assente | `audits/reports/2026-11-07-BTCORA.md` | chiuso (collaudo; nessuna correzione attesa) |
| 2026-11-15 | Prova 157: CB, il funding coperto su Bitcoin ed Ether senza ricambio (A: N = 30, B: N = 90) | regole `0a0b941` (15 nov 06:12:45) e correzioni `049a4ae` (06:16:18), codice e risultati `2fa46b5` (06:20:55), ordine confermato sul remoto; repository locale `2fa46b5` | FAIL del calcolo pubblicato (ricalcolo identico; dati, tempi, costi, conto e Sharpe corretto 1,00 puliti); Bloccante: margine contato senza le perdite chiuse, senza mantenimento, una volta al giorno: margine vero sotto zero in 335 aperture BTC e 172 ETH (A), leva oltre 5 per 987 e 862 giorni, 9 liquidazioni in A e 5 in B (con liquidazioni A +7,2%, Sharpe 2,22); Alto: il numero vero con un margine possibile (regola dell'audit, solo per capire) e' +7,3% e +7,4% (Sharpe 3,66 e 3,71, ogni anno positivo, corretto 1,00), 70-72 USDT su 1.000 con i passi veri, dal 2022 circa +4% l'anno; il 2021 fa il 53-55% del guadagno; Medi: passi e minimi (a 280 USDT niente BTC sopra 93.000), quantita' al rientro dal capitale iniziale, rischi del conto vero non misurati | `audits/reports/2026-11-15-PROVA157.md` | chiuso per il calcolo: rifatta come prova 161 con la regola scritta prima (audit del 15 novembre, PASS tecnico); restano le decisioni sul livello |
