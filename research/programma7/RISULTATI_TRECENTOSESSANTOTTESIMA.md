# Prova 368 — risultati (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. Tutte perdono già prima delle spese (lordo negativo); le spese aggiungono il resto. Il periodo 2025-2026 non è stato letto. La credibilità la valuta il revisore separato, se la sessione principale lo chiede.

## La prova come è scritta
File delle regole `TRECENTOSESSANTOTTESIMA.md`, con «Chiuso prima del calcolo» (punti 1-6). Quota delle 100 monete sopra l'apertura delle 00:00 alla chiusura delle 11:00; almeno 0,90 si compra, al massimo 0,10 si vende, le 20 più scambiate senza Bitcoin ed Ether, un ventesimo l'una, dalle 12:00 alle 00:00. Conto composto da 1.000 USDT.

## Implementazione
* Programma: `research/programma7/trecentosessantottesima.py` (seme 368), dati solo da `research/src/lettori.py`, fino al 31 dicembre 2024. Commit di partenza `00ef414b`; il programma non è ancora salvato in git.
* Uscite: `research/programma7/risultati_trecentosessantottesima/` (`settimane_`, `giorni_`, `operazioni_` per A, B, C; `giorni_segnale.csv`; `controllo_caso_*.csv`; `misure.json`).
* Per il periodo chiuso il programma vuole `le.apri(368)` e date nuove in `DAL` e `AL`.
* Controlli fatti con un secondo calcolo: lordo di tutte le operazioni di A a uscita regolare uguale a quello rifatto dalle candele; funding uguale su 80 operazioni a campione; segnale uguale su 21 giorni a campione; netto = lordo − spese − funding. `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 passati.

## Versioni provate
Tre, quelle dichiarate (A principale, B, C). Registro: `research/trials/trecentosessantottesima.csv`, una riga per versione.

## Esame
|  | A (due lati) | B (solo in su) | C (solo in giù) |
|---|---|---|---|
| Netto (media settimanale per 52) | -33,6% | -13,3% | -21,3% |
| Anni positivi su 4 (somma) | 0 | 1 | 1 |
| t robusto (serve almeno 3) | -1,98 | -1,30 | -1,26 |
| Probabilità (serve almeno 0,80) | 0,032 | 0,095 | 0,115 |
| Settimane / efficaci | 208 / 269 | 208 / 275 | 207 / 249 |
| Esito | non passa | non passa | non passa |

Motivi: netto non positivo, almeno un anno in perdita, t sotto 3, probabilità sotto 0,80, per tutte e tre.

## Risultati per versione
|  | A (due lati) | B (solo in su) | C (solo in giù) |
|---|---|---|---|
| Rendimento composto | -80,7% | -47,6% | -67,5% |
| Somma dei giorni | -133,0% | -52,8% | -88,5% |
| Lordo (somma) | -75,9% | -19,8% | -58,6% |
| Spese (somma) | +51,5% | +30,1% | +27,0% |
| Funding pagato (somma) | +5,6% | +2,9% | +2,8% |
| Sharpe settimanale (52) | -0,87 | -0,56 | -0,57 |
| Sharpe giornaliero (365) | -0,85 | -0,55 | -0,65 |
| Discesa più grande | -81,2% | -59,3% | -67,7% |
| Discesa ai prezzi peggiori | -81,3% | -60,1% | -68,1% |
| Operazioni / giorni operati | 7701 / 438 | 4471 / 231 | 3988 / 207 |
| Durata media (ore) | 12,0 | 12,0 | 12,0 |
| Quota vinte | 44,7% | 42,6% | 47,3% |
| Vincita / perdita media | +3,7% / -3,6% | +3,5% / -3,0% | +3,8% / -4,3% |
| Lordo medio per operazione | -0,2% | -0,1% | -0,3% |
| Netto medio per operazione | -0,36% | -0,24% | -0,46% |
| Costo medio (andata e ritorno) | 0,14% | 0,14% | 0,14% |
| Ordini saltati sotto il minimo | 1058 | 148 | 152 |

## Risultati per anno
| Versione | Anno | Composto | Netto (somma) | Lordo | Spese | Funding | Operazioni | Giorni | Vinte | Lordo medio |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -64,0% | -89,7% | -69,9% | +15,6% | +4,2% | 2318 | 125 | 40,8% | -0,63% |
| A | 2022 | -11,5% | -1,2% | +15,5% | +15,6% | +1,1% | 2348 | 139 | 47,4% | +0,14% |
| A | 2023 | -21,5% | -22,5% | -12,1% | +10,5% | -0,0% | 1545 | 90 | 43,6% | -0,15% |
| A | 2024 | -22,8% | -19,6% | -9,4% | +9,9% | +0,3% | 1490 | 84 | 47,5% | -0,14% |
| B | 2021 | -28,3% | -28,9% | -15,1% | +9,8% | +4,0% | 1467 | 77 | 40,1% | -0,21% |
| B | 2022 | -29,4% | -30,6% | -22,9% | +8,8% | -1,0% | 1294 | 67 | 43,5% | -0,36% |
| B | 2023 | -10,6% | -10,7% | -5,1% | +6,3% | -0,6% | 918 | 46 | 38,5% | -0,09% |
| B | 2024 | +15,9% | +17,3% | +23,2% | +5,3% | +0,6% | 792 | 41 | 50,4% | +0,59% |
| C | 2021 | -50,6% | -62,1% | -55,7% | +6,2% | +0,3% | 909 | 48 | 41,6% | -1,30% |
| C | 2022 | +21,6% | +28,9% | +40,5% | +9,3% | +2,3% | 1388 | 72 | 51,5% | +0,61% |
| C | 2023 | -15,0% | -14,7% | -8,1% | +6,0% | +0,6% | 877 | 44 | 49,4% | -0,19% |
| C | 2024 | -36,2% | -40,6% | -35,4% | +5,5% | -0,3% | 814 | 43 | 44,2% | -0,88% |

## Casi contati
| Anno | In su | In giù |
|---|---|---|
| 2021 | 77 | 48 |
| 2022 | 67 | 72 |
| 2023 | 46 | 44 |
| 2024 | 41 | 43 |

Coincidono con quelli scritti nelle regole. Monete tolte dalla quota perché ferme: 9 monete-giorno; per un prezzo mancante: 10.

## Controlli scritti prima
|  | A (due lati) | B (solo in su) | C (solo in giù) |
|---|---|---|---|
| Conto severo, composto | -88,4% | -61,5% | -76,0% |
| Ritardo di un'ora, composto | -82,6% | -26,2% | -79,6% |
| Ritardo di un'ora, lordo | -87,6% | +16,4% | -109,9% |
| Senza i 5 giorni migliori | -89,6% | -66,6% | -82,9% |
| Senza la settimana migliore | -85,6% | -53,0% | -74,7% |
| Caso: estrazioni su 200 sotto il vero, composto | 14 | 64 | 7 |
| Caso: estrazioni su 200 sotto il vero, Sharpe | 32 | 54 | 47 |
| Caso: estrazioni su 200 sotto il vero, lordo | 24 | 60 | 24 |
| Caso: mediana del composto | -55,2% | -33,3% | -30,4% |
| Caso: 95° percentile del composto | +20,2% | +37,0% | +42,8% |

Nel controllo a caso la mediana del lordo è circa zero: il vero sta nella parte bassa delle 200 estrazioni (A: 24 su 200 sotto il vero sul lordo). La perdita mediana del caso viene soprattutto dalle spese.

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni (i valori vicini delle soglie li prova il revisore). Il lato in su (B) perde 2021-2023 e guadagna nel 2024; il lato in giù (C) guadagna solo nel 2022. Con il ritardo di un'ora B migliora (lordo positivo, netto ancora negativo), A e C peggiorano.

## Anomalie e possibili errori
* Conto in forte discesa in A: 1058 ordini su 8.760 saltati perché sotto il minimo (Bitcoin ed Ether esclusi; contano i minimi da 20 USDT e il passo delle quantità). Quindi A non è esattamente la somma di B e C.
* LUNAUSDT, entrata del 12 maggio 2022: il contratto sparisce e l'uscita è all'ultima chiusura, vendita allo scoperto con +73% sulla posizione (in A e C; a favore della strategia).
* Con il ritardo di un'ora una vendita allo scoperto di LUNAUSDT (11 maggio 2022) perde il 126% della posizione: la liquidazione non è simulata (sul conto pesa un ventesimo).
* Peggiore operazione senza ritardo: 1000PEPEUSDT venduta il 13 novembre 2024, -56% della posizione.
* Funding mancante sulle posizioni tenute: zero casi. Candela d'entrata mancante: un ordine in A e in B.
* C ha 207 settimane invece di 208 nell'esame: lo strumento toglie le settimane ferme prima della prima operata.
* Nessun errore trovato nei motori o nei dati. Nella cartella ci sono file di dati modificati da altre sessioni prima del mio avvio (non toccati).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Non fatto
Anni 2018-2020 (servono le ore). Rilettura al minuto (solo per versioni che passano; nessuno scarico). Periodo 2025-2026.

## Domande aperte
Nessuna.

## Letture delle regole scelte
* Moneta ferma: ogni candela presente dalle 00:00 alle 11:00 ha apertura, massimo, minimo e chiusura uguali.
* Nessuna entrata in un giorno a volume zero (punto 10 del metodo).
* Il regolamento di mezzanotte sta nel giorno che finisce; la chiusura e le sue spese nel giorno dopo (punto 41).
* La quantità usa il valore del conto alle 12:00, prima delle spese, e i minimi e passi di `minimi_binance.json`.
* Controllo a caso: confronto per conto composto, Sharpe, somma e lordo; il funding è quello vero del giorno di arrivo.
* Prezzi peggiori: ora per ora, comprate al minimo e vendute al massimo della stessa ora.

## Fatti per la scheda
Nel 2021-2024 i mezzogiorni (UTC) con almeno il 90% delle 100 monete più scambiate sopra l'apertura sono 231 e quelli con al massimo il 10% sono 207.
