# Prova 299: la soglia dei 5 dollari. Risultati (31 dicembre 2026)

## Riepilogo
**La prova non passa. Esame intero: no.** La versione fissata (V2) rende 3,7% l'anno contro il 15,2% dello SPY degli stessi giorni (discesa -33,0% contro -33,7%), con **5 anni in perdita: 2016, 2018, 2020, 2022, 2024**.
**Con lo scarto dello 0,05% per lato non batte lo SPY** (2,8% l'anno). Non lo batte nemmeno senza. Il 2025-2026 non va aperto.

| condizione scritta prima (V2) | numero | esito |
|---|---|---|
| 1. più dello SPY con discesa non peggiore | +36% contro +233% in tutto; -33,0% contro -33,7% | no (discesa sì, rendimento no) |
| 2a. probabilità di battere lo SPY (almeno 0,80) | 0,05 | no |
| 2b. serie differenza con sconto per 3 versioni (almeno 0,80) | 0,04 | no |
| 3. segnale rimescolato: il criterio 1 passa al massimo 5 volte su 100 | 0 su 100 (ma il criterio non passa nemmeno col segnale vero) | sì |
| 4. nessun anno in perdita oltre i contanti | 5 anni in perdita | no |
| 4. t robusto da 3 | 0,50 | no |
| 4. probabilità da 0,80 (con sconto) | 0,44 | no |

## La prova come è scritta
`REGOLE.md` (compresa la nota della sessione). Letture chiuse prima dei rendimenti in `AMBIGUITA.md`. Conto di 10.000 $, dal 24/6/2016 al 31/12/2024 (2.143 sedute).

## Implementazione
File in `stock/ricerca/prova_299/`: `scarica.py`, `casi.py` (eventi), `motore.py` (conto), `prova.py` (versioni ed esami), `caso.py` (rimescolato), `controllo.py`, `esiti.json`, `serie_giornaliere.csv`, `rimescolato.csv`, `fondi_esclusi.csv`.
Dati in `stock/ricerca/dati/p299/` (meno di 3 MB). Non salvato in git (lo fa la sessione).

Eventi: 2.445 attraversamenti; 1 da frazionamento; 28 fra fondi, veicoli e titoli che non sono azioni; 1 doppione; 2.299 dopo la regola delle 250 sedute; **1.378 segnali** con almeno 2 milioni al giorno
(38 nel 2016, 63, 120, 107, 289, 156, 366, 130, 109 nel 2024). Posizioni usate dalla V2: 637 (più delle 200 richieste). Segnali persi per posto pieno: 736.

## Versioni provate
Tre, registrate in `varianti.csv` (con il rimescolato e le soglie 7 e 10 come informazione).

| | V1 (n 1, h 20) | **V2 (n 5, h 20)** | V3 (n 5, h 60) | SPY |
|---|---|---|---|---|
| operazioni | 638 | 637 | 318 | |
| rendimento l'anno | 7,0% | 3,7% | -4,4% | 15,2% |
| rendimento in tutto | +78% | +36% | -32% | +233% |
| discesa più grande | -30,6% | -33,0% | -52,0% | -33,7% |
| Sharpe (252) | 0,45 | 0,28 | -0,09 | 0,88 |
| Sharpe oltre i contanti | 0,34 | 0,18 | -0,19 | 0,76 |
| spese di borsa e d'asta | 1.126 $ | 1.010 $ | 422 $ | |
| prestito di IWM | 1.350 $ | 1.194 $ | 1.494 $ | |
| interessi sui contanti | +1.283 $ | +1.150 $ | +509 $ | |
| conto finale | 17.746 $ | 13.629 $ | 6.806 $ | |
| con scarto 0,05%: l'anno e discesa | 6,0%, -31,1% | 2,8%, -33,6% | -4,8%, -52,6% | |
| t robusto | 0,99 | 0,50 | -0,60 (-0,54 con giorni non oltre i veri) | |
| probabilità con sconto | 0,63 | 0,44 | 0,11 | |
| battere lo SPY / serie differenza | 0,11 / 0,09 | 0,05 / 0,04 | 0,001 / 0,008 | |
| anni in perdita (somma dei giorni = composto) | 2016, 2018 | 2016, 2018, 2020, 2022, 2024 | 2017, 2018, 2021, 2022, 2024 | |
| esame intero | no | no | no | |

Con i giorni efficaci mai sopra i veri cambia solo la V3 (ha più giorni efficaci che veri): nessun esito cambia. Con 65 ritardi (controllo) il t resta sotto 3 per tutte.

## Per anno (rendimento composto, %)
| anno | V1 | V2 | V3 | SPY | contanti |
|---|---|---|---|---|---|
| 2016 (dal 24/6) | -0,2 | -2,4 | 4,7 | 11,2 | 0,2 |
| 2017 | 7,1 | 1,8 | -8,2 | 21,7 | 0,9 |
| 2018 | -10,9 | -3,4 | -5,3 | -4,6 | 1,9 |
| 2019 | 7,9 | 5,4 | 16,3 | 31,2 | 2,1 |
| 2020 | 17,8 | -3,0 | 4,6 | 18,3 | 0,4 |
| 2021 | 0,7 | 10,9 | -23,9 | 28,7 | 0,0 |
| 2022 | 11,8 | -3,2 | -11,3 | -18,2 | 2,0 |
| 2023 | 12,1 | 40,3 | 13,1 | 26,2 | 5,2 |
| 2024 | 16,3 | -7,7 | -19,4 | 24,9 | 5,1 |

## Sensibilità alle versioni vicine
* Ritardo: entrare il giorno dopo (V1) rende più che dopo 5 giorni; l'attesa scritta nelle regole non aiuta. Tenere 60 sedute (V3) perde.
* Soglia a 7 $ (informazione, 1.668 segnali): -1,8% l'anno, discesa -52,5%. Soglia a 10 $ (1.895 segnali): -8,0% l'anno, discesa -56,8%. Le soglie più alte rendono meno.
* Segnale rimescolato (V2, 100 giri, seme 299): rendimento l'anno mediano -1,5% (da -7,9% a +4,4%); 98 giri su 100 rendono meno della V2 vera. Il criterio 1 passa 0 volte.
* Media per operazione dell'azione, senza copertura né spese: V2 +2,5% (mediana 0,0%); senza le 5 migliori +1,5%.

## Controlli e anomalie
* IWM: 36 dividendi e prezzi di Alpaca uguali a Yahoo per il totale dei dividendi.
* Prezzo corretto e grezzo discordi nella tenuta: 1 caso (NYRT, dicembre 2017, distribuzione).
* 58 serie passate da `correggi()`; 1 raggruppamento non applicato annullato (TAOP, 30/7/2020). Raggruppamenti di azioni caduti durante una tenuta: 0 in tutte le versioni.
* Serie finite nella tenuta: 0 (V1, V2), 3 nella V3 (2 senza accordo di acquisto, -30%). Margine mai scattato. Debito mai pagato. Posizioni non aperte per le quote intere di IWM: 0; per quote intere dell'azione: 0; per mancanza di barra: 3-5.
* 5 attraversamenti (EQC, MIC, MTBL, RVI, SMTA) vengono da distribuzioni straordinarie o scorpori, non da un calo di mercato: le regole escludono solo i frazionamenti, quindi restano.
* 106 segnali senza società collegata (molte estere o uscite dalla borsa): per loro il controllo dei fondi si fa solo sul nome, dove c'è.
* Un comando è stato rifiutato perché cominciava con `/usr/bin/env` (c'è il divieto su `env`): tolta quella parola, inutile, lo script è stato lanciato con `python3`. Segnalato per trasparenza.
* I cambi di simbolo sono stati scaricati anche dopo il 2024 (fino al 30/12/2026): solo nomi per riconoscere le serie, nessun prezzo.

## Cosa la fa fallire (dalle regole)
Anni in perdita: sì. Soglie 7 e 10 $ uguali o migliori: no. Guadagno che sparisce con lo scarto 0,05%: no (si riduce). Meno di 200 eventi: no.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
Nessuna revisione indipendente. Eseguibilità degli ordini d'asta e prestabilità di IWM sul conto demo. Completezza delle società uscite dalla borsa nel file comune delle serie (solo 3 delle serie con un segnale finiscono entro 25 sedute).
Il divieto nei mandati e il margine più alto sotto 5 $ (l'idea di partenza).

## Letture scelte
Vedi `AMBIGUITA.md` (17 punti e la tavola dei costi).
