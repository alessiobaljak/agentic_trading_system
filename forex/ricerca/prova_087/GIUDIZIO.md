# Prova 87: il giudizio

Calcolato da un ricercatore diverso da chi ha cercato. Ricette e programmi non cambiati.

## Controlli prima del lancio (scritti il 2027-01-02 17:50, ora di Greenwich, prima di leggere il 2021-2024)

Impronte dei sette programmi: uguali a quelle di `forex/ricerca/giudizi.json`.

**Sguardo avanti, letto nel codice**
| Punto | Esito |
|---|---|
| Taglio dei file scaricati | i fondi usati vengono da tre siti: iShares tagliato nella riga che legge, ProShares e State Street tagliati con `ar.taglia` subito dopo la lettura del foglio; `flussi.fondo` taglia di nuovo |
| Giorno in cui un flusso è noto | `base.noti`: 8:05 di Londra del secondo giorno lavorativo dopo; flussi, medie e oscillazioni solo all'indietro |
| Feste | mancano le feste inglesi spostate (per esempio 27 e 28 dicembre 2021, 3 gennaio e 27 dicembre 2022): in quei casi il dato può essere usato un giorno lavorativo di Londra prima di quanto dice la regola, ma sempre almeno un giorno di borsa americana intero dopo. Imprecisione, non uso di dati futuri |
| Quote mancanti | si ripetono le ultime (flusso zero), poi il cambio cade sul primo giorno dopo |
| Quote corrette dopo dal gestore | non si può controllare: i file sono quelli di oggi |
| Divisioni per le oscillazioni | finestra di 120 giorni spostata di un giorno per la coppia; 500 giorni fino al giorno stesso per i flussi (dato già spostato da `noti`) |
| Programma che impara | per ogni anno usa righe fino a 38 giorni prima del 1° gennaio; la risposta più lontana (22 giorni di cambi dopo) finisce prima dell'anno da scambiare. Il `bfill` dell'oscillazione tocca solo l'inizio del 2006, dentro l'addestramento |
| Prezzo delle 8:05 e uscite senza prezzo | senza prezzo non si compra; chi riduce usa il primo prezzo dopo dello stesso giorno; se non c'è, la posizione resta |
| Leva | tagliata a 4,995 volte sul voluto; dopo una perdita può salire |
| Fondi scelti | l'elenco è quello di oggi: mancano fondi chiusi (già scritto nelle regole) |
| Parametri | pesi, freno, soglia e scala sono stati scelti guardando il 2016-2020: quegli anni non sono una prova |

**Spese di `forex/README.md`**: differenza intera a ogni acquisto con commissione, scarto a ogni ordine, per 3 nelle ore forti e con le riunioni (alle 8:05 di Londra praticamente mai), interessi con margine nei due versi e notte tripla, guadagno in dollari, posizioni valutate alle 17:00 di New York. Ci sono tutte.

