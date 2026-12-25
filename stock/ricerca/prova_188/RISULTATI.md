# Prova 188: il modello della notte rifatto per tenere le azioni da una chiusura alla successiva. Risultati

## Riepilogo
**NON PASSA.** La V0 non soddisfa nessuna delle 6 condizioni: **-9,1% l'anno** contro +13,6% dello SPY, discesa -51% contro -34%,
2 anni positivi su 7. Anche le altre tre versioni perdono. Nei rimescolati la prova passa 0 volte su 20 (limite: 1). Il periodo chiuso non si apre.

Il modello ha un piccolo potere di previsione sul giorno intero, ma vale circa **+4% l'anno prima delle spese** e le spese ne costano circa 14.

## La prova come è scritta
Regole: `REGOLE.md` (scritte il 25/12/2026, prima di ogni calcolo). Citazione: «Ogni giorno alle 15:45 si ordinano i titoli per previsione. Leva 1:
metà conto in 25 comprati, metà in 25 venduti allo scoperto [...] un titolo in mano resta finché la sua previsione è fra le prime 100 (comprati) o le ultime 100 (venduti)».
La V0 passa solo se valgono tutte le condizioni 1-6. Scala di tempo: un giorno, scambi alle aste di chiusura peggiorate dello scarto. Sviluppo 2/1/2018 - 31/12/2024.

## Controlli prima dei rendimenti: tutti superati
1. **V2 della 176 rifatta**: differenza massima 0 sia sulla tavola di partenza (2.490.726 righe) sia sull'elenco completo (2.527.660 righe). File `risultati/controllo1_v2.csv`.
   La prima esecuzione segnava «righe diverse» per un errore d'ordine del mio controllo (i file salvati sono anno per anno); corretto l'ordine, differenza 0.
2. **Chiusura su chiusura = notte per giorno**: entro 0,05% nel 100% delle 2.523.137 righe con le aste (3.074 righe senza il giorno dopo). Le 20 differenze più grandi
   sono tutte zero alla sesta cifra (`risultati/controllo2_differenze.csv`, `controllo2_differenze_livelli.csv`).
3. **Niente prezzi dopo le 15:45**: disturbando a caso tutti i prezzi successivi, i 25 dati d'ingresso non cambiano (differenza 0, 5 giorni per 2 gruppi,
   `risultati/controllo3_disturbo.csv`). In ogni allenamento il bersaglio finisce prima dell'anno di prova (verificato nel codice, `dati/p188/info_*.json`).

## Implementazione
`prova.py` (prezzi, bersagli, modelli), `conto.py` (portafoglio, esame, rimescolati, semi), `controlli.py`, `diagnosi.py`, `aste_dopo.py`, `test_prova188.py` (8 prove superate).
Scelte sui punti ambigui: `AMBIGUITA.md` (26 punti, nessuno cambia il senso della prova). Dati intermedi in `stock/ricerca/dati/p188/` (circa 0,8 GB, ignorati da git, rigenerabili).
**Il codice non è salvato in un commit**: il commit scritto in `varianti.csv` (f578fdbb) è quello di partenza, non contiene il codice della 188.
Seme fisso: 1-5 per il modello, 1001-1020 per i rimescolati. Ordine: `partenza`, `completo`, `modelli NOTTE,H1,H3,H5`, `modelli H1g1,...,H1g5`, `conto`.

## Versioni provate
Quattro, più il controllo di fragilità con 5 altri gruppi di semi. Registro: `varianti.csv`. Nessuna fallita per errore, nessuna versione aggiunta.

## Risultati (1.760 giorni, interessi compresi)
| Versione | Annuo | Discesa | Anni positivi | t robusto | Probabilità di battere lo SPY (Sharpe / serie differenza) | Spese per 1,5 | Spese per 0 | Condizioni superate |
|---|---|---|---|---|---|---|---|---|
| **V0** (1 seduta, cuscinetto) | **-9,1%** | -51% | 2 su 7 | -1,50 | 0,001 / 0,004 | -15,1% | +4,1% | 0 su 6 |
| V1 (3 sedute) | -3,5% | -44% | 3 su 7 | -0,59 | 0,010 / 0,022 | -6,8% | +3,5% | 0 su 6 |
| V2 (5 sedute) | -2,5% | -39% | 3 su 7 | -0,51 | 0,010 / 0,027 | -5,3% | +3,2% | 0 su 6 |
| V3 (1 seduta, senza cuscinetto) | -9,9% | -54% | 1 su 7 | -1,67 | 0,000 / 0,003 | -18,1% | +9,3% | 0 su 6 |
| SPY | +13,6% | -34% | 5 su 7 | | | | | |

Sharpe oltre i contanti: V0 -0,54, V1 -0,22, V2 -0,18, V3 -0,60, SPY +0,64. Contanti: 2,4% l'anno.

| Anno | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| V0 | -6,3% | -14,9% | -17,3% | +1,3% | +3,3% | -14,3% | -13,1% |
| SPY | -5,6% | +31,1% | +18,4% | +28,6% | -18,2% | +26,2% | +24,9% |
| V1 | -1,2% | -14,4% | +3,3% | -21,7% | +23,3% | -10,2% | +3,1% |
| V2 | +1,5% | -15,7% | -3,2% | -7,6% | +29,1% | -16,3% | +0,9% |
| V3 | -15,3% | -14,6% | -12,8% | +9,5% | -3,4% | -15,4% | -14,6% |

