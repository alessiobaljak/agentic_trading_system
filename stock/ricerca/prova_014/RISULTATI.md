# Prova 14: la stessa mezz'ora del giorno prima. Risultati (13 dicembre 2026)

**Esito: non promettente. Nessuna delle 3 varianti passa l'esame.** Lo slot 15:30 ha un piccolo effetto lordo vero, ma vale circa 2 punti base per
posizione e il costo è circa 9,6 punti base: senza costi Sharpe 3,80, con i costi del brief -14,4.

## La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (copia fedele, non riformulata). Segnale = media dei rendimenti Close/Open dello stesso slot da 30 minuti nei 20 giorni prima (almeno 15),
50 lunghi e 50 corti, entrata all'Open e uscita al Close dello slot, ogni giorno in giornata. 2016-2024, universo mensile 500 azioni. Scala di tempo: giorni di
borsa (252 l'anno), un'operazione in mezz'ora. Letture scelte: `VERIFICA.md` (scritto prima di calcolare i rendimenti).

## Implementazione
`scarica.py` (dati), `prova.py` (calcolo), `test_prova014_scelta.py` (2 test, passano), `risultati/` (serie, JSON per variante, controlli), `varianti.csv`.
Commit: nessuno (non committato, come chiesto; HEAD al momento del calcolo scritto in `varianti.csv`). Seme 14 (nessuna casualità).

## Varianti provate: 4 (3 previste + diagnostica), registro `varianti.csv`
1. Slot 15:30, 50/50. 2. Slot 10:00, 50/50. 3. Slot 15:30, 25/25. D (diagnostica, non per il verdetto): segnale 15:30 sullo slot 13:00. Nessuna variante fallita.

## Risultati (costi del brief; Sharpe su 252 giorni; 2.230-2.245 giorni; circa 99 posizioni al giorno, 50 nella variante 3)
| Variante | Sharpe senza costi / con costi / doppi | Rend. annuo composto netto | Discesa più grande | t robusto (netto) | Prob. non fortuna | Prob. battere SPY | Beta giorno / slot | Anni positivi | Costo medio |
|---|---|---|---|---|---|---|---|---|---|
| 1 (15:30, 50/50) | 3,80 / -14,38 / -32,01 | -17,2% | -81,4% | -33,3 | 0,00 | 0,00 | 0,00 / 0,01 | 0 su 9 | 9,5 bp/giorno, 9,6 bp/posizione |
| 2 (10:00, 50/50) | -0,53 / -8,06 / -15,60 | -22,9% | -90,1% | -28,3 | 0,00 | 0,00 | 0,00 / -0,06 | 0 su 9 | 9,6 bp/giorno |
| 3 (15:30, 25/25) | 3,03 / -9,94 / -22,68 | -16,8% | -80,6% | -23,8 | 0,00 | 0,00 | 0,00 / -0,01 | 0 su 9 | 9,5 bp/giorno |
| D (13:00) | -0,36 / -18,23 / -35,56 | -21,6% | -88,5% | -45,0 | 0,00 | 0,00 | 0,00 / 0,04 | 0 su 9 | 9,4 bp/giorno |
SPY tenuto negli stessi giorni: Sharpe 0,89. Alfa netto variante 1: -18,9% annuo (t -33). Giorni in guadagno variante 1: 13% (63% senza costi). 2020-2024 netto variante 1:
Sharpe -12,2. Cinque anni peggiori (variante 1): 2024 -21%, 2023 -20%, 2022 -20%, 2019 -18%, 2017 -17%; cinque giorni peggiori: 16/3/2020 -0,86%, 13/3/2020, 28/1/2022, 25/3/2020, 31/1/2022.
**Senza costi (non per il verdetto)**: variante 1 positiva ogni anno (2016-2023 fra 2% e 9% lordo, 2024 zero), t 8,96, Sharpe 2020-2024 2,77; variante 3 simile (2024 negativo);
variante 2 negativa (t -1,86); diagnostica 13:00 vicina a zero (t -0,90). Guadagno lordo medio per posizione: variante 1 +2,0 bp, variante 3 +2,3 bp, variante 2 -0,7 bp, D -0,2 bp.
Il segnale è quindi proprio dello slot 15:30 (D vicino a zero), ma 2 bp sono meno del costo di un solo lato (0,02% = 2 bp sulle 100 più scambiate).

## Variante migliore e sensibilità
Migliore per i numeri: variante 1 (netto -14,4; la 3 è -9,9 ma ha anche meno posizioni). Le due varianti vicine (25/25 sul 15:30) danno lo stesso segno: il risultato non dipende dal ritocco.
L'unico sopravvissuto lordo è lo slot 15:30. Con i costi doppi tutto peggiora. Anche solo con il costo più basso (0,02% per lato, 4 bp a giro) il costo è doppio del guadagno lordo.

## Anomalie e possibili errori di motore o dati
* Barre da 30 minuti con rendimento oltre ±50%: 4 (slot 15:30), 6 (10:00), 2 (13:00): lasciate.
* Mezze giornate riconosciute dai dati (15 giorni): mancano 4 vere (2019-07-03, 2020-11-27, 2021-11-26, 2023-11-24: in quei giorni lo slot 15:30 ha barre fuori seduta e la
  variante 1 ha scambiato per errore su 6-39 titoli) e 1 è falsa (2018-01-23: Alpaca non ha nessuna barra 15:30). Effetto misurato: Sharpe lordo 3,805 contro 3,783 togliendo i 4 giorni. Non cambia l'esito, non rieseguito.
* Il filtro «volume della barra del giorno ≥ 1.000» usa un dato del giorno stesso (punto debole, scritto nelle regole); sulle azioni liquide è quasi sempre vero.
* Lo scarico è fatto solo per i 3 slot necessari (Alpaca dà 480 barre a pagina e ha un limite di richieste al minuto): stessi dati dello scarico intero, scritto in `VERIFICA.md`.
* Il 15:30 usa il Close dell'ultima barra prima dell'asta: i rendimenti lordi di 2 bp possono contenere in parte il rimbalzo denaro-lettera di fine giornata; non misurabile con le barre.

## Varianti non previste che proporrei (non eseguite)
Nessuna con speranza: il margine lordo (2 bp) è sotto qualsiasi costo a mercato. Solo per curiosità un'esecuzione con ordini limite dentro la seduta a costo quasi zero, ma il demo dovrebbe prima
misurare lo scarto reale; senza quello non ha senso.

## Domande aperte
1. Il conteggio «accanto, contando tutte le famiglie del registro» non è calcolato (non c'è l'elenco delle serie delle altre prove delle azioni e non le ho lette): serve a qualcosa dato l'esito?
2. Il periodo chiuso non si apre (nessuna variante passa).

## Letture delle regole che ho dovuto scegliere (dettagli in `VERIFICA.md`)
Titolo che non rispetta prezzo/volume: resta fuori senza sostituzione; tassa SEC solo sulle vendite; costi doppi = tutto doppio (anche tassa e prestito); beta richiesto su entrambi (giorno e slot);
«5 anni peggiori» = i 5 anni con rendimento più basso; mezze giornate dai dati; gruppo delle 100 più scambiate con la mediana a 60 giorni di Volume×PrezzoMedio giornaliero.
