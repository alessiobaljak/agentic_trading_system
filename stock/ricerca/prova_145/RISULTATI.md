# Prova 145: seguire il giorno nell'ultima mezz'ora con gamma bassa. Risultati, 22 dicembre 2026

> **Limite sul dato, in testa.** I valori della gamma **2016 - 3 dicembre 2020 non sono dimostrati** come noti nel loro giorno (1.240 giorni
> su 2.264, il 55%): nessuna copia più vecchia. I valori **2021-2024 sono confermati dalle copie** (identici in copie salvate al massimo circa
> un anno dopo, non il giorno dopo). Il fornitore scrive che la storia può essere rivista. Dettagli in `VERIFICA.md`.

## Riepilogo
* **Non promettente.** Nessuna delle 6 varianti passa l'esame: il t è sotto 3 e nessuna ha tutti gli anni positivi oltre i contanti.
* La versione fissata V1 passa il criterio del proprietario sul 2016-2024, ma di poco (14,79% contro 14,41% l'anno; discesa −28,1% contro
  −33,7%) e la probabilità di battere lo SPY è 0,50 (serve 0,80).
* **Nel solo 2021-2024, dove il dato è confermato, V1 fa peggio dello SPY** (12,15% contro 13,55%). Per la lettura fissata prima
  (`AMBIGUITA.md`) non è promettente comunque. Non va dal revisore; periodo chiuso non aperto.

## La prova come è scritta, e scala di tempo
«ROD(t) = prezzo delle 15:30 / chiusura di t−1 − 1 [...] Alle 15:30 si cambia la quota in SPY secondo il segno di ROD; alla chiusura [...]
si torna al 100%.» «"Gamma bassa" = GEX(t−1) sotto il suo 20° percentile degli ultimi 252 giorni (fino a t−1).» V1: «SPY 100% sempre; nei
giorni di gamma bassa quota 200% se ROD > 0, 0% se ROD < 0». Segnale su barre di un minuto, un'operazione al giorno al massimo.

## Implementazione
`scarica.py`, `prova.py`, `verifiche_prova145.py` (14 verifiche passate). Codice non ancora salvato in git; versione del deposito al
calcolo: 6433f0b. Seme 145. Dati: 881.934 minuti dello SPY (rettificati e grezzi), 2.264 sedute, 18 mezze sedute, **0 giorni mancanti**.

## Varianti provate
6 su 6, registro `varianti.csv` (le 6 righe «non eseguita» restano, sotto le 6 nuove).

## Risultati, 2016-2024 (conto, costi compresi)
| | Regola | Giorni con operazione | Annuo | Discesa | Sharpe oltre contanti | t robusto (con tetto) | Prob. di battere lo SPY | Netto per giorno, punti base (lordo) | Costo l'anno | Anni non positivi oltre i contanti | Esame | Criterio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **V1** | 20° percentile (fissata) | 401 | 14,79% | −28,1% | 0,74 | 2,69 (2,20) | 0,50 | +0,9 (+3,1) | 0,99% | 2018, 2022 | no | sì |
| V2 | GEX < 0 | 256 | 16,38% | −28,1% | 0,81 | 2,96 (2,42) | 0,61 | +6,3 (+8,5) | 0,63% | 2018, 2022 | no | sì |
| V3 | 40° percentile | 757 | 13,54% | −28,2% | 0,68 | 2,45 (2,03) | 0,42 | −0,8 (+1,4) | 1,86% | 2018, 2022 | no | no |
| V4 | V1 + contrario sopra l'80° | 1.060 | 12,98% | −28,0% | 0,65 | 2,40 (1,94) | 0,37 | −1,0 (+1,2) | 2,60% | 2018, 2022 | no | no |
| V5 | solo scommessa e contanti | 401 | 2,30% | −10,8% | 0,10 | 0,32 (0,29) | 0,02 | +0,9 (+3,1) | 0,98% | 2017, 2021-2024 | no | no |
| V6 | tutti i giorni (controllo) | 2.260 | 11,20% | −28,3% | 0,56 | 2,02 (1,67) | 0,26 | −1,1 (+1,1) | 5,55% | 2018, 2022 | no | no |
| SPY | tenuto | | 14,41% | −33,7% | 0,73 | | | | | | | |

* «Con tetto»: il t robusto supera quello semplice (giorni efficaci più dei giorni veri, trappola 5); accanto il valore senza quel premio.
* Costo medio per operazione: 2,2 punti base in tutte le varianti. Beta verso lo SPY: 1,00-1,02 (V5: 0,00).
* La «probabilità che non sia fortuna» di V1-V4 (oltre 0,99) viene dall'essere comprati di SPY: non dice niente sull'ultima mezz'ora.