**Imperfezioni trovate, non corrette**
1. `ricette.intere`: il giorno in cui un'operazione si chiude è contato sia nell'operazione che finisce sia in quella che comincia (`slice(a, z)` comprende la fine). Tocca solo il file delle operazioni intere, non la serie dell'esame.
2. Un ordine eseguito dopo le 8:05 per prezzo mancante paga la differenza (e l'eventuale per 3) delle 8:05, non dell'ora in cui è eseguito. Pochi casi (si contano sotto).
3. Le posizioni aperte l'ultimo giorno non pagano l'uscita (già scritto).
4. Le feste inglesi spostate, vedi sopra.

Nessuna rende falso il conto: si lancia.

## Lancio
Una sola volta per ricetta (la 1 alle 17:51, le 2 e 3 alle 17:56 del 2 gennaio 2027, ora di Greenwich), con il comando delle regole. Il 2016-2020 della serie e degli ordini è **identico** a quello messo da parte, per tutte e tre. Nel file delle operazioni intere cambiano solo quelle ancora aperte al 31 dicembre 2020 (11, 11 e 8), che ora hanno la loro vera chiusura nel 2021. Nessuna quota corretta dopo dal gestore si vede sul 2016-2020. Le misure accanto (`analisi_giudizio.py`, che richiama il motore congelato) ridanno la serie del lancio con differenza massima zero.

## Esame e giudizio (le versioni contate sono le 3 ricette)

**Ricetta 1**
* esame 2016-2024, riga di `scritta`: `esame intero: no (anni in perdita 2021, 2023; t robusto 2.80 sotto 3)`; `motivi`: `anni in perdita 2021, 2023 | t robusto 2.80 sotto 3`
* guadagno netto sopra zero: sì, 14,21% l'anno; anni in perdita: 2021 e 2023; t robusto 2,80 (serve 3); probabilità 0,996 (serve 0,80)
* giudizio 2021-2024, `esame.giudizio`: `passa = False`, `motivi`: `anni in perdita 2021, 2023 | probabilità 0,86 sotto 0,95`; 7,24% l'anno, Sharpe 0,55, t 1,09

**Ricetta 2**
* esame 2016-2024, riga di `scritta`: `esame intero: no (anni in perdita 2021, 2023; t robusto 2.75 sotto 3)`; `motivi`: `anni in perdita 2021, 2023 | t robusto 2.75 sotto 3`
* guadagno netto sopra zero: sì, 13,73% l'anno; anni in perdita: 2021 e 2023; t robusto 2,75 (serve 3); probabilità 0,995 (serve 0,80)
* giudizio 2021-2024, `esame.giudizio`: `passa = False`, `motivi`: `anni in perdita 2021, 2023 | probabilità 0,75 sotto 0,95`; 3,95% l'anno, Sharpe 0,34, t 0,68

**Ricetta 3**
* esame 2016-2024, riga di `scritta`: `esame intero: no (anni in perdita 2021, 2023; t robusto 2.30 sotto 3)`; `motivi`: `anni in perdita 2021, 2023 | t robusto 2.30 sotto 3`
* guadagno netto sopra zero: sì, 11,78% l'anno; anni in perdita: 2021 e 2023; t robusto 2,30 (serve 3); probabilità 0,982 (serve 0,80)
* giudizio 2021-2024, `esame.giudizio`: `passa = False`, `motivi`: `anni in perdita 2021, 2023 | probabilità 0,66 sotto 0,95`; 2,03% l'anno, Sharpe 0,21, t 0,41

## Anni
I punti sono somme di frazioni giornaliere del conto. Le medie «dal file» soffrono il doppio conteggio del giorno di chiusura (imperfezione 1); le righe «diviso operazioni» sono il guadagno vero del periodo diviso il numero di operazioni aperte nel periodo. Un guadagno medio per operazione è in punti base del conto (100 = 1%).

### Ricetta 1
| Voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Dopo le spese, % | 20,85 | 40,00 | 21,59 | 9,50 | 10,81 | -3,19 | 19,36 | -5,06 | 20,53 |
| Prima di spese e interessi, % | 20,89 | 47,46 | 18,75 | 8,87 | 12,84 | 0,22 | 20,40 | -3,86 | 23,51 |
| Spese, punti | 0,27 | 0,24 | 0,22 | 0,44 | 0,36 | 0,30 | 0,47 | 0,32 | 0,53 |
| Interessi pagati, punti | -0,78 | -5,07 | -0,56 | -1,37 | -1,49 | -3,16 | -1,34 | -1,68 | -2,85 |
| Interessi incassati, punti | 1,02 | 0,11 | 3,14 | 2,38 | 0,03 | 0,01 | 0,94 | 0,75 | 0,93 |
| Con differenza doppia, % | 20,68 | 39,83 | 21,45 | 9,25 | 10,58 | -3,34 | 19,02 | -5,23 | 20,21 |
| Discesa più grande, % | -7,8 | -10,5 | -14,2 | -6,7 | -5,1 | -10,6 | -13,0 | -15,7 | -6,9 |
| Sharpe | 1,25 | 1,82 | 1,07 | 0,79 | 1,19 | -0,25 | 0,94 | -0,34 | 1,60 |
| Mesi in guadagno su 100 | 67 | 58 | 67 | 67 | 67 | 42 | 50 | 50 | 75 |
| Ordini | 358 | 340 | 329 | 556 | 435 | 426 | 493 | 462 | 603 |
| Operazioni intere aperte | 29 | 35 | 24 | 70 | 68 | 39 | 45 | 95 | 38 |
| Netto diviso operazioni, punti base | 69,8 | 101,6 | 89,8 | 14,1 | 15,7 | -6,8 | 44,3 | -4,6 | 51,1 |
| Lordo diviso operazioni, punti base | 69,9 | 116,4 | 80,0 | 13,3 | 18,4 | 2,0 | 46,2 | -3,3 | 57,5 |
| Media per operazione prima, dal file | 70,3 | 126,8 | 89,3 | 14,0 | 2,7 | 16,5 | 46,7 | 6,0 | 30,8 |
| Media per operazione dopo, dal file | 69,5 | 111,1 | 103,8 | 12,7 | -2,9 | 14,1 | 44,8 | 3,3 | 27,7 |
| Giorno peggiore, % | -2,72 | -2,71 | -3,27 | -3,04 | -2,20 | -2,07 | -3,62 | -4,83 | -2,47 |
| Leva media | 2,75 | 3,05 | 3,84 | 3,07 | 1,72 | 3,03 | 2,64 | 2,27 | 3,34 |

| Voce | 2021-2022 | 2023-2024 | 2016-2020 | 2021-2024 | 2016-2024 |
|---|---|---|---|---|---|
| Dopo le spese, % | 15,55 | 14,43 | 149,60 | 32,23 | 230,03 |
| Prima di spese e interessi, % | 20,67 | 18,74 | 160,07 | 43,28 | 272,63 |
| Spese, punti | 0,77 | 0,84 | 1,52 | 1,61 | 3,13 |
| Interessi pagati, punti | -4,51 | -4,53 | -9,27 | -9,04 | -18,31 |
| Interessi incassati, punti | 0,95 | 1,67 | 6,67 | 2,63 | 9,30 |
| Con differenza doppia, % | 15,04 | 13,93 | 147,61 | 31,06 | 224,53 |
| Discesa più grande, % | -13,2 | -15,8 | -14,2 | -15,8 | -17,1 |
| Sharpe | 0,51 | 0,60 | 1,22 | 0,55 | 0,93 |
| Mesi in guadagno su 100 | 46 | 62 | 65 | 54 | 60 |
| Ordini | 919 | 1065 | 2018 | 1984 | 4002 |
| Operazioni intere aperte | 84 | 133 | 226 | 217 | 443 |
| Netto diviso operazioni, punti base | 20,5 | 11,3 | 43,3 | 14,9 | 29,4 |
| Lordo diviso operazioni, punti base | 25,7 | 14,1 | 45,1 | 18,6 | 32,1 |
| Media per operazione prima, dal file | 32,7 | 13,1 | 43,3 | 20,7 | 32,2 |
| Media per operazione dopo, dal file | 30,6 | 10,3 | 40,2 | 18,1 | 29,4 |
| Giorno peggiore, % | -3,62 | -4,83 | -3,27 | -4,83 | -4,83 |
| Leva media | 2,83 | 2,81 | 2,89 | 2,82 | 2,86 |

Leva massima 5,32 (quando apre 5,00). Giorno peggiore il 2023-11-14 (-4,83%).
Peggior momento dentro un giorno, approssimato: -4,88% il 2023-11-14.

### Ricetta 2
| Voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Dopo le spese, % | 19,49 | 38,47 | 19,29 | 4,22 | 32,32 | -2,84 | 16,03 | -6,70 | 10,98 |
| Prima di spese e interessi, % | 19,31 | 45,98 | 17,24 | 3,24 | 35,79 | 1,33 | 16,50 | -4,80 | 14,76 |
| Spese, punti | 0,31 | 0,32 | 0,43 | 0,71 | 0,70 | 0,60 | 0,57 | 0,51 | 0,73 |
| Interessi pagati, punti | -0,64 | -5,09 | -0,82 | -1,26 | -1,91 | -3,60 | -1,04 | -2,38 | -3,70 |
| Interessi incassati, punti | 1,10 | 0,11 | 2,98 | 2,91 | 0,02 | 0,01 | 1,21 | 0,88 | 1,09 |
| Con differenza doppia, % | 19,32 | 38,23 | 19,05 | 3,82 | 31,84 | -3,11 | 15,52 | -6,95 | 10,60 |
| Discesa più grande, % | -8,2 | -9,4 | -12,1 | -7,4 | -4,6 | -13,9 | -11,5 | -13,3 | -7,7 |
| Sharpe | 1,25 | 1,82 | 1,02 | 0,40 | 2,58 | -0,17 | 0,86 | -0,52 | 0,87 |
| Mesi in guadagno su 100 | 67 | 67 | 58 | 50 | 58 | 42 | 50 | 50 | 50 |
| Ordini | 423 | 397 | 499 | 794 | 675 | 768 | 539 | 574 | 724 |
| Operazioni intere aperte | 68 | 59 | 49 | 90 | 102 | 59 | 99 | 117 | 76 |
| Netto diviso operazioni, punti base | 27,9 | 58,2 | 39,7 | 5,4 | 28,1 | -3,6 | 16,9 | -5,3 | 14,8 |
| Lordo diviso operazioni, punti base | 27,6 | 67,1 | 36,1 | 4,4 | 30,6 | 3,5 | 17,3 | -3,6 | 19,2 |
| Media per operazione prima, dal file | 30,9 | 76,8 | 29,8 | 15,3 | 10,3 | 15,9 | 18,5 | -1,2 | 13,9 |
| Media per operazione dopo, dal file | 30,8 | 66,8 | 36,1 | 14,5 | 7,2 | 11,3 | 18,0 | -4,0 | 11,0 |
| Giorno peggiore, % | -2,32 | -3,00 | -2,63 | -3,09 | -1,85 | -2,39 | -3,22 | -3,83 | -2,53 |
| Leva media | 2,73 | 3,14 | 3,67 | 3,21 | 1,90 | 3,48 | 2,68 | 2,47 | 3,71 |

| Voce | 2021-2022 | 2023-2024 | 2016-2020 | 2021-2024 | 2016-2024 |
|---|---|---|---|---|---|
| Dopo le spese, % | 12,73 | 3,55 | 172,19 | 16,74 | 217,74 |
| Prima di spese e interessi, % | 18,04 | 9,25 | 186,28 | 28,95 | 269,17 |
| Spese, punti | 1,18 | 1,24 | 2,47 | 2,42 | 4,89 |
| Interessi pagati, punti | -4,65 | -6,08 | -9,71 | -10,73 | -20,44 |
| Interessi incassati, punti | 1,22 | 1,97 | 7,12 | 3,19 | 10,32 |
| Con differenza doppia, % | 11,92 | 2,92 | 168,75 | 15,19 | 209,59 |
| Discesa più grande, % | -13,9 | -14,5 | -12,1 | -20,0 | -20,0 |
| Sharpe | 0,45 | 0,20 | 1,36 | 0,34 | 0,92 |
| Mesi in guadagno su 100 | 46 | 50 | 60 | 48 | 55 |
| Ordini | 1307 | 1298 | 2788 | 2605 | 5393 |
| Operazioni intere aperte | 158 | 193 | 368 | 351 | 719 |
| Netto diviso operazioni, punti base | 9,3 | 2,6 | 28,9 | 5,6 | 17,5 |
| Lordo diviso operazioni, punti base | 12,2 | 5,4 | 30,2 | 8,4 | 19,6 |
| Media per operazione prima, dal file | 17,5 | 4,7 | 28,6 | 10,5 | 19,8 |
| Media per operazione dopo, dal file | 15,5 | 1,9 | 26,7 | 8,0 | 17,6 |
| Giorno peggiore, % | -3,22 | -3,83 | -3,09 | -3,83 | -3,83 |
| Leva media | 3,08 | 3,09 | 2,93 | 3,09 | 3,00 |

Leva massima 5,15 (quando apre 5,00). Giorno peggiore il 2023-11-14 (-3,83%).
Peggior momento dentro un giorno, approssimato: -4,85% il 2022-03-29.

### Ricetta 3
| Voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Dopo le spese, % | 16,90 | 40,17 | 14,58 | 7,87 | 23,89 | -5,41 | 9,70 | -7,93 | 13,43 |
| Prima di spese e interessi, % | 16,67 | 48,37 | 11,90 | 5,89 | 27,02 | -1,42 | 9,48 | -6,28 | 16,51 |
| Spese, punti | 0,30 | 0,33 | 0,47 | 0,73 | 0,72 | 0,61 | 0,60 | 0,53 | 0,71 |
| Interessi pagati, punti | -0,55 | -5,46 | -0,48 | -0,72 | -1,80 | -3,52 | -0,55 | -2,20 | -3,17 |
| Interessi incassati, punti | 1,05 | 0,10 | 3,32 | 3,31 | 0,01 | 0,01 | 1,35 | 0,96 | 1,21 |
| Con differenza doppia, % | 16,74 | 39,95 | 14,35 | 7,51 | 23,44 | -5,68 | 9,32 | -8,18 | 13,05 |
| Discesa più grande, % | -10,4 | -10,3 | -12,8 | -10,2 | -8,0 | -17,3 | -13,7 | -15,6 | -7,8 |
| Sharpe | 0,98 | 1,72 | 0,84 | 0,61 | 2,06 | -0,36 | 0,59 | -0,50 | 0,87 |
| Mesi in guadagno su 100 | 67 | 67 | 58 | 67 | 50 | 33 | 58 | 50 | 50 |
| Ordini | 384 | 390 | 514 | 740 | 648 | 677 | 508 | 563 | 637 |
| Operazioni intere aperte | 39 | 56 | 49 | 78 | 96 | 50 | 84 | 108 | 70 |
| Netto diviso operazioni, punti base | 43,9 | 64,2 | 31,1 | 11,0 | 22,9 | -9,4 | 13,1 | -6,7 | 19,8 |
| Lordo diviso operazioni, punti base | 43,4 | 74,4 | 26,3 | 8,6 | 25,5 | -1,2 | 12,8 | -5,0 | 23,6 |
| Media per operazione prima, dal file | 44,7 | 78,7 | 31,9 | 12,3 | 10,1 | 14,8 | 12,5 | -2,3 | 19,9 |
| Media per operazione dopo, dal file | 45,0 | 67,9 | 38,8 | 12,4 | 6,6 | 9,7 | 12,7 | -4,6 | 16,7 |
| Giorno peggiore, % | -2,73 | -3,33 | -2,80 | -3,37 | -2,14 | -3,55 | -3,06 | -4,92 | -2,72 |
| Leva media | 2,67 | 3,05 | 3,25 | 2,89 | 1,61 | 3,27 | 2,31 | 2,27 | 3,37 |

| Voce | 2021-2022 | 2023-2024 | 2016-2020 | 2021-2024 | 2016-2024 |
|---|---|---|---|---|---|
| Dopo le spese, % | 3,76 | 4,44 | 150,92 | 8,37 | 171,92 |
| Prima di spese e interessi, % | 7,92 | 9,19 | 160,53 | 17,84 | 207,01 |
| Spese, punti | 1,21 | 1,24 | 2,56 | 2,46 | 5,02 |
| Interessi pagati, punti | -4,07 | -5,37 | -9,00 | -9,44 | -18,45 |
| Interessi incassati, punti | 1,36 | 2,16 | 7,80 | 3,53 | 11,32 |
| Con differenza doppia, % | 3,12 | 3,80 | 147,94 | 7,04 | 165,40 |
| Discesa più grande, % | -17,3 | -16,5 | -12,8 | -22,5 | -22,5 |
| Sharpe | 0,20 | 0,22 | 1,19 | 0,21 | 0,77 |
| Mesi in guadagno su 100 | 46 | 50 | 62 | 48 | 56 |
| Ordini | 1185 | 1200 | 2676 | 2385 | 5061 |
| Operazioni intere aperte | 134 | 178 | 318 | 312 | 630 |
| Netto diviso operazioni, punti base | 4,7 | 3,7 | 31,1 | 4,1 | 17,7 |
| Lordo diviso operazioni, punti base | 7,6 | 6,2 | 32,3 | 6,8 | 19,7 |
| Media per operazione prima, dal file | 13,3 | 6,4 | 30,3 | 9,4 | 19,9 |
| Media per operazione dopo, dal file | 11,6 | 3,8 | 28,5 | 7,1 | 17,9 |
| Giorno peggiore, % | -3,55 | -4,92 | -3,37 | -4,92 | -4,92 |
| Leva media | 2,79 | 2,82 | 2,69 | 2,81 | 2,74 |

Leva massima 5,20 (quando apre 5,00). Giorno peggiore il 2023-11-14 (-4,92%).
Peggior momento dentro un giorno, approssimato: -5,34% il 2022-03-29.

## Pezzi, coppie, valute

Netto per coppia, punti (2016-2024 / 2021-2024)

| Coppia | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| EURUSD | 22,4 / 7,8 | 40,2 / 12,9 | 44,7 / 14,4 |
| GBPUSD | 18,5 / 7,5 | 14,9 / 5,4 | 16,9 / 6,5 |
| USDSEK | 20,2 / 4,3 | 13,1 / 2,4 | 15,0 / 2,7 |
| USDNOK | 13,4 / 4,5 | 11,2 / 3,6 | 12,2 / 3,9 |
| EURAUD | 9,5 / 1,3 | 6,9 / -2,2 | 7,5 / -2,3 |
| EURCAD | 8,8 / 0,4 | 15,4 / 1,3 | 16,9 / 1,5 |
| EURJPY | 1,1 / -6,1 | -8,4 / -10,7 | -9,0 / -11,8 |
| EURNZD | 9,4 / -0,3 | 7,8 / -1,4 | 7,7 / -1,9 |
| AUDUSD | 10,1 / 4,5 | 9,6 / 3,3 | - |
| NZDUSD | 9,3 / 6,9 | 8,6 / 4,7 | - |
| USDCAD | 7,6 / 1,5 | 6,6 / 0,5 | - |

Guadagno di prezzo per valuta contro dollaro, punti (2016-2024 / 2021-2024); approssimato (posizioni dell'ultimo ordine per il movimento dalle 8:05 alle 8:05)

| Valuta | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| EUR | 67,4 / 9,2 | 85,7 / 19,0 | 95,8 / 21,0 |
| GBP | 19,7 / 8,4 | 15,5 / 5,8 | 17,5 / 6,9 |
| SEK | 20,0 / 3,9 | 13,4 / 2,5 | 15,1 / 2,6 |
| NOK | 14,3 / 4,7 | 11,8 / 3,7 | 12,9 / 3,9 |
| AUD | 10,4 / 7,3 | 10,1 / 1,9 | -1,8 / -2,8 |
| CAD | 6,6 / 3,0 | 8,3 / 1,4 | -0,0 / 0,1 |
| JPY | -6,9 / -5,1 | -13,1 / -10,2 | -14,3 / -11,4 |
| NZD | 8,5 / 7,3 | 6,4 / 3,8 | -4,4 / -2,3 |

Quota della valuta che rende di più sul totale: ricetta 1 2016-2024: EUR 48 su 100; ricetta 2 2016-2024: EUR 62 su 100; ricetta 3 2016-2024: EUR 79 su 100; ricetta 1 2021-2024: EUR 24 su 100; ricetta 2 2021-2024: EUR 68 su 100; ricetta 3 2021-2024: EUR 117 su 100 (sopra 100 quando le altre insieme perdono).

## I 10 giorni migliori

| Ricetta, periodo | Somma dei 10 giorni, punti | Somma di tutti i giorni, punti | Composto senza quei 10 giorni, % |
|---|---|---|---|
| 1, 2016-2024 | 52,7 | 130,2 | 97,5 |
| 1, 2021-2024 | 39,1 | 32,3 | -9,9 |
| 2, 2016-2024 | 48,6 | 125,9 | 97,8 |
| 2, 2021-2024 | 35,6 | 19,7 | -17,7 |
| 3, 2016-2024 | 51,8 | 111,8 | 64,2 |
| 3, 2021-2024 | 35,0 | 12,9 | -23,2 |

## Giorni senza prezzo alle 8:05 (giorni con almeno una coppia della ricetta / coppie-giorno)

| Ricetta | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 / 11 | 1 / 2 | 0 / 0 | 1 / 8 | 1 / 11 | 1 / 11 | 0 / 0 | 1 / 2 | 1 / 1 |
| 2 | 1 / 11 | 1 / 2 | 0 / 0 | 1 / 8 | 1 / 11 | 1 / 11 | 0 / 0 | 1 / 2 | 1 / 1 |
| 3 | 1 / 8 | 1 / 1 | 0 / 0 | 1 / 5 | 1 / 8 | 1 / 8 | 0 / 0 | 1 / 2 | 1 / 1 |

Ordini eseguiti dopo le 8:05 per prezzo mancante: 0 in tutte e tre (l'imperfezione 2 non ha avuto casi).

## Giorni da ricordare (guadagno netto del giorno, %)

| Giorno | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| 2016-06-24 | 8,28 | 6,02 | 7,75 |
| 2016-10-07 | -0,31 | -0,84 | -0,94 |
| 2016-11-09 | 1,27 | 1,06 | 0,63 |
| 2019-01-03 | -0,33 | -0,49 | -0,03 |
| 2024-08-02 | 1,49 | 2,20 | 2,38 |
| 2024-08-05 | 0,45 | 0,54 | 0,50 |
| 2024-08-06 | -0,16 | -0,76 | -1,18 |

Il 15 gennaio 2015 è prima della serie (e nelle ricette non c'è il franco).

**5 agosto 2024**: le tre ricette chiudono il giorno in guadagno (circa mezzo punto). Erano comprate di euro contro yen e perdono lì; guadagnano sul dollaro canadese (USDCAD venduto) e su euro contro australiano e neozelandese.

| Coppia: quota in conto / netto in punti | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| EURUSD | -0,02 / -0,01 | -0,07 / -0,03 | -0,08 / -0,03 |
| GBPUSD | -0,02 / 0,01 | -0,03 / 0,01 | -0,03 / 0,01 |
| USDSEK | 0,05 / -0,01 | 0,02 / -0,00 | 0,02 / -0,00 |
| USDNOK | 0,04 / 0,03 | 0,02 / 0,01 | 0,02 / 0,01 |
| EURAUD | 0,49 / 0,29 | 0,84 / 0,49 | 0,95 / 0,55 |
| EURCAD | 0,66 / 0,04 | 1,14 / 0,08 | 1,27 / 0,09 |
| EURJPY | 0,26 / -0,33 | 0,36 / -0,45 | 0,38 / -0,48 |
| EURNZD | 0,52 / 0,32 | 0,53 / 0,33 | 0,59 / 0,36 |
| AUDUSD | 0,50 / -0,10 | 0,29 / 0,03 | - |
| NZDUSD | 0,52 / -0,14 | 0,30 / -0,08 | - |
| USDCAD | -0,96 / 0,35 | -0,48 / 0,17 | - |

## Il prezzo al posto del flusso (solo misura, stesso metodo di `tentativi/r42.py`)
Al posto di ogni flusso, il rendimento passato della valuta; per i fondi americani comprati da europei zero. Nella ricetta 1 il prezzo così costruito esiste solo dal 2013, quindi il programma impara su meno anni.

**Ricetta 1**

| Variante di misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | l'anno 2016-2024 | l'anno 2021-2024 | Sharpe 2016-2024 | Sharpe 2021-2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stesso verso | -16,2 | 4,8 | 8,4 | -19,0 | -19,2 | -8,2 | -3,4 | -9,8 | -4,0 | -7,9 | -6,4 | -0,44 | -0,29 |
| verso opposto | 13,4 | -13,0 | -18,1 | 14,7 | 11,3 | 0,3 | -11,5 | 5,7 | -0,3 | -0,4 | -1,7 | 0,05 | -0,01 |

**Ricetta 2**

| Variante di misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | l'anno 2016-2024 | l'anno 2021-2024 | Sharpe 2016-2024 | Sharpe 2021-2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stesso verso | -1,8 | 0,5 | -3,3 | -7,9 | -14,6 | -1,6 | -4,8 | -2,9 | -2,3 | -4,4 | -2,9 | -0,67 | -0,44 |
| verso opposto | 0,2 | -4,3 | -1,5 | 5,1 | 11,0 | -1,6 | -0,1 | 0,9 | -1,4 | 0,8 | -0,6 | 0,16 | -0,06 |

**Ricetta 3**

| Variante di misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | l'anno 2016-2024 | l'anno 2021-2024 | Sharpe 2016-2024 | Sharpe 2021-2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stesso verso | -2,3 | 0,5 | -4,5 | -10,8 | -9,9 | -3,4 | -5,8 | -3,6 | -0,9 | -4,6 | -3,4 | -0,56 | -0,41 |
| verso opposto | 0,8 | -4,3 | -0,1 | 8,8 | 5,5 | 0,6 | 0,6 | 1,7 | -2,9 | 1,1 | 0,0 | 0,18 | 0,04 |

## Ricetta 2, ogni gamba da sola (solo misura)

| Variante di misura | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | l'anno 2016-2024 | l'anno 2021-2024 | Sharpe 2016-2024 | Sharpe 2021-2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| atlantico | 6,4 | 20,9 | 14,5 | 7,7 | 5,9 | -5,6 | 12,7 | -5,8 | 22,0 | 8,3 | 5,2 | 0,77 | 0,49 |
| incroci | 8,5 | 12,5 | -0,8 | -0,7 | 14,4 | -0,5 | -3,8 | -1,8 | -8,1 | 1,9 | -3,6 | 0,30 | -0,51 |
| Cina | 3,5 | 1,4 | 5,7 | -2,6 | 9,0 | 1,6 | 6,8 | 0,5 | -1,4 | 2,7 | 1,8 | 0,59 | 0,39 |

## Ricetta 1: segni e pesi imparati a ogni inizio d'anno
Somma dei pesi sulle sei finestre, per mille (positivo = si segue il flusso, negativo = si va contro, sulla valuta). I 18 pesi uno per uno sono in `giudizio.csv`. Per il 2022-2024 il programma impara anche dagli anni 2021-2023 già finiti.

| Gruppo | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Europa | 98 | 95 | 104 | 104 | 101 | 97 | 89 | 88 | 84 |
| America | -71 | -68 | -70 | -70 | -68 | -68 | -71 | -80 | -77 |
| Cina | -68 | -71 | -71 | -74 | -74 | -86 | -83 | -87 | -84 |

I segni non cambiano mai: Europa si segue, America e Cina si va contro, su tutte le finestre (unica eccezione un peso quasi nullo dell'America a 5 giorni nel 2022).

## Che cosa non è verificato
* Quote corrette dal gestore dopo la loro prima pubblicazione, e se il secondo giorno lavorativo basta davvero per ogni fondo: i file sono quelli di oggi.
* Fondi chiusi che mancano dagli elenchi.
* La perdita dentro il giorno è approssimata: posizioni dell'ultimo ordine, senza spese, solo nei 25 giorni peggiori alla chiusura.
* Il guadagno per valuta è approssimato.
* Nessuna seconda fonte dei prezzi o delle quote; nessun conto rifatto a mano su una singola operazione del 2021-2024.
* Il 2025-2026 non è stato letto.

## Comandi fermati dal blocco
Due comandi di sola lettura sono stati fermati. Il primo (nomi abbreviati) riguardava elenco, ambiguità, impronte e modulo degli anni: rifatto con i percorsi interi. Il secondo cercava anche nel rapporto di chi ha cercato: non l'ho letto; ho cercato solo nel codice della mia prova con il filtro sui file `.py`, come il blocco consente.

## Fatti per la scheda
* Nelle regole usuali delle feste di Londra mancano le feste inglesi spostate al lunedì o martedì (27-28 dicembre 2021, 3 gennaio 2022, 27 dicembre 2022): vanno scritte a mano.
