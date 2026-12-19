# Prova 277 - risultati (periodo di sviluppo, fino al 29 dicembre 2024)

Esecuzione del 19 dicembre 2026, codice `research/programma7/duecentosettantasettesima.py`, regole commit 7e2b66c, seme 277. Non giudico la credibilità.

## Riepilogo
* I due controlli del motore passano: T1_s a 0 con il ripiego ×62,971 contro ×62,968 della 275 (0,00%), stop 19738 negli stessi giorni; T1_m ×24,988 contro ×24,987, stop 19739. Segni della tendenza dalle ore diversi da quelli del pannello a 0: 3 monete-giorno su 134.414.
* Esito secondo l'esame scritto prima, parte A: **nessuna delle 48 ore passa per nessuno dei due filtri** (nessuna ha il t della differenza contro il proprio H0 da 3, anzi nessuna oltre 1,0 in positivo). T3 e T6 non passano per nessuno dei due (T1_s: Sharpe sotto H0 e discesa più profonda; T1_m: Sharpe, discesa e composto ok, ma l'esame in vigore dà «non promettente», anche per il suo H0). Quindi: **non promettente**.
* Il filtro vale a quasi tutte le ore contro G1 alla stessa ora (T1_s +0,4/+1,0 punti a settimana, t da 1,5 a 2,8; T1_m +0,1/+0,2, t da 1,0 a 2,7): non è un vantaggio solo delle 00:00, ma l'ora 0 non è peggiore delle altre.
* Parte B: entrare in ritardo costa: T1_s perde 0,03-0,05 punti al giorno già a h = 1 (da ×36,2 a ×21,7) e T1_m 0,01-0,03; G1 quasi niente (×14,8 a ×13,9). Il vantaggio di T1_s su G1 si dimezza da 0,073 a 0,043 punti al giorno a h = 1.
* 52 varianti registrate, 0 errori. Conto dell'esame: 631 serie, 245 famiglie (come nella 276).

## La prova come è scritta e scala di tempo
Citata, non riformulata: `research/programma7/DUECENTOSETTANTASETTESIMA.md` (sezioni «Le varianti», «La tendenza all'ora h», «Quando passa», «Chiuso prima del calcolo») e `verifica_duecentosettantasettesima.md` (14 proposte accettate). Scala: giornaliera con candele a 1 ora, decisione e ribilancio all'ora h UTC; G1 al 300% (m = 1,5), stop del conto vero (0,65), periodo di sviluppo 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni, 208 settimane).

## Implementazione
`research/programma7/duecentosettantasettesima.py` (non committato da me: lo committa la sessione principale). Importa dalla 276 `contesto`, `simula`, `valori_00`, `metriche`, `tdiff` (senza toccarla) e dalla 275 `pesi_sm`, `tendenze`, `contesto`. Copia `periodi_ora` della 276 con la sola aggiunta del filtro (`pesi_sm(W0, sig, tendenza_oraria, modo)` prima del ×1,5). Parte B copiata da `parte_orario` della revisione. Solo `vault.pannello_sviluppo` e `vault.ore_sviluppo`; `controlla_serie` su ogni serie salvata.

