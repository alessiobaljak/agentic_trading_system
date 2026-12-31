# Prova 314: il ribilancio di fine giornata dei fondi a leva sulla volatilità (VIXY), risultati

Calcolata il 31 dicembre 2026 sui soli dati 2016-2024.

## Riepilogo
**La prova non passa nessuna delle quattro condizioni. Esame intero: no** (anni in perdita 2016, 2020, 2021, 2022). La versione fissata (A) perde il 4,69% l'anno contro il +14,41% dello SPY.
Il guadagno medio lordo per operazione è 0,001%, contro circa 0,10% di spese: il segnale non ha dato guadagno prima delle spese.
Vendita allo scoperto: il 31 dicembre 2026 Alpaca segna VIXY come non vendibile allo scoperto e non facile da prestare. Senza il lato venduto l'esito non cambia (-0,00% l'anno).

## La prova come è scritta
`REGOLE.md`. Letture chiuse prima dei rendimenti in `AMBIGUITA.md`.

## Implementazione
`scarica.py` (barre al minuto di VIXY grezze e rettificate, calendario; 32 MB in `dati/p314/`), `prova.py` (conto, lettura, informazioni). Il codice non è ancora salvato in git: la riga del registro porta il commit di partenza.
Si rifà con `python3 -m stock.ricerca.prova_314.prova` (seme 314). Uscite: `controllo_dati.md`, `risultati.json`, `informazioni.json`, `rendimenti_giornalieri.csv`, `operazioni_A.csv`, `_B`, `_C`.

Controlli: 531 giorni a soglia 4% (254 in salita, 277 in discesa) e 1.140 a soglia 2%, contro 532 e 1.142 contati dalle regole con le barre a mezz'ora. Un ricalcolo separato di 523 operazioni di A dà gli stessi segnali e lo stesso movimento (differenza massima 0,0085%).
Cinque raggruppamenti di azioni, gestiti con la serie rettificata. Nessuna operazione non apribile (prezzo grezzo fra 5,25 e 62,44 $).

## Versioni provate
Tre, quelle scritte, tutte in `varianti.csv`. Le varianti di informazione (sotto) non sono versioni e non cambiano l'esito.

## Lettura scritta prima (decide A)
| Condizione | A | Passa |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -4,69% contro 14,41%; discesa -63,4% contro -33,7% | no |
| 2a. Probabilità di battere lo SPY (Sharpe) | 0,000 | no |
| 2b. Probabilità sulla serie differenza, scontata per 3 versioni | 0,005 | no |
| 3. Segnale rimescolato | 0 giri su 1.000 | sì (non dice niente: nemmeno il segnale vero passa il criterio) |
| 4. Anni in perdita oltre gli interessi | 2016, 2020, 2021, 2022 | no |
| 4. t robusto (soglia 3) | -1,33 (con il tetto ai giorni veri: -1,33) | no |
| 4. Probabilità con lo sconto (soglia 0,80) | 0,038 | no |

## Risultati per versione
| | A | B | C | SPY |
|---|---|---|---|---|
| Operazioni (giornate) | 531 | 1.140 | 531 (più 531 notti) | - |
| Rendimento l'anno | -4,69% | -10,76% | -28,71% | 14,41% |
| Discesa più grande | -63,4% | -74,2% | -98,6% | -33,7% |
| Sharpe su 252 giorni | -0,33 | -0,73 | -0,64 | - |
| Spese in $ | 4.930 | 7.777 | 10.503 | - |
| Conto finale da 10.000 $ | 6.498 | 3.596 | 478 | - |
| t robusto | -1,33 | -2,66 (con tetto -2,61) | -2,05 | - |
| Segnale rimescolato, giri che passano | 0 | 0 | 0 | - |

## Per anno (conto, interessi compresi; percentuale)
| Anno | A | B | C | SPY | Operazioni di A |
|---|---|---|---|---|---|
| 2016 | -0,4 | -3,4 | 19,0 | 12,0 | 63 |
| 2017 | 6,7 | -3,7 | 18,3 | 21,7 | 25 |
| 2018 | 13,4 | -2,4 | 17,1 | -4,6 | 70 |
| 2019 | 12,0 | 4,7 | 54,9 | 31,2 | 56 |
| 2020 | -31,3 | -31,4 | -82,4 | 18,3 | 86 |
| 2021 | -41,8 | -43,0 | -46,6 | 28,7 | 76 |
| 2022 | -4,9 | -18,0 | -53,3 | -18,2 | 65 |
| 2023 | 12,9 | 5,3 | -4,2 | 26,2 | 43 |
| 2024 | 12,2 | 12,1 | -55,5 | 24,9 | 47 |

Anni in perdita oltre gli interessi, uguali con la somma e con il guadagno composto: A 2016, 2020, 2021, 2022; B 2016, 2017, 2018, 2020, 2021, 2022; C dal 2020 al 2024.

## Informazioni (non cambiano l'esito)
* Lati di A, media per operazione: comprato (254) lordo +0,052%, netto -0,051%; venduto (277) lordo -0,045%, netto -0,148%.
* Conto con il solo lato comprato: -0,00% l'anno, discesa -43,4%. Con il solo lato venduto: -2,80%, discesa -36,9%.
* Prima del 27 febbraio 2018 (97 operazioni): lordo medio +0,317%, +10,3% l'anno contro 17,7% dello SPY. Dopo (434): lordo -0,069%, -9,0% l'anno.
* Prima del 26 ottobre 2020 (285): lordo +0,101%, +0,2% l'anno. Dopo (246): lordo -0,114%, -10,0% l'anno.
* Scarto doppio: A -10,15% l'anno. Senza scarto: A +1,11%, discesa -55,3%, ancora sotto lo SPY e con 2020 e 2021 in perdita.
* Peggior giorno: A -8,8% (18 marzo 2020); C -44,4% (5 agosto 2024).
* Senza le 10 operazioni migliori: A -10,07% l'anno.
* Versione C, prestito: 0% dà -28,57% l'anno, 15% dà -29,71%. A e B sono in giornata e non pagano prestito. Margine minimo controllato a ogni apertura: 1,22 volte il richiesto, nessuna chiusura forzata.

## Anomalie e possibili errori
* VIXY oggi risulta non vendibile allo scoperto su Alpaca (lettura del 31 dicembre 2026): il lato venduto delle regole oggi non si potrebbe eseguire. Sul passato la disponibilità non è nota.
* Regola sulle vendite allo scoperto dopo un calo del 10%: tocca 27 vendite su 277; senza, A fa -2,95% l'anno. Le regole non ne parlano.
* In C il margine è controllato solo all'apertura regolare, non sui prezzi prima dell'apertura.
* 57 sedute senza il minuto 15:29 e 31 entrate dopo le 15:31 (lettura 1 e 3).

## Non verificato
Orario del regolamento dei contratti prima del 26 ottobre 2020; applicazione sul conto demo della nuova regola sulle operazioni in giornata; testi interi degli studi; disponibilità passata del prestito. Il periodo 2025-2026 non è stato letto.

## Versioni non previste
Nessuna proposta.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Le 14 di `AMBIGUITA.md`.
