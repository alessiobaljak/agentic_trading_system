# Prova 315: specialisti stranieri (richieste H-1B per milione di beni). Risultati 2016-2024

## Riepilogo
**Non passa. Esame intero: no.** La versione fissata A (50 società comprate, SPY venduto) rende il 2,83% l'anno contro il 14,60% dello SPY, con una discesa di -59,2% contro -33,7%. Anni in perdita oltre i contanti: 2021, 2022, 2024. Il periodo chiuso non va aperto.

| Condizione (versione A) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 2,83% contro 14,60%; -59,2% contro -33,7% | no |
| 2a. Probabilità Sharpe sopra lo SPY, almeno 0,80 | 0,036 (uguale con i giorni veri) | no |
| 2b. Probabilità della serie differenza, con sconto per 3 versioni | 0,001 | no |
| 3. Segnale rimescolato: il criterio passa al massimo in 5 giri su 100 | 0 giri su 1.000 | sì (ma A vera non passa il criterio) |
| 4. Nessun anno in perdita oltre i contanti | 3 anni (2021 -12,8%, 2022 -30,9%, 2024 -18,8%) | no |
| 4. t robusto almeno 3 | 0,40 (uguale con i giorni veri) | no |
| 4. Probabilità dell'esame almeno 0,80 | 0,22 con lo sconto (0,65 senza) | no |

## La prova come è scritta
`REGOLE.md`: ogni marzo le 50 società (fra le 1.000 più scambiate) con più posti H-1B certificati per milione di beni, scelte nel quinto più alto di ogni settore; tenute un anno. A: copertura con SPY venduto; B: senza copertura; C: copertura con QQQ venduto.

