# Prova 141: SSO più un fondo di tendenza (22 dicembre 2026)

## Riepilogo
**Esame non passato da nessuna variante** (0 su 6). **Criterio del proprietario sullo sviluppo (2020-2024) non passato da nessuna variante**.
La versione fissata V1 rende +15,5% l'anno contro +14,5% dello SPY, ma la discesa è peggiore (-35,2% contro
-33,7%, marzo 2020). **Periodo chiuso non aperto.** V1 manca l'esame per: t robusto 1,63 (serve 3), 2022 negativo
oltre i contanti, probabilità di battere lo SPY 0,52 (serve 0,80).

## La prova come è scritta e scala di tempo
`REGOLE.md`: «Ribilanciamento all'ultima seduta del mese, ordini eseguiti all'apertura dopo; fra due date i pesi si muovono coi prezzi.
Nessun segnale, nessun parametro da scegliere.» Chiarimento: fonte Yahoo, soglia dei dati solo su dividendi e frazionamenti 2020-2024, DBMF
dal suo inizio, giudizio dal 2020. Scala: giorni di borsa.

## Implementazione
`scarica.py`, `controllo_dati.py`, `prova.py`, `verifiche_prova141.py` (6 passate, fra cui V1 rifatta con un conto a parte). Non committati.
Il commit delle regole non è stato verificato con la storia di git (vietata su `stock/`).

## Varianti provate
6 varianti, 3 controlli, più V1 su Alpaca. `varianti.csv`: le 9 righe «non eseguita» della prima fermata (tenute) più 10 righe eseguite.

## Risultati 2020-2024 (1.258 giorni)
| V | Pesi | annuo | discesa | Sharpe oltre contanti | t robusto | prob. di battere lo SPY | criterio | esame |
|---|---|---|---|---|---|---|---|---|
| V1 | SSO 50 + DBMF 50 (fissata) | +15,5% | -35,2% | 0,65 | 1,63 | 0,52 | no | no |
| V2 | SSO 50 + DBMF 25 + GLD 25 | +16,7% | -34,7% | 0,70 | 1,70 | 0,57 | no | no |
| V3 | SSO 67 + DBMF 33 | +17,7% | -43,9% | 0,63 | 1,57 | 0,50 | no | no |
| V4 | UPRO 33 + DBMF 67 | +15,9% | -34,1% | 0,66 | 1,63 | 0,53 | no | no |
| V5 | SSO 50 + DBMF 25 + BTAL 25 | +14,0% | -32,2% | 0,65 | 1,64 | 0,52 | no | no |
| V6 | SPY 100 + DBMF 50 a debito | +14,3% | -36,4% | 0,59 | 1,55 | 0,46 | no | no |
| SPY | stessi giorni | +14,5% | -33,7% | 0,63 | | | | |

| Anno (sul conto) | V1 | V2 | V3 | V4 | V5 | V6 | SPY |
|---|---|---|---|---|---|---|---|
| 2019 (giu-dic, solo letto) | +23,0% | +24,6% | +27,7% | +24,5% | +19,9% | +21,7% | - |
| 2020 | +16,4% | +22,3% | +19,4% | +16,1% | +13,1% | +15,1% | +18,3% |
| 2021 | +34,3% | +29,7% | +42,9% | +36,1% | +29,0% | +31,1% | +28,7% |
| 2022 | -10,4% | -15,3% | -20,7% | -7,5% | -10,4% | -11,7% | -18,2% |
| 2023 | +17,5% | +23,6% | +27,2% | +14,7% | +16,1% | +17,2% | +26,2% |
| 2024 | +24,8% | +30,3% | +31,0% | +24,7% | +26,7% | +25,0% | +24,9% |

2018 non c'è (DBMF nasce nel maggio 2019): vedi i controlli lunghi.

| | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|
| beta | 1,01 | 1,02 | 1,34 | 0,97 | 0,87 | 1,05 |
| media nei giorni con SPY sotto -2% (SPY -3,3%) | -3,4% | -3,4% | -4,5% | -3,3% | -2,9% | -3,5% |
| costi l'anno | 0,03% | 0,03% | 0,02% | 0,04% | 0,03% | 0,02% |
| interessi sul debito l'anno | 0,0% | 0,0% | 0,0% | 0,0% | 0,0% | 3,4% |
| operazioni l'anno | 24 | 36 | 24 | 24 | 36 | 24 |
| somma posizioni massima / conto | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,68 |
| correlazione con la 13 | 0,02 | -0,01 | -0,02 | 0,05 | -0,00 | 0,01 |
| correlazione con la 20 | 0,45 | 0,45 | 0,46 | 0,44 | 0,44 | 0,43 |
| correlazione con la 50 | 0,62 | 0,63 | 0,63 | 0,62 | 0,60 | 0,59 |
| correlazione con la 56 | 0,77 | 0,79 | 0,79 | 0,76 | 0,76 | 0,75 |
| correlazione con la 88 | -0,01 | 0,03 | 0,01 | -0,02 | -0,00 | -0,01 |
| correlazione con la 96 | 0,64 | 0,63 | 0,63 | 0,65 | 0,61 | 0,62 |
| correlazione con la 116 | 0,89 | 0,91 | 0,92 | 0,87 | 0,88 | 0,88 |

