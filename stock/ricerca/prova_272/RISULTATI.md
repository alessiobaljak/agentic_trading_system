# Prova 272: le mattine su e i pomeriggi giù, contati per un mese

### Riepilogo
**Non è promettente. Esame intero: no** (t robusto 2,02 sotto 3; due anni in perdita oltre gli interessi, 2018 e 2022).
La versione fissata (V1) rende 192,81% contro 194,08% dello SPY negli stessi giorni, con una discesa peggiore (-39,65% contro -33,72%).
Il periodo 2025-2026 non va aperto. Venti giorni rovesciati a caso: il segno della notte cambia in 0 su 20.
Con i giorni efficaci mai sopra i giorni veri l'esito non cambia (t 1,76).

### La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (citate, non riformulate). «Comprati i **50** con il segnale più alto, venduti allo scoperto i **50** più bassi»;
«Asta di apertura del primo giorno del mese t+1, fino a quella del mese dopo»; «**V1 (fissata)**: SPY 100% + 30% comprati (50 titoli) +
30% venduti (50 titoli)»; V2 con 20 titoli per lato; V3 «SPY 70% + 30% nei 50 comprati». Scala: un mese. Conto 10.000 $.
Periodo del conto: 1 febbraio 2017 - 31 dicembre 2024, 1.992 sedute.

