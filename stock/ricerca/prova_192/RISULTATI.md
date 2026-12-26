# Prova 192: la notte solo quando la borsa è agitata, lo SPY quando è calma. **Nessuna versione passa** (26/12/2026)

## Riepilogo
La V0 (fissata) passa **1 condizione su 6** (la prima); V1, V2 e V3 uguale. Nessuna batte la notte da sola, né nel 2018-2024 né nel 2025-2026.
Il 2025-2026 era già stato visto e il 2018-2024 è quello da cui è nata l'idea: anche un risultato buono non sarebbe stata una conferma.
Secondo le regole la 176 resta com'è e non si provano altri interruttori sullo stesso dato.

## La prova come è scritta, e scala di tempo
`REGOLE.md` (non modificato). Regola fissata V0: «VIX di chiusura della seduta **prima** di g >= mediana delle 2.520 chiusure del VIX che finiscono in quella seduta»:
agitato = notte a leva 1, calmo = SPY al 100% dalla chiusura di g alla chiusura dopo; 0,02% del conto a ogni cambio. V1 distanza prevista dal modello,
V2 movimento delle ultime 20 notti, V3 come V0 con notte a leva 1,5 nei giorni agitati e SPY più notte nei calmi. Scala: una notte o un giorno.
Non ho controllato il salvataggio delle regole nella storia di git (l'incarico chiedeva di non leggerla).

## Implementazione
`prova.py`, `controlli.py` (controllo 2), `test_prova192.py` (3 test, passano). Funzioni importate dalle prove 001, 018, 172, 176, 180. Nessun salvataggio in git.
Letture scritte prima del calcolo: `AMBIGUITA.md`.

## Controlli
1. **Passa.** Notte da sola: 30,41%/-8,64% e 47,70%/-12,71% (2018-2024); 20,50%/-7,65% e 31,61%/-14,55% (2025-2026).
2. **Passa.** 20 giorni rifatti a mano, nessuna differenza.
3. **Passa sull'intero periodo.** Quota di giorni agitati 2018-2024: V0 e V3 64,7%, V1 53,7% (46,0% senza riscaldamento), V2 56,4% (48,4%).

| quota % | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| V0, V3 | 41 | 37 | 90 | 98 | 100 | 56 | 31 | 59 | 61 |
| V1 | 100 | 25 | 41 | 81 | 33 | 59 | 37 | 45 | 37 |
| V2 | 100 | 50 | 74 | 28 | 77 | 9 | 56 | 52 | 72 |

Letta «ogni anno», la soglia 20-80% sarebbe violata da tutte e quattro (V0 e V3: 2020-2022; V1: 2018, 2021; V2: 2018, 2023).

## Varianti provate
Quattro (V0-V3), tutte in `varianti.csv`. Nessuna variante in più.

## Risultati
Rendimento annuo composto e discesa più grande.

| | 2018-2024 | discesa | Sharpe | 2025-2026 | discesa | Sharpe |
|---|---|---|---|---|---|---|
| V0 | 28,4% | -14,7% | 2,38 | 7,5% | -10,1% | 0,65 |
| V1 | 23,2% | -19,9% | 1,39 | 8,6% | -17,0% | 0,55 |
| V2 | 21,9% | -14,1% | 1,74 | 19,1% | -6,4% | 1,49 |
| V3 | 46,6% | -16,1% | 2,58 | 20,2% | -16,2% | 1,04 |
| Notte da sola, leva 1 | 30,4% | -8,6% | 2,89 | 20,5% | -7,7% | 1,57 |
| Notte da sola, leva 1,5 | 47,7% | -12,7% | 2,80 | 31,6% | -14,6% | 1,51 |
| SPY | 13,5% | -33,8% | 0,76 | 11,9% | -18,8% | 0,72 |

(Sharpe della tabella: interessi compresi, 252 giorni.)

| | giorni | cambi di stato (18-24 / 25-26) | notti con ordini l'anno (18-24 / 25-26) | giorno peggiore 18-24 | giorno peggiore 25-26 |
|---|---|---|---|---|---|
| V0 | 1.761 / 482 | 98 / 72 | 163 / 151 | -4,87% (6/11/2020) | -2,97% (11/9/2026) |
| V1 | 1.761 / 482 | 669 / 210 | 135 / 103 | -10,80% (13/3/2020) | -5,86% (3/4/2025) |
| V2 | 1.761 / 482 | 65 / 7 | 142 / 156 | -4,87% (6/11/2020) | -2,70% (9/10/2025) |
| V3 | 1.761 / 482 | 98 / 72 | 252 / 252 | -7,72% (6/11/2020) | -5,43% (11/9/2026) |

### Anni
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| V0 | -5,9 | 13,1 | 94,1 | 55,4 | 19,8 | 32,4 | 12,7 | 20,3 | -4,6 |
| V1 | 0,6 | 39,0 | 22,1 | 55,3 | -2,4 | 21,5 | 36,8 | 13,4 | 3,3 |
| V2 | 0,6 | 16,1 | 79,7 | 33,6 | -4,6 | 19,6 | 24,5 | 28,2 | 9,0 |
| V3 | -7,0 | 20,0 | 177,9 | 92,7 | 29,0 | 41,0 | 32,9 | 40,0 | 1,6 |
| Notte 1 | 0,6 | 10,3 | 98,5 | 56,3 | 19,8 | 22,4 | 26,5 | 28,1 | 11,5 |
| Notte 1,5 | 0,8 | 15,8 | 182,0 | 93,4 | 29,0 | 31,2 | 41,7 | 44,0 | 17,4 |
| SPY | -5,6 | 32,3 | 15,7 | 31,2 | -19,0 | 26,0 | 25,3 | 19,1 | 4,0 |

### Le sei righe
| condizione | V0 | V1 | V2 | V3 |
|---|---|---|---|---|
| 1. più dello SPY, discesa non superiore | 28,4 contro 13,5: **sì** | 23,2: sì | 21,9: sì | 46,6: sì |
| 2. almeno +2 punti sulla notte da sola | -2,0: **no** | -7,2: no | -8,5: no | -1,1: no |
| 3. due probabilità >= 0,80 (Sharpe ; differenza) | 0,02 ; 0,13: **no** | 0,00 ; 0,07: no | 0,00 ; 0,01: no | 0,07 ; 0,20: no |
| (primo numero senza sconto) | 0,18 | 0,00 | 0,01 | 0,34 |
| 4. anni meglio su 7 ; in più senza 2019 | 2 ; -2,9: **no** | 2 ; -13,3: no | 1 ; -11,2: no | 2 ; -2,3: no |
| 5. stati fatti scorrere battuti (su 1.000, ne servono 950) | 805: **no** | 744: no | 445: no | 641: no |
| 6. 2025-2026: più della notte, discesa <= SPY | 7,5 contro 20,5 ; -10,1: **no** | 8,6 ; -17,0: no | 19,1 ; -6,4: no | 20,2 contro 31,6 ; -16,2: no |

### Stati fatti scorrere (annuo 2018-2024 delle versioni finte)
| | vera | mediana delle finte | 95° su 100 | minimo | massimo |
|---|---|---|---|---|---|
| V0 | 28,4 | 23,8 | 31,7 | 8,3 | 37,2 |
| V1 | 23,2 | 20,0 | 27,5 | 6,9 | 33,6 |
| V2 | 21,9 | 22,6 | 31,3 | 8,8 | 37,1 |
| V3 | 46,6 | 45,0 | 51,6 | 30,7 | 57,7 |

### Tre gruppi (tagli sul 2018-2024; media per notte, in %)
| per | periodo | gruppo | giorni | notte 176 | sua oscillazione | SPY chiusura-chiusura |
|---|---|---|---|---|---|---|
| VIX prima (tagli 15,73 e 21,16) | 18-24 | basso | 587 | 0,065 | 0,34 | 0,047 |
| | | medio | 586 | 0,040 | 0,50 | 0,006 |
| | | alto | 587 | 0,217 | 0,81 | 0,120 |
| | 25-26 | basso | 98 | 0,057 | 0,65 | -0,008 |
| | | medio | 291 | 0,087 | 0,81 | 0,058 |
| | | alto | 93 | 0,068 | 0,81 | 0,091 |
| Distanza prevista (tagli 0,00191 e 0,00235) | 18-24 | basso | 587 | 0,119 | 0,59 | 0,131 |
| | | medio | 586 | 0,077 | 0,53 | 0,019 |
| | | alto | 587 | 0,126 | 0,64 | 0,024 |
| | 25-26 | basso | 183 | -0,023 | 0,74 | -0,017 |
| | | medio | 204 | 0,126 | 0,73 | 0,041 |
| | | alto | 95 | 0,165 | 0,94 | 0,201 |

In tutti i gruppi di VIX del 2018-2024 la notte rende in media più dello SPY, anche in quello basso (0,065 contro 0,047).

## Variante migliore e sensibilità alle vicine
Nessuna passa. La V0 è quella che batte più stati finti (805 su 1.000, sotto i 950). Le vicine V1 e V2, con un altro modo di riconoscere l'agitazione,
rendono 5-7 punti l'anno meno della V0 nel 2018-2024; nel 2025-2026 l'ordine si rovescia (V2 19,1%, V0 7,5%). La V3 ha il rendimento più alto ma resta sotto la sua base.

## Anomalie e possibili errori di dati
Nessun problema Bloccante o Alto trovato.
* Medio: la tavola del 2025-2026 non ha le notti dal 2 all'8 gennaio 2025 (comincia il 10); ereditato da 176 e 180.
* Basso: gli interessi sui contanti nel 2025-2026 sono fermi all'ultimo tasso del 2024 (`contanti.py`); ereditato.
* Basso: il file del VIX di Yahoo del 2025-2026 ha righe in giorni di festa (3 cambiavano il VIX «della seduta prima»: tolte dopo il primo giro, risultati identici).
* Basso: la notte del 31/12/2024 sta nel 2018-2024 senza rendimento della notte, e il suo `spy_cc` è del 2025. Nella V0 quel giorno è agitato: vale -0,02% (costo del cambio).
* Il costo dei cambi pesa molto nella V1 (669 cambi in sette anni, circa 1,9% l'anno).

## Varianti non previste che proporrei (non eseguite)
Nessuna: le regole dicono di non provare altri interruttori sullo stesso dato.

## Domande aperte
1. «Fra 20% e 80% in tutto il 2018-2024»: l'ho letto come quota dell'intero periodo. Se si intendeva ogni anno, tutte e quattro le versioni sono nulle invece che bocciate. L'esito pratico non cambia.

## Letture delle regole scelte
Sono le 13 di `AMBIGUITA.md`. Numeri completi in `risultati/`.
