# Prova 142: «TQQQ for the long term» (risultati, 22 dicembre 2026)

## Riepilogo
* **Esame (2016-2024): passano V1, V2, V3 (la versione fissata) e V5. Non passano V4 e V6** (2018 negativo).
* **Criterio del proprietario: non passa nessuna variante.** Tutte rendono più dello SPY, ma tutte hanno una discesa peggiore (V3 -48,5%
  contro -33,7%; V6 -33,74% contro -33,72%, peggiore di 0,02 punti: la regola letta alla lettera dice no).
* **Periodo chiuso non aperto**: la versione fissata (V3) non passa il criterio. Nessun dato dal 2025 scaricato. **Aggiornamento del 22 dicembre, sera**: aperto dal proprietario come eccezione, non regge (`CHIUSO_2025_2026.md`).
* 6 varianti più il controllo a caso (su V1 e V3). Registro: `varianti.csv`.
* Non vuol dire «strategia valida»: la credibilità la giudica il revisore.

## La prova come è scritta, e scala di tempo
Da `REGOLE.md`: «Se SPY è sopra la media a 200 giorni: se RSI(TQQQ) > 79 allora UVXY; altrimenti se RSI(SPXL) > 80 allora UVXY; altrimenti
TQQQ. Se SPY è sotto: se RSI(TQQQ) < 31 allora TECL; altrimenti se RSI(SPY) < 30 allora SPXL; altrimenti, se TQQQ è sotto la sua media a 20
giorni, fra SQQQ e TLT quello con l'RSI più alto; altrimenti TQQQ. Un solo fondo, 100% del conto, nessun debito. Segnale alla chiusura,
scambio all'apertura dopo.» Giorni di borsa; V2 con il prezzo delle 15:45 e scambio in chiusura. Versione fissata per il chiuso: V3.

## Implementazione
`scarica.py`, `controllo_dati.py`, `prova.py`, `verifiche_prova142.py`. Letture in `AMBIGUITA.md`, chiuse prima di scaricare i prezzi.
Codice non committato. Esame: `prova_001/esame.py` con `contanti.py`; seme 142.

## Risultati 2016-2024 (2.264 giorni; rendimento sul conto, costi compresi)
| V | Regola | Annuo | Discesa | Sharpe oltre contanti | t robusto | Prob. di battere lo SPY | Cambi di fondo/anno | Costi/anno | Beta | Esame | Criterio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | base | 126,3% | -63,8% | 1,51 | 4,83 | 0,99 | 21,7 | 2,2% | 1,59 | passa | no |
| V2 | base alle 15:45 | 208,7% | -56,2% | 1,97 | 5,08 | 1,00 | 22,2 | 2,3% | 1,26 | passa | no |
| **V3** | SPY 50 + base 50 | **66,7%** | **-48,5%** | 1,47 | 4,66 | 0,99 | 21,7 | 1,1% | 1,28 | **passa** | **no** |
| V4 | senza UVXY | 78,4% | -65,6% | 1,21 | 4,10 | 0,95 | 21,7 | 1,8% | 1,80 | no (2018) | no |
| V5 | SPY 75 + base 25 | 39,4% | -41,3% | 1,35 | 4,34 | 0,97 | 21,7 | 0,6% | 1,14 | passa | no |
| V6 | senza leva | 24,9% | -33,7% | 1,05 | 3,40 | 0,84 | 22,2 | 1,3% | 0,60 | no (2018) | no |
| SPY | comprato e tenuto | 14,4% | -33,7% | 0,73 | | | | | 1 | | |

La probabilità «che non sia fortuna» (senza sconto) è 1,00 per tutte le varianti. Volatilità annua: V1 68%, V3 39%, SPY 18%.

### Anni (rendimento composto sul conto)
| Anno | V1 | V2 | V3 | V4 | V5 | V6 | SPY |
|---|---|---|---|---|---|---|---|
| 2012 (a parte) | 90% | | 52% | 38% | 33% | 13% | 16% |
| 2013 (a parte) | 237% | | 115% | 151% | 69% | 39% | 32% |
| 2014 (a parte) | 62% | | 37% | 41% | 25% | 14% | 14% |
| 2015 (a parte) | -11% | | -3% | -11% | -1% | -2% | 1% |
| 2016 | 86% | 84% | 48% | 83% | 29% | 24% | 12% |
| 2017 | 120% | 203% | 67% | 106% | 43% | 30% | 22% |
| **2018** | -2% | -0% | 1% | -30% | -1% | -10% | -5% |
| 2019 | 206% | 239% | 107% | 132% | 66% | 38% | 31% |
| **2020** | 613% | 5.073% | 217% | 165% | 99% | 24% | 18% |
| 2021 | 149% | 162% | 83% | 93% | 54% | 30% | 29% |
| **2022** | 68% | 104% | 25% | 68% | 3% | 38% | -18% |
| 2023 | 143% | 180% | 79% | 113% | 51% | 32% | 26% |
| 2024 | 73% | 71% | 49% | 62% | 37% | 27% | 25% |

### Periodi a parte (annuo / discesa; SPY accanto)
| V | 2012-2015 (solo Yahoo) | 2016-2021 | 2022-2024 |
|---|---|---|---|
| V1 | 74,5% / -38,1% | 145,4% / -63,8% | 92,4% / -58,6% |
| V2 | non calcolabile (barre dal 2016) | 270,1% / -55,1% | 114,5% / -56,2% |
| V3 | 44,3% / -25,3% | 76,1% / -48,5% | 49,5% / -33,2% |
| V4 | 44,4% / -38,1% | 77,5% / -65,6% | 80,1% / -58,6% |
| V5 | 29,3% / -18,7% | 45,2% / -41,3% | 28,6% / -18,4% (passa il criterio) |
| V6 | 15,1% / -14,3% | 21,4% / -33,7% | 32,4% / -22,3% (passa il criterio) |
| SPY | 15,3% / -11,9% | 17,3% / -33,7% | 8,9% / -24,5% |

