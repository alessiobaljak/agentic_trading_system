# Prova 313: risultati (calcolati il 31 dicembre 2026, solo dati fino al 31 dicembre 2024)

## Riepilogo
**Esame intero: no.** La versione fissata (V1, 5 sedute) rende il 2,95% l'anno contro il 15,36% dello SPY degli stessi giorni. Anni in perdita (oltre gli interessi): 2017, 2020, 2023. Nessuna versione passa. Il 2025-2026 non è stato aperto.

| Condizione della lettura (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 2,95% contro 15,36%; discesa -17,2% contro -33,7% | no (rende meno) |
| 2. Probabilità di Sharpe sopra lo SPY almeno 0,80 | 0,03 | no |
| 2. Probabilità della serie differenza, sconto per 3 versioni | 0,02 | no |
| 3. Segnale rimescolato: il criterio passa al massimo in 5 giri su 100 | 0 su 100 | condizione rispettata |
| 4. Nessun anno in perdita | 2017, 2020, 2023 | no |
| 4. t robusto almeno 3 | 0,45 | no |
| 4. Probabilità almeno 0,80 (con sconto) | 0,37 | no |

Con i giorni efficaci mai sopra i giorni veri (2.225): t 0,45, probabilità di battere lo SPY 0,03. L'esito non cambia. Gli anni contati col guadagno composto oltre gli interessi sono gli stessi della somma.

Nessuna delle informazioni richieste (scarto, prestito zero o cinque volte, senza i non facili, debito compensato, senza spese) cambia l'esito.

## La prova come è scritta
`REGOLE.md` (congelato, non toccato). Letture chiuse prima dei rendimenti: `AMBIGUITA.md`.

## Implementazione
`dati.py` (universo, dieci liste, segnale), `scarica.py` (frazionamenti e aste), `prova.py` (conto, esame, rimescolato). Uscite: `risultati.json`, `serie.csv`, `rimescolato.csv`, `varianti.csv`; dati in `stock/ricerca/dati/p313/` (12 MB). Commit: non ancora salvato in git. Seme 313.

Si rifà con, in ordine: `python3 -m stock.ricerca.prova_313.scarica fraz`, `...dati`, `...scarica aste`, `...scarica resto`, `...prova`.

## Versioni provate
Tre (V1, V2, V3), tutte in `varianti.csv`, con le informazioni e il rimescolato. Nessuna interrotta da errori.

## Risultati per versione (1 marzo 2016 - 31 dicembre 2024, 2.225 sedute)
| | Operazioni | L'anno | Discesa più grande | Sharpe oltre i contanti | Spese in $ | Conto finale | t | Prob. batte SPY | Prob. con sconto |
|---|---|---|---|---|---|---|---|---|---|
| V1 (5 sedute) | 5.212 | 2,95% | -17,2% | 0,15 | 1.060 | 12.922 | 0,45 | 0,03 | 0,37 |
| V2 (10 sedute) | 5.221 | 4,18% | -18,1% | 0,24 | 1.721 | 14.357 | 0,73 | 0,05 | 0,47 |
| V3 (tutto il mese) | 4.854 | -11,61% | -81,8% | -0,34 | 1.747 | 3.363 | -0,79 | 0,00 | 0,04 |
| SPY | | 15,36% | -33,7% | 0,78 | | | | | |

Spese = commissioni, tasse, prestito e debito. Gamba venduta davvero: in media 90,7% del conto (V1), 90,7% (V2), 87,0% (V3); gamba comprata 87,3%, 87,7%, 72,2% (azioni intere). V1: 94 titoli saltati nella gamba venduta perché cari, 88 comprati a zero azioni.

## Per anno (guadagno del conto; fra parentesi oltre gli interessi)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 (da marzo) | 8,3 (8,0) | 3,7 (3,4) | -6,8 (-7,1) | 18,0 |
| 2017 | -1,9 (-2,8) | 4,3 (3,4) | 4,8 (3,9) | 21,7 |
| 2018 | 3,4 (1,5) | -1,7 (-3,7) | -2,9 (-4,8) | -4,6 |
| 2019 | 8,3 (6,3) | 4,0 (1,9) | -4,3 (-6,4) | 31,2 |
| 2020 | -9,5 (-9,9) | -4,4 (-4,8) | -16,9 (-17,3) | 18,3 |
| 2021 | 8,1 (8,1) | 10,1 (10,1) | -68,5 (-68,5) | 28,7 |
| 2022 | 3,5 (1,4) | 8,0 (5,9) | 36,6 (34,6) | -18,2 |
| 2023 | -0,2 (-5,3) | -3,6 (-8,8) | -4,0 (-9,2) | 26,2 |
| 2024 | 7,4 (2,4) | 18,6 (13,5) | 7,8 (2,7) | 24,9 |

## Informazioni (l'anno; fra parentesi anni in perdita)
| | V1 | V2 | V3 |
|---|---|---|---|
| Scarto 0,05% per lato | 0,43% (6) | 1,14% (4) | -13,22% (7) |
| Prestito zero | 3,40% (3) | 5,38% (3) | -10,04% (6) |
| Prestito 15% | 0,62% (6) | -0,76% (6) | -20,08% (8) |
| Senza i non facili da prestare | 3,26% (4) | 4,05% (3) | -11,01% (7) |
| NETTO al posto del SEGNALE | 4,44% (4) | 6,50% (4) | 3,34% (4) |
| Debito compensato dal ricavato | 2,95% (3) | 4,18% (3) | -11,66% (6) |
| Senza spese | 4,10% (3) | 6,24% (3) | -9,72% (6) |

Prima delle spese, i 25 comprati di V1 fanno in media +0,55% nelle 5 sedute e i 25 venduti +0,28% (per chi li ha venduti è una perdita).

## Sensibilità alle versioni vicine
Da 5 a 10 sedute cambia poco (2,95% e 4,18%). Tenere tutto il mese porta a -11,61%, quasi tutto per un titolo venduto (GameStop, gennaio 2021).

## Segnale rimescolato
100 giri su V1: il criterio passa 0 volte; rendimento mediano 0,90% l'anno, 95° percentile 3,46%. Il 12% dei giri rende più della V1.

## Anomalie e possibili errori
* V3, gennaio 2021: GameStop venduto allo scoperto e salito di 16 volte nel mese (perdita 4.895 $); 20 chiusure forzate in V3. È un fatto di mercato, non un errore dei dati.
* Aste mancanti: 1,0% delle aperture e 1,0% delle chiusure; lì si usa la barra del giorno. Al primo scarico mancava il 10% per cambi di simbolo e per righe del giorno prima: corretto prima di ogni rendimento (`scarica.py resto`).
* Lista 3 (utile lordo): il dato c'è solo per 500-590 titoli su 1.000; lista 6 per 725-750.
* Due giri di preparazione di `dati.py`, prima di ogni rendimento, hanno usato circa 4,8 GB di memoria, sopra il limite di 4 GB; corretto (3,4 GB) senza cambiare il segnale.
* Il file delle rettifiche comune ha reso neutri 76 giorni.

## Non verificato
Bilanci controllati a campione solo su tre società (Apple, Walmart, Microsoft: utile, cassa, attività, patrimonio); valori di borsa e voti delle liste non controllati a mano. Il legame fra serie e società e l'elenco dei frazionamenti sono presi come sono. La disponibilità al prestito nel passato non si conosce. Lo studio di partenza non è stato letto.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
Sono in `AMBIGUITA.md` (15 punti, con l'ora).
