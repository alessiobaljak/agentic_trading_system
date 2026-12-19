# Risultati della prova 274 (regole di mezzanotte su G1)

## Riepilogo
Regola scelta sul solo 2021: **S4_50 azione b** (Bitcoin sopra la media dei 50 giorni: lato venduto a zero). Esito secondo i 5 punti scritti prima: **non promettente** (0 punti su 5).
Nel 2021 la regola fa +2.715% contro +336% di G1, ma nel 2022-2024 fa +348% contro +292% di G1 con Sharpe più basso (1,05 contro 1,46), perdite quasi doppie e una discesa molto più profonda (-74% contro -46%). Il 2022 è negativo (-44%). Controlli: base uguale a `base_G1.csv.gz` (differenza 0), segnali senza il giorno k (59 giorni controllati, nessuna differenza). Non giudico la credibilità.

## La prova come è scritta e scala di tempo
Regole: `DUECENTOSETTANTAQUATTRESIMA.md` (commit 9d99e14) più «Chiuso prima del calcolo» e `verifica_duecentosettantaquattresima.md` (commit 95288c1), citati senza riformularli. 19 segnali x 3 azioni = 57 regole su G1 al 300% con stop del conto vero, 4 gennaio 2021 - 29 dicembre 2024 (1.456 giorni), scala giornaliera con candele a 1 ora, seme 274. Solo periodo di sviluppo.

## Implementazione
`research/programma7/duecentosettantaquattresima.py` (motore copiato dalla 257, file della 257 non toccato; una corsa continua per regola dal 2021 al 2024). Commit: il codice non è ancora committato (la sessione principale lo commette); i registri riportano il commit di partenza 95288c1 o successivo.

## Varianti provate
57 regole, tutte eseguite, 0 errori. Registro: `research/trials/duecentosettantaquattresima.csv` (57 regole + controllo base + riferimento senza regola + riga di scelta = 60 righe). Serie: `risultati_duecentosettantaquattresima/giorni_<segnale>_<azione>.csv.gz`. Scelta: `scelta_2021.json` (scritto prima delle misure 2022-2024; la corsa è unica, quindi il 2022-2024 esisteva già come numeri ma non è stato calcolato né guardato prima).

## Risultati
G1 senza regola: 2021 +336%, 2022 +50%, 2023 +7%, 2024 +144%; 2021-2024 +1.610%; 2022-2024 +292%, Sharpe 1,46, somma perdite 6,47 su 514 giorni in perdita; discesa con chiusure orarie -45,9%; costo medio 0,026 punti al giorno.

