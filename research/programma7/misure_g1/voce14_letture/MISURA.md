# La misura della voce 14 di G1

Regole: `VOCE14_REGOLE.md`, punti 6-9. Script: `research/programma7/misure_g1/voce14_misura.py`. Generato il 2027-01-01T04:26:18+00:00 UTC. Prezzi mark a un'ora da data.binance.vision (impronte dei file in `misura.json`).

**Esito: IN CORSO.** Mattine lette 38; mattine con almeno un «sì» e misura completa 16; «sì» con la misura completa 19. Media delle differenze (sì meno le altre) -0.69 punti, t -1.13, soglia del t di oggi 2.04 (f = 0.95; da 10 mattine con un «sì» e 10 «sì»). Prima di 20 mattine e 20 «sì» non si dice mai «non serve».

«Sì» salite più del 10%: 0 su 19. Fiammate sopra il 10% fra le «no» delle stesse mattine (mancate): 31. Effetto sul conto di G1 delle monete «sì» (somma peso × rendimento, in punti del conto; negativo = perdita per G1): +0.72 punti.

Secondo orizzonte, solo descrittivo (24 ore dalla stessa ora): media delle differenze 0.34 punti su 16 mattine.

Mattine con un «sì» scritto ma non misurabili (orizzonte non finito): 2026-12-31.

## Ogni mattina con almeno un «sì»

Rendimenti dalla partenza (prima ora intera dopo il commit) all'apertura delle 00:00 UTC del giorno dopo. Peso in % del conto.

| mattina | «sì» (peso, rendimento) | media «sì» | media altre | differenza (punti) | «sì» sopra +10% | fiammate fra le «no» | effetto su G1 (punti) | differenza a 24 ore |
|---|---|---|---|---|---|---|---|---|
| 2026-11-26 | HYPE (-6.46%, +0.67%); VVV (-3.57%, -4.21%) | -1.77% | +0.79% | -2.56 | 0 | BULLA, IDOL | +0.11 | +0.14 |
| 2026-11-27 | HYPE (-6.36%, -3.70%); NEAR (-4.90%, -2.69%) | -3.20% | -4.49% | +1.30 | 0 | - | +0.37 | +3.30 |
| 2026-11-28 | HYPE (-6.51%, -2.04%) | -2.04% | -0.59% | -1.45 | 0 | IDOL, EVAA | +0.13 | +0.97 |
| 2026-11-30 | HYPE (-8.45%, +1.11%) | +1.11% | +0.47% | +0.63 | 0 | USELESS, BLESS, EVAA | -0.09 | +2.92 |
| 2026-12-01 | HYPE (-8.64%, -2.23%) | -2.23% | -0.46% | -1.77 | 0 | IDOL, BULLA, AGT | +0.19 | -4.71 |
| 2026-12-02 | HYPE (-8.32%, -4.43%) | -4.43% | -0.27% | -4.16 | 0 | AGT, EVAA | +0.37 | -3.33 |
| 2026-12-05 | HYPE (-8.76%, -1.43%) | -1.43% | -3.91% | +2.48 | 0 | MEGA, ARIA, IDOL, BLESS | +0.13 | +4.10 |
| 2026-12-07 | XMR (-5.74%, +4.62%) | +4.62% | +3.11% | +1.51 | 0 | H, PIEVERSE, BLESS, AKE | -0.27 | +4.90 |
| 2026-12-08 | HYPE (-16.34%, +0.15%) | +0.15% | +0.20% | -0.06 | 0 | AGT | -0.02 | +0.67 |
| 2026-12-11 | VVV (-8.11%, -3.07%) | -3.07% | +0.61% | -3.67 | 0 | AKE | +0.25 | -1.10 |
| 2026-12-13 | HYPE (-12.76%, +0.75%) | +0.75% | -1.23% | +1.99 | 0 | - | -0.10 | +0.76 |
| 2026-12-16 | HYPE (-14.42%, -0.13%) | -0.13% | +0.47% | -0.61 | 0 | AGT | +0.02 | +2.17 |
| 2026-12-17 | ZRO (-8.33%, -1.10%) | -1.10% | +3.09% | -4.19 | 0 | SKY, INIT, AKE, RIVER | +0.09 | -3.76 |
| 2026-12-24 | ASTER (-10.69%, +1.19%); VVV (-8.09%, +4.08%) | +2.64% | +0.70% | +1.94 | 0 | LIT | -0.46 | +1.40 |
| 2026-12-25 | VVV (-7.63%, -2.16%) | -2.16% | +1.91% | -4.07 | 0 | IDOL, EVAA | +0.16 | -2.68 |
| 2026-12-26 | VVV (-8.72%, +1.83%) | +1.83% | +0.20% | +1.63 | 0 | SKYAI | -0.16 | -0.27 |
| 2026-12-31 | n/c | | | | | | | |

## Come ho letto le regole (scelte da controllare)

* Ora di partenza dalla storia vera del repository (`gh api`); la copia locale di git è troncata al 7 dicembre (vedi la misura dei fatti gravi). Per tutte le mattine la partenza è 05:00 UTC.
* Rendimento semplice dalla apertura delle 05:00 all'apertura delle 00:00 del giorno dopo; nessuna spesa e nessun Bitcoin tolto (il punto 6 non li prevede). «Le altre monete vendute» = tutte le altre righe del foglio di quella mattina con i prezzi disponibili.
* Una mattina conta solo se la fine (apertura delle 00:00 del giorno dopo) esiste nell'archivio: per la lettura dell'11 dicembre serve il file del 12 dicembre, che l'archivio non ha ancora.
* Punto 8: «mattine lette» per la soglia anticipata = tutti i fogli letti (19, anche quelli senza «sì» e quello non ancora misurabile); «sì» = coppie moneta-mattina con la misura completa. f = il più piccolo fra mattine lette / 20 e «sì» / 20 (al massimo 1). La condizione di partenza (10 mattine con un «sì» e 10 «sì») si conta sulle mattine misurabili.
* t sulle differenze delle mattine (media / (dev standard / radice del numero di mattine)), confrontato con la soglia come numero normale, come scritto.
* Effetto su G1 = somma di peso (in % del conto, negativo perché venduta) × rendimento: una moneta venduta che sale dà un numero negativo.
* Le mattine del 9 e 10 dicembre non hanno foglio (saltate, non recuperate).
