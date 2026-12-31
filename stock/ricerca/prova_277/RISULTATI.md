# Prova 277: le società dove si lavora meglio. Risultati 2016-2024 (31 dicembre 2026)

## Riepilogo
**esame intero: no** (t robusto 2,29 sotto 3; anni in perdita 2018 e 2022, al massimo 1). **La lettura non passa**: V1 rende più dello SPY ma con una discesa peggiore, e le probabilità di batterlo sono 0,49 e 0,70. **Non è promettente.** Il periodo chiuso non va aperto. Con i giorni efficaci mai sopra quelli veri il verdetto non cambia (t 2,17). Gli anni in perdita col guadagno composto oltre gli interessi sono gli stessi due.

## La prova come è scritta, e scala di tempo
Vale `REGOLE.md`: «Si compra all'asta d'apertura, si tiene fino alla classifica dell'anno dopo» e «Si usa dal quinto giorno di borsa dopo l'annuncio, all'apertura». V1 è tutta la classifica quotata a quote uguali; V2 solo chi c'era anche l'anno prima. Barre giornaliere, un cambio l'anno, conto da 10.000 $.

## Le condizioni della lettura (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY degli stessi giorni | +270,8% contro +235,3% (15,7% l'anno contro 14,4%) | sì |
| 1. Discesa massima non peggiore | -39,2% contro -33,7% | **no** |
| 2. Sharpe sopra quello dello SPY, probabilità almeno 0,80 | Sharpe oltre gli interessi 0,723 contro 0,734; probabilità 0,49 (0,49 coi giorni veri) | **no** |
| 2. Serie V1 meno SPY, sconto per 2 versioni, almeno 0,80 | 0,70 (+1,6 punti l'anno per somma, t 0,62) | **no** |
| 3. Panieri a caso che passano il criterio 1 (al massimo 5%) | 0,0% | sì |
| 3. V1 nel 5% migliore per rendimento | solo l'1,5% dei panieri rende almeno quanto V1 | sì |
| 4. Esame: al massimo un anno in perdita | 2 (2018, 2022) | **no** |
| 4. Esame: t robusto da 3 | 2,29 (2,17 coi giorni veri) | **no** |
| 4. Esame: probabilità da 0,80, con lo sconto | 0,98 (0,98 coi giorni veri, senza sconto) | sì |

La condizione 3 passa anche se V1 non passa il criterio 1: i panieri a caso fanno molto peggio (mediana +157%, 95° su 100 +238%, discesa mediana -39,9%; solo lo 0,4% ha una discesa non peggiore dello SPY).

## Tabella delle versioni contro lo SPY
| | Finale da 10.000 $ | Totale | L'anno | Discesa | Sharpe oltre interessi | Spese | Scambi | t | Prob. di battere lo SPY | Differenza con sconto | Esame intero |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 37.076 | +270,8% | 15,7% | -39,2% | 0,723 | 51 $ | 453 | 2,29 | 0,49 | 0,70 | no |
| V2 | 39.755 | +297,6% | 16,6% | -37,3% | 0,760 | 48 $ | 363 | 2,45 | 0,53 | 0,79 | no |
| SPY | 33.525 | +235,3% | 14,4% | -33,7% | 0,734 | 0 | | | | | |

Anche V2 non passa (discesa peggiore, anni 2018 e 2022, t 2,45, coi giorni veri 2,28).
Dal giorno della prima entrata (solo informazione): V1 +270,6%, SPY +242,8%, stesse discese.

## Anno per anno
| Anno | V1 | V2 | SPY | V1 oltre interessi (composto) | V1 quotate comprate | V2 | Private o non quotate |
|---|---|---|---|---|---|---|---|
| 2016 | +13,9% | +13,8% | +12,0% | +13,6% | 34 | 31 | 66 |
| 2017 | +30,8% | +30,1% | +21,7% | +29,9% | 39 | 32 | 61 |
| 2018 | -3,6% | -1,7% | -4,6% | -5,6% | 44 | 37 | 56 |
| 2019 | +28,1% | +29,2% | +31,2% | +26,0% | 44 | 36 | 56 |
| 2020 | +22,2% | +23,5% | +18,3% | +21,9% | 41 | 38 | 59 |
| 2021 | +24,5% | +32,2% | +28,7% | +24,4% | 49 | 31 | 51 |
| 2022 | -21,4% | -25,3% | -18,2% | -23,4% | 46 | 38 | 54 |
| 2023 | +38,7% | +42,6% | +26,2% | +33,6% | 51 | 39 | 49 |
| 2024 | +21,4% | +21,5% | +24,9% | +16,3% | 51 | 47 | 49 |

Settori di V1 (dal campo «Industry» di Fortune): informatica 23-39% secondo l'anno, finanza e assicurazioni 18-28%, poi alberghi 8-12% e commercio. Tutto in `risultati.json`.

## Dato e controlli
* Classifiche 2015-2024: 100 nomi per anno (100%), da Fortune; membri uguali a quelli di Great Place to Work 2016-2024 (`classifiche.csv`).
* Date di annuncio (`date_annuncio.csv`): 5/3/2015, 3/3/2016, 9/3/2017, 15/2/2018, 14/2/2019, 18/2/2020, 12/4/2021, 11/4/2022, 4/4/2023, 4/4/2024.
* Legami (`legami_a_mano.csv`, `legami.csv`): 20 presi a caso fra quelli con un titolo, ricontrollati sui dati della SEC, **0 sbagliati** (`controllo_20_legami.csv`). I 114 nomi esclusi, cercati nell'elenco SEC: nessuna società quotata persa.
* Tutte le società contate come quotate hanno barre alla data di annuncio e al giorno d'entrata.
* Chi è uscito dalla borsa mentre era in portafoglio: WFM, ULTI, RHT, PS, CTXS, XM, HZNP, NS.

## Implementazione
`scarica.py`, `classifiche.py`, `legami.py`, `controllo_legami.py`, `controllo_esclusi.py`, `prova.py`, `stampa.py` (più `sbircia.py`, `struttura.py`, `date.py`, `nomi.py`, `diverse.py`, `esplora.py`, `guarda.py`, `guarda2.py`, di sola ispezione). Si rifà con `python3 classifiche.py`, `python3 legami.py`, `python3 prova.py` da questa cartella. Seme 277. Commit: non letto e nulla salvato in git.

## Versioni provate
Due, V1 e V2, una volta ciascuna (`varianti.csv`). Nessun'altra.

## La versione migliore e le vicine
V2 è un po' meglio di V1 (rendimento, discesa, Sharpe, differenza 0,79 contro 0,70), ma V1 è quella fissata. La differenza fra le due è piccola: il risultato non dipende dal filtro dell'anno prima.

## Anomalie e possibili errori nei dati
* **JWN, 26/3/2018**: chiusura 64,13 $ contro 46,36 il giorno prima e 47,37 il giorno dopo, anche nel file per titolo di Alpaca. Probabile barra sbagliata, **non verificata** (la seconda fonte ha rifiutato la richiesta) e **non corretta**. Vale circa +0,9% del conto per un giorno, poi torna indietro; nessuno scambio cade lì.
* Le pagine di Fortune e di Great Place to Work riscrivono alcuni nomi con quello di oggi.
* La SEC ha risposto più volte «troppe richieste»: ho rilanciato il controllo dopo una pausa, tenendo le risposte già avute.
* Atlassian 2019 non ha una società nel legame delle serie (allora era inglese): contata per simbolo.

## Cosa non è verificato
* Le date di annuncio vengono solo dai dati della pagina di Fortune (nessun comunicato letto).
* Che le pagine di oggi siano identiche alle classifiche pubblicate allora (le due fonti coincidono, ma sono entrambe di oggi).
* Che le regole siano salvate in git (non ho letto git, come richiesto).
* Le 72 voci di legame non estratte a sorte non sono state ricontrollate una per una.
* Nessuna revisione indipendente.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
Tutte in `AMBIGUITA.md` (con l'ora, prima di ogni rendimento), con la tabella di dove sta ogni costo.