## Implementazione
`scarica.py` (file del Ministero, a righe), `universo.py`, `abbina.py`, `prova.py`; letture in `AMBIGUITA.md` (scritte prima di ogni rendimento). Codice non ancora salvato in git (l'impronta del codice è in `varianti.csv`; il commit segnato è quello del repository al momento del calcolo). Seme 315. Dati in `stock/ricerca/dati/p315/` (45 MB); i file grezzi sono cancellati. Uscite: `risultati.json`, `rendimenti_giornalieri.csv`, `scelte.csv`, `casi_100.csv`, `varianti.csv`.

## Dati e abbinamento
* Anni fiscali 2015-2023 (FY2019 ha 383.931 righe vuote in fondo; i file trimestrali si sovrappongono in parte, le pratiche ripetute si contano una volta).
* Società dell'universo abbinate: 2016 526, 2017 538, 2018 529, 2019 537, 2020 546, 2021 569, 2022 562, 2023 551, 2024 532 (soglia 150). Scelte: 50 ogni anno.
* 100 casi controllati a mano (`casi_100.csv`): 97 giusti, 3 sbagliati o dubbi (ATI Holdings verso Allegheny, Gannett verso Tegna, «The News Inc» verso 21st Century Fox); nessuno dei 3 entra nelle scelte.
* Ai nomi delle società dell'universo va solo dall'8% (2016) al 20% (2022) di tutti i posti: il resto è di società non quotate, estere, di consulenza, o di controllate non riconosciute.

## Versioni provate
Tre, tutte in `varianti.csv`: A, B, C. Nessun'altra.

## Risultati per versione (2016-2024, conto da 10.000 $)
| | A | B | C | SPY |
|---|---|---|---|---|
| Ordini | 683 | 593 | 674 | |
| Rendimento l'anno | 2,83% | 19,45% | -1,88% | 14,60% |
| Discesa più grande | -59,2% | -47,7% | -57,7% | -33,7% |
| Sharpe su 252 giorni | 0,25 | 0,81 | -0,06 | 0,85 |
| Sharpe oltre i contanti | 0,13 | 0,73 | -0,19 | 0,74 |
| Spese di ordini / prestito / debito, $ | 39 / 4.088 / 947 | 31 / 0 / 1 | 30 / 3.212 / 937 | |
| Conto finale, $ | 12.852 | 49.344 | 8.432 | |
| t robusto (giorni veri) | 0,40 (0,40) | 2,33 (2,20) | -0,55 (-0,55) | |
| Probabilità 2a / 2b | 0,036 / 0,001 | 0,487 / 0,351 | 0,004 / 0,000 | |
| Probabilità dell'esame con sconto | 0,22 | 0,84 | 0,05 | |
| Più dello SPY con discesa non peggiore | no | no (discesa) | no | |
| Esame intero | no | no (2022; t) | no | |

## Per anno (rendimento del conto)
| Anno | A | B | C | SPY |
|---|---|---|---|---|
| 2016 (in contanti fino al 1° aprile) | 1,6% | 13,5% | 2,7% | 13,6% |
| 2017 | 7,6% | 32,9% | -1,8% | 21,7% |
| 2018 | 8,0% | 5,6% | 2,6% | -4,6% |
| 2019 | 9,2% | 44,3% | 2,2% | 31,2% |
| 2020 | 74,1% | 94,7% | 37,2% | 18,3% |
| 2021 | -12,7% | 18,9% | -9,6% | 28,7% |
| 2022 | -28,9% | -40,3% | -14,6% | -18,2% |
| 2023 | 7,0% | 38,0% | -11,5% | 26,2% |
| 2024 | -13,7% | 12,6% | -14,9% | 24,9% |

Anni in perdita contati col guadagno composto oltre i contanti: A 2021, 2022, 2024; B 2022; C 2017, 2021, 2022, 2023, 2024 (gli stessi della somma dei giorni).

## Sensibilità (solo informazione, non versioni)
| Versione A con | Rendimento l'anno | Discesa | Esito |
|---|---|---|---|
| prestito zero | 6,1% | -53,4% | non cambia |
| prestito cinque volte (15%) | -9,9% | -76,8% | non cambia |
| debito compensato dal ricavato | 3,4% | -57,9% | non cambia |

Segnale rimescolato: rendimento mediano -4,0% l'anno, 95° percentile -0,5%; il +2,83% di A non è superato in nessuno dei 1.000 giri (informazione; le società con più richieste sono anche di un tipo preciso, piccole di beni e di tecnologia).

## Anomalie e possibili errori
* **Alto: il lordo di A e C supera il 200% per molti giorni** (1.598 giorni su 2.263 in A, massimo 329%; C massimo 336%). Comprate e SPY venduto crescono insieme mentre il conto resta fermo o scende, e le regole non dicono di ridurre le comprate. Alle riprese di fine mese lo SPY venduto può essere aumentato sopra il limite di Alpaca: così come scritta, A non è del tutto eseguibile. Il margine minimo è sempre rispettato (minimo 1,10 volte), e il debito in più paga il 6,75%. La variante con il lordo riportato al 200% non è stata calcolata.
* Scelta di marzo 2015 non fattibile (prezzi dal 2016): contanti per tre mesi.
* Tempo pieno: colonna vuota nel file 2016; nessun filtro (le scelte sono identiche con il filtro negli altri anni).
* Abbinamento povero sulle controllate, come da regola scritta: Google LLC (Alphabet), Amazon.com Services, Qualcomm Technologies, Cognizant Technology Solutions US non riconosciute.
* 17 chiusure per società uscite dalla borsa, 3 scelte non comprate (nessuna barra il giorno dell'ordine). 16 mosse giornaliere oltre il 45% fra le tenute: quelle guardate per nome corrispondono a fatti noti (offerte di acquisto, crolli), non controllate una per una.
* Gamba venduta davvero: in media il 98,9% delle comprate, minimo 96,4%.
* Prezzi di esecuzione: chiusure giornaliere, non il file delle aste.
* La cartella degli appoggi temporanei è comune ad altri agenti: cancellando i miei fogli grezzi ho usato un comando su tutti i fogli di quella sottocartella (`dl`); non ne risultavano di altri.

## Versioni non previste che proporrei (non eseguite)
1. Abbinare anche le controllate con l'elenco che le società allegano al bilancio.
2. Riportare a fine mese anche le comprate al valore del conto, per restare entro il 200%.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (12 punti e i costi). Le più pesanti: contanti fino al 1° aprile 2016; nessun filtro del tempo pieno; abbinamento solo per nome identico; SPY venduto pari al valore delle comprate senza tetto al lordo; il ricavato dello SPY venduto non rende.
