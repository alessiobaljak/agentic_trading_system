# Prova 319: risultati (vendere allo scoperto chi dice di avere una richiesta formale della SEC)

## Riepilogo
**La prova non passa. Esame intero: no** (versione fissata: anni in perdita 2017 e 2024; t robusto 1,33 invece di almeno 3). La fissata rende il 3,67% l'anno contro il 14,41% dello SPY, con discesa di -9,9% contro -33,7%.
Dei 3.819 $ guadagnati su 10.000 $, 1.929 $ sono interessi sui contanti. Gli eventi sono 63 in nove anni, non 100-200 l'anno come nel conto a mente: la gamba venduta è in media l'11% del conto.
Solo dati fino al 31/12/2024. Il secondo periodo non è stato aperto.

## La lettura scritta prima (versione fissata)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 3,67% contro 14,41%; -9,9% contro -33,7% | no |
| 2a. Probabilità di Sharpe sopra lo SPY almeno 0,80 | 0,14 (0,17 con i giorni veri); Sharpe oltre i contanti 0,40 contro 0,73 | no |
| 2b. Serie differenza con lo SPY, con lo sconto | 0,03 | no |
| 3. Nessun anno in perdita oltre gli interessi | 2017 (-4,3%) e 2024 (-5,6%) | no |
| 3. t robusto almeno 3 | 1,33 (1,18 con i giorni veri) | no |
| 3. Probabilità dell'esame, con lo sconto per 3 versioni | 0,81 (l'esame la calcola già sui giorni veri) | sì |
| 4. Segnale rimescolato: il criterio 1 passa al massimo in 10 giri su 200 | 0 su 200 | sì |

L'esame conta 2.853 giorni efficaci su 2.264 veri; accanto sono dati i numeri con il tetto ai giorni veri. L'esito non cambia.

## La prova come è scritta
Regole in `REGOLE.md`, letture in `AMBIGUITA.md` (le prime 14 scritte prima di ogni scarico; le aggiunte in fondo).

## Implementazione
File in `stock/ricerca/prova_319/`, non ancora salvati in git: `sec.py`, `cerca.py`, `filtro.py`, `documenti.py`, `eventi.py`, `scarica.py`, `conto.py`. Dati in `stock/ricerca/dati/p319/` (circa 7 MB).
Ordine: `cerca` -> `documenti` -> `eventi` -> `scarica` -> `conto`, tutti con `python3 -m stock.ricerca.prova_319.<nome>`. Seme 319.

## Dagli scarichi agli eventi
5.994 risultati della ricerca SEC (dichiarati e letti coincidono), 708 società; 378 hanno il primo documento prima del 2016; delle 330 restanti 166 erano nell'universo in quei giorni; 67 hanno un primo documento valido; 4 fuori universo all'entrata; **63 eventi** (47 solo in 10-Q o 10-K).
Per anno: 2016 2, 2017 12, 2018 3, 2019 7, 2020 4, 2021 13, 2022 6, 2023 6, 2024 10.

Controllo a mano di 50 eventi a caso, prima di ogni rendimento: **45 veri** (soglia 40), in `controllo_50.csv`. Lo ha fatto chi ha scritto il filtro, sulle parole estratte: non è un controllo indipendente. I 5 falsi sono rimasti fra gli eventi (nessuna correzione a mano).

## Versioni provate
Tre, tutte in `varianti.csv` insieme alle prove di sola informazione e al rimescolato.

| | Operazioni | Rendimento l'anno | Discesa più grande | Sharpe 252 | Spese (commissioni e prestito) | Anni in perdita | t | Conto finale |
|---|---|---|---|---|---|---|---|---|
| V1 (126 sedute, fissata) | 60 | 3,67% | -9,9% | 0,84 | 436 $ | 2017, 2024 | 1,33 | 13.819 $ |
| V2 (252 sedute) | 60 | 2,96% | -11,5% | 0,52 | 749 $ | 2017, 2019, 2024 | 0,68 | 12.996 $ |
| V3 (solo 10-Q e 10-K) | 45 | 3,00% | -8,5% | 0,82 | 318 $ | 2017, 2024 (composto: anche 2018) | 1,02 | 13.038 $ |
| SPY stessi giorni | - | 14,41% | -33,7% | 0,84 | - | - | - | 33.525 $ |

Nessuna versione chiude in esame. V2: probabilità dell'esame 0,62. V3: 0,72. Sharpe sopra lo SPY: V2 0,03, V3 0,07.