## Varianti provate
52 (T1_s e T1_m × H0..H23, T3, T6), nessun errore. B: 27 serie, 9 righe di confronto con la revisione, non variante. Registro: `research/trials/duecentosettantasettesima.csv` (139 righe: ogni variante A ha una riga di misure subito dopo il calcolo e una riga di fine corsa con i criteri e l'esame; i controlli del motore compaiono due volte perché ho lanciato una prova dei soli controlli prima della corsa intera; le 27 righe B `B_<strategia>_<h>`).

## Risultati
Colonne: composto 2021-2024 (×, 1 = 0%), Sharpe 365, discesa con chiusure orarie, stop, differenza contro il proprio H0 (punti a settimana, t con settimane efficaci), differenza contro G1 alla stessa ora della 276 (punti a settimana, t), esito dell'esame, anni (composto 2021/22/23/24), criteri (p1 p2 p3 p4 per le ore; c1 c2 c3 c4 per T3 e T6).


### Curva delle 24 ore, T1_s

| variante | composto | Sharpe | discesa | stop | contro H0 | contro G1 stessa ora | esame | anni | criteri |
|---|---|---|---|---|---|---|---|---|---|
| T1_s_H0 | ×71.8 | 2.30 | -36% | 1 | - | +0.77 / t 2.7 | PROMETTENTE | +499%/+96%/+66%/+267% | - |
| T1_s_H1 | ×46.4 | 1.92 | -57% | 3 | -0.17 / t -0.9 | +0.64 / t 2.0 | NON PROMETTENTE | +576%/+41%/+48%/+229% | 0000 |
| T1_s_H2 | ×62.3 | 1.95 | -56% | 2 | -0.01 / t -0.0 | +0.80 / t 2.2 | NON PROMETTENTE | +654%/+61%/+43%/+260% | 0000 |
| T1_s_H3 | ×37.7 | 1.90 | -56% | 2 | -0.31 / t -1.3 | +0.50 / t 1.5 | NON PROMETTENTE | +566%/+33%/+20%/+253% | 0000 |
| T1_s_H4 | ×36.6 | 1.92 | -56% | 3 | -0.35 / t -1.6 | +0.47 / t 1.6 | NON PROMETTENTE | +475%/+37%/+27%/+264% | 0000 |
| T1_s_H5 | ×51.0 | 1.93 | -58% | 2 | -0.17 / t -0.7 | +0.66 / t 2.1 | NON PROMETTENTE | +491%/+71%/+32%/+282% | 0000 |
| T1_s_H6 | ×60.4 | 2.03 | -58% | 2 | -0.07 / t -0.3 | +0.74 / t 2.2 | PROMETTENTE | +522%/+56%/+72%/+263% | 0001 |
| T1_s_H7 | ×76.2 | 2.05 | -55% | 1 | +0.07 / t 0.3 | +0.94 / t 2.5 | PROMETTENTE | +558%/+84%/+81%/+249% | 0001 |
| T1_s_H8 | ×65.8 | 2.05 | -57% | 2 | -0.00 / t -0.0 | +0.73 / t 2.2 | PROMETTENTE | +600%/+76%/+37%/+292% | 0001 |
| T1_s_H9 | ×47.5 | 1.91 | -52% | 3 | -0.15 / t -0.5 | +0.58 / t 1.7 | NON PROMETTENTE | +447%/+103%/-1%/+334% | 0000 |
| T1_s_H10 | ×46.3 | 1.88 | -58% | 2 | -0.15 / t -0.5 | +0.57 / t 1.6 | NON PROMETTENTE | +496%/+110%/+20%/+208% | 0000 |
| T1_s_H11 | ×46.1 | 1.96 | -65% | 3 | -0.17 / t -0.5 | +0.58 / t 1.8 | NON PROMETTENTE | +600%/+65%/+5%/+280% | 0000 |
| T1_s_H12 | ×77.1 | 2.07 | -64% | 2 | +0.10 / t 0.3 | +0.81 / t 2.1 | PROMETTENTE | +696%/+96%/+19%/+314% | 0001 |
| T1_s_H13 | ×64.4 | 1.98 | -57% | 3 | +0.00 / t 0.0 | +0.73 / t 2.0 | NON PROMETTENTE | +642%/+122%/+23%/+219% | 0000 |
| T1_s_H14 | ×118.7 | 2.28 | -56% | 3 | +0.30 / t 0.9 | +0.97 / t 2.5 | PROMETTENTE | +638%/+165%/+38%/+341% | 1001 |
| T1_s_H15 | ×74.2 | 2.25 | -57% | 2 | +0.01 / t 0.0 | +0.76 / t 2.6 | PROMETTENTE | +562%/+67%/+52%/+339% | 0001 |
| T1_s_H16 | ×75.7 | 2.29 | -43% | 1 | +0.02 / t 0.0 | +0.84 / t 2.5 | PROMETTENTE | +595%/+39%/+69%/+362% | 1001 |
| T1_s_H17 | ×59.1 | 2.21 | -44% | 1 | -0.13 / t -0.4 | +0.59 / t 2.1 | PROMETTENTE | +563%/+49%/+75%/+242% | 0001 |
| T1_s_H18 | ×52.6 | 2.17 | -43% | 1 | -0.16 / t -0.5 | +0.58 / t 1.9 | PROMETTENTE | +530%/+40%/+104%/+192% | 0001 |
| T1_s_H19 | ×68.4 | 2.28 | -40% | 1 | -0.03 / t -0.1 | +0.71 / t 2.3 | PROMETTENTE | +670%/+34%/+95%/+241% | 0001 |
| T1_s_H20 | ×64.5 | 2.33 | -43% | 1 | -0.07 / t -0.2 | +0.87 / t 2.8 | PROMETTENTE | +614%/+21%/+92%/+289% | 0001 |
| T1_s_H21 | ×46.5 | 2.15 | -53% | 1 | -0.22 / t -0.7 | +0.74 / t 2.2 | NON PROMETTENTE | +520%/+8%/+81%/+284% | 0000 |
| T1_s_H22 | ×37.9 | 2.07 | -53% | 1 | -0.33 / t -1.2 | +0.60 / t 1.9 | NON PROMETTENTE | +447%/+18%/+66%/+255% | 0000 |
| T1_s_H23 | ×55.0 | 2.18 | -41% | 1 | -0.16 / t -0.6 | +0.76 / t 2.3 | PROMETTENTE | +579%/+29%/+78%/+251% | 0001 |
| T1_s_T3 | ×71.0 | 2.27 | -42% | 4 | -0.03 / t -0.1 | +0.76 / t 2.7 | PROMETTENTE | +548%/+74%/+54%/+310% | 0011 |
| T1_s_T6 | ×65.1 | 2.15 | -49% | 10 | -0.07 / t -0.4 | +0.74 / t 2.6 | PROMETTENTE | +556%/+68%/+46%/+304% | 0001 |

### Curva delle 24 ore, T1_m

| variante | composto | Sharpe | discesa | stop | contro H0 | contro G1 stessa ora | esame | anni | criteri |
|---|---|---|---|---|---|---|---|---|---|
| T1_m_H0 | ×26.0 | 2.07 | -43% | 1 | - | +0.19 / t 2.5 | NON PROMETTENTE | +377%/+65%/+19%/+177% | - |
| T1_m_H1 | ×21.8 | 1.95 | -37% | 2 | -0.09 / t -1.0 | +0.13 / t 1.6 | NON PROMETTENTE | +308%/+52%/+22%/+188% | 0000 |
| T1_m_H2 | ×26.2 | 2.06 | -37% | 2 | -0.01 / t -0.1 | +0.21 / t 2.3 | NON PROMETTENTE | +357%/+60%/+19%/+202% | 0000 |
| T1_m_H3 | ×20.9 | 1.95 | -42% | 2 | -0.12 / t -1.0 | +0.10 / t 1.0 | NON PROMETTENTE | +310%/+54%/+15%/+188% | 0000 |
| T1_m_H4 | ×23.4 | 2.04 | -35% | 1 | -0.07 / t -0.5 | +0.16 / t 2.1 | NON PROMETTENTE | +294%/+55%/+22%/+216% | 0000 |
| T1_m_H5 | ×23.0 | 1.98 | -35% | 2 | -0.08 / t -0.6 | +0.16 / t 2.0 | NON PROMETTENTE | +278%/+60%/+25%/+205% | 0000 |
| T1_m_H6 | ×24.7 | 2.04 | -36% | 1 | -0.04 / t -0.3 | +0.18 / t 2.2 | NON PROMETTENTE | +315%/+54%/+32%/+193% | 0000 |
| T1_m_H7 | ×23.1 | 1.96 | -36% | 2 | -0.07 / t -0.5 | +0.22 / t 2.7 | NON PROMETTENTE | +311%/+50%/+35%/+178% | 0000 |
| T1_m_H8 | ×25.9 | 1.99 | -39% | 1 | +0.00 / t 0.0 | +0.15 / t 1.7 | NON PROMETTENTE | +375%/+76%/+12%/+176% | 0000 |
| T1_m_H9 | ×25.2 | 1.97 | -38% | 1 | -0.00 / t -0.0 | +0.15 / t 1.8 | NON PROMETTENTE | +342%/+85%/-1%/+212% | 0000 |
| T1_m_H10 | ×24.0 | 1.99 | -39% | 2 | -0.03 / t -0.1 | +0.12 / t 1.4 | NON PROMETTENTE | +362%/+79%/+2%/+183% | 0000 |
| T1_m_H11 | ×24.9 | 2.07 | -39% | 2 | -0.00 / t -0.0 | +0.16 / t 2.1 | NON PROMETTENTE | +398%/+69%/-1%/+197% | 0000 |
| T1_m_H12 | ×28.8 | 2.14 | -38% | 1 | +0.06 / t 0.3 | +0.18 / t 2.1 | NON PROMETTENTE | +415%/+75%/+2%/+213% | 1000 |
| T1_m_H13 | ×26.5 | 2.04 | -38% | 2 | +0.02 / t 0.1 | +0.17 / t 2.1 | NON PROMETTENTE | +426%/+60%/+2%/+209% | 0000 |
| T1_m_H14 | ×33.1 | 2.19 | -38% | 2 | +0.12 / t 0.6 | +0.21 / t 2.6 | PROMETTENTE | +467%/+74%/+7%/+212% | 1001 |
| T1_m_H15 | ×27.7 | 2.09 | -37% | 1 | +0.03 / t 0.1 | +0.19 / t 2.4 | NON PROMETTENTE | +374%/+64%/+10%/+223% | 0000 |
| T1_m_H16 | ×26.2 | 2.10 | -33% | 0 | -0.02 / t -0.1 | +0.22 / t 2.1 | NON PROMETTENTE | +378%/+54%/+16%/+207% | 0000 |
| T1_m_H17 | ×26.3 | 2.13 | -33% | 0 | -0.01 / t -0.1 | +0.13 / t 1.7 | NON PROMETTENTE | +430%/+49%/+13%/+194% | 0000 |
| T1_m_H18 | ×23.6 | 2.08 | -31% | 0 | -0.06 / t -0.3 | +0.10 / t 1.3 | NON PROMETTENTE | +395%/+41%/+20%/+180% | 0000 |
| T1_m_H19 | ×25.8 | 2.14 | -32% | 0 | -0.02 / t -0.1 | +0.14 / t 1.7 | NON PROMETTENTE | +406%/+45%/+19%/+197% | 0000 |
| T1_m_H20 | ×19.4 | 2.00 | -36% | 1 | -0.15 / t -0.7 | +0.20 / t 1.9 | NON PROMETTENTE | +347%/+33%/+16%/+182% | 0000 |
| T1_m_H21 | ×18.1 | 1.95 | -36% | 1 | -0.19 / t -1.0 | +0.18 / t 1.8 | NON PROMETTENTE | +347%/+25%/+12%/+189% | 0000 |
| T1_m_H22 | ×18.6 | 1.98 | -34% | 0 | -0.18 / t -0.9 | +0.17 / t 1.6 | NON PROMETTENTE | +325%/+31%/+11%/+201% | 0000 |
| T1_m_H23 | ×18.6 | 1.97 | -38% | 1 | -0.19 / t -1.0 | +0.15 / t 1.8 | NON PROMETTENTE | +311%/+32%/+13%/+204% | 0000 |
| T1_m_T3 | ×26.0 | 2.11 | -38% | 2 | -0.02 / t -0.1 | +0.19 / t 2.3 | NON PROMETTENTE | +372%/+67%/+15%/+188% | 1110 |
| T1_m_T6 | ×24.9 | 2.08 | -37% | 5 | -0.04 / t -0.3 | +0.18 / t 2.4 | NON PROMETTENTE | +358%/+63%/+13%/+196% | 1110 |

Costo medio: spese annue in punti per variante e il funding incassato sono in `tabella_varianti.json` (`spese_annue_punti`, `funding_incassato_annuo_punti`); monete tolte (s) o dimezzate (m) per giorno e giorni-lato spenti dalla regola dei 5, per ogni ora e filtro, sono in `tabella_varianti.json` (`filtro_stat`; a 0: T1_s toglie in media 7,0 monete comprate e 5,8 vendute al giorno, 389 e 374 giorni-lato spenti dai 5; le monete-giorno con tendenza non calcolabile sono circa 1.350 su 134.414 a ogni ora, 1347 a 0).

### Parte B: entrare in ritardo (decisione alle 00:00, esecuzione all'ora h, tutto a mercato, senza stop, funding del pannello)
Composto senza stop (×), Sharpe 365, media al giorno in punti, Sharpe 2022-2024, differenza contro l'ora 0 della stessa strategia (punti al giorno, t settimane efficaci), per T1_s e T1_m differenza contro G1 alla stessa ora (punti al giorno, t).

| strategia | h | composto | Sharpe | media/giorno | Sharpe 22-24 | contro h=0 | contro G1 |
|---|---|---|---|---|---|---|---|
| G1 | 0 | ×14.76 | 1.77 | 0.210 | 1.38 | - | - |
| G1 | 1 | ×13.94 | 1.74 | 0.207 | 1.44 | -0.004 / t -0.5 | - |
| G1 | 2 | ×14.41 | 1.75 | 0.209 | 1.41 | -0.001 / t -0.3 | - |
| G1 | 3 | ×13.06 | 1.71 | 0.202 | 1.43 | -0.009 / t -0.8 | - |
| G1 | 4 | ×13.11 | 1.72 | 0.202 | 1.48 | -0.009 / t -0.7 | - |
| G1 | 5 | ×12.77 | 1.68 | 0.201 | 1.45 | -0.009 / t -0.8 | - |
| G1 | 6 | ×13.47 | 1.73 | 0.204 | 1.45 | -0.007 / t -0.6 | - |
| G1 | 7 | ×11.81 | 1.64 | 0.196 | 1.35 | -0.015 / t -1.0 | - |
| G1 | 8 | ×12.37 | 1.64 | 0.200 | 1.39 | -0.011 / t -0.8 | - |
| T1_s | 0 | ×36.16 | 1.97 | 0.284 | 1.63 | - | +0.073 / t 1.8 |
| T1_s | 1 | ×21.69 | 1.72 | 0.250 | 1.37 | -0.034 / t -1.9 | +0.043 / t 1.1 |
| T1_s | 2 | ×24.51 | 1.77 | 0.258 | 1.42 | -0.025 / t -1.2 | +0.049 / t 1.1 |
| T1_s | 3 | ×19.52 | 1.66 | 0.243 | 1.33 | -0.041 / t -1.9 | +0.041 / t 0.9 |
| T1_s | 4 | ×19.06 | 1.65 | 0.241 | 1.35 | -0.043 / t -1.6 | +0.039 / t 0.9 |
| T1_s | 5 | ×17.97 | 1.61 | 0.238 | 1.34 | -0.045 / t -1.7 | +0.037 / t 0.8 |
| T1_s | 6 | ×21.10 | 1.70 | 0.248 | 1.34 | -0.035 / t -1.4 | +0.044 / t 1.0 |
| T1_s | 7 | ×19.59 | 1.66 | 0.244 | 1.30 | -0.040 / t -1.5 | +0.048 / t 1.1 |
| T1_s | 8 | ×18.34 | 1.61 | 0.240 | 1.37 | -0.043 / t -1.5 | +0.040 / t 0.9 |
| T1_m | 0 | ×19.83 | 1.92 | 0.231 | 1.55 | - | +0.021 / t 2.0 |
| T1_m | 1 | ×16.40 | 1.82 | 0.218 | 1.50 | -0.013 / t -1.2 | +0.012 / t 1.1 |
| T1_m | 2 | ×16.74 | 1.82 | 0.220 | 1.47 | -0.011 / t -1.0 | +0.011 / t 1.0 |
| T1_m | 3 | ×14.64 | 1.76 | 0.210 | 1.44 | -0.021 / t -1.6 | +0.009 / t 0.8 |
| T1_m | 4 | ×14.35 | 1.75 | 0.209 | 1.49 | -0.023 / t -1.5 | +0.007 / t 0.6 |
| T1_m | 5 | ×13.77 | 1.70 | 0.207 | 1.47 | -0.024 / t -1.5 | +0.006 / t 0.5 |
| T1_m | 6 | ×15.14 | 1.77 | 0.213 | 1.46 | -0.018 / t -1.2 | +0.009 / t 0.8 |
| T1_m | 7 | ×13.32 | 1.68 | 0.205 | 1.37 | -0.026 / t -1.6 | +0.009 / t 0.8 |
| T1_m | 8 | ×13.55 | 1.67 | 0.207 | 1.43 | -0.024 / t -1.4 | +0.007 / t 0.6 |

Controllo di B contro la revisione (`audits/repro/prova275_2026-12-19_esito_orario.json`, ore 0, 1 e 4, tre strategie): differenza sul capitale 0,0000% in tutti e nove i casi (entro 0,1%). Le monete usate senza candele orarie: 16 (valgono il rendimento del giorno).

## Variante migliore e sua sensibilità alle varianti vicine
Contro il proprio H0 nessuna ora è migliore in modo credibile: la migliore per T1_s è H14 (+0,30 punti a settimana, t 0,9; composto ×118,7 contro ×71,8) e per T1_m H14 (+0,12, t 0,6). H14 passa solo p1 e p4: p2 (t da 3) e p3 (una ora vicina con t da 2) no. Le ore vicine non la sostengono: T1_s H13 ×64,4 e H15 ×74,2 (circa pari a H0, ×71,8), T1_m H13 ×26,5 e H15 ×27,7. Le peggiori contro il proprio H0: T1_s H4 (-0,35, t -1,6), H22 (-0,33, t -1,2), H3 (-0,31, t -1,3); T1_m H21 e H23 (-0,19, t -1,0), H3 (-0,12, t -1,0). Tutte sono dentro il rumore (|t| sotto 2). Nota: gli H0 di questa prova (senza le 99 monete senza candele orarie) sono ×71,8 (T1_s) e ×26,0 (T1_m), non i ×63 e ×25 della 275; l'H0 di T1_m non è promettente all'esame in vigore.

## Anomalie e possibili errori di motore o dati
* Nessun errore nei controlli, nei regolamenti (parità 2,8e-17), nelle serie (`controlla_serie`).
* L'esame in vigore dà «PROMETTENTE» a molte ore di T1_s (anche H0), con 1-3 stop a testa: un solo stop sposta il composto di molto (T1_s da ×36 a ×118 a seconda dell'ora). I composti di T1_s a ore diverse sono quindi molto rumorosi, più delle differenze settimanali.
* T3 e T6 di T1_s hanno 4 e 10 stop (somma degli scatti delle parti), non confrontabili con 1 di H0.
* Il controllo di B ridà la revisione alla lettera perché usa il funding del pannello anche per h > 0 (scelta della sessione principale): il funding vero ora per ora a h > 0 non è stato usato in B.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
* Il funding di B a h > 0 usa i regolamenti del giorno 00:00-24:00, non quelli dell'intervallo [h, h+24): voluto, ma la differenza non è misurata.
* Mettere nel conto delle prove i criteri per T3 e T6 «discesa non più profonda» dà sempre «non passa» a T1_s: è la regola come scritta, applicata alla lettera.

