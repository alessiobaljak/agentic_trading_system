# Prova 320: vendere allo scoperto chi è appena entrato in procedura fallimentare

**Gli eventi sono molto meno di 100: 7 operazioni in nove anni (2016-2024).**

## Riepilogo
**Lettura: non passa. Esame intero: no** (anni in perdita per la V1: 2017, 2019, 2021, 2022; nel 2020, 2023 e 2024 nessuna operazione, quindi zero oltre gli interessi). Il conto della V1 arriva a 11.591 $ da 10.000 $, quasi tutto interessi sui contanti (1.884 $): le operazioni nel complesso perdono. Il 2025-2026 non si apre.

## La prova come è scritta
`REGOLE.md`. Letture in `AMBIGUITA.md`.

## Implementazione
`scarica.py` (comunicati SEC), `passo1_conta.py` e `passo2_conta.py` (società e prezzi), `buchi.py` (barre mancanti), `passo3_documenti.py` (testi e minimi), `conto.py` (conto, esame, rimescolato). La scelta dei comunicati è stata letta a mano ed è scritta in `conto.py` (`TENUTI`). File: `eventi.csv`, `cambi.csv`, `operazioni.csv`, `serie.csv`, `risultati.json`, `rimescolato.csv`. Dati in `dati/p320/` (2,3 MB). Non salvato in git: nessun commit.

## Imbuto degli eventi
* 3.816 comunicati con voce 1.03 dal 2014 (2.631 nel 2024, non controllato perché: probabilmente società veicolo senza azioni); 592 primi comunicati nel periodo.
* Con una serie di prezzi nei file di casa: 230; recuperate da Alpaca altre 11.
* Alla vigilia almeno 3 $ e 1 milione di scambi (terza seduta): 18; contando anche il rinvio, 13 con barre all'entrata.
* Scartati alla lettura: Luna, Barings, Ping (voce segnata per errore), LendingTree (controllata non operativa), AirXpanders (simbolo sbagliato).
* Restano 8; Sequential saltata (sei sedute senza barra o con la regola 201). **Operazioni: 7.**
* Con la lettura alla lettera delle parole «confirmed, emerged, effective date» cadrebbero 3 degli 8 (Stone, NRG, Revlon): non calcolato.

## Operazioni (V1; movimento del titolo, positivo = perdita per chi vende)
| Società | Entrata | Uscita | Motivo | Titolo |
|---|---|---|---|---|
| Stone Energy | 19/12/2016 | 28/2/2017 | azioni nuove | -31,7% |
| Dynegy (controllata) | 14/12/2016 | 17/3/2017 | 63 sedute | -12,8% |
| NRG (controllata) | 19/6/2017 | 18/9/2017 | 63 sedute | +40,8% |
| FirstEnergy (controllata) | 10/4/2018 | 10/7/2018 | 63 sedute | +4,0% |
| PG&E | 1/2/2019 | 3/5/2019 | 63 sedute | +64,3% |
| HighPoint | 22/3/2021 | 25/3/2021 | raddoppio | +49,0% |
| Revlon | 22/6/2022 | 21/9/2022 | 63 sedute | -21,3% |

## Versioni (3, registro `varianti.csv`)
| | Operazioni | L'anno | Discesa | Sharpe totale | Spese (prestito + altre) | t | Prob. con sconto | Sharpe sopra SPY | Serie differenza |
|---|---|---|---|---|---|---|---|---|---|
| V1 (fissata) | 7 | 1,66% | -3,4% | 0,88 | 14 + 3 $ | -0,81 | 0,27 | 0,00 | 0,01 |
| V2 senza IWM | 7 | 1,59% | -3,4% | 0,85 | 14 + 3 $ | -0,96 | 0,23 | 0,00 | 0,01 |
| V3 21 sedute | 7 | 1,64% | -3,4% | 1,13 | 5 + 3 $ | -1,07 | 0,19 | 0,00 | 0,01 |
| SPY stessi giorni | | 14,41% | -33,7% | 0,84 | | | | | |

