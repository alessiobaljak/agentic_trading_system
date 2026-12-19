# Prova 271: prevedere il resto della giornata di G1 per chiudere prima del calo: risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente per tutte e 4 le varianti.** Il resto della giornata non si prevede: la correlazione per rango fra previsto e vero e fra -0,03 e +0,08 (t sui giorni da -0,56 a +1,60), e i quinti per previsione non sono ordinati.
* Periodo 4 gennaio 2021 - 29 dicembre 2024; in avanti 2022-2024; il periodo chiuso non e stato toccato.

## La prova come e scritta
Vedi `DUECENTOSETTANTUNESIMA.md` (bab875c). Scala: ore chiuse 0-22 di ogni giorno (23 righe al giorno, 1456 giorni), G1 al 300%.

## Implementazione
`research/programma7/duecentosettantunesima.py` (importa il motore della 257, che non e toccato; `simula3` e una copia di `simula2` con i segnali di chiusura dati da una tabella; non committato). Seme 271 (alberi); ridge senza casualita.
* **Controllo del motore: senza regola `simula3` ridà `base_G1` della 257 byte per byte; con la regola «guadagno del giorno >= +5%» ridà `giorni_G1_A` della 257 byte per byte.**
* **Controllo contro lo sguardo nel futuro:** su 60 giorni a caso e un'ora h a caso, le informazioni delle ore 0..h non cambiano (uguaglianza esatta) quando si alterano a caso i valori del conto, dei prezzi delle monete e di Bitcoin dalle ore dopo h; le informazioni delle ore dopo h invece cambiano (in tutti i 60 giorni). Il giorno prima e il giorno della settimana sono noti alle 00:00.

## Le informazioni (11 del testo, 13 colonne)
Guadagno del giorno fino a h; massimo fino a h; distanza dal massimo; ora h; rendimento del conto nell'ultima ora e nelle ultime 3 ore; Bitcoin dalle 00:00 e nelle ultime 3 ore; volatilita dei rendimenti orari del conto dalle 00:00; rendimento del conto del giorno prima; giorno della settimana (numero 0-6, lunedi = 0); ore dall'ultimo funding (00, 08, 16) = (h+1) modulo 8; quota delle monete che salgono dalle 00:00 nel verso della posizione. Il resto della giornata e il rapporto fra il valore del conto all'ora 23 e quello alla chiusura di h, meno 1 (senza funding, come il valore orario del motore).

## La previsione per anno (allenata sugli anni prima, provata sull'anno dopo)
| modello e anno | correlazione per rango | t sui giorni | resto medio per quinto della previsione, dal piu basso al piu alto (%) | resto medio di tutte le ore |
|---|---|---|---|---|
| A 2022 | +0.033 | +0.63 | +0.128 / +0.107 / +0.093 / +0.184 / +0.139 | +0.130 |
| B 2022 | +0.018 | +0.34 | +0.047 / +0.094 / +0.189 / +0.104 / +0.216 | +0.130 |
| A 2023 | -0.029 | -0.56 | +0.039 / -0.013 / -0.104 / -0.029 / -0.079 | -0.037 |
| B 2023 | -0.000 | -0.01 | +0.003 / -0.089 / +0.004 / -0.075 / -0.029 | -0.037 |
| A 2024 | +0.020 | +0.38 | +0.130 / +0.175 / +0.192 / +0.141 / +0.206 | +0.169 |
| B 2024 | +0.084 | +1.60 | +0.106 / -0.004 / +0.184 / +0.141 / +0.417 | +0.169 |

Il t usa il numero dei giorni (non delle ore, che dentro un giorno sono legate). A = ridge (alpha 1), B = alberi (profondita 3, 200 alberi, passo 0,05).

## Le quattro varianti in avanti (2022-2024) contro G1 senza regola
| variante | composto (senza) | Sharpe (senza) | discesa (senza) | anni 2022/23/24 (senza) | punti 1-2-3-4 | esame prob., t | diff. settimane media, t | chiusure, stop conto vero |
|---|---|---|---|---|---|---|---|---|
| A_K030 | +1.52 (+2.92) | 1.04 (1.46) | -47.9% (-45.9%) | -2%/+4%/+148% (+50%/+7%/+144%) | 0000 | 0.18, 1.37 | -0.284 punti, -3.35 | 121, 2 |
| A_K060 | +2.76 (+2.92) | 1.42 (1.46) | -45.9% (-45.9%) | +44%/+7%/+144% (+50%/+7%/+144%) | 0110 | 0.34, 1.86 | -0.027 punti, -1.17 | 4, 1 |
| B_K030 | +1.58 (+2.92) | 1.10 (1.46) | -46.4% (-45.9%) | +25%/+0%/+105% (+50%/+7%/+144%) | 0010 | 0.22, 1.50 | -0.294 punti, -2.12 | 71, 1 |
| B_K060 | +2.68 (+2.92) | 1.40 (1.46) | -46.1% (-45.9%) | +60%/+3%/+124% (+50%/+7%/+144%) | 0010 | 0.33, 1.93 | -0.047 punti, -0.52 | 33, 1 |

K0,30% = varianti ..._K030, K0,60% = ..._K060. Le 12 varianti della 257 sono nel conto dell'esame (famiglia). Il tetto impossibile della 257 per G1 (chiudere ogni giorno al massimo) resta nel rapporto della 257.

## Anomalie
Nessuna. Il motore e quello della 257; il costo e la riapertura sono quelli della 257.

## Letture scelte (le piu semplici)
* Il giorno della settimana e un numero; il rendimento del giorno prima e quello netto del motore (lordo - spese - funding); il resto della giornata e senza funding.
* Il t della correlazione usa il numero di giorni dell'anno.
* Nel 2021 la regola non c'e (nessun modello allenato); le serie in avanti partono dal 1 gennaio 2022 con il conto riportato a 1.

## Varianti non previste che proporrei (non eseguite)
Nessuna: il resto della giornata non ha mostrato nessuna previsione migliore del caso.

## Domande aperte
Nessuna.
