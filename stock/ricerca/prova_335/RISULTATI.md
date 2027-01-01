# Prova 335: i vincenti dell'anno attorno ai conti. Risultati

## Riepilogo
**Esame intero: no.** La versione fissata (V1) rende il **5,08% l'anno** contro il **14,59%** dello SPY degli stessi giorni (discesa peggiore 33,1% contro 33,7%). Anni in perdita: **2016 e 2022**. Nessuna delle tre versioni passa, in nessuno degli scenari accanto. Solo dati fino al 31 dicembre 2024; il 2025-2026 non è stato aperto.

Lettura scritta prima, per la V1:
| Condizione | Numero | Esito |
|---|---|---|
| 1. più dello SPY con discesa non peggiore | 5,08% contro 14,59%; discesa -33,1% contro -33,7% | no (il rendimento) |
| 2a. Sharpe sopra quello dello SPY (probabilità almeno 0,80) | 0,08 (Sharpe 0,26 contro 0,74) | no |
| 2b. serie «strategia meno SPY», con lo sconto per 3 versioni | 0,08 | no |
| 3. segnale rimescolato: il criterio passa al massimo in 5 giri su 100 | passa in 0 | sì |
| 4. nessun anno in perdita oltre gli interessi | 2016, 2022 | no |
| 4. t robusto da 3 | 0,76 | no |
| 4. probabilità da 0,80 (con lo sconto per 3 versioni) | 0,61 (senza sconto 0,78) | no |

Con i giorni efficaci mai sopra i veri (2.264) nulla cambia: la V1 ne ha 2.111; t 0,76. Col guadagno composto gli anni in perdita sono gli stessi (2016, 2022).

## La prova come è scritta
`REGOLE.md`: comprare i vincenti dell'anno (5% più alto fra le 1.500 più scambiate) all'asta di chiusura di P−5 e vendere a P−1; venderli allo scoperto all'asta di chiusura di R e ricomprare a R+5; 10% a posizione, al massimo 10 per parte, differenza pareggiata con lo SPY.

## Implementazione
`prepara.py` (universo e casi), `scarica.py` (aste e prezzo delle 15:45 da Alpaca, meno di 40 richieste al minuto, nessuna alla SEC), `conto.py`, `prova.py`, `controlli.py`; letture in `AMBIGUITA.md` (scritte prima di ogni rendimento). **Non salvati in git.** Seme 335. Dati in `dati/p335/` (121 MB); serie giornaliere in `dati/p335/serie.csv`, tutti i numeri in `dati/p335/esito.json`. Annunci: `dati/p334/annunci.parquet` (solo letto).
Lo scarico delle aste e delle barre al minuto è stato interrotto da un riavvio dell'ambiente e ripreso da dove era; i giorni già salvati non sono stati richiesti di nuovo.

## Versioni provate
Tre: V1 (due gambe, 5%), V2 (solo dopo i conti, 5%), V3 (due gambe, 10%). Registro `varianti.csv`: 3 versioni per 6 scenari più il riassunto del rimescolato (19 righe).

## Risultati per versione
| | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| Operazioni (prima / dopo) | 2.674 (1.405 / 1.269) | 1.268 | 4.031 (2.133 / 1.898) | |
| Rendimento l'anno | 5,08% | -0,90% | 0,85% | 14,59% |
| Discesa peggiore | -33,1% | -29,3% | -35,9% | -33,7% |
| Sharpe (oltre i contanti, 252 giorni) | 0,26 | -0,14 | 0,03 | 0,74 |
| Spese in 9 anni ($, su 10.000 iniziali) | 1.842 | 1.031 | 2.016 | |
| di cui prestito / commissioni / tasse | 1.035 / 706 / 94 | 688 / 299 / 42 | 1.137 / 764 / 106 | |
| Conto finale ($) | 15.605 | 9.220 | 10.793 | |
| t robusto | 0,76 | -0,43 | 0,09 | |
| Probabilità con sconto / Sharpe sopra SPY / differenza | 0,61 / 0,08 / 0,08 | 0,18 / 0,00 / 0,01 | 0,34 / 0,02 / 0,04 | |
| Anni in perdita | 2 | 6 | 6 | |

