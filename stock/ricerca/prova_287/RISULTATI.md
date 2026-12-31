# Prova 287: la calma prima dei conti. Risultati (31 dicembre 2026, solo dati fino al 31/12/2024)

## Riepilogo
**La prova non passa. Esame intero: no** (anni in perdita 2018 e 2022). V1 rende 9,7% l'anno contro il 14,7% dello SPY, con discesa peggiore. Il segnale è andato al contrario:
rispetto allo SPY i titoli venduti sono saliti (+0,11% in media per evento) e quelli comprati scesi (-0,12%).

| Condizione scritta prima (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY, discesa non peggiore | 9,7% contro 14,7% l'anno; discesa -36,2% contro -33,7% | no |
| 2a. Probabilità di Sharpe sopra lo SPY, almeno 0,80 | 0,18 (con i giorni efficaci non sopra i veri 0,22) | no |
| 2b. Probabilità della differenza, con lo sconto per 3 versioni | 0,02 (senza sconto, col tetto, 0,12) | no |
| 3. Rimescolato: il criterio 1 passa al massimo 25 volte su 500 | 16 su 500 (ma 169 giri su 500 rendono meno di V1: il segnale vero non fa meglio del caso) | sì |
| 4. Nessun anno in perdita oltre gli interessi | 2018 e 2022 | no |
| 4. t robusto almeno 3 | 1,49 (col tetto 1,25) | no |
| 4. Probabilità con lo sconto almeno 0,80 | 0,37 | no |

## La prova come è scritta
`REGOLE.md`. Letture scelte, costi e controlli sui dati in `AMBIGUITA.md`, chiusi prima di ogni rendimento. Il 2025-2026 non è stato aperto né letto.

## Implementazione
In `stock/ricerca/prova_287/`: `prepara.py` (universo, eventi, volume, limiti), `casi.py` (controlli), `aste.py` (scarico), `motore.py` (conto, esame, rimescolato). Nessun
salvataggio in git (commit non letto). Seme 287. Dati nuovi in `dati/p287/` (9 MB; 106 richieste ad Alpaca; nessuna alla SEC). Prima del calcolo il motore è stato provato una
volta in modo meccanico: ha stampato solo conteggi e costi, nessun rendimento.

## Controlli sui dati
* Data attesa: 45.127 eventi, sbagliati oltre 10 giorni 9,0% (limite 15%). Entro 3 giorni 64,6%, entro 5 il 72,4%.
* 20 eventi a caso nel quinto basso: 0 errori di dato. Controllo a mano di media, deviazione e limiti: uguali, solo eventi conclusi.

| Anno | Eventi col segnale | di società poi uscite | Quinto basso (usciti) | Quinto alto | Saltati perché i conti erano già usciti |
|---|---|---|---|---|---|
| 2017 | 4.435 | 987 | 825 (184) | 875 | 418 |
| 2018 | 4.617 | 879 | 949 (193) | 1.121 | 479 |
| 2019 | 4.659 | 694 | 1.116 (146) | 854 | 434 |
| 2020 | 4.477 | 546 | 1.007 (130) | 1.056 | 538 |
| 2021 | 4.227 | 386 | 926 (85) | 872 | 572 |
| 2022 | 4.512 | 306 | 1.024 (75) | 1.020 | 428 |
| 2023 | 4.690 | 175 | 943 (36) | 1.075 | 415 |
| 2024 | 4.793 | 49 | 1.134 (8) | 900 | 321 |

## Versioni provate
Tre, più tre di sola informazione; tutte in `varianti.csv`. 2017-2024, 10.000 $, SPY sugli stessi giorni: 14,7% l'anno, discesa -33,7%, Sharpe 0,84.

| Versione | Operazioni (di cui vendite) | L'anno | Discesa | Sharpe | Spese in 8 anni | t | Anni in perdita |
|---|---|---|---|---|---|---|---|
| V1 | 13.520 (5.753) | 9,7% | -36,2% | 0,55 | 3.443 $ | 1,49 | 2018, 2022 |
| V2 | 13.693 (5.926) | -5,6% | -45,5% | -0,43 | 1.741 $ | -1,90 | 2017, 2019, 2020, 2021, 2022, 2023 |
| V3 | 6.069 (6.069) | 12,5% | -33,0% | 0,71 | 3.600 $ | 1,99 | 2022 |
| V1 prestito zero (informazione) | 13.572 | 10,4% | -36,1% | 0,57 | | 1,59 | esame: 1 anno (2022) |
| V1 scarto 0,05% (informazione) | 13.227 | 6,0% | -36,4% | 0,38 | | 0,94 | 2018, 2022, 2023 |
| V1 debito compensato (informazione) | 13.649 | 11,4% | -36,0% | 0,62 | | 1,73 | 2022 |

Gli anni in perdita sono gli stessi contati a somma, a guadagno composto oltre gli interessi e col conto composto contro i contanti (per le tre versioni).
Probabilità di battere lo SPY: V2 0,000 e 0,000; V3 0,34 e 0,06 (con lo sconto); probabilità con lo sconto dell'esame: V2 0,001, V3 0,54.
Spese di V1: commissioni d'asta 865 $, tasse 110 $, prestito 759 $, debito 1.708 $, scarto 0.

## Per anno (percento)
| Anno | V1 | V2 | V3 | SPY | Contanti | V1 oltre i contanti |
|---|---|---|---|---|---|---|
| 2017 | 9,0 | -10,3 | 15,0 | 21,7 | 0,9 | 8,0 |
| 2018 | -0,2 | 8,7 | 13,5 | -4,6 | 1,9 | -2,1 |
| 2019 | 25,5 | -9,0 | 25,6 | 31,2 | 2,1 | 22,9 |
| 2020 | 14,5 | -5,5 | 3,9 | 18,3 | 0,4 | 14,1 |
| 2021 | 20,6 | -11,2 | 37,2 | 28,7 | 0,0 | 20,5 |
| 2022 | -18,8 | 0,6 | -20,7 | -18,2 | 2,0 | -20,4 |
| 2023 | 5,9 | -20,0 | 10,9 | 26,2 | 5,2 | 0,7 |
| 2024 | 29,4 | 5,3 | 24,6 | 24,9 | 5,1 | 23,2 |

## Sensibilità alle versioni vicine
Nessuna delle sei batte lo SPY. Togliendo il prestito o compensando il debito V1 migliora di 0,7-1,7 punti; con lo scarto 0,05% perde 3,7 punti. Informazione: per evento, comprati
meno venduti (lordo) è negativo nel 2017, 2019, 2020, 2021, 2023 e positivo nel 2018, 2022, 2024.

## Anomalie e possibili errori
* **Alto. Titoli difficili da prestare**: sul passato non si sa quali erano; le vendite sono tutte fatte pagando il 3% (nessuna scartata, nessun costo a lotti di 100). Lo studio dice
  che l'effetto è più forte proprio dove vendere è difficile.
* **Alto. Eseguibilità con 10.000 $**: 2.171 vendite su 7.924 (27%) non si aprono in V1 (V2 1.998, V3 1.855); fino a 187 titoli comprati insieme (circa 27 $ l'uno). Le comprate
  usano frazioni, che con ordini d'asta Alpaca probabilmente non accetta (da verificare). In media i lati di V1 sono pieni solo al 22% (venduti) e 28% (comprati).
* Medio: nel conto V2 la leva tocca 2,08 (sopra il limite notturno di 2); le altre 2,00. Margine minimo mai violato.
* Medio: V2 non incassa interessi sui contanti liberi, e l'esame glieli toglie.
* Medio: volume ricavato da dollari diviso chiusura (errore circa 1%); 150 frazionamenti dell'elenco non confermati dal prezzo e non applicati; 89 eventi con un salto del prezzo
  oltre 1,8 volte non spiegato (0,24%).
* 439 aste scartate perché lontane oltre il 5% dalla barra; 98-99% degli scambi sui titoli al prezzo d'asta; nel rimescolato i titoli senza asta scaricata usano la barra.
* Non verificato: le ore degli 8-K contro le pagine della SEC (file già in casa); il rifacimento completo da zero.

## Versioni non previste che proporrei
Nessuna. Girare il segnale (comprare il volume basso) sarebbe scelto guardando il risultato.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md`, punti 1-20.
