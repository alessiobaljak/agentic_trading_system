# Prova 85: il mese a metà, i giorni di paga, prima metà del mese sullo SPY (2016-2024 oltre i contanti, sconto N = 8)
**Cosa può sbagliare**: (1) i contanti (DTB3) esistono dal 2006: la colonna 1993-2015 non toglie gli interessi del 1993-2005 (strategia e SPY uguali); (2) «placebo spostato» = in avanti di 10 giorni (le regole non dicono la direzione), «controllo a caso» = blocchi contigui dello stesso numero di giorni per mese, scelti da me; (3) corto = ricavo che rende i contanti meno prestito 1%; (4) V = Sharpe delle varianti 1-5. Letture complete in `VERIFICA.md`. Commit delle regole non verificato (git bloccato dal controllo delle aree); codice non committato.
**Esito: nessuna delle 4 varianti giudicate passa (non promettente).** 6 varianti registrate in `varianti.csv` (copia in `risultati/varianti.csv`), più 1.000 calendari a caso; nessun errore. Codice: `prova.py`; test: `test_prova085_regole.py` (8, verdi); dati: `risultati/` (`varianti.json`, `controllo_a_caso.csv`, `prestito_accanto.csv`, `controllo_dati.md`).

| 2016-2024 | giorni a mercato | Sharpe oltre | annuo oltre (SPY 12,2%) | discesa (SPY -34%) | t robusto | prob. N=8 (N=6 / N=82) | batte SPY | anni negativi |
|---|---|---|---|---|---|---|---|---|
| V1 prima metà | 51% | 0,74 (SPY 0,73) | 9,5% | -27% | 2,41 | 0,82 (0,85 / 0,54) | 0,51 | 2018, 2022 |
| V2 lungo e corto | 100% | 0,31 | 4,0% | -36% | 0,99 | 0,37 (0,42 / 0,12) | 0,09 | 2016, 2022 |
| V3 giorni di paga | 14% | 0,00 | -0,3% | -16% | 0,00 | 0,10 | 0,01 | 6 anni su 9 |
| V4 da T-4 al giro | 38% | 0,61 | 6,0% | -12% | 2,34 | 0,71 (0,76 / 0,38) | 0,31 | 2016, 2024 |
| V5 placebo +10 giorni | 51% | 0,50 | 5,7% | -27% | 1,70 | 0,60 | 0,22 | 2018 |
**Migliore: V1** (Sharpe 0,74, t 2,41; non batte lo SPY, prob. 0,51; 2018 -2,5%, 2020 +14,0%, 2022 -15,6% contro SPY -6,4%, +17,9%, -19,8%). **Vicina: V4** (2018 +3,1%, 2020 +22,6%, 2022 +4,9%, discesa -12%, Sharpe 0,61): più prudente ma non passa.
**Controllo a caso** (seme 7, 1.000 calendari, stessi 4.098 giorni): mediana 0,38, 90° percentile 0,64, V1 0,74 = rango 0,96, sopra il 90° e sopra il placebo (0,74 contro 0,50, prob. 0,75). V1 supera i due controlli, ma l'esame fallisce su anni negativi, t e SPY.
**Mezzi mesi, SPY, punti base al giorno** (lordo, 2016-2024): prima metà +8,8, seconda +3,1; 1993-2015: +5,4 e +2,8. La prima metà rende più della seconda in entrambi i periodi, ma anche la seconda è positiva: il corto (V2) perde (lordo per cambio 0,25% contro 0,022% di costo; prestito 0%/1%/3%: Sharpe 0,34/0,31/0,25).
**1993-2015 accanto** (stesso codice): V1 Sharpe 0,47 (SPY 0,52), 6 anni negativi, prob. SPY 0,39, rango nel controllo 0,92; V4 Sharpe 0,63, t 3,37, prob. SPY 0,72, 4 anni negativi (1998, 2002, 2007, 2015); V2 0,12; V3 0,40. Solo 2006-2015 (con contanti): V1 0,12 contro 0,39 dello SPY, V4 0,53. L'effetto del giro del mese è più forte prima del 2016 per V4 e più debole per V1.
**Costi**: ~24 ordini l'anno per V1, V3, V4; lordo per ordine V1 0,43%, V4 0,28%, V3 0,011% (= costo 0,011%): i giorni di paga da soli non rendono più dei costi.
Per la sessione principale: nessuna variante non prevista eseguita. Proposta: nessuna sulle stesse finestre. Domande aperte: il placebo indietro di 10 giorni è ammesso come controllo? i contanti prima del 2006 (serie lunga dei buoni del Tesoro) vanno cercati per il 1993-2005?
