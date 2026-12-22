# Prova 136: rimbalzo di gennaio dei titoli venduti per le tasse (22 dicembre 2026, non committata)

## Riepilogo
* **Esame: non passa** (nessuna variante). V1: t robusto 2,62 (serve 3), 2022 negativo, probabilità di battere lo SPY 0,60 (serve 0,80).
* **Criterio del proprietario sullo sviluppo 2016-2024: V1 passa**: **16,6% l'anno contro 14,4% dello SPY**, discesa uguale, -33,7%.
  Passano anche V3, V5, V6.
* **Periodo chiuso 2025 - 11/12/2026 (V1, aperto una volta): non passa.** **10,9% l'anno contro 11,1% dello SPY**, discesa uguale
  (-18,8%). Totale 22,2% contro 22,7%. I 30 titoli hanno reso **-0,2%** nella finestra contro +0,3% dello SPY e +3,8% di un portafoglio
  a caso (2,5° percentile su 1.000).

## Cosa può sbagliare
1. **Il «passa» dello sviluppo poggia su poche finestre.** Sono 8. Titoli meno SPY per finestra: +1,8, +4,0, +6,8, -4,2, +10,7, -12,4,
   +22,6, -4,2 punti. Senza dicembre 2022 la media scende da 3,1 a 0,4 punti.
2. **La discesa «non peggiore» è un pareggio per costruzione**: la discesa massima cade fuori dalle finestre, dove V1 è lo SPY.
3. **Il criterio diceva «no» nel primo giro** per un mio errore di contabilità (0,00009 punti di discesa), corretto dopo aver visto i
   numeri. Il periodo chiuso è stato aperto in base al giro corretto (dettagli in `VERIFICA.md`).
4. **125 dei 240 titoli non si possono verificare** con una seconda fonte (società uscite). Alpaca aveva errori grossi (sopra il 80% in
   un giorno), corretti uno per uno; altri possono restare.
5. **Costi**: 0,10% per lato su titoli appena crollati può essere poco (con 0,30% V1 fa 16,4%). L'acquisto è alla chiusura, senza
   misurare la liquidità di quel giorno.
6. **Il periodo chiuso è una sola finestra** (dicembre 2025): smentisce, ma con un campione minimo.
7. Aperto **senza revisione** (lo chiedeva il brief; la nota in `vault.py` prevede di aprire dopo il revisore).

## La prova come è scritta, e scala di tempo
Da `REGOLE.md`: «Perdita dell'anno = rendimento dalla prima chiusura dell'anno alla chiusura del sesto ultimo giorno di borsa di dicembre.
Acquisto alla chiusura del quinto ultimo giorno di dicembre. Azioni piccole: prezzo almeno 5 $, controvalore mediano a 63 giorni fra 1 e 20
milioni di $, le 30 peggiori, pesi uguali (costo 0,10% per lato, controllo 0,30%). Fondi chiusi: i 15 peggiori dell'elenco, pesi uguali».
Varianti: «V1 SPY 100% sempre, più azioni 50%; uscita al decimo giorno di gennaio; V2 al ventesimo; V3 gamba coperta vendendo IWM; V4 solo la
gamba azioni al 100%; V5 SPY 100% più fondi chiusi 50% lunghi e MUB 50% corto; V6 SPY 100% più V1 e V5 a metà». «Versione fissata ora per il
periodo chiuso: V1». Scala: giorni di borsa; conto su 252 giorni. Sviluppo 4/1/2016 - 31/12/2024 (2.264 giorni), 8 finestre.

## Implementazione (non committata)
`scarica.py`, `universo.py`, `prova.py`, `chiuso_2025_2026.py`, `verifiche_prova136.py`, `AMBIGUITA.md`, `VERIFICA.md`.
Unica modifica fuori dalla cartella: `stock/ricerca/aperture.json` (apertura della prova 136).

## Varianti provate
6 varianti dichiarate (V1-V6) più i controlli; **44 righe in `varianti.csv`**, nessuna con errore di esecuzione: un primo giro con la
contabilità errata, il giro corretto, 2 righe del periodo chiuso. Seme 136.

## Risultati sullo sviluppo
Sharpe oltre i contanti; costi, debito e prestito per anno. Operazioni = acquisti più vendite di titoli l'anno (V5: solo fondi).

| V | Operazioni l'anno | Annuo sul conto | Discesa | Sharpe | t robusto | Prob. batte SPY | Anni negativi | Costi | Debito | Prestito | Criterio | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **V1** | 53 | **16,6%** | -33,7% | 0,81 | 2,62 | 0,60 | 2022 | 0,09% | 0,19% | 0 | **sì** | no |
| V2 | 53 | 15,0% | -37,2% | 0,72 | 2,28 | 0,48 | 2022 | 0,09% | 0,31% | 0 | no (discesa) | no |
| V3 | 53 | 15,5% | -33,7% | 0,78 | 2,56 | 0,55 | 2018, 2022 | 0,11% | 0,19% | 0,08% | sì | no |
| V4 | 53 | 6,2% | -19,3% | 0,53 | 1,14 | 0,32 | 2016, 2020, 2022, 2024 | 0,18% | 0 | 0 | no (rendimento) | no |
| V5 | fondi | 14,7% | -33,7% | 0,75 | 2,51 | 0,52 | 2018, 2022 | 0,14% | 0,19% | 0,08% | sì (+0,3 punti) | no |
| V6 | 53 | 15,7% | -33,7% | 0,78 | 2,60 | 0,56 | 2018, 2022 | 0,11% | 0,19% | 0,04% | sì | no |
| SPY | | 14,4% | -33,7% | 0,75 | | | 2018, 2022 | | | | | |

