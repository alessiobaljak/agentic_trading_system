# Il riconto delle prove delle azioni con il conto delle crypto

Calcolato da `python -m stock.prove.riconto_crypto` il 2026-12-08 02:04 UTC. Decisione del proprietario dell'8 dicembre 2026 (`stock/METODO.md`, sezione 1, «Il conto delle crypto decide anche qui»): lo Sharpe corretto si conta come nelle crypto (dispersione simmetrica: fuori dalla varianza i gruppi con il t sotto −3 e sopra +3, che restano nel numero dei gruppi; probabilità sui giorni efficaci di Newey e West a 20 giorni di borsa); soglia 0,80. Il conto è `banco.come_le_crypto`, importata. **Da leggere: non è un giudizio.** Una prova che passasse l'esame intero va dal revisore separato prima di ogni passo.

## In breve

* **Serie ricontate: 184** (lette 194 in `stock/prove/serie/`; uscite 10 perché tutte nel periodo chiuso: `P002_QQQ_chiuso`, `P009_QQQ_chiuso`, `P009_SPY_chiuso`, `P014_QQQ_chiuso`, `P014_SPY_chiuso`, `P015_QQQ_chiuso`, `P015_SPY_chiuso`, `P019_contro_dirigenti_chiuso`, `P029_notizie_cattive_chiuso`, `P045_chiuso`; giorni dal 2 gennaio 2025 tagliati appena letti: 4370).
* **Sopra 0,80 con il conto nuovo (20 giorni): 0**.
* Accanto: sopra 0,80 con la regola delle azioni (stessa varianza simmetrica, ritardi 4·(n/100)^(2/9)) 0; con lo Sharpe corretto di prima 0.
* La probabilità nuova è più alta di quella di prima in 36 serie su 184 e più bassa in 130: nessun gruppo ha il t sopra +3, quindi la varianza e la soglia sono quelle di prima: la differenza viene solo dai giorni efficaci (sale con il rapporto sopra 1, quando i giorni vicini si compensano; scende sotto 1, quando si somigliano). Il cambio più grande: 0,077.
* **Quanto manca**: la più alta è `P061_M_dieci` (prova 61) con 0,37, Sharpe annuo 0,99 oltre i contanti su 2182 giorni; per 0,80 sui suoi 2612 giorni efficaci servirebbe uno Sharpe annuo di circa 1,36 (con i rendimenti normali; il migliore fra 64 gruppi di prove senza vantaggio ha 1,10).

## Il conto

