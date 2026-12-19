# Prova 278, periodo chiuso (aperto una volta per decisione del proprietario)

Dal 30 dicembre 2024 al 2026-12-13: 714 giorni, capitale riportato a 1 al 30 dicembre 2024. Programma `research/programma7/duecentosettantottesima_chiuso.py`, commit 919e745. Nessuna decisione: i numeri vanno al proprietario. G11 T1_s e' la scelta del 2021; F5 T1_s e' stata scelta dal proprietario (la scelta del 2021 per F5 era T2_e, solo da mostrare, come T1_m). Perdite e spese in punti percentuali del capitale (perdite: somma dei rendimenti dei giorni in perdita).

## Ordini limite al tocco (la prova)

### G11

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G11 com'e' | 714 | +311.2% | +106.0% | +163.7% | +55.0% | 2.08 | 3.09 | 1.29 | -31.9% | -458.3 | 316 | 16.6 | 0 |
| G11 T1_s | 714 | +708.6% | +191.1% | +253.5% | +127.5% | 1.96 | 2.55 | 1.53 | -40.4% | -704.7 | 318 | 36.9 | 2 |
| G11 T1_m (solo da mostrare) | 714 | +397.1% | +127.0% | +191.0% | +69.8% | 2.24 | 3.18 | 1.47 | -30.1% | -480.1 | 312 | 20.6 | 0 |

| differenza settimanale contro G11 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| G11 T1_s | +1.029 | +1.22 | 102 | 86 |
| G11 T1_m | +0.213 | +1.35 | 102 | 113 |

### F5

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 com'e' | 714 | +242.8% | +87.7% | +95.8% | +72.9% | 1.76 | 2.16 | 1.47 | -44.7% | -496.8 | 309 | 5.6 | 1 |
| F5 T1_s | 714 | +3414.1% | +516.9% | +392.9% | +604.0% | 3.14 | 3.15 | 3.17 | -32.3% | -677.4 | 301 | 11.2 | 0 |
| F5 T1_m (solo da mostrare) | 714 | +570.3% | +164.5% | +148.9% | +165.9% | 2.53 | 2.66 | 2.43 | -33.0% | -492.9 | 311 | 6.5 | 0 |
| F5 T2_e (solo da mostrare) | 714 | +263.6% | +93.5% | +80.2% | +102.0% | 1.55 | 1.57 | 1.56 | -44.2% | -616.3 | 318 | 5.5 | 2 |

| differenza settimanale contro F5 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| F5 T1_s | +2.482 | +3.57 | 102 | 87 |
| F5 T1_m | +0.648 | +2.92 | 102 | 97 |
| F5 T2_e | +0.140 | +0.39 | 102 | 122 |

## 27% a mercato

### G11

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G11 com'e' | 714 | +297.9% | +102.6% | +157.7% | +53.4% | 2.04 | 3.02 | 1.26 | -32.5% | -459.3 | 319 | 18.3 | 0 |
| G11 T1_s | 714 | +667.5% | +183.4% | +238.4% | +125.6% | 1.92 | 2.47 | 1.52 | -40.8% | -705.8 | 318 | 39.7 | 2 |
| G11 T1_m (solo da mostrare) | 714 | +379.9% | +122.9% | +183.6% | +68.2% | 2.20 | 3.10 | 1.45 | -30.5% | -480.9 | 313 | 22.4 | 0 |

| differenza settimanale contro G11 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| G11 T1_s | +1.006 | +1.20 | 102 | 86 |
| G11 T1_m | +0.210 | +1.34 | 102 | 114 |

### F5

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 com'e' | 714 | +240.0% | +86.9% | +94.5% | +72.7% | 1.75 | 2.13 | 1.47 | -44.8% | -496.9 | 309 | 6.0 | 1 |
| F5 T1_s | 714 | +3395.4% | +515.2% | +385.9% | +610.5% | 3.14 | 3.12 | 3.19 | -32.4% | -676.7 | 302 | 11.5 | 0 |
| F5 T1_m (solo da mostrare) | 714 | +565.5% | +163.5% | +146.8% | +166.4% | 2.52 | 2.63 | 2.44 | -33.1% | -492.9 | 312 | 6.8 | 0 |
| F5 T2_e (solo da mostrare) | 714 | +262.0% | +93.0% | +79.8% | +101.7% | 1.54 | 1.56 | 1.56 | -44.3% | -616.2 | 318 | 6.0 | 2 |

