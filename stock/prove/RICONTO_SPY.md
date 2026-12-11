# Il riconto delle prove con la regola dell'11 dicembre 2026: battere lo SPY con i soli dati dell'idea

Calcolato da `python -m stock.prove.riconto_spy` il 2026-12-11 04:31 UTC. Regola: `METODO.md`, sezione 1 (decisione del proprietario: l'asticella non cambia, ogni idea si giudica solo sui suoi dati). DTB3 di FRED dalla cache (fred/DTB3_fino_2024.csv), dal 1954-01-04 al 2024-12-31; SPY rettificato di Yahoo; tutto tagliato al 31 dicembre 2024.

## In breve

* **Serie ricontate: 234**. Passano le condizioni (1) Sharpe con i costi sopra lo SPY, (2) probabilità di battere lo SPY almeno 0,80 e (4) 60% dei trimestri: **13**, di cui 3 da sole (le altre sono la versione nella miscela).
* La condizione (3), i costi doppi sopra zero, si legge nel file dei risultati (le serie con i costi doppi non sono salvate).
* Chi passa va ai suoi dati chiusi (dal 2 gennaio 2025 al 30 settembre 2026, `METODO.md` sezione 1, punto 2).

## Che cosa vuol dire (scritto a mano dopo il calcolo, 11 dicembre 2026)

* Le serie «nella miscela» passano perché la miscela della prova 25 batte già lo SPY: sono 3/4 la miscela e 1/4 l'idea, quindi non dicono niente dell'idea da sola. Per la regola conta la serie senza «_miscela».
* **Da sole passano il punto 1 tre serie**: la prova 14 sullo SPY e sul QQQ (sempre investiti, con la leva al 148% nelle 24 ore prima della banca centrale) e la prova 61 sulle 10 azioni più scambiate con la media di 200 sedute.
* **Punto 2, i dati chiusi.** La prova 14 li ha già usati in ottobre (`P014_risultati.md`): rifatto il confronto con lo SPY oltre i contanti sui giorni dal 2 gennaio 2025 al 30 settembre 2026 (437 giorni, SPY di Yahoo, DTB3 di FRED), **sul QQQ Sharpe 0,89 contro 0,81 dello SPY: passa**; sullo SPY 0,78 contro 0,81: non passa. Attenzione: sui dati chiusi la prova 14 sul QQQ ha fatto meno del QQQ tenuto fermo (1,07 contro 1,09, Sharpe grezzi): il vantaggio sullo SPY viene dal QQQ, non dalla regola della banca centrale. La prova 61 non ha ancora i suoi dati chiusi: da calcolare. Le stesse 10 azioni tenute sempre fanno 0,99 come la regola: anche lì il vantaggio è delle 10 azioni.

## Le serie che passano (1), (2) e (4)

| serie | prova | giorni | Sharpe | SPY | **probabilità** | z | trimestri | nella miscela | risultati |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `P014_SPY` | 14 | 2264 | 0,78 | 0,73 | **0,96** | 1,80 | 74% | no | `stock/prove/P014_risultati.md` |
| `P061_M_dieci_miscela` | 61 | 2054 | 0,98 | 0,75 | **0,88** | 1,17 | 68% | sì | `stock/prove/P061_risultati.md` |
| `P061_R_dieci_miscela` | 61 | 2054 | 0,95 | 0,75 | **0,87** | 1,14 | 68% | sì | `stock/prove/P061_risultati.md` |
| `P014_QQQ` | 14 | 2264 | 0,87 | 0,73 | **0,86** | 1,08 | 68% | no | `stock/prove/P014_risultati.md` |
| `P067_miscela` | 67 | 2054 | 0,92 | 0,75 | **0,85** | 1,06 | 71% | sì | `stock/prove/P067_risultati.md` |
| `P064_miscela` | 64 | 2054 | 0,93 | 0,75 | **0,85** | 1,03 | 61% | sì | `stock/prove/P064_risultati.md` |
| `P066_miscela` | 66 | 2054 | 0,92 | 0,75 | **0,85** | 1,03 | 64% | sì | `stock/prove/P066_risultati.md` |
| `BANCO_I119_miscela` | banco I119 | 2054 | 0,93 | 0,75 | **0,84** | 1,01 | 64% | sì | `stock/prove/banco/I119_risultati.md` |
| `P037_miscela` | 37 | 2054 | 0,92 | 0,75 | **0,83** | 0,97 | 79% | sì | `stock/prove/P037_risultati.md` |
| `BANCO_I126_miscela` | banco I126 | 2054 | 0,85 | 0,75 | **0,83** | 0,96 | 75% | sì | `stock/prove/banco/I126_risultati.md` |
| `P061_M_dieci` | 61 | 2182 | 0,99 | 0,74 | **0,81** | 0,90 | 63% | no | `stock/prove/P061_risultati.md` |
| `P063_miscela` | 63 | 2054 | 0,89 | 0,75 | **0,81** | 0,88 | 61% | sì | `stock/prove/P063_risultati.md` |
| `BANCO_I71_miscela` | banco I71 | 2011 | 0,86 | 0,72 | **0,81** | 0,87 | 63% | sì | `stock/prove/banco/I71_risultati.md` |

## Tutte le serie (dalla probabilità più alta)

| # | serie | prova | giorni | Sharpe | SPY | probabilità | trimestri |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | `P014_SPY` | 14 | 2264 | 0,78 | 0,73 | 0,96 | 74% |
| 2 | `P061_M_dieci_miscela` | 61 | 2054 | 0,98 | 0,75 | 0,88 | 68% |
| 3 | `P061_R_dieci_miscela` | 61 | 2054 | 0,95 | 0,75 | 0,87 | 68% |
| 4 | `P014_QQQ` | 14 | 2264 | 0,87 | 0,73 | 0,86 | 68% |
| 5 | `P067_miscela` | 67 | 2054 | 0,92 | 0,75 | 0,85 | 71% |
| 6 | `P064_miscela` | 64 | 2054 | 0,93 | 0,75 | 0,85 | 61% |
| 7 | `P066_miscela` | 66 | 2054 | 0,92 | 0,75 | 0,85 | 64% |
| 8 | `BANCO_I119_miscela` | banco I119 | 2054 | 0,93 | 0,75 | 0,84 | 64% |
| 9 | `P037_miscela` | 37 | 2054 | 0,92 | 0,75 | 0,83 | 79% |
| 10 | `BANCO_I126_miscela` | banco I126 | 2054 | 0,85 | 0,75 | 0,83 | 75% |
| 11 | `P061_M_dieci` | 61 | 2182 | 0,99 | 0,74 | 0,81 | 63% |
| 12 | `P063_miscela` | 63 | 2054 | 0,89 | 0,75 | 0,81 | 61% |
| 13 | `BANCO_I71_miscela` | banco I71 | 2011 | 0,86 | 0,72 | 0,81 | 63% |
| 14 | `P061_S_dieci_miscela` | 61 | 2054 | 0,92 | 0,75 | 0,80 | 64% |
| 15 | `P061_S_SPY_miscela` | 61 | 2054 | 0,90 | 0,75 | 0,79 | 64% |
| 16 | `BANCO_I97_miscela` | banco I97 | 2054 | 0,88 | 0,75 | 0,79 | 61% |
| 17 | `P049_miscela` | 49 | 2054 | 0,84 | 0,75 | 0,79 | 71% |
| 18 | `P015_QQQ` | 15 | 2240 | 0,96 | 0,79 | 0,78 | 65% |
| 19 | `P025_miscela` | 25 | 2054 | 0,87 | 0,75 | 0,77 | 68% |
| 20 | `P061_R_SPY_miscela` | 61 | 2054 | 0,88 | 0,75 | 0,77 | 68% |
| 21 | `P061_M_SPY_miscela` | 61 | 2054 | 0,89 | 0,75 | 0,77 | 68% |
| 22 | `P067b_miscela` | 67b | 2054 | 0,87 | 0,75 | 0,77 | 71% |
| 23 | `BANCO_I122_miscela` | banco I122 | 1994 | 0,83 | 0,71 | 0,76 | 67% |
| 24 | `P040_miscela` | 40 | 2012 | 0,80 | 0,72 | 0,74 | 59% |
| 25 | `BANCO_I90_miscela` | banco I90 | 1993 | 0,82 | 0,71 | 0,74 | 67% |
| 26 | `P045_miscela` | 45 | 2054 | 0,85 | 0,75 | 0,73 | 61% |
| 27 | `P050_miscela` | 50 | 2054 | 0,81 | 0,75 | 0,73 | 71% |
| 28 | `BANCO_I123_miscela` | banco I123 | 2054 | 0,82 | 0,75 | 0,72 | 64% |
| 29 | `BANCO_I9_miscela` | banco I9 | 2054 | 0,83 | 0,75 | 0,72 | 64% |
| 30 | `BANCO_I95_miscela` | banco I95 | 2054 | 0,80 | 0,75 | 0,71 | 71% |
| 31 | `P061_S_dieci` | 61 | 2182 | 0,90 | 0,74 | 0,69 | 57% |
| 32 | `BANCO_I99_miscela` | banco I99 | 2054 | 0,82 | 0,75 | 0,69 | 68% |
| 33 | `P016_QQQ` | 16 | 2054 | 0,84 | 0,75 | 0,68 | 64% |
| 34 | `BANCO_I106_miscela` | banco I106 | 2054 | 0,80 | 0,75 | 0,68 | 68% |
| 35 | `P003_rimbalzo` | 3 | 2182 | 0,85 | 0,74 | 0,66 | 63% |
| 36 | `P005_QQQ` | 5 | 2012 | 0,81 | 0,72 | 0,66 | 59% |
| 37 | `P053_miscela` | 53 | 2054 | 0,82 | 0,75 | 0,66 | 68% |
| 38 | `BANCO_I146_miscela` | banco I146 | 1489 | 0,80 | 0,72 | 0,65 | 74% |
| 39 | `BANCO_I48_miscela` | banco I48 | 2054 | 0,81 | 0,75 | 0,64 | 61% |
| 40 | `BANCO_I109_miscela` | banco I109 | 2054 | 0,80 | 0,75 | 0,64 | 68% |
| 41 | `P069_miscela` | 69 | 2054 | 0,79 | 0,75 | 0,64 | 68% |
| 42 | `BANCO_I119` | banco I119 | 2253 | 0,89 | 0,79 | 0,64 | 61% |
| 43 | `P061_R_dieci` | 61 | 2182 | 0,86 | 0,74 | 0,63 | 73% |
| 44 | `P031_miscela` | 31 | 2054 | 0,81 | 0,75 | 0,63 | 64% |
| 45 | `P051_miscela` | 51 | 2054 | 0,79 | 0,75 | 0,62 | 61% |
| 46 | `BANCO_I80_miscela` | banco I80 | 2012 | 0,77 | 0,72 | 0,62 | 70% |
| 47 | `P026_miscela_nuova` | 26 | 2054 | 0,80 | 0,75 | 0,61 | 64% |
| 48 | `P062_miscela` | 62 | 2054 | 0,81 | 0,75 | 0,60 | 68% |
| 49 | `P057_miscela` | 57 | 2054 | 0,78 | 0,75 | 0,59 | 71% |
| 50 | `P060_miscela` | 60 | 1592 | 0,66 | 0,62 | 0,59 | 71% |
| 51 | `P067_sconto_fondi_chiusi` | 67 | 2245 | 0,84 | 0,77 | 0,58 | 77% |
| 52 | `P016_SPY` | 16 | 2054 | 0,77 | 0,75 | 0,57 | 64% |
| 53 | `BANCO_I13_miscela` | banco I13 | 2054 | 0,78 | 0,75 | 0,57 | 61% |
| 54 | `P039_miscela` | 39 | 1992 | 0,74 | 0,71 | 0,57 | 59% |
| 55 | `BANCO_I118_miscela` | banco I118 | 986 | 0,73 | 0,69 | 0,57 | 73% |
| 56 | `P044_miscela` | 44 | 2054 | 0,82 | 0,75 | 0,57 | 68% |
| 57 | `P015_SPY` | 15 | 2240 | 0,82 | 0,79 | 0,56 | 65% |
| 58 | `P061_M_SPY` | 61 | 2264 | 0,78 | 0,73 | 0,56 | 71% |
| 59 | `P070_miscela` | 70 | 2054 | 0,78 | 0,75 | 0,56 | 57% |
| 60 | `P043_miscela` | 43 | 2054 | 0,77 | 0,75 | 0,56 | 61% |
| 61 | `P058_miscela` | 58 | 2010 | 0,74 | 0,71 | 0,55 | 63% |
| 62 | `P002_QQQ` | 2 | 2264 | 0,79 | 0,73 | 0,55 | 71% |
| 63 | `BANCO_I94_miscela` | banco I94 | 2054 | 0,76 | 0,75 | 0,54 | 68% |
| 64 | `BANCO_I93_miscela` | banco I93 | 2054 | 0,76 | 0,75 | 0,54 | 64% |
| 65 | `BANCO_I104_miscela` | banco I104 | 2054 | 0,76 | 0,75 | 0,54 | 68% |
| 66 | `BANCO_I107_miscela` | banco I107 | 2054 | 0,76 | 0,75 | 0,54 | 68% |
| 67 | `P041_miscela` | 41 | 1992 | 0,73 | 0,71 | 0,54 | 67% |
| 68 | `P066_obbligazioni_fine_mese` | 66 | 2264 | 0,77 | 0,73 | 0,53 | 68% |
| 69 | `P033_miscela` | 33 | 2054 | 0,76 | 0,75 | 0,53 | 61% |
| 70 | `P046_miscela` | 46 | 2054 | 0,76 | 0,75 | 0,53 | 75% |
| 71 | `P055_miscela` | 55 | 2012 | 0,73 | 0,72 | 0,53 | 59% |
| 72 | `BANCO_I155_miscela` | banco I155 | 2054 | 0,76 | 0,75 | 0,52 | 64% |
| 73 | `P073_miscela` | 73 | 2054 | 0,76 | 0,75 | 0,51 | 57% |
| 74 | `P056_miscela` | 56 | 2012 | 0,72 | 0,72 | 0,51 | 59% |
| 75 | `BANCO_I127_miscela` | banco I127 | 1048 | 0,83 | 0,84 | 0,49 | 67% |
| 76 | `P061_S_SPY` | 61 | 2264 | 0,72 | 0,73 | 0,48 | 58% |
| 77 | `BANCO_I138_miscela` | banco I138 | 2054 | 0,74 | 0,75 | 0,48 | 64% |
| 78 | `P047_miscela` | 47 | 2054 | 0,74 | 0,75 | 0,47 | 61% |
| 79 | `P064_call_indice` | 64 | 2264 | 0,70 | 0,73 | 0,46 | 65% |
| 80 | `P059_miscela` | 59 | 2051 | 0,71 | 0,74 | 0,44 | 68% |
| 81 | `P028_miscela_grandi` | 28 | 2054 | 0,72 | 0,75 | 0,43 | 57% |
| 82 | `BANCO_I131_miscela` | banco I131 | 1005 | 0,63 | 0,67 | 0,42 | 45% |
| 83 | `P052_miscela` | 52 | 2054 | 0,70 | 0,75 | 0,42 | 64% |
| 84 | `BANCO_I120_miscela` | banco I120 | 2054 | 0,72 | 0,75 | 0,41 | 68% |
| 85 | `P030_miscela` | 30 | 2012 | 0,68 | 0,72 | 0,40 | 63% |
| 86 | `BANCO_I152_miscela` | banco I152 | 1761 | 0,59 | 0,64 | 0,39 | 70% |
| 87 | `BANCO_I108_miscela` | banco I108 | 1510 | 0,71 | 0,77 | 0,38 | 63% |
| 88 | `BANCO_I139_miscela` | banco I139 | 1489 | 0,67 | 0,72 | 0,37 | 68% |
| 89 | `BANCO_I141_miscela` | banco I141 | 2054 | 0,71 | 0,75 | 0,37 | 57% |
| 90 | `BANCO_I96_miscela` | banco I96 | 2054 | 0,66 | 0,75 | 0,34 | 57% |
| 91 | `BANCO_I136_miscela` | banco I136 | 2054 | 0,67 | 0,75 | 0,34 | 61% |
| 92 | `P061_R_SPY` | 61 | 2264 | 0,53 | 0,73 | 0,30 | 58% |
| 93 | `P048_miscela` | 48 | 2054 | 0,66 | 0,75 | 0,30 | 61% |
| 94 | `P052_svxy` | 52 | 2264 | 0,56 | 0,73 | 0,30 | 65% |
| 95 | `BANCO_I118` | banco I118 | 986 | 0,37 | 0,69 | 0,29 | 55% |
| 96 | `P028_miscela_piccole` | 28 | 2054 | 0,65 | 0,75 | 0,28 | 54% |
| 97 | `P009_QQQ` | 9 | 2264 | 0,50 | 0,73 | 0,26 | 65% |
| 98 | `P038_miscela` | 38 | 1992 | 0,59 | 0,71 | 0,25 | 56% |
| 99 | `P027_miscela_nuova` | 27 | 2054 | 0,65 | 0,75 | 0,25 | 68% |
| 100 | `P024_B` | 24 | 1740 | 0,55 | 0,60 | 0,25 | 74% |
| 101 | `P010_bilanci` | 10 | 2182 | 0,51 | 0,74 | 0,24 | 63% |
| 102 | `BANCO_I105_miscela` | banco I105 | 2054 | 0,64 | 0,75 | 0,23 | 61% |
| 103 | `BANCO_I126` | banco I126 | 2225 | 0,66 | 0,78 | 0,22 | 74% |
| 104 | `BANCO_I149_miscela` | banco I149 | 2054 | 0,62 | 0,75 | 0,22 | 57% |
| 105 | `P009_SPY` | 9 | 2264 | 0,46 | 0,73 | 0,21 | 68% |
| 106 | `P049_dix` | 49 | 2264 | 0,65 | 0,73 | 0,21 | 74% |
| 107 | `BANCO_I97` | banco I97 | 2246 | 0,38 | 0,79 | 0,20 | 42% |
| 108 | `P065_miscela` | 65 | 2054 | 0,60 | 0,75 | 0,20 | 57% |
| 109 | `P034_miscela` | 34 | 2054 | 0,59 | 0,75 | 0,19 | 54% |
| 110 | `P012_bassa_volatilita` | 12 | 1992 | 0,48 | 0,71 | 0,18 | 70% |
| 111 | `P037_ribilanciamento` | 37 | 2264 | 0,31 | 0,73 | 0,18 | 52% |
| 112 | `BANCO_I146` | banco I146 | 1489 | 0,19 | 0,72 | 0,18 | 63% |
| 113 | `P005_SPY` | 5 | 2012 | 0,56 | 0,72 | 0,17 | 63% |
| 114 | `P004_QQQ` | 4 | 2264 | 0,45 | 0,73 | 0,15 | 71% |
| 115 | `BANCO_I123` | banco I123 | 2259 | 0,66 | 0,77 | 0,14 | 77% |
| 116 | `P060_vendite_del_giorno` | 60 | 1592 | -0,07 | 0,62 | 0,13 | 43% |
| 117 | `P044_volatilita` | 44 | 2264 | 0,08 | 0,73 | 0,13 | 10% |
| 118 | `P007_QQQ` | 7 | 2264 | 0,21 | 0,73 | 0,12 | 52% |
| 119 | `BANCO_I106` | banco I106 | 2245 | 0,66 | 0,77 | 0,12 | 65% |
| 120 | `P017_QQQ_5m` | 17 | 2264 | 0,17 | 0,73 | 0,12 | 48% |
| 121 | `P040_dividendi` | 40 | 2012 | 0,41 | 0,72 | 0,12 | 56% |
| 122 | `BANCO_I71` | banco I71 | 2011 | 0,14 | 0,72 | 0,11 | 52% |
| 123 | `BANCO_I131` | banco I131 | 1005 | -0,22 | 0,67 | 0,11 | 0% |
| 124 | `P019_contro_dirigenti` | 19 | 2263 | 0,44 | 0,74 | 0,11 | 58% |
| 125 | `BANCO_I99` | banco I99 | 2203 | 0,40 | 0,74 | 0,11 | 35% |
| 126 | `P006_QQQ` | 6 | 2247 | 0,35 | 0,79 | 0,10 | 61% |
| 127 | `P013_momento_12_mesi` | 13 | 1992 | 0,48 | 0,71 | 0,10 | 56% |
| 128 | `BANCO_I109` | banco I109 | 2203 | 0,41 | 0,74 | 0,10 | 61% |
| 129 | `BANCO_I122` | banco I122 | 1994 | 0,07 | 0,71 | 0,10 | 48% |
| 130 | `P063_piccole_con_utili` | 63 | 2264 | 0,07 | 0,73 | 0,10 | 45% |
| 131 | `P002_SPY` | 2 | 2264 | 0,09 | 0,73 | 0,09 | 48% |
| 132 | `P006_SPY` | 6 | 2247 | 0,32 | 0,79 | 0,09 | 65% |
| 133 | `P069_paura` | 69 | 2264 | 0,43 | 0,73 | 0,08 | 55% |
| 134 | `P036_miscela` | 36 | 2054 | 0,55 | 0,75 | 0,08 | 61% |
| 135 | `BANCO_I139` | banco I139 | 1489 | 0,41 | 0,72 | 0,08 | 53% |
| 136 | `P004_SPY` | 4 | 2264 | 0,37 | 0,73 | 0,08 | 65% |
| 137 | `P057_rimbalzo_senza_notizie` | 57 | 2245 | 0,49 | 0,77 | 0,08 | 58% |
| 138 | `P011_rimbalzo_500` | 11 | 2254 | 0,44 | 0,79 | 0,07 | 65% |
| 139 | `BANCO_I95` | banco I95 | 2245 | 0,45 | 0,77 | 0,07 | 35% |
| 140 | `BANCO_I107` | banco I107 | 2245 | 0,42 | 0,77 | 0,06 | 58% |
| 141 | `P062_silenzio_analisti` | 62 | 2228 | 0,03 | 0,78 | 0,06 | 45% |
| 142 | `BANCO_I9` | banco I9 | 2264 | 0,31 | 0,73 | 0,06 | 68% |
| 143 | `P050_incertezza` | 50 | 2264 | 0,58 | 0,73 | 0,05 | 74% |
| 144 | `BANCO_I93` | banco I93 | 2245 | 0,33 | 0,77 | 0,05 | 65% |
| 145 | `BANCO_I127` | banco I127 | 1048 | -0,37 | 0,84 | 0,05 | 42% |
| 146 | `BANCO_I152` | banco I152 | 1761 | -0,01 | 0,64 | 0,04 | 17% |
| 147 | `P027_dirigenti_piccole` | 27 | 2243 | 0,37 | 0,78 | 0,03 | 65% |
| 148 | `P067b_sconto_coperto` | 67b | 2245 | -0,07 | 0,77 | 0,03 | 52% |
| 149 | `P045_ultima_mezzora_gamma` | 45 | 2264 | -0,09 | 0,73 | 0,03 | 29% |
| 150 | `P007_SPY` | 7 | 2264 | -0,12 | 0,73 | 0,03 | 39% |
| 151 | `P017_QQQ_15m` | 17 | 2264 | -0,18 | 0,73 | 0,03 | 48% |
| 152 | `BANCO_I141` | banco I141 | 2225 | 0,41 | 0,78 | 0,03 | 52% |
| 153 | `P073_perdenti_fine_mese` | 73 | 2263 | -0,21 | 0,74 | 0,03 | 52% |
| 154 | `BANCO_I90` | banco I90 | 1993 | -0,28 | 0,71 | 0,03 | 22% |
| 155 | `P026_tendenza_classi` | 26 | 2245 | -0,00 | 0,77 | 0,02 | 58% |
| 156 | `BANCO_I80` | banco I80 | 2012 | -0,23 | 0,72 | 0,02 | 41% |
| 157 | `P058_conti_in_ritardo` | 58 | 2010 | -0,30 | 0,71 | 0,02 | 52% |
| 158 | `P054_ciclo` | 54 | 2264 | 0,25 | 0,73 | 0,02 | 71% |
| 159 | `P031_redditivita` | 31 | 2139 | -0,31 | 0,74 | 0,02 | 47% |
| 160 | `P053_analisti` | 53 | 2264 | -0,25 | 0,73 | 0,02 | 42% |
| 161 | `P018_dirigenti` | 18 | 2261 | 0,32 | 0,75 | 0,02 | 61% |
| 162 | `BANCO_I94` | banco I94 | 2245 | 0,50 | 0,77 | 0,01 | 58% |
| 163 | `P032_miscela` | 32 | 1740 | 0,10 | 0,60 | 0,01 | 52% |
| 164 | `P033_momento_settori` | 33 | 2245 | -0,31 | 0,77 | 0,01 | 45% |
| 165 | `P029_notizie_cattive_visto` | 29 | 2225 | -0,32 | 0,78 | 0,01 | 42% |
| 166 | `P070_lotteria` | 70 | 2245 | -0,52 | 0,77 | 0,01 | 35% |
| 167 | `BANCO_I108` | banco I108 | 1510 | -0,64 | 0,77 | 0,01 | 26% |
| 168 | `P046_dimissioni` | 46 | 2264 | -0,42 | 0,73 | 0,01 | 39% |
| 169 | `BANCO_I104` | banco I104 | 2260 | -0,10 | 0,76 | 0,01 | 32% |
| 170 | `P056_aziende_legate` | 56 | 2012 | -0,62 | 0,72 | 0,01 | 26% |
| 171 | `BANCO_I105` | banco I105 | 2225 | 0,09 | 0,78 | 0,01 | 55% |
| 172 | `P039_emissione` | 39 | 1992 | -0,61 | 0,71 | 0,00 | 22% |
| 173 | `P068_azioni_B_miscela` | 68 | 2054 | -0,51 | 0,75 | 0,00 | 39% |
| 174 | `BANCO_I136` | banco I136 | 2245 | -0,49 | 0,77 | 0,00 | 42% |
| 175 | `BANCO_I138` | banco I138 | 2245 | -0,32 | 0,77 | 0,00 | 39% |
| 176 | `P068_azioni_B` | 68 | 2182 | -0,56 | 0,74 | 0,00 | 20% |
| 177 | `P020_notizie` | 20 | 2262 | -0,54 | 0,74 | 0,00 | 39% |
| 178 | `P059_condor` | 59 | 2261 | -0,40 | 0,73 | 0,00 | 42% |
| 179 | `P017_SPY_5m` | 17 | 2264 | -0,53 | 0,73 | 0,00 | 29% |
| 180 | `P023_prima_candela_15m` | 23 | 2182 | -0,62 | 0,74 | 0,00 | 40% |
| 181 | `P051_acquisizioni` | 51 | 2264 | -0,15 | 0,73 | 0,00 | 48% |
| 182 | `BANCO_I96` | banco I96 | 2225 | -0,72 | 0,78 | 0,00 | 26% |
| 183 | `BANCO_I120` | banco I120 | 2225 | 0,31 | 0,78 | 0,00 | 65% |
| 184 | `P001_QQQ` | 1 | 2264 | -0,69 | 0,73 | 0,00 | 35% |
| 185 | `BANCO_I13` | banco I13 | 2245 | -0,73 | 0,77 | 0,00 | 32% |
| 186 | `P017_SPY_15m` | 17 | 2264 | -0,73 | 0,73 | 0,00 | 42% |
| 187 | `P023_prima_candela_5m` | 23 | 2182 | -0,80 | 0,74 | 0,00 | 33% |
| 188 | `P048_scadenza` | 48 | 2264 | -0,35 | 0,73 | 0,00 | 55% |
| 189 | `P023_zona_di_rumore` | 23 | 2182 | -0,81 | 0,74 | 0,00 | 37% |
| 190 | `P041_lazy_prices` | 41 | 1992 | -0,80 | 0,71 | 0,00 | 26% |
| 191 | `BANCO_I155` | banco I155 | 2203 | -0,89 | 0,74 | 0,00 | 29% |
| 192 | `P047_prima_candela_gamma` | 47 | 2264 | -0,76 | 0,73 | 0,00 | 23% |
| 193 | `P008_usciti` | 8 | 2182 | -0,58 | 0,74 | 0,00 | 33% |
| 194 | `P068_indici_B_miscela` | 68 | 2054 | 0,19 | 0,75 | 0,00 | 46% |
| 195 | `P038_stagionalita` | 38 | 1992 | -1,12 | 0,71 | 0,00 | 19% |
| 196 | `P001_SPY` | 1 | 2264 | -1,04 | 0,73 | 0,00 | 29% |
| 197 | `P072_QQQ_miscela` | 72 | 2054 | -0,14 | 0,75 | 0,00 | 46% |
| 198 | `P043_carry` | 43 | 2245 | -0,65 | 0,77 | 0,00 | 26% |
| 199 | `P030_premio_comunicato` | 30 | 2012 | -1,32 | 0,72 | 0,00 | 26% |
| 200 | `P024_A` | 24 | 1740 | -1,32 | 0,60 | 0,00 | 17% |
| 201 | `P021_notizie_limite` | 21 | 2262 | -1,17 | 0,74 | 0,00 | 29% |
| 202 | `P032_poco_vendute` | 32 | 1740 | -2,11 | 0,60 | 0,00 | 0% |
| 203 | `P028_tono_piccole` | 28 | 2225 | -1,43 | 0,78 | 0,00 | 26% |
| 204 | `P028_tono_grandi` | 28 | 2245 | -1,78 | 0,77 | 0,00 | 13% |
| 205 | `P034_deriva_piccole` | 34 | 2225 | -1,32 | 0,78 | 0,00 | 19% |
| 206 | `P068b_MS_B_miscela` | 68b | 2054 | -0,08 | 0,75 | 0,00 | 46% |
| 207 | `BANCO_I48` | banco I48 | 2263 | -1,65 | 0,74 | 0,00 | 10% |
| 208 | `P068b_MS_A_miscela` | 68b | 2054 | -0,18 | 0,75 | 0,00 | 50% |
| 209 | `P036_dirigenti_subito` | 36 | 2264 | -1,18 | 0,73 | 0,00 | 16% |
| 210 | `P065_fondi_esteri` | 65 | 2064 | -1,88 | 0,75 | 0,00 | 14% |
| 211 | `P071_QQQ_miscela` | 71 | 2054 | -1,21 | 0,75 | 0,00 | 54% |
| 212 | `P068_azioni_A_miscela` | 68 | 2054 | -1,20 | 0,75 | 0,00 | 54% |
| 213 | `P071_SPY_miscela` | 71 | 2054 | -1,22 | 0,75 | 0,00 | 54% |
| 214 | `P072_QQQ` | 72 | 2245 | -1,97 | 0,77 | 0,00 | 16% |
| 215 | `P068_azioni_A` | 68 | 2182 | -2,08 | 0,74 | 0,00 | 37% |
| 216 | `P055_mese_del_dividendo` | 55 | 2012 | -1,34 | 0,72 | 0,00 | 11% |
| 217 | `P072_SPY_miscela` | 72 | 2054 | -1,46 | 0,75 | 0,00 | 36% |
| 218 | `P071_QQQ` | 71 | 2245 | -2,15 | 0,77 | 0,00 | 0% |
| 219 | `P071_SPY` | 71 | 2245 | -2,18 | 0,77 | 0,00 | 0% |
| 220 | `P072_SPY` | 72 | 2245 | -2,13 | 0,77 | 0,00 | 3% |
| 221 | `BANCO_I128_miscela` | banco I128 | 2054 | -0,60 | 0,75 | 0,00 | 50% |
| 222 | `P022_QQQ` | 22 | 2264 | -3,09 | 0,73 | 0,00 | 6% |
| 223 | `P022_SPY` | 22 | 2264 | -4,42 | 0,73 | 0,00 | 0% |
| 224 | `BANCO_I149` | banco I149 | 2246 | -4,34 | 0,79 | 0,00 | 0% |
| 225 | `BANCO_I128` | banco I128 | 2245 | -11,91 | 0,77 | 0,00 | 0% |
| 226 | `P035_miscela` | 35 | 2054 | -1,84 | 0,75 | 0,00 | 50% |
| 227 | `P023_ultima_mezzora` | 23 | 2182 | -3,66 | 0,74 | 0,00 | 3% |
| 228 | `P023_inversione` | 23 | 2182 | -5,85 | 0,74 | 0,00 | 13% |
| 229 | `P035_azioni_in_gioco` | 35 | 2250 | -5,71 | 0,78 | 0,00 | 0% |
| 230 | `P068_indici_A_miscela` | 68 | 2054 | -1,21 | 0,75 | 0,00 | 36% |
| 231 | `P068b_MS_A` | 68b | 2245 | -3,36 | 0,77 | 0,00 | 10% |
| 232 | `P068_indici_B` | 68 | 2245 | -6,72 | 0,77 | 0,00 | 0% |
| 233 | `P068_indici_A` | 68 | 2245 | -6,72 | 0,77 | 0,00 | 0% |
| 234 | `P068b_MS_B` | 68b | 2245 | -4,02 | 0,77 | 0,00 | 6% |