Lo Sharpe totale è alto solo perché il conto è quasi sempre fermo in contanti; oltre gli interessi è negativo.

## La lettura scritta prima (V1)
1. Più dello SPY con discesa non peggiore: **no** (1,66% contro 14,41%; discesa -3,4% contro -33,7%).
2. Due probabilità almeno 0,80: **no** (0,00 e 0,01).
3. Esame intero: **no** (netto oltre i contanti negativo; t -0,81; probabilità 0,27; anni in perdita).
4. Segnale rimescolato: il criterio 1 passa in 0 giri su 200 (soglia 10). Condizione formalmente rispettata ma senza significato, perché nessun titolo a caso può arrivare allo SPY. Rendimento l'anno mediano a caso 2,01% contro 1,66% della V1: 185 giri su 200 fanno almeno come la V1.

Giorni efficaci: l'esame ne conta 6.541 contro 2.264 veri. Con i giorni veri: t -0,48, probabilità 0,30 (senza sconto). Esito uguale.

## Per anno (V1, %)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Conto | 1,13 | 0,29 | 2,08 | 0,58 | 0,36 | -1,53 | 1,92 | 5,16 | 5,10 |
| Composto oltre interessi | 0,81 | -0,64 | 0,13 | -1,50 | 0,00 | -1,58 | -0,11 | 0,00 | 0,00 |
| SPY | 12,00 | 21,71 | -4,57 | 31,22 | 18,33 | 28,73 | -18,18 | 26,18 | 24,89 |

Gli anni in perdita contati col composto non sono di più: gli «anni» in più segnati dal calcolo (2024) e il 2020 dell'esame sono zeri senza operazioni (errore di arrotondamento).

## Informazioni (non sono versioni)
| V1 con | Operazioni | L'anno | Discesa |
|---|---|---|---|
| prestito 0 | 7 | 1,67% | -3,4% |
| prestito 15% | 7 | 1,59% | -3,5% |
| prestito 50% | 7 | 1,41% | -3,5% |
| solo titoli facili oggi | 4 | 1,74% | -1,6% |
| ricompra a 1,5 volte sui sospesi | 7 | 1,66% | -3,4% |

Nessuna cambia l'esito. La ricompra a 1,5 volte non tocca nessuna operazione (nessuna uscita per sospensione). Gamba venduta davvero: circa 300 $ a posizione; comprato più venduto al massimo 14% del conto; margine al massimo 6%; nessuna chiusura forzata, nessuna posizione non aperta.

## Anomalie e possibili errori
* **Alto (dati comuni):** `barre_tutte.parquet` e `legame_tutte.parquet` non hanno la serie di 361 primi comunicati su 592. Dai moduli degli amministratori: 254 con un simbolo, 75 con barre vicine, 11 abbastanza grandi da riscaricare. Molti sono fuori listino o senza azioni. Restano 107 senza simbolo, non controllati.
* **Alto (dati):** il simbolo preso dai moduli può essere di un'altra borsa: «AXP» di AirXpanders portava American Express. Controllati a mano solo i casi arrivati alla fine.
* **Medio:** la voce 1.03 nell'archivio SEC è a volte sbagliata (3 casi su 13 candidati).
* **Medio:** `varianti.csv` ha l'intestazione della riga «avviata» (5 colonne), le righe «finita» ne hanno di più: non riscritto (sola aggiunta).
* La domanda ha un limite di sostanza: le borse sospendono quasi subito chi fallisce, quindi con prezzo almeno 3 $ restano soprattutto capogruppo sane di una controllata fallita (NRG, FirstEnergy, Dynegy, PG&E), che non sono il «biglietto della lotteria» dello studio.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che blocchi.

## Non verificato
Revisione indipendente; i 107 casi senza simbolo; perché il 2024 ha 2.631 comunicati; prestabilità ai tempi (solo quella di oggi); le uscite su Alpaca nei casi fuori listino. I prezzi delle 7 operazioni non sono stati confrontati con una seconda fonte.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (17 punti).
