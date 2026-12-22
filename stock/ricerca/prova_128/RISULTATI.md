# Prova 128: gli acquisti dei dirigenti sopra lo SPY (sviluppo 2016-2024, 2.264 giorni, non committata)

## Riepilogo
**Non passa.** Nessuna delle 6 varianti passa l'esame né il criterio del proprietario. La versione fissata, V3, rende il **9,1% l'anno
contro il 14,5% dello SPY**, con discesa -37,8% contro -33,8%. Il **periodo chiuso non è stato aperto**. La gamba da sola (40% dirigenti -
40% IWM) perde il 2,0% l'anno: i titoli scelti hanno reso meno dell'IWM.

**Cosa può sbagliare**
1. **Prezzi mancanti, non scartati in silenzio.** Sul 2016-2024: 1.266 eventi GRUPPO su 22.689 (5,6%) e 827 eventi CAPO su 11.124 (7,4%) non
   hanno un prezzo utilizzabile (1.054 e 677 senza barre, 212 e 150 con un prezzo diverso da quello del modulo, cioè simbolo riusato o
   acquisto fuori mercato). Fra le righe d'acquisto la quota senza barre era l'8,4%. **Cosa se ne fa: non si comprano**; il posto va a un altro
   segnale (ce ne sono molti più dei posti) o resta in IWM. 693 eventi GRUPPO e 324 CAPO fra questi avevano prezzo nel modulo di almeno 5 $ e
   potevano entrare nell'universo. Non so in che direzione spostino il risultato. Elenco: `risultati/eventi_senza_prezzo.csv`.
2. **Simboli riusati e cambi di nome**: trattati col controllo del prezzo (67 eventi GRUPPO e 45 CAPO recuperati alla seconda richiesta). Un
   simbolo riusato con prezzo simile passerebbe il controllo.
3. **Società sparite**: in V3 solo 4 posizioni su 854 finiscono per serie interrotta. XL (luglio 2016) e CLNS (giugno 2018) sono in realtà
   riorganizzazioni o cambi di nome, CSFL e AYX fusioni o acquisizioni. Col -30% in più V3 passa da 9,1% a 8,9%. Un numero così basso può
   anche voler dire che le società sparite presto sono fra quelle senza prezzo (punto 1).
4. **Difetti di Alpaca corretti da me**: 13 giorni con rettifica sbagliata sui titoli degli eventi (41 su tutti i titoli), per esempio SRC il
   1/6/2018 (-91% rettificato, -13% non rettificato; tocca solo V5), e barre a volume zero che tenevano fermo un titolo dopo il cambio di nome
   (WTW). La prova 129 e le altre che usano Alpaca giornaliero possono avere lo stesso problema.
5. **Il tetto di 30 lavora sempre**: si tengono 854 eventi e se ne scartano 7.553, scelti in pratica dal giorno in cui si libera un posto. Il
   risultato è quello di un campione dei segnali, non di tutti.
6. **SEC non verificata** (risponde 403): le righe di OpenInsider non sono state confrontate con la fonte. Completezza: 20 giorni su 20 identici.
7. **La lettura del debito pesa 3 punti l'anno** (V3 9,1% contro 12,1% compensato), ma l'esito non cambia.

## La prova come è scritta, e scala di tempo
Regole in `REGOLE.md` (con i «Chiarimenti del 22 dicembre 2026»), letture in `AMBIGUITA.md`. Dalle regole: «Solo codice P; solo persone con
carica»; «GRUPPO: almeno 2 persone diverse in 30 giorni di calendario, totale almeno 100.000 $»; «CAPO: chi ha nel titolo CEO o CFO, almeno
50.000 $»; «Al massimo 30 posizioni, peso 1/30 ciascuna della gamba»; «Entrata alla chiusura del giorno dopo il deposito [...], uscita dopo H
giorni di borsa»; «Posto libero nella gamba lunga = IWM». Scala: giorni di borsa; conto su 252 giorni.

## Implementazione (non committata)
`scarica.py` (OpenInsider), `scarica_prezzi.py` e `scarica_entita.py` (eventi e barre Alpaca), `conteggi.py`, `prova.py`, `verifiche_prova128.py`.

## Varianti provate
6 varianti dichiarate e 19 righe di controlli (costi doppi e -30% su tutte, debito compensato su V3-V6, data spostata, gamba sola, 200 a
caso). In tutto **25 righe in `varianti.csv`**, nessuna con errore. Prima del giro registrato c'è stato un giro identico senza registro.
Seme 128.

## Risultati
Sharpe oltre i contanti, t robusto e costi sono per anno; il conto comprende costi, debito e prestito.

| V | Regola | Annuo conto | Discesa | Sharpe | t robusto | Anni negativi | Operazioni l'anno | Scarto e tassa | Debito | Prestito | Criterio | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | GRUPPO 63, 100% | +6,5% | -58,7% | 0,30 | 0,86 | 2018, 2022 | 187 | 1,05% | 0 | 0 | no | no |
| V2 | GRUPPO 63, 150% | +3,1% | -76,5% | 0,24 | 0,69 | 2018, 2022 | 187 | 1,64% | 3,43% | 0 | no | no |
| **V3** | SPY + 40% GRUPPO 63 - 40% IWM | **+9,1%** | **-37,8%** | 0,45 | 1,44 | 2018, 2022 | 187 | 0,45% | 2,69% | 1,19% | no | no |
| V4 | come V3, CAPO | +10,6% | -39,0% | 0,52 | 1,65 | 2018, 2022 | 197 | 0,43% | 2,68% | 1,19% | no | no |
| V5 | come V3, 126 giorni | +8,7% | -39,1% | 0,43 | 1,31 | 2018, 2022 | 88 | 0,32% | 2,71% | 1,20% | no | no |
| V6 | come V3, titolo sceso del 20% | +9,1% | -39,6% | 0,43 | 1,31 | 2018, 2022 | 162 | 0,42% | 2,05% | 0,91% | no | no |
| SPY | stessi giorni | +14,5% | -33,8% | 0,75 | | | | | | | | |

