# Prova 275: società vicine per brevetti. Risultati (31 dicembre 2026)

## Riepilogo
**Non passa.** V1 (la versione fissata) rende meno dello SPY con una discesa più profonda. **esame intero: no** (t robusto 1,68 sotto 3; 2 anni in perdita, 2018 e 2022, al massimo 1).
Il periodo chiuso non si apre. Contati col guadagno composto oltre gli interessi, gli anni in perdita di V1 sono **tre**: 2018, 2022 e 2024.

## La prova come è scritta e scala di tempo
`REGOLE.md` (non modificato): «comprato il quinto col segnale più alto, a pesi uguali, 100% del conto»; ingresso e uscita all'apertura del primo giorno di borsa del mese; scala mensile;
dal 1° febbraio 2016 al 31 dicembre 2024 (2.245 giorni). Le scelte fatte sono in `AMBIGUITA.md`, con l'ora.

## Implementazione
`scarica.py`, `riduci.py`, `nomi.py`, `dati.py`, `segnale.py`, `conto.py` (da `prova_271/conto.py`, con lo scarto), `prova.py`; controlli in `controllo_*.py`. Nessun salvataggio in git.
Si rifà con `scarica`, `riduci`, `nomi`, `dati tavole`, `dati universo`, `segnale`, `prova` (seme 275). I file grezzi dei brevetti sono cancellati (md5 controllato allo scarico).

## Varianti provate
Tre versioni delle regole, quattro righe di sola informazione e il rimescolato: 8 righe in `varianti.csv`.

## Lettura scritta prima (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. più dello SPY, discesa non peggiore | 12,72% l'anno contro 15,28%; discesa -38,7% contro -33,7% | no |
| 2. due probabilità almeno 0,80 | Sharpe sopra lo SPY 0,24; serie differenza con lo sconto 0,34 | no |
| 3. rimescolato passa al massimo 5 su 100 | 0 su 100 | sì, ma non dice nulla: nessun giro rimescolato batte lo SPY, e 33 su 100 rendono almeno quanto V1 (mediana 12,0%, massimo 14,7%) |
| 4. esame intero | t 1,68; probabilità con lo sconto 0,93; anni in perdita 2018, 2022 | no |

Giorni efficaci contati dall'esame 2.368 su 2.245 veri: col tetto ai giorni veri t 1,63, probabilità 0,93, Sharpe sopra lo SPY 0,25, differenza 0,34. L'esito non cambia.

## Versioni contro lo SPY (conto di 10.000 $, al netto di tutte le spese)
| | annuo | discesa | Sharpe oltre i contanti | spese l'anno | finale $ | esame |
|---|---|---|---|---|---|---|
| SPY | 15,28% | -33,7% | 0,78 | - | - | - |
| V1 | 12,72% | -38,7% | 0,55 | 1,05% | 29.048 | no: t 1,68, p 0,93 |
| V2 | 12,00% | -43,3% | 0,50 | 1,21% | 27.447 | no: t 1,57, p 0,91 |
| V3 | 14,19% | -38,8% | 0,61 | 0,83% | 32.606 | no: t 2,03, p 0,95 |
| V3 prestito zero (info) | 15,02% | -38,3% | 0,64 | 0,84% | 34.778 | - |
| V3 debito compensato (info) | 16,11% | -37,9% | 0,68 | 0,84% | 37.827 | - |
| V1 senza lo stesso settore (info) | 14,09% | -38,3% | 0,60 | 1,07% | 32.369 | - |
| Paniere di tutte le ammesse (info) | 13,26% | -38,1% | 0,58 | 0,11% | 30.311 | - |

| anno | 2016* | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 18,6 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| V1 | 29,6 | 18,9 | -11,0 | 22,8 | 50,7 | 15,5 | -22,4 | 22,5 | 4,4 |

*2016 da febbraio. Valori in percento.

## Variante migliore e sensibilità
Fra le tre versioni rende di più V3 (14,19%), sempre sotto lo SPY; V1 e V2 sono vicine. V1 rende meno del paniere di tutte le ammesse (12,72% contro 13,26%).

## Universo, legami, spese
* Società ammesse per mese da 569 a 676 (cancello a 250 passato); per anno in `universo_per_anno.csv`, con le società che hanno brevetti (1.275-1.508).
* Società ammesse almeno un mese: 1.395; **poi uscite dalla borsa: 365** (l'ultima barra prima del 20/12/2024).
* Controllo dei 30 legami: 2 sbagliati (BRC Holdings, Cosmos), al massimo 3 ammessi. 36 nomi normalizzati valgono per più società quotate.
* V1: scambiato 17 volte il conto l'anno; 9 posizioni non aperte, 51 uscite a metà mese, nessuna chiusura forzata.
* V3: con 10.000 $ non si aprono **5.201 corti su 13.103** (40%, circa 49 al mese); manca in media il 26% del conto su un lato corto del 50%. Fra i 7.902 aperti, 698 sono oggi segnati non facili da prestare e 1.513 non sono nell'elenco di oggi (nessuno escluso: `AMBIGUITA.md` 13). Debito 3,4% e prestito 0,7% l'anno.
* Dove sta ogni voce di spesa del README: `AMBIGUITA.md` 12.

## Anomalie e problemi
* Bloccanti: nessuno.
* Alto (di esecuzione, non dei numeri): il passo `dati universo` ha toccato **4,3 GB** di memoria, oltre il limite di 3 GB; il primo tentativo è stato fermato dal sistema per mancanza di memoria. Poi il codice è stato spezzato in due passi (tavole 2,4 GB).
* Medio: il legame serie-società ha buchi (senza società a fine 2017, fra le molto scambiate: NXPI, FOXA, TEAM, DINO, FRCB e altre, in parte estere).
* Medio: il nome esatto lega poco chi brevetta tramite controllate (per esempio Alphabet: i brevetti sono di «Google», che non è un suo nome depositato). È la regola scritta.

## Controlli fatti
V1 rifatta da apertura ad apertura senza spese: 13,89% l'anno contro 12,72% netto (spese 1,05%). Segnale rifatto a mano su tre società: differenza 1e-17. Nessuna posizione con un buco di prezzo oltre 5 sedute nel mese. I rendimenti di posizione più grandi (da -85% a +256%) non sono stati verificati uno a uno.

## Non verificato
Apertura della barra contro il prezzo d'asta; qualità dei prezzi e del legame serie-società oltre i controlli sopra; le classi dei brevetti sono quelle di oggi, il titolare è quello ripulito nel 2024, i nomi SEC e il codice di settore non hanno data (un po' di sguardo avanti, dichiarato);
chi è estero e non ha ancora depositato niente si classifica dal primo rapporto futuro; il controllo dei 30 è fatto su nomi e titoli dei brevetti, senza fonti esterne; nessuna revisione indipendente.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.
