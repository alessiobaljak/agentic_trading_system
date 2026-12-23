# Prova 155: sentimento speculativo sulla quota di SPY (23 dicembre 2026). Dettagli: `risultati/DETTAGLI.md`
**Esito: l'esame NON passa (0 su 6). La lettura scritta prima dice «interessante» (va al revisore), ma con un margine minimo.** Periodo chiuso non aperto.
Nei numeri doppi: 2016-2024 / 2019-2024. Sharpe e t oltre i contanti; «t tetto» = con i giorni veri; p = probabilità di battere lo SPY.

| V | annuo % | discesa % | Sharpe | t (t tetto) | anni negativi | p | costi %/anno | criterio proprietario |
|---|---|---|---|---|---|---|---|---|
| SPY | 14,4 / 17,1 | −33,7 / −33,7 | 0,73 / 0,78 | | | | | |
| **V1 fissata** | **15,3 / 17,5** | −33,7 / −33,7 | 0,76 / 0,77 | 2,50 (2,28) / 2,06 (1,88) | 2018, 2022 | 0,53 / 0,49 | 0,10 / 0,11 | **sì / sì** |
| V2 | 14,3 / 16,4 | −34,6 / −34,6 | 0,73 / 0,74 | 2,41 (2,19) / 1,97 (1,81) | 2018, 2022 | 0,49 / 0,46 | 0,07 / 0,07 | no / no |
| V3 solo meno | 13,9 / 16,0 | −33,7 / −33,7 | 0,72 / 0,73 | 2,42 (2,15) / 2,01 (1,79) | 2018, 2022 | 0,48 / 0,45 | 0,01 / 0,01 | no / no |
| V4 solo più | 15,8 / 18,6 | −33,7 / −33,7 | 0,77 / 0,81 | 2,56 (2,32) / 2,17 (1,98) | 2018, 2022 | 0,55 / 0,54 | 0,09 / 0,11 | sì / sì |
| V5 settimane | 10,5 / 14,6 | −32,5 / −32,5 | 0,54 / 0,66 | 1,69 (1,61) / 1,73 (1,63) | 2018, 2022 | 0,27 / 0,39 | 0,59 / 0,66 | no / no |
| V6 solo prezzo | 12,8 / 13,7 | −32,4 / −32,4 | 0,65 / 0,63 | 2,10 (1,95) / 1,68 (1,55) | 2018, 2022 | 0,39 / 0,36 | 0,22 / 0,23 | no / no |

**Lettura fissata:** V1 passa il criterio sul 2016-2024: sì (discesa uguale allo SPY, non peggiore); sul 2019-2024: sì (idem); rende più di V6: sì (+2,5 / +3,8 punti).
**Perché è debole:** il vantaggio di V1 è +0,87 / +0,36 punti l'anno (stima delle regole: +3); 1.000 permutazioni: 75° / **50° percentile** (fuori campione il momento scelto vale zero).
Senza il mese migliore (7/2022) il 2019-2024 fa 15,2% contro 15,6%; 2021-2024: 12,1% contro 13,6%. Senza marzo-aprile 2020 il criterio cade (discesa −25,3% contro −24,5%).
**Correzione dopo aver visto i numeri:** al primo giro V1 e V4 risultavano «no» sul 2016-2024 per una differenza di discesa di 0,0000000000000003 (nel crollo del 2020 erano SPY puro).
Ora le discese uguali contano come «non peggiori»; cambiano solo le voci del criterio, e la lettura passa da «no» a «sì». Le righe del primo giro restano in `varianti.csv`.
**Dati:** controlli passati (`VERIFICA.md`): quote uguali a 36 su 36 valori dei bilanci SEC 2018-2023; AR(1) dello studio rifatta (0,29 contro 0,28). Verifiche: 9 su 9.