Gli anni negativi sono oltre i contanti. Margine mai violato; lordo massimo 2,0 (V3 e V5: in 22 e 28 giorni le posizioni sono state
ridotte per non superare 2).

Anni sul conto (%):

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 9,7 | 25,2 | 1,9 | 36,2 | 15,5 | 37,5 | -22,4 | 40,8 | 19,9 |
| V2 | 9,7 | 23,3 | 0,5 | 36,5 | 8,3 | 35,7 | -26,7 | 44,5 | 21,4 |
| V3 | 10,1 | 25,5 | -2,3 | 32,3 | 15,7 | 33,1 | -20,8 | 36,5 | 22,8 |
| V4 | -3,7 | 7,2 | 17,1 | 11,0 | -4,1 | 14,5 | -8,1 | 30,6 | -3,0 |
| V5 | 11,8 | 22,2 | -4,8 | 33,4 | 18,9 | 29,2 | -18,5 | 26,6 | 24,6 |
| V6 | 10,7 | 23,7 | -1,5 | 34,8 | 17,2 | 33,3 | -20,4 | 33,7 | 22,2 |
| SPY | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |

(La finestra di dicembre di un anno pesa su quell'anno e sul successivo.)

| | Beta | Media negli 82 giorni con SPY sotto -2% (SPY -3,12%) |
|---|---|---|
| V1 | 1,02 | -3,13% |
| V2 | 1,04 | -3,14% |
| V3 | 1,00 | -3,12% |
| V4 | 0,04 | -0,02% |
| V5 | 1,00 | -3,12% |
| V6 | 1,01 | -3,12% |

Correlazione (oltre i contanti) con le promosse:

| | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| V1 | -0,02 | 0,48 | 0,63 | 0,79 | 0,02 | 0,63 | 0,90 |
| V3 | -0,02 | 0,48 | 0,63 | 0,80 | 0,02 | 0,64 | 0,91 |
| V4 | -0,01 | 0,08 | 0,09 | 0,07 | 0,02 | 0,07 | 0,09 |
| V5 | -0,02 | 0,49 | 0,64 | 0,81 | 0,02 | 0,64 | 0,92 |

## Controlli
| Controllo | Esito |
|---|---|
| 1.000 portafogli di 30 titoli a caso (contro V1) | V1 al 99,7° percentile: 16,6% contro mediana 15,5% e 95° 16,1%; per finestra +5,7% contro mediana +3,1% |
| Stessa regola a giugno | **13,5% contro 14,4% dello SPY**: non passa. Titoli meno SPY: -1,7, -0,9, -6,5, -5,7, -5,5, -15,9, -1,1, +4,5 punti |
| Costo titoli 0,30% per lato | V1 16,4%, V2 14,8%, V3 15,3%, V4 5,8%, V6 15,6% (esiti del criterio invariati) |
| -30% sui titoli spariti nella finestra | identico: nessuno sparisce |
| Debito compensato dal ricavato del corto (solo informazione) | V3 15,7%, V5 14,9%, V6 15,8% |

## Variante migliore e varianti vicine
V1. V6 15,7%, V3 15,5%. Allungare l'uscita al ventesimo giorno (V2) toglie 1,6 punti e peggiora la discesa. La gamba da sola (V4)
rende 6,2% l'anno con beta quasi zero. I fondi chiusi (V5) aggiungono 0,3 punti allo SPY.

## Periodo chiuso (V1, 2/1/2025 - 11/12/2026, 488 giorni)
| | 2025 | 2026 | Totale | Annuo | Discesa |
|---|---|---|---|---|---|
| V1 | 13,5% | 7,7% | 22,2% | 10,9% | -18,8% |
| SPY | 17,7% | 4,2% | 22,7% | 11,1% | -18,8% |

Criterio: **no**. Sharpe oltre i contanti 0,45, t 0,78. Finestra 24/12/2025 - 15/1/2026: 30 comprati, nessuno sparito; titoli -0,2%,
SPY +0,3%, media dell'universo +4,0%, mediana a caso +3,8%. La gamba perde negli ultimi giorni di dicembre e recupera solo in parte a
gennaio. File: `risultati/chiuso_2025_2026.json`, `chiuso_2025_2026_posizioni.csv`, `chiuso_2025_2026_giornaliero.csv`.

## Anomalie e possibili errori di motore o dati
Errori di Alpaca su scorpori registrati come raggruppamenti e su date delle rettifiche (tabella in `VERIFICA.md`): vanno controllati
anche nelle altre prove che usano barre giornaliere rettificate. `git log` sulle regole è bloccato dal controllo delle aree: ho potuto
solo vedere che `REGOLE.md` è tracciato e non modificato.

## Varianti non previste che proporrei (non eseguite)
Nessuna. Il periodo chiuso è ormai visto: una variante costruita ora su questi dati non avrebbe più un periodo pulito.

## Domande aperte
1. La finestra di dicembre 2026 (in avanti, solo elenco dei titoli): farla o no dopo il «no» del periodo chiuso? Decide la sessione principale.
2. Il revisore deve ricontrollare la correzione di contabilità che ha portato all'apertura?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-16). Aggiunte fatte guardando nomi e perdite, prima dei rendimenti: fondi chiusi riconosciuti anche dal
nome della casa; rettifiche senza salto e con data sbagliata; differenze con Yahoo oltre il 10%; titoli «quando emessi» nell'anno esclusi.
Un frazionamento o uno scorporo si cercano nei simboli collegati da un cambio di nome. La discesa si confronta al centesimo di punto.