Regola scelta, i 5 punti uno per uno:
1. Rendimento 2022-2024 più alto di G1 e in almeno 2 anni su 3: **no**. +348% contro +292% (sì), ma meglio solo in 1 anno su 3 (2023: +364% contro +7%; 2022: -44% contro +50%; 2024: +72% contro +144%).
2. Sharpe 2022-2024 non più basso: **no** (1,05 contro 1,46).
3. Somma delle perdite più piccola: **no** (13,12 su 505 giorni contro 6,47 su 514).
4. Discesa non più profonda di 3 punti: **no** (-74,1% contro -45,9%).
5. Esame in vigore 2021-2024 senza anni negativi: **no**. Non promettente: 2022 negativo; t robusto 2,75 sotto 3; probabilità che non sia fortuna 0,53 sotto 0,80 (145 settimane efficaci; N = 245 famiglie del mazzo intero; quante famiglie formino le 57 da sole non l'ho calcolato).
Accanto: 2021-2024 +12.512%, Sharpe 1,86; differenza settimanale contro G1 2021-2024 media +1,75 punti, t 1,56; 2022-2024 media +0,56 punti, t 0,56. 10 scatti di stop. Giorni accesi 215/83/248/244 (2021/22/23/24).

## Le 5 migliori del 2021 con i numeri del 2022-2024
| regola | comp. 2021 | comp. 2022-24 | Sharpe 22-24 | somma perdite | anni 2022/23/24 | discesa 21-24 |
|---|---|---|---|---|---|---|
| S4_50_b | +27,15 | +3,48 | 1,05 | 13,12 | -0,44/+3,64/+0,72 | -0,74 |
| S2_0_b | +17,46 | +1,59 | 0,80 | 13,22 | -0,15/+0,40/+1,18 | -0,61 |
| S4_100_b | +16,60 | +0,66 | 0,59 | 12,77 | -0,07/+0,50/+0,19 | -0,66 |
| S2_3_b | +15,73 | +1,90 | 0,92 | 9,54 | -0,26/+1,23/+0,76 | -0,54 |
| S4_50_a | +13,30 | +3,64 | 1,41 | 7,66 | 0,00/+1,43/+0,91 | -0,46 |
(G1: 2021 +3,36; 2022-24 +2,92, Sharpe 1,46, perdite 6,47.) La classifica del 2021 non regge fuori: nessuna delle 5 ha lo Sharpe di G1 né perdite più piccole, 4 su 5 con il 2022 negativo.

## Tabella delle 57 regole
Colonne: rendimento 2021, 2022, 2023, 2024 (composto, 1 = +100%); giorni accesi 2021/22/23/24; composto 2022-24; Sharpe 2022-24; somma perdite 2022-24; discesa 2021-24; t della differenza settimanale contro G1 (2021-2024).
| regola | 2021 | 2022 | 2023 | 2024 | giorni accesi | comp. 22-24 | Sharpe 22-24 | perdite 22-24 | discesa | t diff |
|---|---|---|---|---|---|---|---|---|---|---|
| S1_0_a | +2.19 | -0.43 | +0.18 | +0.71 | 184/168/182/195 | +0.16 | 0.34 | 8.75 | -0.65 | -1.2 |
| S1_0_b | +1.79 | -0.83 | +0.20 | -0.04 | 184/168/182/195 | -0.81 | -0.36 | 13.89 | -0.94 | -1.1 |
| S1_0_c | +1.95 | +0.14 | -0.08 | +0.65 | 184/168/182/195 | +0.73 | 0.79 | 5.15 | -0.41 | -3.7 |
| S1_1_a | +4.84 | -0.14 | +0.08 | +0.81 | 139/108/104/123 | +0.67 | 0.61 | 7.90 | -0.60 | -0.4 |
| S1_1_b | +4.53 | -0.56 | -0.02 | -0.03 | 139/108/104/123 | -0.59 | -0.08 | 11.54 | -0.90 | -0.6 |
| S1_1_c | +2.10 | +0.19 | -0.11 | +0.78 | 139/108/104/123 | +0.88 | 0.85 | 5.71 | -0.47 | -4.0 |
| S1_2_a | +8.14 | -0.25 | -0.21 | +1.38 | 108/65/56/78 | +0.40 | 0.48 | 7.70 | -0.70 | -0.1 |
| S1_2_b | +11.19 | -0.51 | -0.24 | +0.94 | 108/65/56/78 | -0.28 | 0.07 | 9.69 | -0.86 | -0.0 |
| S1_2_c | +2.49 | +0.18 | -0.09 | +0.94 | 108/65/56/78 | +1.09 | 0.93 | 6.07 | -0.48 | -4.0 |
| S1_3_a | +7.03 | -0.09 | -0.09 | +1.51 | 76/40/34/49 | +1.10 | 0.82 | 7.19 | -0.50 | 0.3 |
| S1_3_b | +10.82 | -0.23 | -0.14 | +1.13 | 76/40/34/49 | +0.42 | 0.49 | 8.28 | -0.64 | 0.4 |
| S1_3_c | +2.64 | +0.27 | +0.00 | +1.02 | 76/40/34/49 | +1.57 | 1.12 | 6.22 | -0.45 | -3.3 |
| S2_0_a | +9.70 | +0.21 | +0.36 | +1.70 | 185/175/203/200 | +3.44 | 1.36 | 7.90 | -0.40 | 1.3 |
| S2_0_b | +17.46 | -0.15 | +0.40 | +1.18 | 185/175/203/200 | +1.59 | 0.80 | 13.22 | -0.61 | 1.1 |
| S2_0_c | +1.90 | +0.22 | +0.07 | +0.67 | 185/175/203/200 | +1.19 | 1.13 | 4.81 | -0.35 | -2.6 |
| S2_3_a | +6.43 | +0.06 | +0.59 | +1.47 | 139/76/67/108 | +3.16 | 1.41 | 7.15 | -0.45 | 0.8 |
| S2_3_b | +15.73 | -0.26 | +1.23 | +0.76 | 139/76/67/108 | +1.90 | 0.92 | 9.54 | -0.54 | 1.1 |
| S2_3_c | +1.99 | +0.33 | +0.10 | +0.82 | 139/76/67/108 | +1.66 | 1.21 | 5.75 | -0.44 | -3.0 |
| S2_6_a | +5.77 | +0.44 | +0.34 | +1.52 | 75/32/34/46 | +3.83 | 1.59 | 6.67 | -0.39 | 1.3 |
| S2_6_b | +8.54 | +0.34 | +0.62 | +1.45 | 75/32/34/46 | +4.31 | 1.45 | 7.64 | -0.39 | 1.3 |
| S2_6_c | +2.71 | +0.42 | +0.13 | +1.20 | 75/32/34/46 | +2.51 | 1.40 | 6.13 | -0.43 | -1.4 |
| S3_0_a | +6.36 | -0.20 | +0.87 | +0.87 | 196/154/206/208 | +1.78 | 1.01 | 8.00 | -0.55 | 0.4 |
| S3_0_b | +8.77 | -0.64 | +1.55 | -0.06 | 196/154/206/208 | -0.13 | 0.30 | 13.34 | -0.83 | 0.4 |
| S3_0_c | +1.92 | +0.42 | +0.09 | +0.77 | 196/154/206/208 | +1.74 | 1.33 | 4.81 | -0.30 | -2.2 |
| S3_5_a | +5.68 | +0.17 | +0.69 | +1.68 | 126/56/84/103 | +4.29 | 1.60 | 7.04 | -0.39 | 1.1 |
| S3_5_b | +5.71 | -0.27 | +1.50 | +1.42 | 126/56/84/103 | +3.41 | 1.16 | 9.44 | -0.70 | 0.9 |
| S3_5_c | +2.06 | +0.50 | +0.17 | +1.04 | 126/56/84/103 | +2.56 | 1.48 | 5.67 | -0.35 | -2.0 |
| S3_10_a | +4.69 | +0.21 | +0.56 | +2.30 | 73/21/47/43 | +5.21 | 1.78 | 6.72 | -0.42 | 1.4 |
| S3_10_b | +6.16 | -0.02 | +1.19 | +3.08 | 73/21/47/43 | +7.75 | 1.76 | 7.58 | -0.50 | 1.6 |
| S3_10_c | +2.66 | +0.44 | +0.12 | +1.26 | 73/21/47/43 | +2.65 | 1.45 | 6.10 | -0.37 | -1.4 |
| S4_20_a | +6.41 | -0.08 | +0.58 | +1.00 | 190/128/223/214 | +1.91 | 1.04 | 8.05 | -0.48 | 0.5 |
| S4_20_b | +9.24 | -0.54 | +0.97 | +0.36 | 190/128/223/214 | +0.23 | 0.47 | 13.36 | -0.74 | 0.5 |
| S4_20_c | +1.78 | +0.34 | +0.16 | +0.69 | 190/128/223/214 | +1.63 | 1.35 | 4.79 | -0.30 | -2.1 |
| S4_50_a | +13.30 | +0.00 | +1.43 | +0.91 | 215/83/248/244 | +3.64 | 1.41 | 7.66 | -0.46 | 1.4 |
| S4_50_b | +27.15 | -0.44 | +3.64 | +0.72 | 215/83/248/244 | +3.48 | 1.05 | 13.12 | -0.74 | 1.6 |
| S4_50_c | +2.09 | +0.49 | +0.31 | +0.78 | 215/83/248/244 | +2.47 | 1.68 | 4.53 | -0.24 | -1.3 |
| S4_100_a | +10.60 | +0.26 | +0.62 | +1.27 | 248/26/276/276 | +3.63 | 1.45 | 7.33 | -0.39 | 1.3 |
| S4_100_b | +16.60 | -0.07 | +0.50 | +0.19 | 248/26/276/276 | +0.66 | 0.59 | 12.77 | -0.66 | 0.9 |
| S4_100_c | +1.51 | +0.46 | +0.07 | +0.77 | 248/26/276/276 | +1.77 | 1.41 | 4.61 | -0.25 | -2.0 |
| S5_50_a | +1.82 | -0.29 | -0.01 | +1.79 | 195/162/186/168 | +0.94 | 0.71 | 8.43 | -0.71 | -0.7 |
| S5_50_b | +1.70 | -0.64 | -0.37 | +0.92 | 195/162/186/168 | -0.57 | -0.06 | 13.17 | -0.95 | -0.8 |
| S5_50_c | +1.70 | +0.10 | -0.14 | +0.83 | 195/162/186/168 | +0.74 | 0.79 | 5.24 | -0.39 | -3.6 |
| S5_60_a | +1.96 | -0.21 | -0.01 | +1.72 | 175/144/166/151 | +1.12 | 0.78 | 8.22 | -0.64 | -0.7 |
| S5_60_b | +2.22 | -0.63 | -0.28 | +0.75 | 175/144/166/151 | -0.53 | -0.06 | 12.52 | -0.94 | -0.7 |
| S5_60_c | +2.31 | +0.14 | -0.15 | +1.06 | 175/144/166/151 | +1.00 | 0.93 | 5.35 | -0.38 | -3.2 |
| S5_70_a | +1.87 | -0.25 | -0.12 | +1.54 | 152/131/139/134 | +0.68 | 0.61 | 8.11 | -0.72 | -1.0 |
| S5_70_b | +2.11 | -0.65 | -0.36 | +0.87 | 152/131/139/134 | -0.58 | -0.16 | 11.63 | -0.94 | -1.0 |
| S5_70_c | +2.12 | +0.12 | -0.12 | +1.04 | 152/131/139/134 | +1.02 | 0.93 | 5.51 | -0.39 | -3.5 |
| S6_0_a | +1.89 | -0.37 | -0.02 | +1.58 | 219/176/203/186 | +0.59 | 0.57 | 8.53 | -0.72 | -0.8 |
| S6_0_b | +2.71 | -0.81 | -0.24 | +0.69 | 219/176/203/186 | -0.75 | -0.26 | 13.76 | -0.96 | -0.7 |
| S6_0_c | +1.55 | +0.14 | -0.13 | +0.79 | 219/176/203/186 | +0.78 | 0.83 | 5.04 | -0.38 | -3.5 |
| S6_m2_a | +2.29 | -0.20 | +0.03 | +1.84 | 153/106/99/109 | +1.34 | 0.87 | 7.75 | -0.67 | -0.4 |
| S6_m2_b | +2.78 | -0.60 | -0.12 | +1.79 | 153/106/99/109 | -0.02 | 0.28 | 10.48 | -0.91 | -0.3 |
| S6_m2_c | +1.90 | +0.15 | -0.07 | +1.08 | 153/106/99/109 | +1.22 | 1.02 | 5.70 | -0.41 | -3.3 |
| S7_a | +6.20 | -0.50 | +0.04 | +2.65 | 168/176/177/160 | +0.89 | 0.70 | 8.35 | -0.68 | 0.1 |
| S7_b | +4.85 | -0.85 | -0.10 | +2.94 | 168/176/177/160 | -0.47 | 0.07 | 12.87 | -0.94 | -0.3 |
| S7_c | +1.74 | +0.32 | +0.01 | +1.27 | 168/176/177/160 | +2.02 | 1.36 | 5.07 | -0.32 | -2.2 |

## Variante migliore e sensibilità alle vicine
Le vicine con lo stesso segnale e azione b vanno molto peggio fuori dal 2021: S4_20_b 2022-24 +23% (Sharpe 0,47), S4_100_b +66% (Sharpe 0,59), contro +348% della scelta. S4_50_a (metà lato venduto) ha 2022-24 +364% e Sharpe 1,41 ma non è la scelta del 2021. La scelta quindi non è stabile fra le varianti vicine; il 2021 (anno di salita) premia di per sé le regole che tolgono il lato venduto.

## Anomalie e possibili errori
Nessun errore di motore o dati. Limiti: il 2022-2024 di ogni regola eredita lo stato dello stop e il massimo del 2021 (corsa unica, non è un'esperienza indipendente). Le regole che azzerano il lato venduto per molti giorni fanno rendimenti enormi nel 2021 (+2.700%) con la discesa più profonda: da leggere con cautela.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Quante famiglie formano le 57 serie da sole (il programma conta N dal mazzo intero, 245): se serve, va calcolato con `gruppi`.

## Letture delle regole che ho dovuto scegliere
Tutte come nel file di verifica, con queste scelte mie: S5 con la matrice `Ud` boolean dell'universo; S4 con media di `C[i-n..i-1]` (n valori); le 5 migliori scelte una alla volta con la stessa parità (0,001, meno giorni accesi, ordine tabella); le settimane del 2022-24 sono quelle che partono dal 3 gennaio 2022 (156); punto 5 letto come esito dell'esame PROMETTENTE e nessun anno negativo 2021-2024; punto 1 «almeno 2 anni su 3» contato come composto annuo strettamente più alto di G1.