## Controlli
| Controllo (informazione) | giorni | annuo / SPY | discesa / SPY | Sharpe | t | criterio |
|---|---|---|---|---|---|---|
| V1 con DBMF in contanti, 2020-2024 | 1258 | +13,2% / +14,5% | -32,7% / -33,7% | 0,59 | 1,42 | no |
| SSO + AQMIX, 2011-2024 | 3522 | +13,8% / +13,7% | -30,7% / -33,7% | 0,78 | 3,37 | sì |
| SSO + AQMIX, 2020-2024 | 1258 | +16,9% / +14,5% | -30,7% / -33,7% | 0,76 | 1,94 | sì |
| SSO + PQTIX, 2015-2024 | 2516 | +13,0% / +13,0% | -27,2% / -33,7% | 0,71 | 2,56 | no |
| SSO + PQTIX, 2020-2024 | 1258 | +15,4% / +14,5% | -27,2% / -33,7% | 0,71 | 1,79 | sì |
| V1 su prezzi Alpaca, 2020-2024 | 1258 | +15,5% / +14,5% | -35,2% / -33,8% | 0,66 | 1,61 | no |

* Senza DBMF (contanti) V1 fa +13,2%: metà conto in SSO da solo sta sotto lo SPY, DBMF aggiunge circa
  2,3 punti l'anno rispetto ai contanti.
* Sulla storia lunga il margine sullo SPY quasi sparisce: con AQMIX +13,8% contro +13,7% (2011-2024), con PQTIX
  +13,0% contro +13,0% (2015-2024). La discesa è migliore in entrambi (marzo 2020).
* Con AQMIX e PQTIX sul 2020-2024 il criterio passa: sono controlli, non versioni fissate, e non aprono il periodo chiuso.
* Anni AQMIX (conto / SPY): 2011 -3,5% / +1,9%, 2012 +17,6% / +16,0%, 2013 +37,2% / +32,3%, 2014 +17,7% / +13,5%, 2015 +1,7% / +1,2%, 2016 +6,1% / +12,0%, 2017 +19,8% / +21,7%, 2018 -10,7% / -4,6%, 2019 +31,4% / +31,2%, 2020 +16,5% / +18,3%, 2021 +27,0% / +28,7%, 2022 -5,3% / -18,2%, 2023 +24,4% / +26,2%, 2024 +25,3% / +24,9%.

## Variante migliore e sensibilità
Nessuna passa. La più vicina per rendimento e discesa insieme è V4 (discesa -34,1%, cioè 0,4 punti peggio dello SPY) e V2 (la più alta
per Sharpe, discesa 1,0 punti peggio). Cambiando i pesi il rendimento va da 14,0% a 17,7% e la discesa segue la quantità di azioni (V3).
Il margine sullo SPY (circa 1 punto per V1) viene dai cinque anni 2020-2024 e dipende molto dal 2022: non è distinguibile dal caso.

## Anomalie e limiti dei dati
* Chiusure di Alpaca diverse da Yahoo a marzo 2020 (2,7% SPY, 2,0% SSO, 13,2% UPRO): qui decide Yahoo. V1 su Alpaca dà quasi gli stessi
  numeri (tabella dei controlli).
* Ad Alpaca mancano distribuzioni (DBMF 12/2019, SPY 3/2016; BTAL 12/2024 solo nell'elenco delle operazioni). Vedi `VERIFICA.md`.
* DBMF nel 2019-2020 scambiato poco (barre senza scambi in Alpaca): le aperture usate per gli ordini sono meno affidabili.
* AQMIX e PQTIX su una fonte sola; non si comprano su Alpaca.
* Sbilancio dichiarato nelle regole: DBMF è stato scelto sapendo che il 2022 era buono per la tendenza.

## Errori di contabilità
Nessuno trovato dopo aver visto i numeri.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito. Da sapere: BTAL 2024 è passato alla soglia perché il dividendo sta nella rettifica di Alpaca anche se manca
dall'elenco delle operazioni (tocca solo V5, che non passa comunque).

## Letture delle regole che ho scelto
`AMBIGUITA.md`, parti A, B (punti 3, 5, 6, 7) e C. Prima del chiarimento avevo visto i rendimenti annui dei singoli fondi.