| differenza settimanale contro F5 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| F5 T1_s | +2.484 | +3.58 | 102 | 87 |
| F5 T1_m | +0.649 | +2.93 | 102 | 97 |
| F5 T2_e | +0.144 | +0.40 | 102 | 122 |

## Tutto a mercato

### G11

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G11 com'e' | 714 | +263.7% | +93.5% | +142.1% | +49.2% | 1.92 | 2.83 | 1.20 | -33.9% | -462.2 | 325 | 22.9 | 0 |
| G11 T1_s | 714 | +561.8% | +162.8% | +200.7% | +118.9% | 1.80 | 2.25 | 1.48 | -41.7% | -710.3 | 320 | 47.5 | 2 |
| G11 T1_m (solo da mostrare) | 714 | +336.0% | +112.3% | +164.4% | +63.8% | 2.08 | 2.90 | 1.39 | -31.6% | -483.3 | 315 | 27.4 | 0 |

| differenza settimanale contro G11 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| G11 T1_s | +0.938 | +1.13 | 102 | 86 |
| G11 T1_m | +0.204 | +1.31 | 102 | 115 |

### F5

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 com'e' | 714 | +232.7% | +84.9% | +91.0% | +72.2% | 1.72 | 2.08 | 1.46 | -45.0% | -497.3 | 313 | 7.1 | 1 |
| F5 T1_s | 714 | +3339.1% | +510.2% | +367.5% | +627.1% | 3.12 | 3.05 | 3.23 | -32.5% | -678.4 | 303 | 12.2 | 0 |
| F5 T1_m (solo da mostrare) | 714 | +552.6% | +160.9% | +141.2% | +167.4% | 2.50 | 2.57 | 2.45 | -33.3% | -493.8 | 314 | 7.8 | 0 |
| F5 T2_e (solo da mostrare) | 714 | +279.8% | +97.8% | +77.6% | +114.3% | 1.60 | 1.53 | 1.69 | -40.9% | -610.8 | 319 | 7.2 | 2 |

| differenza settimanale contro F5 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| F5 T1_s | +2.491 | +3.61 | 102 | 88 |
| F5 T1_m | +0.651 | +2.97 | 102 | 99 |
| F5 T2_e | +0.200 | +0.55 | 102 | 119 |

## Entrata alle 00:00, tutto a mercato, senza stop (solo G11)

### G11

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G11 com'e' | 714 | +263.7% | +93.5% | +142.1% | +49.2% | 1.92 | 2.83 | 1.20 | -31.3% | -462.2 | 325 | 22.9 | - |
| G11 T1_s | 714 | +567.6% | +163.9% | +200.7% | +120.8% | 1.81 | 2.25 | 1.49 | -36.7% | -717.0 | 322 | 47.7 | - |
| G11 T1_m (solo da mostrare) | 714 | +336.0% | +112.3% | +164.4% | +63.8% | 2.08 | 2.90 | 1.39 | -28.1% | -483.3 | 315 | 27.4 | - |

| differenza settimanale contro G11 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| G11 T1_s | +0.952 | +1.12 | 102 | 84 |
| G11 T1_m | +0.204 | +1.31 | 102 | 115 |

## Entrata alle 01:00, tutto a mercato, senza stop (solo G11)

### G11

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G11 com'e' | 714 | +259.7% | +92.4% | +142.8% | +46.5% | 1.85 | 2.75 | 1.12 | -35.0% | -482.6 | 315 | 22.9 | - |
| G11 T1_s | 714 | +407.0% | +129.3% | +162.9% | +90.9% | 1.61 | 2.05 | 1.29 | -40.3% | -737.6 | 330 | 47.7 | - |
| G11 T1_m (solo da mostrare) | 714 | +308.8% | +105.4% | +157.8% | +56.8% | 1.94 | 2.77 | 1.26 | -32.4% | -504.1 | 317 | 27.4 | - |

| differenza settimanale contro G11 com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| G11 T1_s | +0.665 | +0.86 | 102 | 94 |
| G11 T1_m | +0.147 | +0.99 | 102 | 121 |

Le serie dei giorni sono in `giorni_<strategia>_<variante>_<esecuzione>.csv.gz` (colonne giorno, rendimento, capitale_fine_giorno). Il file completo dei numeri e' `risultati_chiuso.json`, con la continuita' del motore aperto fino al 29 dicembre 2024 contro le serie dello sviluppo.