### Implementazione
`completa.py` (buchi dei dati), `dati.py` (pannello, universo, segnale), `aste_scarica.py`, `controllo.py` e `qualita.py` (controlli sui
dati), `conto.py` (motore), `prova.py` (versioni, caso, esame), tutti in `stock/ricerca/prova_272/`. Dati di passaggio in
`stock/ricerca/dati/p272/` (5,5 MB). Commit: non letto (l'incarico vieta la storia di git); nulla salvato in git.
Riuso: `correggi()`, `simboli_noti()`, `prova_001/esame.py`, `giudizio.py`, `contanti.py`.

### Varianti provate
Tre versioni (V1, V2, V3), nessun'altra. Accanto, solo come informazione: prestito zero e debito compensato. Una prova sul segnale
rimescolato (1.000 giri, seme 272). Registro: `varianti.csv`.

### La lettura scritta prima, condizione per condizione (su V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 192,81% contro 194,08%; discesa -39,65% contro -33,72% | **no** |
| 2a. Probabilità che lo Sharpe superi quello dello SPY (almeno 0,80) | 0,39 (0,41 con i giorni veri); Sharpe oltre i contanti 0,627 contro 0,714 | **no** |
| 2b. Serie differenza, con lo sconto per 3 versioni (almeno 0,80) | 0,51; differenza 0,69% l'anno, t 0,48 | **no** |
| 3. Segnale rimescolato, al massimo 5 giri su 100 passano il criterio 1 | 0 su 1.000 | sì, ma vedi sotto |
| 4. Esame intero | t 2,02 (soglia 3); anni in perdita 2018 e 2022 (ammesso 1); probabilità con lo sconto 0,94 | **no** |

Sulla condizione 3: nessun giro passa perché **nessuno** ha una discesa non peggiore dello SPY (tutti hanno il 130% comprato). Sul solo
rendimento 148 giri su 1.000 battono lo SPY e 165 battono V1. La mediana dei giri è 175,86% (5-95%: 147,92% - 206,01%). Il segnale
quindi non si distingue in modo netto dal caso.

### Tabella delle versioni contro lo SPY
| | Rendimento totale | L'anno | Discesa più grande | Sharpe oltre i contanti | Conto finale | t robusto | Prob. esame (sconto 3) | Prob. Sharpe sopra SPY | Prob. differenza (sconto 3) | Esame |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | 194,08% | 14,62% | -33,72% | 0,714 | 29.408 $ | | | | | |
| V1 | 192,81% | 14,56% | -39,65% | 0,627 | 29.281 $ | 2,02 | 0,94 | 0,39 | 0,51 | no |
| V2 | 167,31% | 13,25% | -37,67% | 0,593 | 26.731 $ | 1,93 | 0,93 | 0,35 | 0,23 | no |
| V3 | 201,63% | 14,99% | -34,77% | 0,721 | 30.163 $ | 2,25 | 0,97 | 0,51 | 0,51 | no |

V3 fa più dello SPY, ma con discesa peggiore, t 2,25 e due anni in perdita: non passa. Non è la versione fissata.

Solo informazione (totale, discesa): prestito zero V1 202,84% (-39,63%), V2 185,62% (-37,65%); debito compensato dal ricavato dei corti
V1 214,82% (-39,53%), V2 203,70% (-37,32%). Con uno o l'altro la discesa resta peggiore dello SPY.

Giorni efficaci mai sopra i veri (1.992; l'esame ne conta 2.601, 2.658, 2.451): t 1,76 / 1,67 / 2,03 per V1 / V2 / V3; probabilità senza
sconto 0,96 / 0,95 / 0,98; Sharpe sopra SPY 0,41 / 0,37 / 0,51. La probabilità con lo sconto usa già il limite.

### Anno per anno (percento)
| | 2017 (11 mesi) | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| SPY | 19,57 | -4,57 | 31,22 | 18,33 | 28,73 | -18,18 | 26,18 | 24,89 |
| V1 conto | 21,53 | -6,72 | 36,80 | 21,22 | 28,39 | -18,14 | 23,49 | 20,00 |
| V1 meno SPY | 1,96 | -2,15 | 5,58 | 2,89 | -0,34 | 0,04 | -2,69 | -4,89 |
| V1 oltre gli interessi (somma, quello dell'esame) | 20,66 | -6,87 | 30,38 | 27,41 | 26,18 | -18,31 | 17,37 | 14,40 |
| V1 guadagno composto del conto meno interessi composti | 20,64 | -8,66 | 34,72 | 20,86 | 28,35 | -20,17 | 18,33 | 14,90 |
| V2 meno SPY | -0,06 | -4,53 | 0,14 | -3,73 | -1,23 | 5,14 | -1,43 | -6,70 |
| V3 meno SPY | 1,02 | 1,12 | 0,95 | 4,62 | -4,47 | 4,01 | -1,97 | -4,55 |

Contati col guadagno composto gli anni in perdita restano due (2018 e 2022) in tutte le versioni.

### Variante migliore e sensibilità
La più alta è V3 (senza scoperto). Passando da 50 a 20 titoli (V2) il risultato peggiora; togliendo lo scoperto migliora. Il vantaggio
sullo SPY è piccolo in ogni caso e negli ultimi due anni è negativo in tutte le versioni.

### Spese, corti non apribili, margine (V1, sull'intero periodo)
* Posizioni corte vuote perché una quota intera costa più della parte assegnata: **2.174 su 4.750 (45,8%)** in V1; 259 su 1.900 (13,6%) in V2.
* Interessi sul debito 2.950 $, prestito dei corti 596 $, commissioni e tasse 140 $ (conto medio 18.139 $).
* Scambi in tutto: 74,9 volte il conto (circa 9,5 l'anno).
* Margine: nessuna chiusura forzata; il conto non scende mai sotto 2,2 volte il minimo.
* Posizioni non aperte perché senza barra il giorno d'entrata: 4 in V1.

### Anomalie e possibili errori dei dati
* **Alto (dati, gestito qui, da segnalare a chi cura i dati)**: `dati/p176d_barre.parquet`, usato come base, non contiene del tutto o in
  parte società grandi (FISV, DOW, LLL, TTE, MRSH, BNY e altre), soprattutto chi ha cambiato simbolo. Aggiunte 27 serie. La ricerca dei
  buchi guarda i simboli noti con un mese fra i primi 700 per controvalore: può non aver visto tutto.
* **Medio**: ad `rettifiche_sbagliate.csv` il file base applicava già una correzione senza le aperture; qui è stata tolta e rifatta con
  `correggi()` e le aperture (35 giorni).
* 157 titoli-giorno su 49.531 senza asta valida (usata l'apertura della barra). 16 serie dell'universo hanno buchi di oltre 20 sedute.
* Motore: con il solo SPY riproduce lo SPY con uno scarto finale di 0,005 punti (le spese). Salti oltre il 60% in un giorno fra i titoli
  scelti: due (GME il 24/2/2021, NVAX il 29/1/2021), movimenti veri.

### Cosa non è verificato
* Che le regole siano salvate in git prima del calcolo (l'incarico vieta di leggere la storia).
* Quali titoli fossero davvero prestabili: nessuno scartato; resta il 3%.
* L'uscita dei titoli spariti dalla borsa è all'ultima chiusura; per i fallimenti può essere ottimistica sui comprati.
* L'entrata dello SPY usa l'apertura di Yahoo, non l'asta. Le regole di margine di Alpaca non ricontrollate sul sito.
* Nessuna revisione indipendente.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Il file base delle barre ha buchi sulle società che hanno cambiato simbolo: va corretto per le altre prove che lo usano?

### Letture delle regole che ho dovuto scegliere
Sono in `AMBIGUITA.md` (17 scelte, scritte alle 01:40 UTC, e la sezione sui dati alle 02:35 UTC, tutto prima dei rendimenti).