Le due fette che «passano il criterio» sono solo informazione: il criterio si giudica sul 2016-2024.

### Giorni con SPY sotto -2% (82 giorni; SPY in media -3,12%)
V1 -2,60%, V2 -0,63%, V3 -2,87%, V4 -3,46%, V5 -2,99%, V6 -1,33%.

### Correlazione con le promosse (oltre i contanti, giorni comuni)
| Prova | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| 13 | 0,05 | 0,09 | 0,04 | 0,11 | 0,02 | 0,11 |
| 20 | 0,24 | 0,21 | 0,32 | 0,29 | 0,41 | 0,29 |
| 50 | 0,33 | 0,33 | 0,43 | 0,45 | 0,55 | 0,43 |
| 56 | 0,36 | 0,33 | 0,50 | 0,46 | 0,66 | 0,45 |
| 88 | 0,03 | 0,01 | 0,02 | 0,04 | 0,02 | 0,03 |
| 96 | 0,47 | 0,46 | 0,56 | 0,56 | 0,65 | 0,54 |
| 116 | 0,43 | 0,38 | 0,59 | 0,55 | 0,76 | 0,54 |

### Da dove viene il rendimento (V1, 2016-2024, somma dei rendimenti giornalieri)
TQQQ 84% dei giorni (+506 punti), UVXY 4,9% (+270), TECL 2,7% (+155), SQQQ 5,4% (+57), TLT 2,9% (-39), SPXL 0,2% (-9).

### Controllo a caso (stesse quote di giorni, blocchi di 10 rimescolati, 500 volte, 2016-2024)
| | Vero | Mediana a caso | 95° percentile a caso | Percentile del vero |
|---|---|---|---|---|
| V1 annuo | 128%* | 16% | 51% | 100% |
| V1 discesa | -63,8% | -84,6% | -70,3% | 99,8% |
| V1 Sharpe | 1,52 | 0,53 | 0,91 | 100% |
| V3 annuo | 67% | 20% | 36% | 100% |
| V3 discesa | -48,5% | -60,1% | -48,7% | 96% |
| V3 Sharpe | 1,48 | 0,60 | 0,92 | 100% |

\* 128% contro 126,3% della tabella sopra: nel controllo il conto parte dai contanti il 4/1/2016 (stessa partenza dei casi).
La scelta dei giorni conta: con gli stessi fondi nelle stesse quantità ma in giorni a caso non si arriva a questi numeri.

## Variante migliore e sensibilità alle vicine
Per rendimento e Sharpe è V2; la versione fissata è V3. Vicine: cambiare l'ora (V1 contro V2) sposta l'annuo da 126% a 209% e il 2020 da
+613% a +5.073%: il risultato dipende molto dall'ora dell'ordine. Togliere UVXY (V4) scende a 78% e rende negativo il 2018 (-30%).
Senza i 20 giorni migliori V1 fa 54% l'anno invece di 126%, V2 102% invece di 209% (lettura dei giorni, non una variante).

## Anomalie e possibili errori
1. **L'esame conta gli anni sulla somma dei rendimenti, non sul composto.** Composto oltre i contanti, il 2018 è negativo per tutte: V1
   -3,5%, V2 -2,0%, V3 -1,1%, V5 -2,8% (SPY -6,4%). Con quel conto anche V1, V2, V3 e V5 avrebbero un anno negativo. Lo stesso per il 2015
   fuori giudizio (V1 -11% sul conto, anno «positivo» per l'esame). Con fondi a leva la differenza fra somma e composto è grande. È il
   comportamento di `prova_001/esame.py`: non l'ho cambiato.
2. Chiusure di Alpaca di marzo 2020 lontane da Yahoo (SPXL, UVXY): `VERIFICA.md`.
3. Risultati molto alti: controllati con un conto rifatto a parte e con i dati tagliati (nessuno sguardo avanti trovato). Restano i limiti
   non misurabili qui: soglie ricostruite da una strategia pubblica già vista funzionare sul passato (rischio dichiarato nelle regole),
   scarto di prezzo reale all'apertura e in chiusura sui fondi a leva e sul VIX in giorni agitati, costi 0,05% per lato ipotizzati.
4. UVXY da leva 2 a 1,5 nel febbraio 2018.
5. Nessun errore di contabilità trovato dopo aver visto i numeri.

## Varianti non previste che proporrei (non eseguite)
* V1 con l'ordine alle ore vicine (15:45 di t+1, apertura di t+2): per misurare quanto il risultato dipende dall'ora (trappola 45).
* Scarto doppio o triplo su UVXY, SQQQ e TECL nei giorni agitati.

## Domande aperte
1. L'esame deve contare gli anni positivi sul rendimento composto invece che sulla somma? Con fondi a leva qui cambia l'esito (2018).
2. La discesa di V6 è peggiore dello SPY di 0,02 punti con rendimento 24,9% contro 14,4%: confermate la lettura letterale («no»)?
3. V5 e V6 nel 2022-2024 passano il criterio, ma non sul 2016-2024: nessuna azione proposta.

## Letture delle regole che ho scelto
Tutte in `AMBIGUITA.md` (12 punti, scritti prima dei prezzi; il punto 8 cambiato prima di ogni calcolo, per il limite di richieste di
Alpaca: barre da 15 minuti invece che al minuto, stesso prezzo). Le principali: Yahoo principale; in V6 la sostituzione vale anche per i
segnali; V2 scambia alla chiusura senza sconto sui costi; esame e criterio sul 2016-2024; contanti al tasso dei buoni del Tesoro.
