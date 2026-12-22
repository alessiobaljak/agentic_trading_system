# Prova 146: mettersi davanti al ribilanciamento dei fondi pensione (22 dicembre 2026)

## Esito
**Non passa l'esame. Il periodo chiuso NON è stato aperto.** La versione fissata V1 passa il criterio del proprietario (16,0% l'anno
contro 14,6% dello SPY, discesa −27,6% contro −33,7%), ma ha due anni negativi (2018, 2022), t robusto 2,96 (2,34 contando solo i giorni
veri) e probabilità di battere lo SPY 0,56 (serve 0,80). **Il vantaggio sullo SPY viene tutto dal marzo 2020.**

Regole: `REGOLE.md`. Letture chiuse prima del calcolo: `AMBIGUITA.md`. Dati e conti: `VERIFICA.md`. Scala: giorni di borsa, segnale e
ribilancio ogni giorno. Codice: `scarica.py`, `controllo_dati.py`, `prova.py`, `verifiche_prova146.py` (non committato).

## Varianti, 5/1/2016 - 31/12/2024 (2.263 giorni), dopo costi e interessi
SPY negli stessi giorni: **14,6% l'anno, discesa −33,7%, Sharpe oltre i contanti 0,74**.

| V | annuo sul conto | discesa | Sharpe oltre i contanti | t robusto (con tetto) | anni non positivi | prob. di battere lo SPY | costi/anno | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|
| **V1** (fissata) | 16,0% | −27,6% | 0,78 | 2,96 (2,34) | 2018, 2022 | 0,56 | 1,5% | no | sì |
| V2 senza corti di IEF | 16,7% | −27,8% | 0,82 | 3,10 (2,47) | 2018, 2022 | 0,62 | 1,1% | no | sì |
| V3 solo la coppia | 3,7% | −15,5% | 0,26 | 0,63 (0,63) | 2017, 2018, 2019, 2024 | 0,11 | 3,0% | no | no |
| V4 apertura del giorno dopo | 13,6% | −37,5% | 0,66 | 2,40 (1,99) | 2018, 2022 | 0,39 | 1,5% | no | no |
| V5 solo soglia | 16,6% | −26,6% | 0,81 | 3,12 (2,44) | 2018, 2022 | 0,61 | 1,3% | no | sì |
| V6 controllo (segnale di 63 giorni prima) | 12,6% | −31,8% | 0,68 | 2,17 (2,03) | 2018, 2022 | 0,42 | 1,5% | no | no |

«Con tetto»: l'esame di casa conta fino a 1,6 volte più giorni di quelli veri perché i rendimenti si compensano da un giorno all'altro
(trappola 5). Il t di V2 e V5 sopra 3 dipende da questo; con i giorni veri nessuna arriva a 3.

## Costi, interessi, rischio
| V | debito/anno | prestito/anno | interessi dei contanti/anno | volatilità | beta | giro/anno (volte il conto) |
|---|---|---|---|---|---|---|
| V1 | 0,2% | 0,1% | 0,0% | 18,7% | 1,02 | 42 |
| V2 | 0,2% | 0,0% | 0,0% | 18,5% | 1,02 | 34 |
| V3 | 0,0% | 0,8% | 1,4% | 7,6% | 0,05 | 84 |
| V4 | 0,2% | 0,1% | 0,0% | 19,0% | 1,04 | 43 |
| V5 | 0,2% | 0,1% | 0,0% | 18,7% | 1,02 | 37 |
| V6 | 0,2% | 0,1% | 0,0% | 16,6% | 0,92 | 43 |

Chiusure forzate per margine: 0. Con il debito ridotto dal ricavato dei corti (solo informazione): V1 16,2%, V4 13,9%, V5 16,8%, le
altre invariate; nessun esito cambia.

## Anni (conto %, fra parentesi composto oltre i contanti)
| anno | SPY | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|---|
| 2016 | 13,6 | 14,6 (14,2) | 15,7 | 1,8 | 14,1 | 12,0 | 10,8 |
| 2017 | 21,7 | 20,2 (19,1) | 20,5 | −2,4 | 18,4 | 20,1 | 18,6 |
| 2018 | −4,6 | −4,9 (−6,7) | −3,8 | 1,1 (−0,9) | −4,1 | −5,3 | −8,7 |
| 2019 | 31,2 | 28,4 (25,8) | 30,2 | −3,1 | 26,8 | 31,7 | 31,8 |
| 2020 | 18,3 | 31,0 (30,6) | 31,5 | 24,1 | 13,5 | 39,0 | 20,8 |
| 2021 | 28,7 | 30,0 (30,0) | 30,3 | 1,1 | 25,7 | 27,1 | 29,2 |
| 2022 | −18,2 | −17,3 (−19,0) | −16,8 | 4,1 (2,0) | −17,3 | −12,6 | −21,3 |
| 2023 | 26,2 | 27,1 (20,9) | 27,6 | 5,1 (0,0) | 27,6 | 26,9 | 23,1 |
| 2024 | 24,9 | 25,5 (19,4) | 26,4 | 3,9 (−1,1) | 27,3 | 21,1 | 21,0 |