Probabilità di battere lo SPY: V1 0,10; V2 0,07; V3 0,18; V4 0,24; V5 0,17; V6 0,18 (serve 0,80). Margine mai violato; lordo massimo 1,8.

| | 2018 | 2020 | 2022 | Beta | Media nei 83 giorni con SPY sotto -2% (SPY -3,08%) |
|---|---|---|---|---|---|
| V1 | -15,9% | +7,0% | -30,1% | 1,24 | -3,75% |
| V3 | -10,6% | +9,6% | -24,9% | 1,04 | -3,24% |
| V4 | -9,5% | +15,1% | -20,3% | 1,05 | -3,22% |
| SPY | -5,0% | +18,5% | -18,2% | 1 | -3,08% |

Anni di V3 contro SPY: 2016 12,7 / 13,0; 2017 19,4 / 21,7; 2018 -10,6 / -5,0; 2019 24,7 / 31,1; 2020 9,6 / 18,5; 2021 18,8 / 28,6;
2022 -24,9 / -18,2; 2023 25,3 / 26,2; 2024 19,2 / 24,9. **V3 è sotto lo SPY in tutti i nove anni.**

Correlazione (oltre i contanti) con le promosse:

| | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| V1 | -0,05 | 0,39 | 0,51 | 0,64 | 0,03 | 0,47 | 0,74 |
| V3 | -0,04 | 0,48 | 0,62 | 0,79 | 0,02 | 0,60 | 0,90 |

## Controlli
| Controllo | Esito |
|---|---|
| 200 portafogli a caso (V3 sopra il 95° percentile) | **no**: V3 9,1% al 13° percentile (mediana 10,4%, 95° 12,0%); Sharpe al 6° |
| Data spostata di 63 giorni avanti (V3) | 7,5% contro 9,1%: un po' peggio, ma entrambi sotto lo SPY e sotto la mediana a caso |
| Gamba sola 40% - 40% IWM | -2,0% l'anno senza interessi (-0,3% prima di costi e prestito), discesa -22,7%, t robusto -1,23; negativa in 6 anni su 9 |
| Costi doppi | V1 5,4%, V2 1,4%, V3 8,6%, V4 10,1%, V5 8,3%, V6 8,6% |
| -30% sui titoli spariti | V1 6,0%, V2 2,4%, V3 8,9%, V4 10,4%, V5 8,6%, V6 9,0% |
| Solo informazione: debito compensato dal ricavato del corto | V3 12,1%, V4 13,6%, V5 11,7%, V6 11,3% (tutte ancora sotto lo SPY) |

## Variante migliore e varianti vicine
V4 (solo amministratore delegato o direttore finanziario) è la più alta: 10,6%, 3,9 punti sotto lo SPY. Le varianti V3-V6 stanno fra 8,7% e
10,6%: tenuta, filtro del calo e tipo di segnale cambiano poco. Nessuna è vicina a passare.

## Esame, criterio del proprietario, periodo chiuso
Esame: nessuna passa (anni negativi 2018 e 2022, t robusto sotto 3, probabilità di battere lo SPY sotto 0,80). Criterio del proprietario:
nessuna passa (né il rendimento né la discesa). Periodo chiuso: **non aperto** (V3 non passa il criterio).

## Dove sono i dati (anche per la prova 129), in `dati/`, ignorata da git
* `openinsider_P_2015_2024.csv.gz` (164.109 acquisti; mesi in `openinsider_mesi/`); senza le colonne dei rendimenti futuri.
* `eventi.csv.gz`; `ev_<anno>_{raw,all}.csv.gz` e `rip_{raw,all}.csv.gz` (barre dei titoli con un segnale); `tutti_{raw,all}.csv.gz` (6.716
  titoli, 2016-2024); `barre_raw.csv.gz` (usata solo per i conteggi).
* Alla 129 mancano gli anni da luglio 2003 al 2014 e le vendite.

## Varianti non previste che proporrei (non eseguite)
1. Solo acquisti «non di abitudine» (chi compra ogni anno nello stesso mese si scarta), come in Cohen, Malloy e Pomorski 2012, citato fra i
   perché: è il pezzo dello studio che le regole non usano.
2. Escludere gli acquisti fatti in collocamenti (stesso prezzo, stesso giorno, sotto la chiusura), che non sono scelte di mercato.
Non ho motivo di credere che bastino a colmare i 5 punti di distacco dallo SPY: la gamba contro l'IWM oggi è negativa.

## Domande aperte
Nessuna che cambi l'esito. Da decidere per l'area: i difetti di Alpaca del punto 4 vanno controllati anche nelle prove già fatte su azioni
singole con barre giornaliere?

## Letture scelte
Tutte in `AMBIGUITA.md` (sezioni A-D) e nei «Chiarimenti» di `REGOLE.md`.