* **Le serie**: tutte quelle salvate (`p001.carica_serie`), le «_miscela» comprese (ognuna una prova, come nel banco), passate oltre i contanti con `p059.oltre` (il rendimento dei contanti dello stesso giorno, `riesame_contanti.oltre_i_contanti`) con il DTB3 di FRED dalla cache (fred/DTB3_fino_2024.csv), dal 1954-01-04 al 2024-12-31.
* **I gruppi** (`asticella.gruppi`, correlazione 0,5): 64; con il conto nuovo nella varianza 41, fuori 23 con il t sotto −3 e 0 con il t sopra +3; varianza 8.519e-04 (prima: fuori solo i 23 gruppi sotto −3, varianza 8.519e-04). Sharpe annuo del migliore fra prove senza vantaggio: 1,10 con il conto nuovo, 1,10 con quello di prima.
* **La differenza dal banco**: il banco contava anche le 10 serie «_chiuso» con i giorni del periodo chiuso; qui escono (mai i giorni dal 2 gennaio 2025). Con 10 gruppi in più e la stessa varianza la soglia annua passerebbe da 1,10 a 1,12 (lettura accanto, non calcolata nelle probabilità).
* **Le colonne**: «giorni» quelli della serie prima del 2025; «Sharpe annuo» oltre i contanti (`p035.sr`); «probabilità di prima» lo Sharpe corretto dell'esame fino all'8 dicembre (`asticella.sharpe_corretto`), sulle serie di oggi (nei file dei risultati c'è quello del giorno della prova, con meno serie nel conto); «regola delle azioni» il conto nuovo con i ritardi di Newey e West della regola delle azioni; «probabilità nuova» con 20 giorni; «t robusto» lo Sharpe giornaliero per la radice dei giorni efficaci (20 giorni). «(sopra)» = probabilità nuova ≥ 0,80. Ordinate dalla probabilità nuova più alta.

## Le altre condizioni dell'esame delle serie sopra 0,80

Nessuna serie sopra 0,80 con il conto nuovo: niente da guardare.

## Tutte le serie

| # | serie | prova | giorni | Sharpe annuo oltre i contanti | probabilità di prima | regola delle azioni (ritardi) | **probabilità nuova (20 giorni)** | t robusto (20 giorni) |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `P061_M_dieci` | 61 | 2182 | 0,99 | 0,38 | 0,37 (7) | **0,37** | 3,19 |
| 2 | `P061_M_dieci_miscela` | 61 | 2054 | 0,98 | 0,37 | 0,36 (7) | **0,36** | 3,10 |
| 3 | `P015_QQQ` | 15 | 2240 | 0,96 | 0,34 | 0,33 (7) | **0,33** | 3,17 |
| 4 | `P064_miscela` | 64 | 2054 | 0,93 | 0,32 | 0,31 (7) | **0,31** | 2,69 |
| 5 | `P061_R_dieci_miscela` | 61 | 2054 | 0,95 | 0,34 | 0,32 (7) | **0,31** | 3,13 |
| 6 | `P061_S_dieci_miscela` | 61 | 2054 | 0,92 | 0,31 | 0,30 (7) | **0,30** | 2,84 |
| 7 | `P066_miscela` | 66 | 2054 | 0,92 | 0,31 | 0,30 (7) | **0,29** | 2,93 |
| 8 | `P067_miscela` | 67 | 2054 | 0,92 | 0,31 | 0,29 (7) | **0,29** | 2,92 |
| 9 | `P061_S_SPY_miscela` | 61 | 2054 | 0,90 | 0,29 | 0,28 (7) | **0,27** | 2,82 |
| 10 | `P061_S_dieci` | 61 | 2182 | 0,90 | 0,28 | 0,27 (7) | **0,27** | 2,75 |
| 11 | `P037_miscela` | 37 | 2054 | 0,92 | 0,30 | 0,28 (7) | **0,27** | 3,18 |
| 12 | `P061_M_SPY_miscela` | 61 | 2054 | 0,89 | 0,28 | 0,27 (7) | **0,26** | 2,73 |
| 13 | `P063_miscela` | 63 | 2054 | 0,89 | 0,28 | 0,27 (7) | **0,26** | 2,83 |
| 14 | `P061_R_SPY_miscela` | 61 | 2054 | 0,88 | 0,27 | 0,26 (7) | **0,25** | 2,86 |
| 15 | `P025_miscela` | 25 | 2054 | 0,87 | 0,26 | 0,25 (7) | **0,24** | 2,77 |
| 16 | `P067b_miscela` | 67b | 2054 | 0,87 | 0,26 | 0,24 (7) | **0,24** | 2,74 |
| 17 | `BANCO_I71_miscela` | banco I71 | 2011 | 0,86 | 0,25 | 0,24 (7) | **0,23** | 2,68 |
| 18 | `P044_miscela` | 44 | 2054 | 0,82 | 0,21 | 0,22 (7) | **0,23** | 2,11 |
| 19 | `P003_rimbalzo` | 3 | 2182 | 0,85 | 0,23 | 0,23 (7) | **0,22** | 2,66 |
| 20 | `P014_QQQ` | 14 | 2264 | 0,87 | 0,25 | 0,22 (8) | **0,22** | 3,08 |
| 21 | `P045_miscela` | 45 | 2054 | 0,85 | 0,24 | 0,22 (7) | **0,21** | 2,78 |
| 22 | `BANCO_I146_miscela` | banco I146 | 1489 | 0,80 | 0,24 | 0,22 (7) | **0,21** | 2,23 |
| 23 | `P049_miscela` | 49 | 2054 | 0,84 | 0,24 | 0,22 (7) | **0,21** | 2,68 |
| 24 | `P016_QQQ` | 16 | 2054 | 0,84 | 0,24 | 0,22 (7) | **0,21** | 2,71 |
| 25 | `BANCO_I118_miscela` | banco I118 | 986 | 0,73 | 0,23 | 0,21 (6) | **0,20** | 1,65 |
| 26 | `P053_miscela` | 53 | 2054 | 0,82 | 0,22 | 0,21 (7) | **0,20** | 2,56 |
| 27 | `P015_SPY` | 15 | 2240 | 0,82 | 0,21 | 0,20 (7) | **0,19** | 2,60 |
| 28 | `P062_miscela` | 62 | 2054 | 0,81 | 0,21 | 0,19 (7) | **0,19** | 2,47 |
| 29 | `P050_miscela` | 50 | 2054 | 0,81 | 0,21 | 0,19 (7) | **0,19** | 2,55 |
| 30 | `P031_miscela` | 31 | 2054 | 0,81 | 0,21 | 0,19 (7) | **0,19** | 2,53 |
| 31 | `P051_miscela` | 51 | 2054 | 0,79 | 0,20 | 0,18 (7) | **0,18** | 2,41 |
| 32 | `P005_QQQ` | 5 | 2012 | 0,81 | 0,21 | 0,18 (7) | **0,17** | 2,65 |
| 33 | `BANCO_I80_miscela` | banco I80 | 2012 | 0,77 | 0,18 | 0,17 (7) | **0,17** | 2,20 |
| 34 | `P061_R_dieci` | 61 | 2182 | 0,86 | 0,25 | 0,19 (7) | **0,17** | 3,54 |
| 35 | `P057_miscela` | 57 | 2054 | 0,78 | 0,18 | 0,17 (7) | **0,17** | 2,31 |
| 36 | `P069_miscela` | 69 | 2054 | 0,79 | 0,20 | 0,18 (7) | **0,17** | 2,55 |
| 37 | `P040_miscela` | 40 | 2012 | 0,80 | 0,21 | 0,18 (7) | **0,17** | 2,61 |
| 38 | `P026_miscela_nuova` | 26 | 2054 | 0,80 | 0,20 | 0,18 (7) | **0,17** | 2,55 |
| 39 | `P061_M_SPY` | 61 | 2264 | 0,78 | 0,17 | 0,17 (8) | **0,17** | 2,41 |
| 40 | `P067_sconto_fondi_chiusi` | 67 | 2245 | 0,84 | 0,23 | 0,19 (7) | **0,16** | 3,32 |
| 41 | `BANCO_I13_miscela` | banco I13 | 2054 | 0,78 | 0,19 | 0,17 (7) | **0,16** | 2,46 |
| 42 | `P016_SPY` | 16 | 2054 | 0,77 | 0,18 | 0,17 (7) | **0,16** | 2,38 |
| 43 | `P070_miscela` | 70 | 2054 | 0,78 | 0,19 | 0,17 (7) | **0,16** | 2,51 |
| 44 | `P043_miscela` | 43 | 2054 | 0,77 | 0,18 | 0,16 (7) | **0,16** | 2,43 |
| 45 | `BANCO_I131_miscela` | banco I131 | 1005 | 0,63 | 0,17 | 0,15 (6) | **0,15** | 1,41 |
| 46 | `BANCO_I155_miscela` | banco I155 | 2054 | 0,76 | 0,17 | 0,15 (7) | **0,14** | 2,39 |
| 47 | `P039_miscela` | 39 | 1992 | 0,74 | 0,16 | 0,15 (7) | **0,14** | 2,25 |
| 48 | `P046_miscela` | 46 | 2054 | 0,76 | 0,17 | 0,16 (7) | **0,14** | 2,46 |
| 49 | `BANCO_I138_miscela` | banco I138 | 2054 | 0,74 | 0,16 | 0,14 (7) | **0,14** | 2,24 |
| 50 | `P047_miscela` | 47 | 2054 | 0,74 | 0,15 | 0,14 (7) | **0,14** | 2,22 |
| 51 | `P014_SPY` | 14 | 2264 | 0,78 | 0,17 | 0,14 (8) | **0,14** | 2,68 |
| 52 | `P058_miscela` | 58 | 2010 | 0,74 | 0,16 | 0,14 (7) | **0,14** | 2,28 |
| 53 | `P066_obbligazioni_fine_mese` | 66 | 2264 | 0,77 | 0,15 | 0,14 (8) | **0,13** | 2,51 |
| 54 | `P064_call_indice` | 64 | 2264 | 0,70 | 0,12 | 0,12 (8) | **0,13** | 1,96 |
| 55 | `P055_miscela` | 55 | 2012 | 0,73 | 0,15 | 0,14 (7) | **0,13** | 2,27 |
| 56 | `P041_miscela` | 41 | 1992 | 0,73 | 0,15 | 0,13 (7) | **0,13** | 2,27 |
| 57 | `P002_QQQ` | 2 | 2264 | 0,79 | 0,17 | 0,13 (8) | **0,13** | 2,85 |
| 58 | `P052_miscela` | 52 | 2054 | 0,70 | 0,14 | 0,13 (7) | **0,13** | 2,11 |
| 59 | `P033_miscela` | 33 | 2054 | 0,76 | 0,17 | 0,15 (7) | **0,12** | 2,70 |
| 60 | `P028_miscela_grandi` | 28 | 2054 | 0,72 | 0,14 | 0,13 (7) | **0,12** | 2,28 |
| 61 | `P060_miscela` | 60 | 1592 | 0,66 | 0,14 | 0,12 (7) | **0,12** | 1,82 |
| 62 | `P061_S_SPY` | 61 | 2264 | 0,72 | 0,13 | 0,12 (8) | **0,12** | 2,33 |
| 63 | `P056_miscela` | 56 | 2012 | 0,72 | 0,15 | 0,13 (7) | **0,12** | 2,34 |
| 64 | `P059_miscela` | 59 | 2051 | 0,71 | 0,14 | 0,12 (7) | **0,11** | 2,28 |
| 65 | `P027_miscela_nuova` | 27 | 2054 | 0,65 | 0,11 | 0,10 (7) | **0,10** | 1,89 |
| 66 | `P030_miscela` | 30 | 2012 | 0,68 | 0,12 | 0,11 (7) | **0,10** | 2,08 |
| 67 | `BANCO_I136_miscela` | banco I136 | 2054 | 0,67 | 0,11 | 0,10 (7) | **0,10** | 2,06 |
| 68 | `P048_miscela` | 48 | 2054 | 0,66 | 0,11 | 0,10 (7) | **0,10** | 2,03 |
| 69 | `P028_miscela_piccole` | 28 | 2054 | 0,65 | 0,10 | 0,09 (7) | **0,08** | 2,08 |
| 70 | `BANCO_I96_miscela` | banco I96 | 2054 | 0,66 | 0,11 | 0,09 (7) | **0,07** | 2,25 |
| 71 | `BANCO_I118` | banco I118 | 986 | 0,37 | 0,07 | 0,07 (6) | **0,07** | 0,74 |
| 72 | `P049_dix` | 49 | 2264 | 0,65 | 0,10 | 0,07 (8) | **0,07** | 2,23 |
| 73 | `P065_miscela` | 65 | 2054 | 0,60 | 0,08 | 0,07 (7) | **0,07** | 1,86 |
| 74 | `P052_svxy` | 52 | 2264 | 0,56 | 0,06 | 0,06 (8) | **0,06** | 1,70 |
| 75 | `P034_miscela` | 34 | 2054 | 0,59 | 0,08 | 0,06 (7) | **0,06** | 1,85 |
| 76 | `P024_B` | 24 | 1740 | 0,55 | 0,08 | 0,06 (7) | **0,06** | 1,62 |
| 77 | `P038_miscela` | 38 | 1992 | 0,59 | 0,08 | 0,06 (7) | **0,06** | 1,83 |
| 78 | `P005_SPY` | 5 | 2012 | 0,56 | 0,07 | 0,05 (7) | **0,05** | 1,73 |
| 79 | `P036_miscela` | 36 | 2054 | 0,55 | 0,06 | 0,05 (7) | **0,05** | 1,69 |
| 80 | `P050_incertezza` | 50 | 2264 | 0,58 | 0,06 | 0,04 (8) | **0,05** | 1,92 |
| 81 | `P057_rimbalzo_senza_notizie` | 57 | 2245 | 0,49 | 0,03 | 0,04 (7) | **0,04** | 1,40 |
| 82 | `P011_rimbalzo_500` | 11 | 2254 | 0,44 | 0,03 | 0,04 (7) | **0,04** | 1,19 |
| 83 | `P037_ribilanciamento` | 37 | 2264 | 0,31 | 0,01 | 0,03 (8) | **0,04** | 0,68 |
| 84 | `P010_bilanci` | 10 | 2182 | 0,51 | 0,04 | 0,04 (7) | **0,04** | 1,59 |
| 85 | `P012_bassa_volatilita` | 12 | 1992 | 0,48 | 0,04 | 0,03 (7) | **0,03** | 1,53 |
| 86 | `P009_QQQ` | 9 | 2264 | 0,50 | 0,04 | 0,03 (8) | **0,03** | 1,65 |
| 87 | `BANCO_I131` | banco I131 | 1005 | −0,22 | 0,00 | 0,01 (6) | **0,02** | −0,33 |
| 88 | `P004_QQQ` | 4 | 2264 | 0,45 | 0,03 | 0,02 (8) | **0,02** | 1,48 |
| 89 | `P027_dirigenti_piccole` | 27 | 2243 | 0,37 | 0,02 | 0,02 (7) | **0,02** | 1,09 |
| 90 | `P013_momento_12_mesi` | 13 | 1992 | 0,48 | 0,04 | 0,03 (7) | **0,02** | 1,63 |
| 91 | `P004_SPY` | 4 | 2264 | 0,37 | 0,02 | 0,01 (8) | **0,02** | 1,09 |
| 92 | `P061_R_SPY` | 61 | 2264 | 0,53 | 0,05 | 0,02 (8) | **0,02** | 2,04 |
| 93 | `P009_SPY` | 9 | 2264 | 0,46 | 0,03 | 0,02 (8) | **0,01** | 1,60 |
| 94 | `BANCO_I146` | banco I146 | 1489 | 0,19 | 0,01 | 0,01 (7) | **0,01** | 0,47 |
| 95 | `P069_paura` | 69 | 2264 | 0,43 | 0,02 | 0,01 (8) | **0,01** | 1,51 |
| 96 | `P019_contro_dirigenti` | 19 | 2263 | 0,44 | 0,03 | 0,01 (8) | **0,01** | 1,60 |
| 97 | `P040_dividendi` | 40 | 2012 | 0,41 | 0,03 | 0,01 (7) | **0,01** | 1,44 |
| 98 | `P044_volatilita` | 44 | 2264 | 0,08 | 0,00 | 0,00 (8) | **0,01** | 0,19 |
| 99 | `P018_dirigenti` | 18 | 2261 | 0,32 | 0,01 | 0,01 (7) | **0,01** | 1,02 |
| 100 | `P006_QQQ` | 6 | 2247 | 0,35 | 0,01 | 0,01 (7) | **0,01** | 1,17 |
| 101 | `BANCO_I71` | banco I71 | 2011 | 0,14 | 0,00 | 0,00 (7) | **0,00** | 0,40 |
| 102 | `P006_SPY` | 6 | 2247 | 0,32 | 0,01 | 0,00 (7) | **0,00** | 1,13 |
| 103 | `P032_miscela` | 32 | 1740 | 0,10 | 0,00 | 0,00 (7) | **0,00** | 0,30 |
| 104 | `P068_indici_B_miscela` | 68 | 2054 | 0,19 | 0,00 | 0,00 (7) | **0,00** | 0,59 |
| 105 | `P060_vendite_del_giorno` | 60 | 1592 | −0,07 | 0,00 | 0,00 (7) | **0,00** | −0,18 |
| 106 | `P007_QQQ` | 7 | 2264 | 0,21 | 0,00 | 0,00 (8) | **0,00** | 0,68 |
| 107 | `P017_QQQ_5m` | 17 | 2264 | 0,17 | 0,00 | 0,00 (8) | **0,00** | 0,53 |
| 108 | `P054_ciclo` | 54 | 2264 | 0,25 | 0,01 | 0,00 (8) | **0,00** | 0,89 |
| 109 | `P062_silenzio_analisti` | 62 | 2228 | 0,03 | 0,00 | 0,00 (7) | **0,00** | 0,09 |
| 110 | `P051_acquisizioni` | 51 | 2264 | −0,15 | 0,00 | 0,00 (8) | **0,00** | −0,38 |
| 111 | `P068_azioni_A` | 68 | 2182 | −2,08 | 0,00 | 0,00 (7) | **0,00** | −2,45 |
| 112 | `P071_SPY` | 71 | 2245 | −2,18 | 0,00 | 0,00 (7) | **0,00** | −2,67 |
| 113 | `P063_piccole_con_utili` | 63 | 2264 | 0,07 | 0,00 | 0,00 (8) | **0,00** | 0,24 |
| 114 | `P002_SPY` | 2 | 2264 | 0,09 | 0,00 | 0,00 (8) | **0,00** | 0,33 |
| 115 | `P017_QQQ_15m` | 17 | 2264 | −0,18 | 0,00 | 0,00 (8) | **0,00** | −0,51 |
| 116 | `BANCO_I80` | banco I80 | 2012 | −0,23 | 0,00 | 0,00 (7) | **0,00** | −0,64 |
| 117 | `P071_QQQ` | 71 | 2245 | −2,15 | 0,00 | 0,00 (7) | **0,00** | −2,64 |
| 118 | `P026_tendenza_classi` | 26 | 2245 | −0,00 | 0,00 | 0,00 (7) | **0,00** | −0,00 |
| 119 | `P045_ultima_mezzora_gamma` | 45 | 2264 | −0,09 | 0,00 | 0,00 (8) | **0,00** | −0,29 |
| 120 | `P068b_MS_B_miscela` | 68b | 2054 | −0,08 | 0,00 | 0,00 (7) | **0,00** | −0,25 |
| 121 | `P007_SPY` | 7 | 2264 | −0,12 | 0,00 | 0,00 (8) | **0,00** | −0,38 |
| 122 | `P031_redditivita` | 31 | 2139 | −0,31 | 0,00 | 0,00 (7) | **0,00** | −0,90 |
| 123 | `P020_notizie` | 20 | 2262 | −0,54 | 0,00 | 0,00 (7) | **0,00** | −1,43 |
| 124 | `P072_QQQ_miscela` | 72 | 2054 | −0,14 | 0,00 | 0,00 (7) | **0,00** | −0,48 |
| 125 | `P053_analisti` | 53 | 2264 | −0,25 | 0,00 | 0,00 (8) | **0,00** | −0,80 |
| 126 | `P068b_MS_A_miscela` | 68b | 2054 | −0,18 | 0,00 | 0,00 (7) | **0,00** | −0,60 |
| 127 | `P068_azioni_A_miscela` | 68 | 2054 | −1,20 | 0,00 | 0,00 (7) | **0,00** | −1,57 |
| 128 | `BANCO_I138` | banco I138 | 2245 | −0,32 | 0,00 | 0,00 (7) | **0,00** | −1,01 |
| 129 | `P058_conti_in_ritardo` | 58 | 2010 | −0,30 | 0,00 | 0,00 (7) | **0,00** | −0,94 |
| 130 | `P048_scadenza` | 48 | 2264 | −0,35 | 0,00 | 0,00 (8) | **0,00** | −1,05 |
| 131 | `P071_QQQ_miscela` | 71 | 2054 | −1,21 | 0,00 | 0,00 (7) | **0,00** | −1,66 |
| 132 | `P023_prima_candela_15m` | 23 | 2182 | −0,62 | 0,00 | 0,00 (7) | **0,00** | −1,73 |
| 133 | `P029_notizie_cattive_visto` | 29 | 2225 | −0,32 | 0,00 | 0,00 (7) | **0,00** | −1,06 |
| 134 | `P033_momento_settori` | 33 | 2245 | −0,31 | 0,00 | 0,00 (7) | **0,00** | −1,04 |
| 135 | `P008_usciti` | 8 | 2182 | −0,58 | 0,00 | 0,00 (7) | **0,00** | −1,57 |
| 136 | `P071_SPY_miscela` | 71 | 2054 | −1,22 | 0,00 | 0,00 (7) | **0,00** | −1,70 |
| 137 | `P067b_sconto_coperto` | 67b | 2245 | −0,07 | 0,00 | 0,00 (7) | **0,00** | −0,28 |
| 138 | `BANCO_I128_miscela` | banco I128 | 2054 | −0,60 | 0,00 | 0,00 (7) | **0,00** | −1,69 |
| 139 | `P023_prima_candela_5m` | 23 | 2182 | −0,80 | 0,00 | 0,00 (7) | **0,00** | −2,19 |
| 140 | `P047_prima_candela_gamma` | 47 | 2264 | −0,76 | 0,00 | 0,00 (8) | **0,00** | −2,20 |
| 141 | `P072_SPY` | 72 | 2245 | −2,13 | 0,00 | 0,00 (7) | **0,00** | −2,58 |
| 142 | `P039_emissione` | 39 | 1992 | −0,61 | 0,00 | 0,00 (7) | **0,00** | −1,77 |
| 143 | `P059_condor` | 59 | 2261 | −0,40 | 0,00 | 0,00 (7) | **0,00** | −1,34 |
| 144 | `P017_SPY_5m` | 17 | 2264 | −0,53 | 0,00 | 0,00 (8) | **0,00** | −1,80 |
| 145 | `P017_SPY_15m` | 17 | 2264 | −0,73 | 0,00 | 0,00 (8) | **0,00** | −2,19 |
| 146 | `P001_QQQ` | 1 | 2264 | −0,69 | 0,00 | 0,00 (8) | **0,00** | −2,07 |
| 147 | `P068_indici_A_miscela` | 68 | 2054 | −1,21 | 0,00 | 0,00 (7) | **0,00** | −2,70 |
| 148 | `P035_miscela` | 35 | 2054 | −1,84 | 0,00 | 0,00 (7) | **0,00** | −3,22 |
| 149 | `P070_lotteria` | 70 | 2245 | −0,52 | 0,00 | 0,00 (7) | **0,00** | −1,72 |
| 150 | `P056_aziende_legate` | 56 | 2012 | −0,62 | 0,00 | 0,00 (7) | **0,00** | −1,92 |
| 151 | `P072_SPY_miscela` | 72 | 2054 | −1,46 | 0,00 | 0,00 (7) | **0,00** | −1,94 |
| 152 | `BANCO_I136` | banco I136 | 2245 | −0,49 | 0,00 | 0,00 (7) | **0,00** | −1,71 |
| 153 | `P043_carry` | 43 | 2245 | −0,65 | 0,00 | 0,00 (7) | **0,00** | −2,06 |
| 154 | `P021_notizie_limite` | 21 | 2262 | −1,17 | 0,00 | 0,00 (7) | **0,00** | −3,05 |
| 155 | `BANCO_I13` | banco I13 | 2245 | −0,73 | 0,00 | 0,00 (7) | **0,00** | −2,29 |
| 156 | `BANCO_I96` | banco I96 | 2225 | −0,72 | 0,00 | 0,00 (7) | **0,00** | −2,26 |
| 157 | `P046_dimissioni` | 46 | 2264 | −0,42 | 0,00 | 0,00 (8) | **0,00** | −1,36 |
| 158 | `P035_azioni_in_gioco` | 35 | 2250 | −5,71 | 0,00 | 0,00 (7) | **0,00** | −5,72 |
| 159 | `P041_lazy_prices` | 41 | 1992 | −0,80 | 0,00 | 0,00 (7) | **0,00** | −2,49 |
| 160 | `P038_stagionalita` | 38 | 1992 | −1,12 | 0,00 | 0,00 (7) | **0,00** | −3,07 |
| 161 | `P065_fondi_esteri` | 65 | 2064 | −1,88 | 0,00 | 0,00 (7) | **0,00** | −4,64 |
| 162 | `BANCO_I155` | banco I155 | 2203 | −0,89 | 0,00 | 0,00 (7) | **0,00** | −2,81 |
| 163 | `P001_SPY` | 1 | 2264 | −1,04 | 0,00 | 0,00 (8) | **0,00** | −3,24 |
| 164 | `P023_zona_di_rumore` | 23 | 2182 | −0,81 | 0,00 | 0,00 (7) | **0,00** | −2,86 |
| 165 | `P030_premio_comunicato` | 30 | 2012 | −1,32 | 0,00 | 0,00 (7) | **0,00** | −3,83 |
| 166 | `P068_indici_A` | 68 | 2245 | −6,72 | 0,00 | 0,00 (7) | **0,00** | −6,18 |
| 167 | `P034_deriva_piccole` | 34 | 2225 | −1,32 | 0,00 | 0,00 (7) | **0,00** | −4,11 |
| 168 | `P024_A` | 24 | 1740 | −1,32 | 0,00 | 0,00 (7) | **0,00** | −3,98 |
| 169 | `P028_tono_piccole` | 28 | 2225 | −1,43 | 0,00 | 0,00 (7) | **0,00** | −4,36 |
| 170 | `P023_ultima_mezzora` | 23 | 2182 | −3,66 | 0,00 | 0,00 (7) | **0,00** | −9,67 |
| 171 | `P055_mese_del_dividendo` | 55 | 2012 | −1,34 | 0,00 | 0,00 (7) | **0,00** | −4,33 |
| 172 | `P022_QQQ` | 22 | 2264 | −3,09 | 0,00 | 0,00 (8) | **0,00** | −8,04 |
| 173 | `P036_dirigenti_subito` | 36 | 2264 | −1,18 | 0,00 | 0,00 (8) | **0,00** | −3,95 |
| 174 | `P023_inversione` | 23 | 2182 | −5,85 | 0,00 | 0,00 (7) | **0,00** | −11,27 |
| 175 | `P028_tono_grandi` | 28 | 2245 | −1,78 | 0,00 | 0,00 (7) | **0,00** | −5,42 |
| 176 | `P068b_MS_B` | 68b | 2245 | −4,02 | 0,00 | 0,00 (7) | **0,00** | −12,70 |
| 177 | `P068b_MS_A` | 68b | 2245 | −3,36 | 0,00 | 0,00 (7) | **0,00** | −9,34 |
| 178 | `P032_poco_vendute` | 32 | 1740 | −2,11 | 0,00 | 0,00 (7) | **0,00** | −6,61 |
| 179 | `P072_QQQ` | 72 | 2245 | −1,97 | 0,00 | 0,00 (7) | **0,00** | −6,77 |
| 180 | `P022_SPY` | 22 | 2264 | −4,42 | 0,00 | 0,00 (8) | **0,00** | −12,55 |
| 181 | `P068_azioni_B_miscela` | 68 | 2054 | −0,51 | 0,00 | 0,00 (7) | **0,00** | −1,22 |
| 182 | `BANCO_I128` | banco I128 | 2245 | −11,91 | 0,00 | 0,00 (7) | **0,00** | −8,32 |
| 183 | `P068_indici_B` | 68 | 2245 | −6,72 | 0,00 | 0,00 (7) | **0,00** | −18,42 |
| 184 | `P068_azioni_B` | 68 | 2182 | −0,56 | 0,00 | 0,00 (7) | **0,00** | −1,37 |

