# Prova 258: la notte con il modello riaddestrato ogni tre mesi. Risultati (31 dicembre 2026)

## Riepilogo
**La V0 non passa**: mancano le condizioni 3b, 3c, 4 e 6. **Esame intero: no** (anni in perdita 2018 e 2019, al massimo 1). Il periodo chiuso non si apre.
Solo dati 2018-2024, conto da 10.000 $. Non ancora rivisto dal revisore.

## La prova come è scritta e scala di tempo
`REGOLE.md` di questa cartella (non modificata). «L'originale riaddestra il modello una volta l'anno. La variante lo riaddestra **ogni tre mesi** [...] **Tutto il resto è identico**».
Scala: una decisione al giorno, asta di chiusura → asta d'apertura. Letture scelte prima di ogni rendimento: `AMBIGUITA.md` (18 punti).

## Implementazione
`comune.py`, `prepara.py` (righe e controllo 1), `allena.py` (196 modelli, 5 semi ciascuno), `controlli.py` (2, 3, 4), `conto.py` (conto, condizioni, esame, rimescolati).
Numero di salvataggio in git: non letto (vietato dall'incarico). Semi fissi; previsioni in `ricerca/dati/p258/pred/`. Modelli non salvati.

## Controlli prima dei rendimenti
| Controllo | Esito |
|---|---|
| 1. stesse righe e ordine della tavola | sì, 2.527.660 |
| 2. modelli annuali salvati rifanno `V2` | differenza massima 0 |
| 3. primo trimestre riaddestrato = modello annuale (tutti i 7 anni) | differenza massima 0, 617.168 righe |
| 4. ultima notte prima del periodo (fatto a fine allenamento, prima del conto) | 5 sedute in mezzo per tutti i 196 modelli |

## Varianti provate
Tre versioni (V0, V1, V2) più l'originale ricalcolato; V0 e originale con cinque gruppi di semi. 100 giri rimescolati come controllo. Registro: `varianti.csv`. Nessuna versione non prevista.

## Risultati (2018-2024, 1.760 giorni, netto di tutti i costi; % sul conto, interessi compresi)
| | Annuo | Discesa | Sharpe su 252 giorni (oltre i contanti) | Con scarto 0,02% | Con prestito zero |
|---|---|---|---|---|---|
| V0 ogni tre mesi | 18,90 | -8,9 | 1,57 | 13,70 | 20,50 |
| V1 ogni sei mesi | 18,32 | -9,3 | 1,58 | 13,14 | 19,91 |
| V2 ogni mese | 20,12 | -8,9 | 1,64 | 14,87 | 21,73 |
| Originale | 17,83 | -11,9 | 1,55 | 12,69 | 19,41 |
| SPY (Yahoo, dividendi compresi) | 13,64 | -33,7 | 0,63 | | |

Anno per anno (conto, interessi compresi):
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| V0 | -2,9 | 1,3 | 85,9 | 42,3 | 9,3 | 5,9 | 11,3 |
| Originale | -7,1 | 0,5 | 79,3 | 41,5 | 6,7 | 9,7 | 13,5 |
| SPY | -5,2 | 32,3 | 15,6 | 31,3 | -19,0 | 26,0 | 25,6 |

V0 oltre gli interessi (guadagno composto): 2018 -4,9, **2019 -0,8**, 2020 85,5, 2021 42,2, 2022 7,3, 2023 0,8, 2024 6,2. Senza 2020 e 2021 la V0 rende 4,9% l'anno (originale 4,4%).

### Le sette condizioni (V0, gruppo di semi 1-5)
| | Condizione | Numeri | Esito |
|---|---|---|---|
| 1 | più dello SPY, discesa non peggiore | 18,90 contro 13,64; -8,9 contro -33,7 | sì |
| 2 | più dell'originale, discesa al massimo 1 punto peggiore | 18,90 contro 17,83; -8,9 contro -11,9 | sì |
| 3a | V0 sopra l'originale in tutti i gruppi | 5 su 5 (differenze 1,1 2,2 2,0 1,3 1,0 punti) | sì |
| 3b | mediana delle differenze più grande della distanza fra gli originali | 1,25 contro 1,49 punti | **no** |
| 3c | differenza giornaliera, t almeno 2 | t 1,08 (con giorni mai sopra i veri 0,94) | **no** |
| 4 | due probabilità di battere lo SPY, 0,80 | Sharpe sopra lo SPY 0,96; serie differenza con lo sconto 0,61 | **no** |
| 5 | rimescolati, al massimo 5 su 100 | 0 su 100 (mediana -10,1% l'anno, massimo -8,1%) | sì |
| 6 | esame intero | 2 anni in perdita (2018, 2019); t 3,06; probabilità 0,998 | **no** |
| 7 | tolti 2020 e 2021, ancora sopra l'originale | 4,86 contro 4,42 | sì |

### Esame
I giorni efficaci (V0 955) sono meno dei veri (1.760): t e probabilità limitati ai giorni veri sono uguali (3,06; 0,998). Gli anni in perdita col guadagno composto sono gli stessi due.
V1: t 3,05, V2: t 3,13, originale: t 2,89; tutte con 2018 e 2019 in perdita oltre gli interessi.

### Altro da riportare
* Commissione d'asta e FINRA: circa 1.000 $ l'anno, cioè circa il 10% del conto (originale 992, V0 1.003).
* Prezzo medio dei titoli scelti: 45,0 $ (originale 45,5). Investito in media: 89% del conto fra i due lati.
* Nomi diversi dall'originale: 11,2 al giorno su 50 (0 nel primo trimestre, 12,3, 15,5, 16,8 negli altri).
* Differenza V0 meno originale per trimestre, somma sui 7 anni: primo 0 (identico), secondo +6,3 punti, terzo +0,4, quarto -0,05. Il vantaggio viene quasi tutto dal secondo trimestre (`risultati/trimestri.csv`).

## Variante migliore e sensibilità
Fra le tre rende di più la V2 (ogni mese, 20,12%), che però non decide e non sostituisce la V0; ha anch'essa 2018 e 2019 in perdita oltre gli interessi. Le tre stanno fra 18,3% e 20,1%; il solo cambio di semi sposta l'originale di 1,5 punti (16,8-18,3).

## Anomalie e possibili errori di motore o dati
* **Bloccanti e Alti**: nessuno trovato nei controlli fatti (non è una revisione).
* Medio, ereditato: il conto di `conto_vero.py` accredita il buono del Tesoro su metà del conto, l'esame lo toglie per intero. Il 2019 (-0,8) è vicino a zero; non ho calcolato altre scelte.
* Medio, ereditato, non misurato: il divieto di vendere i titoli non facili usa l'elenco di Alpaca del 24 dicembre 2026, informazione che nel 2018-2024 non c'era.
* Medio: le regole dati del 25 e 28 dicembre (volume zero, `correggi()`) non si applicano qui per restare identici alla tavola. Posizioni su un giorno a volume zero: 6 su 88.000.
* Basso: aste datate dopo l'ultima barra (difetto noto di `dati/p176d`): fra le posizioni scelte solo CZR 28/7/2020, +0,1 punti, uguale nell'originale.
* Basso: circa 40 posizioni con notte oltre il 40% valgono 18 punti (somma su 7 anni) nell'originale e 16 nella V0.
* Procedura: un mio comando è stato negato perché finiva con un inutile `/usr/bin/env true` (i comandi `env` sono vietati); ho rilanciato il solo controllo 2 senza quella coda. L'allenamento in sottofondo è stato fermato una volta al limite di 2 ore (139 modelli su 196) e ripreso dai mancanti.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna domanda che cambi il risultato. Non verificato: che il conto con le aste si possa aprire con 10.000 $ (le regole dicono 30.000 $ di deposito); il 2025-2026 (non aperto).