## Letture della regola che ho dovuto scegliere
1. Il giorno dello stop della 275 si ricava dai file come l'ultimo giorno prima di ogni serie di giorni a rendimento zero.
2. Nel controllo la tendenza delle 99 colonne senza candele orarie viene dal pannello giornaliero; nelle varianti quelle colonne sono tolte dall'universo.
3. La tendenza usa le chiusure `CLs` della 276; un prezzo mancante fra i 20 vale «d'accordo»; il confronto con il pannello a h = 0: 3 segni diversi.
4. T3 e T6 di ogni filtro sono le parti H0, H8, H16 (H0, H4, ... H20) di quel filtro; «proprio H0» = H0 senza ripiego e senza le 99 monete.
5. Esame con le 52 serie come candidate (nomi «277 T1_s H0» ...), parte `in_vigore`; le serie della 276 non sono aggiunte fra le nuove. Conto delle famiglie letto da `asticella`: 245.
6. Differenza contro G1 alla stessa ora: media e t della differenza settimanale con le serie della 276 (non è un criterio).
7. Registro: riga di misure subito dopo ogni variante e riga di fine corsa con i criteri (due righe per variante).
8. Per B la differenza contro G1 e contro l'ora 0 è calcolata sulle settimane (E[7::7]/E[:-7:7]-1) per il t e sui giorni per la media al giorno in punti.