### Per anno (V1, V2, V3: rendimento del conto / oltre gli interessi col composto, %)
| Anno | SPY | Contanti | V1 | V2 | V3 |
|---|---|---|---|---|---|
| 2016 | 13,6 | 0,3 | -17,1 / -17,4 | -15,0 / -15,4 | -18,5 / -18,8 |
| 2017 | 21,7 | 0,9 | 3,7 / 2,8 | 4,9 / 3,9 | -4,2 / -5,1 |
| 2018 | -4,6 | 1,9 | 7,1 / 5,2 | 15,5 / 13,5 | 3,5 / 1,5 |
| 2019 | 31,2 | 2,1 | 6,5 / 4,4 | -0,9 / -3,0 | -3,2 / -5,3 |
| 2020 | 18,3 | 0,4 | 4,6 / 4,3 | -14,8 / -15,1 | -12,0 / -12,4 |
| 2021 | 28,7 | 0,0 | 12,4 / 12,3 | 28,0 / 27,9 | 29,9 / 29,8 |
| 2022 | -18,2 | 2,0 | -3,9 / -5,9 | -13,4 / -15,5 | -4,2 / -6,3 |
| 2023 | 26,2 | 5,2 | 9,7 / 4,6 | 0,4 / -4,7 | 3,0 / -2,2 |
| 2024 | 24,9 | 5,1 | 28,2 / 23,1 | -4,6 / -9,7 | 22,5 / 17,4 |

Il 2016 ha operazioni solo da metà anno (servono 126 sedute).

### Accanto, solo informazione (rendimento l'anno / anni in perdita)
| Scenario | V1 | V2 | V3 |
|---|---|---|---|
| prestito zero | 6,35% / 2 | -0,05% / 6 | 2,12% / 6 |
| prestito 15% | 0,58% / 4 | -3,72% / 6 | -4,94% / 7 |
| senza i titoli oggi non facili | 5,31% / 3 | -0,40% / 6 | 2,99% / 4 |
| scarto 0,05% per lato | 0,80% / 4 | -2,83% / 6 | -4,71% / 7 |
| interessi solo su conto meno comprati e venduti | 4,72% / 2 | -1,29% / 6 | 0,58% / 6 |

Nessuno scenario cambia l'esito. Gli anni in tabella sono contati sommando i giorni; col composto sono uno o due in più con prestito 15% (V1: 6), scarto 0,05% (V1: 5) e senza i non facili (V3: 5).

### Segnale rimescolato (V1, 100 giri)
Il criterio passa 0 volte su 100. Rendimento l'anno dei giri: mediana 0,04%, da -6,1% a 8,1%; 8 giri su 100 rendono almeno quanto la V1 (5,08%).

## Conteggi della V1
- Casi saltati per il tetto di 10 per parte: 884. Per la regola 201: 264 alle 15:45 e 21 il giorno prima. Senza barra: 9.
- Uscite anticipate per un comunicato uscito prima: 143 su 1.405 comprate.
- Corti che costavano più della quota: 9. Venduta davvero la gamba corta: 95% di quanto scritto.
- Uscite senza barra (all'ultimo prezzo noto): 10. Prezzi senza asta coerente (usata la barra): 65 su 5.347.
- Margine violato: 0 giorni. Esposizione media: comprato 24%, venduto 27% del conto.
- Guadagno in dollari per parte: comprati +9.221, venduti allo scoperto -5.050, copertura SPY +2.066.

## Controlli fatti dopo (`controlli.py`, nessuna versione nuova)
Media per operazione senza tetto e senza spese, oltre lo SPY degli stessi giorni (vincenti 5%): comprati prima dei conti **+0,53%** (1.817 casi), titoli venduti dopo i conti **-0,11%** (cioè scendono appena meno di quanto serve: 1.740 casi). La discesa dopo i conti scritta nello studio, in questi dati, quasi non c'è, e non basta a pagare prestito e copertura. La salita prima dei conti c'è in media, ma è negativa nel 2016-2018 e nel 2021.

## Anomalie e possibili errori
- **Lordo massimo 214% (V3 229%)**, sopra il 200% della scheda: le regole riportano i pesi solo all'entrata e qualche titolo si muove molto durante la tenuta. Gravità media; non cambia l'esito.
- Alpaca accetta quote frazionate solo per alcuni tipi di ordine: i comprati frazionati all'asta di chiusura (come da regole) **potrebbero non essere eseguibili**; da verificare.
- 23 casi «dopo i conti» su 2.027 senza prezzo delle 15:45: per loro la regola 201 guarda solo il giorno prima.
- Nessun errore trovato negli strumenti comuni.

## Versioni non previste (non eseguite)
- Solo la gamba comprata prima dei conti. **Attenzione: nasce dopo aver visto i risultati**, quindi non vale come prova; andrebbe scritta come ipotesi nuova e giudicata sapendo questo.

## Domande aperte
Nessuna.

## Cosa non è verificato
Revisione del backtest-auditor non fatta. Prestabilità dei titoli nel passato (solo il segno di oggi). Quantità calcolate col prezzo d'asta (in pratica si userebbe il prezzo di poco prima). Ordini veri sul conto demo. Copertura degli annunci (solo letta dal file comune). 2025-2026 non visto.

## Letture delle regole
Tutte in `AMBIGUITA.md` (23 punti, con l'ora).
