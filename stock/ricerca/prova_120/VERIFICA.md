# Prova 120: ambiguità chiuse e controlli (21 dicembre 2026)
* Periodo e serie assenti: lettura B (REGOLE.md, chiarimento del 21/12, commit f942d3e): 55 (dal 4/4/2017) e 62 (dal 14/1/2019) fuori finché non hanno 126 giorni di storia al primo ribilancio; test `test_pesi_somma_uno_tetto_e_ingresso_tardivo`.
* Lunga: da `posizioni.csv` per 96 e 116 (116: prestito 3% tolto e debito 6,75% rimesso); per le altre 1 nei giorni con serie diversa da zero (C0) o non ferma (C1). Lorda: 1 dove non scritta; 116 = quota (fino a 1,25). Giorni fermi C1 sul 2016-2024: 60, 62, 64 nessuno; 69: 738; 85: 1000.
* Giorni mancanti: conto zero, contati (13 e 22 nascono dopo gennaio 2016; sporadici nelle altre). Dal 2025: la 85 dopo il 30/11/2026 è fuori dalla miscela (non a zero); 60 e 62 non hanno il 2025-2026.
* Tetto 25%: scattato in 8 ribilanci su 98 per V1. Leva V1: media 1,97, a 2 in 1.976 giorni su 2.036; V5 un giorno tagliato dal limite della lorda.
* Nessuno sguardo avanti: pesi (volatilità fino all'ultimo giorno prima del ribilancio), leva (252 giorni fino a t−1), test con dati futuri cambiati.
