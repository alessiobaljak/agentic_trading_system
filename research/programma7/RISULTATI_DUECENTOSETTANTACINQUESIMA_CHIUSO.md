# Prova 275, periodo chiuso (aperto una volta per decisione del proprietario)

Dal 30 dicembre 2024 al 2026-12-13: 714 giorni, capitale riportato a 1 al 30 dicembre 2024. Programma `research/programma7/duecentosettantacinquesima_chiuso.py`, commit fdc6fec. Nessuna decisione: i numeri vanno al proprietario. T1_m e' solo da mostrare. Perdite e spese in punti percentuali del capitale (perdite: somma dei rendimenti dei giorni in perdita).

### Ordini limite al tocco (la prova)

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 714 | +322.6% | +108.9% | +163.7% | +58.4% | 2.19 | 3.18 | 1.38 | -32.4% | -439.0 | 320 | 10.4 | 0 |
| T1_s | 714 | +859.0% | +217.6% | +215.1% | +200.7% | 2.13 | 2.28 | 2.00 | -40.7% | -692.4 | 309 | 33.0 | 2 |
| T1_m (solo da mostrare) | 714 | +435.7% | +135.8% | +179.0% | +89.8% | 2.38 | 3.07 | 1.78 | -30.3% | -459.7 | 314 | 15.0 | 0 |

| differenza settimanale contro G1 | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| T1_s | +1.161 | +1.44 | 102 | 97 |
| T1_m | +0.257 | +1.49 | 102 | 108 |

### 27% a mercato

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 714 | +314.9% | +107.0% | +160.2% | +57.6% | 2.16 | 3.14 | 1.36 | -32.6% | -439.4 | 321 | 11.3 | 0 |
| T1_s | 714 | +817.6% | +210.5% | +203.1% | +199.1% | 2.09 | 2.22 | 1.99 | -40.7% | -693.4 | 312 | 35.4 | 2 |
| T1_m (solo da mostrare) | 714 | +423.8% | +133.1% | +174.1% | +88.8% | 2.36 | 3.02 | 1.77 | -30.6% | -460.3 | 314 | 16.1 | 0 |

| differenza settimanale contro G1 | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| T1_s | +1.134 | +1.41 | 102 | 97 |
| T1_m | +0.253 | +1.47 | 102 | 108 |

### Tutto a mercato

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 714 | +294.9% | +101.8% | +151.0% | +55.4% | 2.09 | 3.02 | 1.33 | -33.1% | -440.8 | 322 | 13.8 | 0 |
| T1_s | 714 | +717.4% | +192.7% | +172.8% | +195.9% | 2.00 | 2.03 | 1.97 | -41.0% | -700.3 | 317 | 41.7 | 2 |
| T1_m (solo da mostrare) | 714 | +392.7% | +126.0% | +161.5% | +86.1% | 2.28 | 2.89 | 1.74 | -31.3% | -462.7 | 313 | 19.3 | 0 |

| differenza settimanale contro G1 | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| T1_s | +1.065 | +1.34 | 102 | 99 |
| T1_m | +0.241 | +1.41 | 102 | 110 |

### Entrata alle 00:00, tutto a mercato, senza stop

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 714 | +294.9% | +101.8% | +151.0% | +55.4% | 2.09 | 3.02 | 1.33 | -30.8% | -440.8 | 322 | 13.8 | - |
| T1_s | 714 | +742.5% | +197.3% | +172.8% | +204.9% | 2.02 | 2.03 | 2.02 | -35.8% | -701.4 | 321 | 41.9 | - |
| T1_m (solo da mostrare) | 714 | +392.7% | +126.0% | +161.5% | +86.1% | 2.28 | 2.89 | 1.74 | -29.1% | -462.7 | 313 | 19.3 | - |

| differenza settimanale contro G1 | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| T1_s | +1.092 | +1.36 | 102 | 96 |
| T1_m | +0.241 | +1.41 | 102 | 110 |

### Entrata alle 01:00, tutto a mercato, senza stop

| variante | giorni | composto | guadagno annuo | 2025 | 2026 | Sharpe | Sharpe 2025 | Sharpe 2026 | discesa | perdite (somma) | giorni in perdita | spese l'anno | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 714 | +284.4% | +99.0% | +148.1% | +52.2% | 1.99 | 2.92 | 1.24 | -32.5% | -455.2 | 321 | 13.9 | - |
| T1_s | 714 | +543.6% | +159.0% | +146.3% | +156.7% | 1.81 | 1.88 | 1.74 | -36.0% | -724.8 | 323 | 41.9 | - |
| T1_m (solo da mostrare) | 714 | +360.3% | +118.2% | +156.4% | +76.4% | 2.13 | 2.79 | 1.56 | -32.0% | -479.4 | 312 | 19.3 | - |

| differenza settimanale contro G1 | media (punti) | t (settimane efficaci) | settimane | efficaci |
|---|---|---|---|---|
| T1_s | +0.826 | +1.12 | 102 | 104 |
| T1_m | +0.198 | +1.20 | 102 | 114 |

Le serie dei giorni sono in `giorni_<variante>_<esecuzione>.csv.gz` (colonne giorno, rendimento, capitale_fine_giorno). Il file completo dei numeri e' `risultati_chiuso.json`.