Giorni con SPY sotto −2% (82): SPY in media −3,12%; V1 −3,08%, V2 −3,06%, V3 +0,09%, V4 −3,21%, V5 −3,02%, V6 −2,87%.

## Accanto
**Aprile 2023 - 2024** (dopo la fine dei dati dello studio): V1 24,8% contro 24,5% dello SPY, discesa uguale (−10%), Sharpe 1,51 contro
1,45; V2 25,3%, V4 26,2%, V5 22,2%, V6 21,5%; V3 3,7% l'anno, meno dei contanti (Sharpe −0,27). Di nuovo non c'è quasi niente.

**2003-2015** (solo informazione, apertura del giorno dopo): V1 9,8% contro 8,8% dello SPY, discesa −46%; V2 10,5%; V3 2,7% (discesa
−17%); V5 10,9%; V6 7,7%. Dal 2006 (contanti veri): V1 8,7% contro 7,2%.

**Correlazioni** (oltre i contanti, 2016-2024):
| con | 13 | 20 | 50 | 56 | 88 (V3) | 96 | 116 | 45 (8 serie) |
|---|---|---|---|---|---|---|---|---|
| V1 | −0,03 | 0,47 | 0,57 | 0,77 | 0,03 | 0,60 | 0,87 | da −0,01 a 0,10 |
| V3 | −0,08 | 0,03 | −0,17 | −0,05 | 0,06 | −0,06 | −0,03 | da 0,02 a 0,40 (mensile A) |

V1 è in sostanza lo SPY (beta 1,02) con una piccola coppia sopra.

## Diagnosi fatte DOPO aver visto i numeri (non sono varianti, non cambiano l'esito)
| Giorni | V1 | SPY | differenza | V3 | contanti |
|---|---|---|---|---|---|
| tutti | 15,96% | 14,60% | +1,36 | 3,71% | 1,98% |
| senza marzo 2020 | 15,93% | 16,49% | −0,56 | 0,21% | 2,00% |
| senza febbraio-aprile 2020 | 16,55% | 16,32% | +0,23 | 1,56% | 2,02% |
| senza il 2020 | 14,20% | 14,15% | +0,05 | 1,41% | 2,19% |

* La somma dei 10 giorni migliori di V1 contro lo SPY è 21,1 punti; quella di tutti i 9 anni è 11,8.
* **Ora dell'ordine** (trappola 45): nel 2020 V1 (15:45 e chiusura) fa 31,0% e V4 (apertura dopo) 13,5%.
* Senza costi e senza ritardo (segnale e ordine alla stessa chiusura, non eseguibile) la coppia rende 6,9% l'anno nel 2016-2024
  (rapporto 0,84; solo soglia 0,81, solo calendario 0,35). Con esecuzione vera, costi (3,0% l'anno) e prestito (0,8%) resta circa
  l'1,7% l'anno oltre i contanti (3,71% − 1,98%), quasi tutto nel marzo 2020.

## Registro delle varianti
`varianti.csv`: 19 righe, 0 errori: le 6 varianti dichiarate, le stesse 6 con il debito compensato e le stesse 6 sul 2003-2015 (solo
informazione), più una riga per la diagnosi. Nessuna variante nuova. Seme non usato (niente di casuale).

## Correzioni dopo aver visto i numeri
Nessuna al codice del segnale, del conto o alle letture. Aggiunte solo le diagnosi qui sopra.

## Anomalie
* Nessun errore di motore trovato. Ad Alpaca mancano dividendi di SPY e IEF (già noto, trappola 48).
* Giorni efficaci dell'esame oltre i giorni veri (rapporto 1,1-1,9): vedi «con tetto».

## Domande aperte
1. Il limite ai giorni efficaci (non più dei giorni veri) deve entrare in `esame.py`? Qui sposta V2 e V5 da t 3,1 a 2,4-2,5 (l'esito non
   cambia perché hanno anni negativi).
2. Come Alpaca conta gli interessi del margine con i corti aperti resta da controllare (qui vale 0,2 punti l'anno).

## Varianti non previste (non eseguite)
Nessuna che proporrei: cercare una soglia, un divisore o un'ora migliore dopo questi numeri sarebbe adattamento. La coppia da sola (V3)
non paga i suoi costi fuori dal 2020.

## Letture scelte
Tutte in `AMBIGUITA.md` (18 punti). Le più pesanti: «scarto almeno δ» in valore assoluto; «ultimi 5 giorni» riferiti al giorno del
segnale; «quart'ultimo» come il giorno −4 dello studio; V6 usa il segnale di 63 giorni **prima**; IEF a 0,05% per lato; solo l'ultimo
punto del segnale usa il prezzo delle 15:45.
