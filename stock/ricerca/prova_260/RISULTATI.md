# Prova 260: quando le notti sono state troppo buone, meno SPY. Risultati

## Riepilogo
**Non promettente. Esame intero: no** (t robusto 2,84 sotto 3; anni in perdita 2018 e 2022, al massimo uno). Il conto della versione fissata rende più dello SPY con
discesa minore, ma non si distingue dal caso (probabilità 0,668 e 0,472 contro 0,80; il rimescolato passa in 121 e 117 giri su 1.000, massimo 50).
Con i giorni efficaci mai sopra i giorni veri: t 2,64 (non passa in nessuno dei due modi).

## La prova come è scritta e scala di tempo
Testo in `REGOLE.md`. In breve dalle regole: V1 (fissata) «notti alte 50% SPY e 50% contanti; altrimenti 150% SPY»; V2 «0% / 100%»; V3 «0% / 150%».
Decisione a fine trimestre, ordine all'asta d'apertura della prima seduta del trimestre dopo, solo se cambia lo stato. Dati fino al 31/12/2024, conto 10.000 $.

## Implementazione
`controllo_dati.py`, `segnale.py`, `prova.py` in questa cartella; letture in `AMBIGUITA.md` (scritta prima di ogni rendimento). Tasso dei contanti 1992-2024 in
`stock/ricerca/dati/p260/`. Commit non letto (il compito vieta di leggere la storia di git). Seme 260.

## Controllo dei dati
* Nessun giorno con apertura fuori da minimo e massimo, nessun volume zero; un solo buco oltre 5 giorni (settembre 2001, borsa chiusa).
* Aperture uguali alla chiusura del giorno prima: 14% nel 1993, 9,5% nel 1994, 4,8% nel 1995, poi mai oltre il 5,2%. Non sono copie sistematiche in nessun anno;
  dal **1995** la quota è normale. Il 1993-1994 (più uguaglianze, prezzi a scatti di 1/32) pesa solo sui primi valori del segnale.
* 129 stacchi ricavati da Yahoo; tasso dei contanti identico alla serie già usata dal 2006.

## Segnale
123 trimestri eseguiti (1994 T2 - 2024 T4). Nel 2016-2024 lo stato cambia **5 volte** (2017 T3, 2020 T2, 2020 T4, 2022 T3, 2024 T2); notti alte in 21 trimestri su 36.
Nel 1994-2015: 18 cambi. Trimestri per trimestre in `risultati/segnale.csv`.

## Varianti provate: 3 (registro `varianti.csv`)

## Risultati 2016-2024 (2.264 giorni)
| | totale | l'anno | discesa | Sharpe oltre i contanti | t | finale | ordini | costi l'anno | esame: anni in perdita | composti |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | +240,9% | 14,6% | -33,7% | 0,745 | | | | | | |
| V1 (fissata) | +293,1% | 16,5% | -24,1% | 0,879 | 2,84 | 39.308 $ | 6 | 1,16% | 2018, 2022 | 2018, 2022 |
| V2 | +163,6% | 11,4% | -16,5% | 0,919 | 2,89 | 26.364 $ | 6 | 0,00% | 2018, 2019, 2021 | 2018 |
| V3 | +246,5% | 14,8% | -23,8% | 0,873 | 2,75 | 34.649 $ | 6 | 1,17% | 2018, 2019 | 2018 |

Costi l'anno = spese d'asta e interessi sul debito sul capitale medio (quasi tutto debito: le spese d'asta sono 2-4 $ in nove anni). Margine mai sotto il 64% anche sul
prezzo più basso del giorno, nessuna chiusura forzata. Leva massima 1,56.

| Probabilità (soglia 0,80) | V1 | V2 | V3 |
|---|---|---|---|
| battere lo SPY (Sharpe) | 0,668 | 0,709 | 0,658 |
| differenza dallo SPY con sconto per 3 | 0,472 | 0,087 | 0,268 |
| che non sia fortuna, con sconto | 0,995 | 0,997 | 0,995 |
| mai sopra i giorni veri: t / non fortuna / battere lo SPY | 2,64 / 0,996 / 0,657 | 2,76 / 0,997 / 0,700 | 2,62 / 0,996 / 0,651 |

## La lettura scritta prima (V1)
1. Criterio del proprietario: **passa** (+293,1% contro +240,9%; discesa -24,1% contro -33,7%).
2. Due probabilità: **non passa** (a 0,668; b 0,472).
3. Esame intero: **non passa** (t 2,84; due anni in perdita; probabilità 0,995).
4. Rimescolato: **non passa**. Scorrimento 121 giri su 1.000, blocchi di 4 trimestri 117 su 1.000 (massimo 50). Il solo rendimento supera lo SPY in 265 e 278 giri.
5. Cambi di stato 5 (almeno 3). 1994-2015 (informazione): V1 +288% contro +601% dello SPY, discesa -78,6% contro -55,2%; V2 +173%, V3 +136%.

## Variante migliore e sensibilità
Resta la V1 per rendimento. V2 ha lo Sharpe più alto ma rende molto meno dello SPY; V3 rende quanto lo SPY. Conto che prosegue dalla chiusura del 2015 invece di partire
all'asta del 4 gennaio 2016: V1 +284% contro +235% dello SPY, stesso esito del criterio 1.

Anno per anno, V1 contro SPY (%): 2016 17,1/13,9; 2017 18,6/21,7; 2018 -1,4/-4,6; 2019 16,3/31,2; 2020 42,4/18,3; 2021 14,6/28,7; 2022 -9,5/-18,2; 2023 35,5/26,2;
2024 23,2/24,9. Il vantaggio viene soprattutto dal 2020 (metà investito nel crollo, 150% dal 1° aprile).

## Anomalie e possibili errori di motore o dati
* `esame` conta più giorni efficaci di quelli veri (V1: 2.637 su 2.264). Il controllo a 65 ritardi ne conta 3.670 e darebbe t 3,36 alla V1: non va usato.
* La somma dei rendimenti di `esame` segna più anni in perdita del guadagno composto per V2 e V3, mai meno: la regola chiesta non cambia esiti.
* 1993-1994 con più aperture uguali alla chiusura precedente (sopra).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Non verificato
Aperture di Yahoo non confrontate con una seconda fonte; quote intere negli ordini d'asta di Alpaca; conto non ricalcolato con un secondo codice; regole salvate in git.
Il 6,75% sul debito è usato anche per il 1994-2015 (solo informazione). Nessun 2025-2026 visto.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Elenco completo in `AMBIGUITA.md` (17 punti).
