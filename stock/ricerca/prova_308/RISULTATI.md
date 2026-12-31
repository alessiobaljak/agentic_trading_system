# Prova 308: vendere dopo le azioni date in privato

## Riepilogo
**Non passa.** La versione fissata perde il 39,9% l'anno contro +14,6% dello SPY, con discesa -99,0% contro -33,7%. **Esame intero: no** (anni in perdita: tutti, 2016-2024).
La perdita nasce dal prestito contato a lotti di 100 azioni sui titoli oggi non facili (8.816 $ di prestito su un conto di 10.000 $).
Il verdetto non cambia senza i lotti (+1,3% l'anno) né con il prestito a zero (+3,8%): sempre molto sotto lo SPY.
Il periodo 2025-2026 non è stato letto né calcolato.

## La prova come è scritta
`REGOLE.md` (con la nota della sessione). Ambiguità chiuse alle 18:40 UTC del 31/12/2026, prima di ogni rendimento: `AMBIGUITA.md`.

## Implementazione
`comune.py`, `passo1_cerca.py` (ricerca SEC), `passo2_societa.py` (universo largo ed elenco depositi), `dati.py` (eventi e prezzi), `conto.py`, `prova.py` (versioni, esame, rimescolato), `controlli.py`, `controllo_ora.py`.
Non salvati in git. Dati in `ricerca/dati/p308/` (7 MB dopo la pulizia; `tavola.parquet` si rifà con `passo2_societa.py`). Usa anche `dati/p285/splits_tutti.json` (elenco grezzo dei frazionamenti di Alpaca). Nessuna richiesta ad Alpaca.
Per rifare: `python3 -m stock.ricerca.prova_308.passo2_societa`, poi `...prova`, poi `...prova rimescolato` (seme 308).

## Eventi
* 28.549 depositi con la voce 3.02; fuori 1.083 rettifiche, 2.928 con la voce 2.01, 2.213 di società veicolo: restano 22.325.
* 9.356 hanno una serie di prezzi legata; 3.088 passano il filtro largo; **3.044 eventi** (1.366 società) passano l'universo il giorno del segnale.
* Ora di accettazione: nessuna mancante; 12 su 12 a campione identiche all'indice del deposito.

## Versioni provate
Tre (126, 63, 252 sedute), nessuna in più. Registro `varianti.csv`: 3 versioni per 7 modi di contare i costi, più 2 giri rimescolati.

## Risultati (2016-2024)
SPY negli stessi giorni: +14,6% l'anno, discesa -33,7%. «Sharpe» è su 252 giorni, non al netto degli interessi.

| Versione | Operazioni | L'anno | Discesa | Sharpe | Prestito $ | Spese $ | Non apribili | t robusto | Probabilità (a) / (b) |
|---|---|---|---|---|---|---|---|---|---|
| 1 (126, fissata) | 744 | -39,9% | -99,0% | -4,24 | 8.816 | 68 | 1.962 | -9,97 | 0,00 / 0,00 |
| 2 (63) | 1.349 | -38,9% | -98,8% | -3,73 | 9.552 | 134 | 1.302 | -11,56 | 0,00 / 0,00 |
| 3 (252) | 536 | -39,8% | -99,0% | -4,56 | 8.952 | 56 | 2.140 | -11,47 | 0,00 / 0,00 |

Versione fissata, condizione per condizione:
* più dello SPY con discesa non peggiore: **no** (-39,9% contro +14,6%; -99,0% contro -33,7%);
* (a) Sharpe sopra lo SPY: probabilità 0,00; (b) differenza con lo sconto per 3 versioni: 0,00; soglia 0,80: **no**;
* esame intero: netto non positivo, t robusto -9,97 (serve 3), probabilità con lo sconto 0,00, 9 anni in perdita: **no**;
* giorni efficaci 1.287 su 2.263 (sotto i giorni veri): il tetto non cambia nulla;
* segnale rimescolato: il criterio passa 0 volte su 1.000 (soglia 5); 895 giri su 1.000 rendono quanto la versione vera o di più.

## Per anno (conto della versione, fra parentesi quello oltre gli interessi, composto)
| Anno | 1 | 2 | 3 | 1 senza lotti (informazione) | SPY |
|---|---|---|---|---|---|
| 2016 | -41,7 (-42,0) | -35,9 (-36,2) | -42,6 (-42,9) | -16,7 (-17,0) | 13,6 |
| 2017 | -44,0 (-45,0) | -26,9 (-27,9) | -48,3 (-49,2) | 3,8 (2,8) | 21,7 |
| 2018 | -48,8 (-50,8) | -33,2 (-35,1) | -46,4 (-48,3) | -0,2 (-2,1) | -4,6 |
| 2019 | -47,2 (-49,3) | -42,1 (-44,2) | -50,9 (-53,0) | 1,3 (-0,8) | 31,2 |
| 2020 | -58,3 (-58,7) | -41,3 (-41,7) | -56,9 (-57,3) | -9,5 (-9,8) | 18,3 |
| 2021 | -54,8 (-54,8) | -55,8 (-55,8) | -45,0 (-45,0) | 8,0 (7,9) | 28,7 |
| 2022 | -37,3 (-39,4) | -34,5 (-36,5) | -41,7 (-43,7) | 29,8 (27,8) | -18,2 |
| 2023 | -2,5 (-7,6) | -42,2 (-47,3) | -9,1 (-14,3) | 5,2 (0,0) | 26,2 |
| 2024 | 1,6 (-3,5) | -32,5 (-37,6) | 7,0 (1,9) | -4,0 (-9,1) | 24,9 |

Anni in perdita col guadagno composto oltre gli interessi: gli stessi dell'esame per le tre versioni (9, 9, 8).

## Sensibilità (solo informazione; versione 1 / 2 / 3, rendimento l'anno)
| Modo | L'anno | Discesa versione 1 | Anni in perdita versione 1 |
|---|---|---|---|
| criterio (lotti sui non facili) | -39,9 / -38,9 / -39,8 | -99,0 | 9 |
| senza lotti, 3% sul valore | 1,3 / 1,6 / 1,9 | -29,4 | 5 |
| lotti su tutti | -41,1 / -40,9 / -41,4 | -99,2 | 9 |
| prestito 0 | 3,8 / 4,0 / 4,1 | -24,2 | 3 |
| prestito 15% (con lotti) | -43,4 / -41,8 / -42,9 | -99,5 | 6 |
| debito compensato | come il criterio | -99,0 | 9 |
| senza i titoli oggi non facili | -4,3 / -2,9 / -3,6 | -34,5 | 8 |

Senza lotti: 1.917 operazioni, 365 non apribili, 844 su titoli oggi non facili, t -0,07, probabilità 0,01 / 0,03. Il rimescolato senza lotti passa 0 volte su 1.000, rende in mediana -1,7% l'anno, e solo 4 giri su 1.000 rendono quanto la versione vera.

Segnale lordo (media per evento, senza spese né limiti del conto): nelle 126 sedute il titolo fa in media +3,1% (mediana -0,9%), IWM negli stessi giorni +5,4%.

## Posizioni
Versione 1: 404 operazioni su 744 sono su titoli oggi non facili da prestare (1.305 eventi su 3.044). Uscite per sparizione: 11 (8 acquisti, 2 fallimenti, 1 altro); senza lotti 20 (16, 2, 2). Chiusure forzate per margine: 3.

## Anomalie e possibili errori
* Il prestito a lotti di 100 azioni su posizioni di poche decine di dollari consuma quasi tutto il conto: è la regola scritta applicata a 10.000 $, non un effetto del segnale. La scelta su quali titoli sono «difficili» usa il segno di oggi (non c'è il dato storico): è prudente e probabilmente troppo severa. Non cambia il verdetto.
* Con il conto quasi azzerato le posizioni diventano minuscole: dopo i primi anni la versione del criterio rappresenta poco il segnale.
* «Senza i titoli oggi non facili» sceglie col senno di poi (toglie chi poi è sparito): non usarlo come risultato.
* 81 correzioni di frazionamenti e scorpori. 21 salti oltre 2,5 volte dentro le tenute: a occhio notizie di società biotecnologiche, non controllati uno per uno sulle fonti.
* 58% dei depositi senza una serie di prezzi legata: in gran parte dovrebbero essere titoli sotto le soglie, ma non è stato verificato.
* Le sparizioni sono poche (circa l'1% delle operazioni): da controllare se le serie dei prezzi perdono società uscite dalla borsa.
* Il 2016 è incompleto (le barre partono da gennaio 2016, nessuna posizione dal 2015).
* La ricerca della SEC ha risposto spesso con errore 500 (ripetuto) e una volta ha chiesto di aspettare (403, attesa di 10 minuti).

## Versioni non previste che proporrei (non eseguite)
Nessuna: il rendimento resta molto sotto lo SPY anche con il prestito a zero.

## Domande aperte
* Per le prove con molti corti piccoli: quali titoli si considerano «difficili da prestare» sul passato, visto che il dato storico non c'è? Qui ho usato il segno di oggi per i lotti, con accanto «senza lotti» e «lotti su tutti».

## Letture scelte
In `AMBIGUITA.md` (13 punti). Aggiunto dopo i risultati, solo come informazione: il rimescolato senza lotti.

## Non verificato
Nessun controllo a mano su un campione di moduli (che la voce 3.02 sia davvero una vendita privata di azioni e non, per esempio, di obbligazioni convertibili o azioni ai dirigenti: le regole non chiedono di distinguerle); frazionamenti non in elenco; memoria usata non misurata.