### V1 e SPY sulle due fette
| Fetta | Annuo V1 / SPY | Discesa V1 / SPY | Sharpe oltre contanti V1 / SPY | t robusto V1 | Prob. di battere lo SPY | Netto per giorno (lordo) | Operazioni |
|---|---|---|---|---|---|---|---|
| 2016-2020 (dato **non** dimostrato) | 16,94% / 15,11% | −28,1% / −33,7% | 0,83 / 0,78 | 2,47 | 0,56 | +3,8 (+6,0) | 228 |
| 2021-2024 (confermato, dopo la pubblicazione) | 12,15% / 13,55% | −25,0% / −24,5% | 0,59 / 0,67 | 1,29 | 0,44 | −2,9 (−0,7) | 173 |

Dopo la pubblicazione l'effetto è negativo anche prima dei costi.

### Anni (rendimento del conto, %)
| Anno | V1 | V2 | V3 | V4 | V5 | V6 | SPY | Giorni V1 |
|---|---|---|---|---|---|---|---|---|
| 2016 | 12,9 | 13,2 | 9,8 | 11,1 | 1,1 | 4,5 | 12,0 | 37 |
| 2017 | 20,3 | 21,9 | 20,0 | 16,5 | −0,3 | 13,7 | 21,7 | 24 |
| 2018 | −1,0 | −2,6 | −3,5 | −2,0 | 5,7 | −5,5 | −4,6 | 98 |
| 2019 | 31,6 | 32,0 | 29,3 | 28,7 | 2,4 | 26,6 | 31,2 | 24 |
| 2020 | 23,6 | 31,5 | 23,0 | 18,7 | 4,8 | 29,2 | 18,3 | 45 |
| 2021 | 25,8 | 26,1 | 26,1 | 20,8 | −2,3 | 22,3 | 28,7 | 43 |
| 2022 | −18,5 | −15,4 | −17,0 | −18,5 | 1,6 | −14,1 | −18,2 | 93 |
| 2023 | 26,0 | 25,7 | 23,3 | 26,9 | 5,0 | 20,3 | 26,2 | 18 |
| 2024 | 22,2 | 24,8 | 19,8 | 23,7 | 2,9 | 11,7 | 24,9 | 19 |

### Giorni con SPY sotto −2% (82), media del giorno
SPY −3,12%; V1 −2,94%; V2 −3,01%; V3 −2,90%; V4 −2,94%; V6 −2,85%; V5 +0,19%. La regola attutisce poco i crolli.

### 1.000 estrazioni di giorni a caso in numero uguale
| | Annuo mediano a caso | Annuo al 95° | Estrazioni con annuo ≥ variante | con Sharpe ≥ variante |
|---|---|---|---|---|
| V1 | 13,85% | 15,09% | 10,6% | 17,8% |
| V2 | 14,02% | 15,04% | 0,1% | 0,2% |
| V3 | 13,37% | 14,95% | 42% | 50% |
| V4 | 11,12% | 13,22% | 7,2% | 9,0% |
| V5 | 1,48% | 2,58% | 10,8% | 13,9% |

### Correlazione dei rendimenti di V1 con le promosse
| Prova | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| Rendimenti | −0,03 | 0,47 | 0,61 | 0,78 | 0,01 | 0,61 | 0,89 |

Tolto lo SPY da entrambe le serie la correlazione è circa zero (116: −0,09; 20: −0,03): la somiglianza è il mercato.

## Variante migliore e sensibilità alle vicine
V2 (GEX < 0): 16,38% l'anno, t 2,96, netto +6,3 punti base per giorno, quasi nessuna estrazione a caso fa meglio. Non è la versione
fissata e non passa l'esame (t sotto 3, 2018 e 2022 negativi oltre i contanti, probabilità 0,61). Allargando la soglia l'effetto svanisce
(V1 +0,9 punti base, V3 −0,8, V6 −1,1): sta nei pochi giorni di gamma molto bassa, concentrati negli anni non dimostrati (il 2020 da solo:
31,5% contro 18,3%). Nel 2021-2024, anno per anno, V2 batte lo SPY solo nel 2022.

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato nei caricatori o nel motore dell'esame.
* Il segno di ROD con la chiusura giornaliera di Alpaca differisce da quello con la chiusura ufficiale di Yahoo in 17 giorni su 2.264
  (2 giorni di operazione di V1): le barre giornaliere di Alpaca non sono sempre la chiusura ufficiale (trappola 43).

## Correzioni fatte dopo aver visto i numeri
1. La mia formula della chiusura di t−1 presa da Yahoo era sbagliata (serve solo al primo giorno e al controllo del segno: il controllo
   dava 1.158 giorni discordi, corretto 17). Rendimenti, misure e registro invariati.
2. Nome sbagliato della colonna della prova 20 nelle correlazioni. Nessun rendimento cambiato.

## Varianti non previste che proporrei (non eseguite)
Nessuna da aggiungere a questa prova. Se si volesse riprendere V2: solo in avanti, salvando la gamma ogni sera, e misurando anche l'ora
dell'ordine (15:30 contro 15:31 e 15:35), che qui non è stata misurata.

## Domande aperte
Nessuna che blocchi l'esito.

## Letture delle regole
Le scelte 1-15 (approvate dalla sessione principale) e 16-20 (aggiunte dal ricercatore prima dei rendimenti) sono in `AMBIGUITA.md`.
