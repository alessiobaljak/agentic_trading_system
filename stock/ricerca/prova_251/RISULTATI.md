# Prova 251: risultati (2017-2024, calcolati il 30 dicembre 2026)

## Riepilogo
**Non passa la lettura scritta prima** (V1 fissata): cadono le condizioni 1, 2 e 4; passa la 3. **Esame intero: no** (t robusto 2,04 sotto 3; due anni in perdita oltre gli interessi, 2018 e 2022, al massimo uno ammesso). Il periodo 2025-2026 non è stato aperto né letto. Anche con i giorni efficaci mai sopra i giorni veri l'esito non cambia (t 1,94).

## La prova come è scritta
`REGOLE.md` della stessa cartella, scala giornaliera: «Entrata all'apertura di D-2, uscita alla chiusura di D+1 [...] Lungo il quinto più basso, corto il quinto più alto»; «V1, fissata: conto nello SPY; ogni lungo prende il 4% togliendolo dallo SPY, al massimo 25 insieme»; V2 100% SPY + lunghi al 2% e corti al 2%; V3 come V2 senza SPY. Conto 10.000 $.

## Implementazione
`dati.py` (barre, comunicati, universo, casi, controlli), `prova.py` (conto, lettura, rimescolato, registro). Letture scelte e posizione di ogni costo: `AMBIGUITA.md` (scritto prima di ogni rendimento). Niente salvato in git (lo fa la sessione principale). Rifare: `python3 -m stock.ricerca.prova_251.dati barre`, poi `casi`, poi `python3 -m stock.ricerca.prova_251.prova` e `... prova rimescolato` (seme 251). Le barre di passaggio sono state cancellate, si rifanno con il primo comando.

## Varianti provate
Tre (V1, V2, V3). Accanto, solo come informazione e fuori dall'esame: V2 e V3 con prestito 0% e con debito compensato. Registro: `varianti.csv`.

## Controlli dei dati
* Ora di arrivo: 20 comunicati a caso, ora uguale a quella della pagina della SEC in 20 su 20, voce 2.02 presente in 20 su 20 (`risultati/controllo_ora.csv`).
* Comunicati: circa 15.400-17.100 l'anno, mediana 4 per società; scartati dal filtro dei 45 giorni l'8%.
* Barre: su un campione di serie confrontate con i file di Alpaca in casa, prezzo grezzo uguale in 287 su 288 (la diversa è un simbolo riusato); rendimento corretto, mediana 99,95% dei giorni uguali. Nessun salto oltre il 25% creato dalla correzione nell'universo.
* Universo: 1.000 titoli ogni giorno; delle 1.000 più scambiate in assoluto resta fuori il 9,7% (in gran parte società estere quotate con certificati).

## Casi per anno (lunghi: nessun anno sotto 200)
| anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| tutti | 1434 | 1937 | 2001 | 1922 | 1903 | 1790 | 1934 | 1998 | 2002 |
| lunghi | 318 | 353 | 428 | 400 | 411 | 368 | 359 | 424 | 390 |
| corti | 257 | 417 | 406 | 376 | 424 | 336 | 434 | 381 | 426 |

## Lettura scritta prima (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Composto sopra lo SPY e discesa non peggiore | 15,9% contro 14,7% l'anno; discesa -36,6% contro -33,7% | no (la discesa) |
| 2a. Probabilità di battere lo SPY (almeno 0,80) | 0,458 (con giorni tronchi 0,460) | no |
| 2b. V1 meno SPY con lo sconto (almeno 0,80) | 0,26 | no |
| 3. Segnale rimescolato (al massimo 10 giri su 200) | 1 su 200 passa il criterio 1; composto mediano 12,5% | sì |
| 4. Esame intero | t robusto 2,04; probabilità 0,98, con lo sconto 0,89; anni in perdita 2018, 2022 | no |

Giorni efficaci: l'esame ne conta 2.221 contro 2.012 veri. Tronchi: t 1,94, probabilità 0,97.
Anni in perdita col guadagno composto del conto meno quello dei contanti: gli stessi (2018, 2022).

## Risultati
| Versione | Composto l'anno | Discesa | Sharpe | Sharpe oltre i contanti | Conto finale | Operazioni | t robusto (tronco) | Anni in perdita oltre i contanti |
|---|---|---|---|---|---|---|---|---|
| V1 | 15,9% | -36,6% | 0,79 | 0,69 | 32.461 $ | 2.775 lunghi | 2,04 (1,94) | 2018, 2022 |
| V2 | 15,5% | -32,2% | 0,82 | 0,72 | 31.501 $ | 2.775 + 2.685 corti | 2,37 (2,02) | 2018, 2022 |
| V3 | 3,2% | -8,3% | 0,60 | 0,21 | 12.901 $ | 2.775 + 2.497 corti | 0,69 (0,59) | 2018, 2019, 2021, 2023 |
| SPY | 14,7% | -33,7% | 0,84 | 0,72 | 29.934 $ | | | |

Probabilità di battere lo SPY: V1 0,46; V2 0,49; V3 0,05 (0,07 con giorni tronchi). V2 soddisfa il criterio 1 ma non è la versione fissata e non passa l'esame.

| Anno | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V1 | 17,7 | -13,9 | 30,9 | 34,7 | 10,0 | -12,2 | 25,7 | 49,5 |
| V2 | 22,2 | -9,7 | 30,8 | 28,9 | 21,5 | -15,0 | 20,8 | 35,8 |
| V3 | 1,7 | -3,1 | 1,6 | 10,7 | -5,7 | 6,8 | 2,7 | 12,4 |
| SPY | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |

Informazioni con prestito zero: V2 15,6% (Sharpe 0,83), V3 3,3% (0,61). Con debito compensato: V2 15,9% (0,84).

Spese in 8 anni (dollari): V1 scarto 2.432, tasse 84; V2 scarto 1.718, tasse 46, debito 721, prestito 272; V3 scarto 999, tasse 27, prestito 151 (interessi incassati 1.778). Margine mai violato. V1: 358 casi saltati per posti pieni. Corti impossibili con quote intere: V2 154, V3 405.

## Per caso (tutti i casi scelti 2017-2024, informazione)
| | casi | medio prima dei costi | dopo i costi | prima dei costi, oltre lo SPY nella stessa finestra | conti dentro la finestra |
|---|---|---|---|---|---|
| lunghi | 3.133 | +0,39% | +0,29% | +0,13% | 68% |
| corti (guadagno del corto) | 3.198 | -0,16% | -0,29% | +0,005% | 68% |

## Variante migliore e sensibilità
Nessuna passa. Per composto V1 (ma con discesa peggiore dello SPY), per discesa e Sharpe V2; le differenze con lo SPY sono piccole. Nessuna variante vicina è stata calcolata: non era prevista.

## Anomalie e limiti
* Bloccanti: nessuno trovato. Alti: nessuno trovato.
* Settore SIC di oggi; segno di prestabilità di allora non disponibile (tutti i corti sono considerati prestabili).
* Le barre e il legame vengono da file e codice già in casa (`p176d_barre.parquet`, `prova_214/dati.lega`), controllati solo a campione.
* Il volume in dollari è quello delle barre corrette (volume per prezzo medio): scelta dell'universo appena diversa da quella sui valori di allora.
* La tassa SEC è quella di oggi su tutti gli anni.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (22 punti). Le più pesanti: un comunicato per trimestre (filtro di 45 giorni); P con i rendimenti della società del caso nei giorni dei vicini; vicini presi dall'universo; soglie dai 90 giorni prima, giorno corrente escluso.
