# Prova 310: il premio dell'inquinamento. Risultati (31 dicembre 2026, solo 2016-2024)

## Riepilogo
La versione fissata (V1) **non passa**: perde il 2,9% l'anno contro il +14,6% dello SPY, con discesa di 35,4% contro 33,7%. **Esame intero: no** (anni in perdita 2016, 2018, 2020, 2023, 2024). Anche V2 e V3 non passano. Il periodo dal 2025 non è stato visto.

## La prova come è scritta
`REGOLE.md`: dentro ogni settore si comprano le 40 società con più rilasci tossici sui beni e si vendono le 20 con meno; una volta l'anno. Tre versioni. Lettura: criterio del proprietario, due probabilità di battere lo SPY almeno 0,80, segnale rimescolato.

## Implementazione
`scarica.py`, `prepara.py`, `conto.py`, `prova.py`, `controlli.py` (file non salvati in git: lo fa la sessione principale). Scelte di lettura e posto di ogni costo in `AMBIGUITA.md`. Dati in `stock/ricerca/dati/p310/` (circa 12 MB più le tavole dei prezzi usate; i file CSV dell'agenzia sono cancellati). Seme 310. Nessuna richiesta ad Alpaca né alla SEC.
Agganci: da 474 a 504 società quotate l'anno (soglia 200), universo da 396 a 419 dopo i filtri, 17-19 settori (`agganci.csv`).

## Versioni provate
Tre, tutte in `varianti.csv`: V1 (fissata), V2, V3. Nessun'altra.

## Risultati per versione (2016-2024, stessi giorni per lo SPY)
| | SPY | V1 | V2 | V3 |
|---|---|---|---|---|
| Operazioni (posizioni aperte) | 1 | 598 | 400 | 599 |
| Rendimento l'anno | 14,59% | -2,88% | 12,92% | 10,82% |
| Discesa più grande | -33,7% | -35,4% | -44,7% | -35,4% |
| Sharpe a 252 giorni (oltre gli interessi) | 0,85 | -0,24 (-0,43) | 0,63 (0,55) | 0,63 (0,52) |
| Spese l'anno sul capitale medio | - | 3,18% | 0,05% | 4,05% |
| 10.000 $ diventano | - | 7.692 | 29.791 | 25.167 |
| Criterio del proprietario | - | no | no | no |
| t robusto (con giorni non sopra i veri) | - | -1,29 (-1,29) | 1,64 (1,64) | 1,78 (1,57) |
| Probabilità con lo sconto per 3 versioni (esame, soglia 0,80) | - | 0,003 | 0,582 | 0,555 |
| Sharpe sopra quello dello SPY (soglia 0,80) | - | 0,000 | 0,281 | 0,231 (0,258) |
| Serie differenza con lo sconto (soglia 0,80) | - | 0,000 | 0,104 | 0,000 |
| Rendimento l'anno con prestito zero (informazione) | - | -0,22% | 12,92% | 12,03% |

Spese in dollari (tasse, scarto, prestito, debito): V1 31, 84, 2.501, 324; V2 25, 62, 0, 5; V3 20, 57, 1.661, 4.417.

## Per anno: rendimento del conto
| Anno | SPY | V1 | V2 | V3 |
|---|---|---|---|---|
| 2016 | 13,6% | -4,8% | 38,6% | 8,8% |
| 2017 | 21,7% | 21,8% | 29,1% | 28,3% |
| 2018 | -4,6% | -9,4% | -21,4% | -11,4% |
| 2019 | 31,2% | 4,6% | 28,8% | 30,9% |
| 2020 | 18,3% | -7,9% | 7,2% | 11,9% |
| 2021 | 28,7% | 0,3% | 26,9% | 25,9% |
| 2022 | -18,2% | 5,2% | -2,6% | -18,3% |
| 2023 | 26,2% | -6,3% | 18,0% | 19,8% |
| 2024 | 24,9% | -23,1% | 5,2% | 12,7% |

Oltre gli interessi (somma dei giorni), V1: -4,9; +19,3; -11,6; +2,7; -8,0; +1,1; +3,5; -11,2; -30,2. Col guadagno composto: -5,1; +20,9; -11,4; +2,5; -8,3; +0,3; +3,1; -11,4; -28,2. Gli anni in perdita sono gli stessi nei due conti, per tutte le versioni (V2 e V3: 2018 e 2022).

## La lettura, condizione per condizione (V1)
1. Più dello SPY con discesa non peggiore: **no** (-2,88% contro 14,59%; -35,4% contro -33,7%).
2. Due probabilità almeno 0,80: **no** (0,000 e 0,000).
3. Segnale rimescolato: **rispettata** (0 giri su 100 passano il criterio 1), ma dice poco: con le misure rimescolate la mediana è -2,2% l'anno (da -7,2% a +7,4%) e la V1 vera è sopra solo il 35% dei giri. Il segnale non fa meglio del caso.

Esame intero: **no** (netto non positivo; t -1,29; probabilità 0,003; 5 anni in perdita).

## Il premio senza spese, formazione per formazione (`formazioni.csv`)
Alte meno basse: -7,4; +23,0; +6,7; +2,9; -8,7; +3,1; +13,6; -5,0; -25,5; -1,7 punti (l'ultima è di due mesi). Media 0,1 punti: prima delle spese il premio nel campione è circa zero.

## Sensibilità alle versioni vicine
Con la borsa sotto (V3) la gamba alte meno basse toglie 3,8 punti l'anno allo SPY. Comprare solo le alte (V2) rende meno dello SPY con discesa più profonda. Con prestito zero la V1 resta in perdita.

## Anomalie e possibili errori
* Le regole dicevano emissioni 2014-2022, ma l'ultima formazione chiede il 2023: scaricato (AMBIGUITA, punto 1).
* Gamba venduta davvero: in media 91% di quella scritta nella V1 (minimo 83%), 19,8 titoli su 20; V3 90%.
* La V1 paga 324 $ di debito: quando i venduti salgono il conto scende sotto il valore dei comprati.
* 11 uscite dalla borsa, tutte, dai simboli, acquisizioni o fusioni (non controllate una per una). 7 giorni oltre il 40%, nessuno con prezzo corretto e grezzo in disaccordo; nessuna correzione sospetta; 8 rettifiche applicate. Nessuna chiusura forzata per margine.
* Beni: un solo salto oltre 20 volte (FTI, fusione); una sola società con beni sotto 10 milioni; 175 righe su 4.055 con rilasci zero (decidono fra le basse gli spareggi).
* Un solo titolo venduto (AMSC) costa alla V1 circa il 17% del conto.
* Non verificato: se il nome del capogruppo nei file di oggi è quello di allora; la correttezza degli agganci uno per uno; quali titoli erano difficili da prestare; dividendi di Alpaca; nessun revisore.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
In `AMBIGUITA.md`, punti 1-16, chiuse il 31/12/2026 alle 20:03 prima di ogni rendimento. Nel codice c'è in più: un'alta o una bassa senza più prezzi al giorno d'entrata non si apre (i soldi restano in contanti).