## Per anno (conto / oltre gli interessi / posizioni aperte in V1)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | 0,7% / 0,4% / 2 | 1,6% / 1,3% | 0,7% / 0,4% | 12,0% |
| 2017 | -3,3% / -4,3% / 12 | -6,4% / -7,4% | 0,7% / -0,2% | 21,7% |
| 2018 | 4,1% / 2,2% / 3 | 8,9% / 7,0% | 1,9% / -0,1% | -4,6% |
| 2019 | 7,0% / 4,9% / 7 | 0,4% / -1,7% | 5,1% / 3,0% | 31,2% |
| 2020 | 3,0% / 2,6% / 4 | 2,8% / 2,5% | 2,9% / 2,6% | 18,3% |
| 2021 | 3,3% / 3,2% / 11 | 5,1% / 5,0% | 0,8% / 0,7% | 28,7% |
| 2022 | 10,5% / 8,5% / 5 | 10,9% / 8,9% | 6,3% / 4,3% | -18,2% |
| 2023 | 8,9% / 3,7% / 6 | 7,2% / 2,1% | 9,3% / 4,1% | 26,2% |
| 2024 | -0,5% / -5,6% / 10 | -2,7% / -7,8% | -0,4% / -5,5% | 24,9% |

## Sensibilità e informazioni (V1; non entrano nel giudizio)
| Variante | Rendimento l'anno | Discesa | Esito |
|---|---|---|---|
| Prestito zero | 4,03% | -9,8% | non passa |
| Prestito 15% | 2,30% | -10,4% | non passa |
| Debito compensato | 3,67% (non c'è debito) | -9,9% | non passa |
| Senza i titoli oggi non facili (39 operazioni) | 2,14% | -9,9% | non passa, t 0,22 |
| Chiusure giornaliere al posto delle aste | 3,67% | -9,9% | non passa |

"Non facili oggi" sono 22 eventi su 63, compresi i simboli usciti che non sono più nell'elenco. Nessuna di queste cambia l'esito.

* Rimescolato: rendimento mediano 1,18% l'anno (dal -0,29% al 2,79% nel 90% dei giri); 199 giri su 200 stanno sotto la versione vera. Il titolo dell'evento va quindi peggio di un titolo a caso, ma troppo di rado per arrivare alla borsa.
* Gamba corta V1: 33 operazioni su 60 guadagnano, mediana 4,3%, somma 1.821 $ (senza contare la copertura). Migliori AGNT +458 $, MNTS +443 $, LCID +347 $, DKNG +300 $; peggiori UPST -790 $, TIME -225 $, HPQ -221 $, ICPT -189 $.
* Venduto davvero: V1 in media 11,4% del conto (massimo 31%), 3,1 posizioni in media (massimo 8 su 25). Nessuna posizione persa per quota intera o per il tetto del 200% (massimo raggiunto 63%; 109% in V2).
* Regola 201 (V1): 40 rinvii di seduta, 3 eventi saltati; 7 aumenti mensili saltati.

## Anomalie e possibili errori
* Il filtro del paragrafo è stato allargato dopo un primo giro (rifiutava veri eventi: sigle della società, "the company", "the SEC issued a subpoena" senza destinatario). Fatto prima di scaricare qualunque prezzo degli eventi o calcolare rendimenti: da 61 a 67 società con documento valido.
* 91 documenti scartati perché il paragrafo non nomina la SEC (campione di 8: richieste di altri uffici, scarto giusto); 9 "non destinataria" non ricontrollati dopo l'allargamento. Possibili eventi veri persi.
* Aste mancanti: 9 prezzi su 117 in V1 presi dalla chiusura. Minimo mancante per la regola 201 in 4 controlli (si usa la chiusura). Le barre scaricate di TBRG non combaciano con la serie (cambio di simbolo): vale la stessa sostituzione.
* IWM: Alpaca contro Yahoo diverge in singoli giorni di marzo 2020 (fino a 1,4 punti, si compensano), somma -0,35 punti in nove anni.
* La ricerca nel testo della SEC non è controllabile: un documento non indicizzato farebbe sembrare "primo" un documento successivo.

## Versioni non previste che proporrei (non eseguite)
* Evento = primo documento **valido** (non primo documento con la frase): più eventi. Cambia la domanda rispetto alla lettura letterale e andrebbe scritta come prova nuova.

## Domande aperte
* La frase "Evento = primo documento così di quella società: nessun documento precedente dal 2012 con una delle tre frasi" è stata letta alla lettera. Con l'altra lettura gli eventi sarebbero di più: la sessione vuole che resti così?

## Non verificato
Nessuna revisione indipendente; controllo dei 50 non indipendente; nessuna conferma su Alpaca di quali titoli fossero prestabili in quei giorni; borsa di quotazione non controllata evento per evento; aste non usate nel rimescolato (né in quello vero a confronto).

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`.