Condizioni della V0: 1 no (rende meno dello SPY e scende di più); 2 no (2 anni positivi, anno peggiore -17%); 3 no; 4 no; 5 no (-17 punti rispetto ai contanti); 6 no (negativa anche senza il 2020: -7,7%).

## Misure da riportare (V0, fra parentesi V1 / V2 / V3)
* **Rotazione**: cambia il 49% dei posti al giorno (22% / 17% / 72%); si scambia il 98% del conto al giorno. Giorni medi in mano 2,0 (4,5 / 5,7 / 1,4). Pesi fra 1% e 3%.
* **Guadagno per posizione al giorno**: comprati +0,085% prima delle spese e +0,026% dopo; venduti -0,041% prima e -0,090% dopo (perdono anche senza spese).
* **Notte e giorno**, punti l'anno sul conto (somma, non composto), prima delle spese:

| V0 | Notte | Giorno | Scarto e tassa | Prestito |
|---|---|---|---|---|
| Comprati | +10,8 | -0,1 | -7,4 | |
| Venduti | -9,8 | +3,7 | -4,7 | -1,5 |

  La notte dei comprati è restituita quasi tutta dalla notte dei venduti; resta poco del giorno.
* **Correlazione giornaliera**: con la 176 V2 0,04 (V1 0,08, V2 0,07, V3 0,04); con lo SPY -0,01.
* **Giorni in guadagno** 50%, **mesi in guadagno** 40% (50% / 50% / 40%).
* **10.000 $ in azioni intere** (V0): -7,1% l'anno, discesa -45%, investito 43% comprato e 46% venduto, correlazione con le frazioni 0,98.
* **Rimescolati** (20): annuo minimo -24,2%, mediana -21,5%, massimo -17,6%; prima delle spese da -3,2% a +5,3%; nessuna condizione superata in nessun giro.
* **Altri semi** (V0): 6-10 -9,2%; 11-15 -6,1%; 16-20 -7,0%; 21-25 -9,2%; 26-30 -7,8%. Minimo -9,2%, mediana -7,8%, massimo -6,1%.
* **Allineamento** (controllo, non una versione; `risultati/legame_previsioni.csv`): il legame medio di giorno in giorno fra previsione e rendimento è positivo ma piccolo
  (V0 0,015 sul giorno intero; il modello della notte 0,024 sulla notte, -0,010 sul giorno dopo, 0,001 sul giorno intero).

## Versione migliore e vicine
La meno peggio è la V2 (-2,5% l'anno). Più lungo è il bersaglio, meno si scambia e meno si perde, ma prima delle spese rendono tutte poco (+3% / +4%). La V3, senza
cuscinetto, rende di più prima delle spese (+9,3%) e perde di più dopo. Nessuna si avvicina all'esame.

## Problemi aperti
1. **Aste di un'altra società dopo l'uscita** (difetto dei dati, `dati/p176d`): GRUB 15/6/2021 (-69%), CZR 21/7/2020 (+210%), WES 28/2/2019 (-32%), SPB 16/7/2018 (-4%)
   (`risultati/aste_dopo_l_ultima_barra.csv`). Il simbolo era passato a un altro titolo. Scartate solo nel rendimento della 188 (scelta presa prima di ogni rendimento, punto 26);
   **i file non sono corretti**, e la «notte» della tavola della 176 per l'ultimo giorno di quei 4 titoli usa quelle aste (3 oltre il 20%). Da valutare per la 176: non ho calcolato se e quanto la tocca.
2. **Fusioni in contanti non riconosciute**: l'elenco delle operazioni societarie di Alpaca non ha fusioni in contanti prima del 2020 e ne manca alcune del 2020.
   Così TSRO, LOXO (2019), ARQL, THOR (gennaio 2020), che credo comprate in contanti (a memoria, non verificato sui dati), hanno preso il -30%. La regola lo chiama prudente.
   La V0 ha 13 penalità sui comprati: al massimo circa 1,1 punti l'anno, non cambia l'esito. Vale per ogni prova che userà quell'elenco.
3. **Titoli non facili da prestare**: l'elenco è quello del 24/12/2026 (come nella 176), quindi usa un'informazione di oggi; gli usciti dalla borsa sono ammessi senza sapere.
4. Il 2018-2024 non è cieco per i dati d'ingresso e i parametri (dichiarato nelle regole).

## Varianti non previste che proporrei (non eseguite)
Nessuna: prima delle spese il margine è troppo piccolo perché un ritocco del cuscinetto o dell'orizzonte lo renda utile.

## Domande aperte
* La sessione principale vuole far controllare l'effetto del punto 1 sulla 176 V2?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`. Le più pesanti: allenamento sulle tavole di partenza e giudizio sull'elenco completo; `prudente()` della 176 non applicata; correzione
degli scorpori solo sul rendimento; pesi riportati al 2% solo se escono da 1%-3%; V3 uguale a un cuscinetto di 25; aste dopo l'ultima barra scartate.
