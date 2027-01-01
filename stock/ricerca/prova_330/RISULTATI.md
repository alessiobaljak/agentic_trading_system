# Prova 330 (azioni): i movimenti fatti da tanti piccoli scambi tornano indietro. Risultati

## Riepilogo
**Non passa. Esame intero: no.** La versione fissata (la prima) rende l'11,2% l'anno contro il 14,6% dello SPY degli stessi giorni, con una discesa del 58% contro il 34%. Anni in perdita oltre gli interessi: 2019, 2021, 2023 (col guadagno composto anche 2017, di 0,2%).
Periodo: dal 7 aprile 2016 al 31 dicembre 2024 (2.199 giorni). Il 2025 e il 2026 non sono stati letti.

| La lettura scritta prima (versione fissata) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 11,22% contro 14,64% l'anno; discesa 58,2% contro 33,7% | no |
| 2. Probabilità di battere lo SPY almeno 0,80 (due numeri) | 0,18 (indice di guadagno per rischio); 0,30 (serie differenza) | no |
| 3. Segnale rimescolato: il criterio passa al massimo 5 volte su 100 | 0 su 100 | sì |
| 4. Nessun anno in perdita oltre gli interessi | 3 (2019, 2021, 2023); 4 col composto | no |
| 4. t robusto almeno 3 | 1,27 | no |
| 4. Probabilità non fortuna almeno 0,80 (sconto per 3 versioni) | 0,75 | no |

Con i giorni efficaci mai sopra i giorni veri (qui 2.192 su 2.199) i numeri della versione fissata sono gli stessi e non passa.

## La prova come è scritta
`stock/ricerca/prova_330/REGOLE.md`. Letture scelte e posto di ogni costo: `AMBIGUITA.md` (scritta alle 07:28 del 1° gennaio 2027, prima dei rendimenti).

## Implementazione
File in `stock/ricerca/prova_330/`: `universo.py`, `scarica.py`, `grandezza.py`, `conto.py` (si lanciano in quest'ordine, `scarica barre` e `ripassa` prima di `grandezza`, `scarica aste` dopo). Uscite: `risultati.json`, `rendimenti_giornalieri.csv`, `varianti.csv`. Seme 330.
Non ancora salvati in git. Dati in `stock/ricerca/dati/p330/` (barre grezze, ripasso, aste); i file di passaggio (matrici, universo, segnale) sono stati cancellati e si rifanno con `universo.py` e `grandezza.py`.
Richieste ad Alpaca: circa 1.900 (barre 687, ripasso 42, aste 1.187), sotto le 40 al minuto. Controllo dei dati: 99,6% dei giorni scaricati torna con le serie (chiusura entro 1%, controvalore entro 5%); senza grandezza lo 0,2% dei primi 500 e lo 0,3% dei posti 501-1500.

## Versioni provate
Tre, quelle scritte (registro `varianti.csv`), più due informazioni richieste dalle regole o dalla lettura: la prima senza filtro e il segnale rimescolato.

| Versione | Operazioni | L'anno | Discesa | Indice di guadagno per rischio (252 giorni) | Spese in dollari (l'anno sul conto) | Anni in perdita oltre interessi |
|---|---|---|---|---|---|---|
| Prima (fissata) | 17.574 | 11,22% | 58,2% | 0,50 | 5.696 (5,4%) | 2019, 2021, 2023 |
| Seconda (metà nel verso, sui grossi) | 17.329 | 1,11% | 61,8% | 0,19 | 3.774 (5,2%) | 2016, 2017, 2018, 2022, 2023 |
| Terza (posti 501-1500) | 17.566 | 17,63% | 59,6% | 0,67 | 15.622 (7,6%) | 2019, 2022, 2023 |
| Prima senza filtro (informazione) | 15.146 | -22,61% | 92,7% | -0,13 | 2.346 (5,1%) | 2016, 2021, 2023, 2024 |
| SPY stessi giorni | - | 14,64% | 33,7% | 0,86 | - | - |

Le spese in dollari crescono col conto. Per le altre versioni: seconda t 0,42, probabilità 0,03 / 0,10 / 0,41; terza t 1,90 (1,80 con i giorni veri: ne contava 2.452), probabilità 0,34 / 0,49 / 0,89. La terza rende più dello SPY ma con una discesa molto peggiore.

## Risultati per anno (guadagno composto del conto, senza interessi sui contanti)
| Anno | Prima | Seconda | Terza | Senza filtro | SPY |
|---|---|---|---|---|---|
| 2016 (da aprile) | 13,0% | -2,3% | 32,2% | -30,5% | 10,0% |
| 2017 | 0,7% | -20,6% | 22,4% | -0,3% | 21,7% |
| 2018 | 8,1% | -10,9% | 36,3% | 20,1% | -4,6% |
| 2019 | -15,4% | 15,8% | -41,3% | 11,9% | 31,2% |
| 2020 | 21,6% | 15,5% | 80,4% | -18,2% | 18,3% |
| 2021 | -19,5% | 19,8% | 63,3% | -80,5% | 28,7% |
| 2022 | 36,4% | -24,2% | -11,3% | 9,9% | -18,2% |
| 2023 | -7,8% | -23,2% | -22,2% | -24,6% | 26,2% |
| 2024 | 97,8% | 70,8% | 56,6% | -13,2% | 24,9% |

Oltre gli interessi, col composto, la prima: 12,7; -0,2; 6,1; -17,5; 21,2; -19,6; 34,4; -13,0; 92,7.

## Accanto, solo informazione (rendimento l'anno, discesa)
| Caso | Prima | Seconda | Terza |
|---|---|---|---|
| Prestito zero | 12,9%, 57% | 3,2%, 60% | 20,7%, 58% |
| Prestito cinque volte più caro | 1,6%, 67% | -6,8%, 75% | 7,1%, 64% |
| Senza i titoli oggi non facili da prestare | 14,2%, 60% (4 anni in perdita) | 0,1%, 74% | 9,4%, 68% |
| Scarto 0,05% per lato | 0,9%, 68% | -7,1%, 75% | 6,9%, 64% |
| Con gli interessi sui contanti | 13,1%, 57% | 2,8%, 60% | 20,2%, 59% |

Nessuna di queste cambia l'esito.

## Segnale rimescolato
100 giri: criterio passato 0 volte; rendimento l'anno mediano 0,7% (da -6,7% a 9,8%); la prima (11,2%) sta sopra tutti i 100. Il filtro sceglie quindi titoli diversi, e migliori, di una scelta a caso dentro il quinto, ma non abbastanza.

## Sensibilità alle versioni vicine
* Togliendo il filtro (i 4 più estremi) si va a -22,6% l'anno: il dato nuovo cambia molto, ma il confronto è con i movimenti più estremi, non solo con la grandezza.
* La metà «nel verso sui grossi» (seconda) peggiora di 10 punti l'anno.
* Le società più piccole (terza) rendono di più, con la stessa discesa.
* Lo scarto di 0,05% per lato toglie 10 punti l'anno alla prima: l'esito dipende dall'eseguire in asta senza scarto.

## Come si muove il conto
* Prima: tutto il guadagno lordo viene dai comprati (+21.058 $), i venduti sono a zero (-243 $). Media per posizione: comprati +0,44%, venduti -0,02%.
* Le 20 posizioni migliori fanno 9.269 dei 20.814 $ lordi (45%).
* Discesa della prima: dal 7 dicembre 2018 al 18 marzo 2020.
* Gamba venduta davvero: in media 74,8% del conto a fine giornata (quattro quinti aperti su cinque) contro 80% teorico, cioè circa il 94% del voluto; comprata 75,8%. Esposizione massima a fine giornata 174%; tetto del 200% scattato 38 giorni (seconda 18, terza 282). Giorni sotto il margine minimo: 0.
* Posizioni: saltate per la regola dopo un calo del 10% 17 (seconda 235, terza 20); saltate per la quota intera 1; senza prezzo d'entrata 0 (24, 6); chiuse all'ultimo prezzo perché senza barra 12 (48, 10); senza asta usata la barra in circa l'1% (terza 1,7%).

## Anomalie e possibili errori
* La versione senza filtro ha un giorno sotto il margine minimo e un'esposizione del 535% (titolo venduto salito del 786% in 5 giorni, gennaio 2021): la chiusura forzata non è simulata. Riguarda solo l'informazione.
* Posizioni con mossa oltre il 50% in 5 giorni: 63 (seconda 101, terza 53). Le più grandi sono rimbalzi di marzo 2020 e titoli molto discussi; non controllate una per una su una seconda fonte.
* Controllo corretto contro grezzo nei 5 giorni: 7 posizioni su 17.542 nella prima (13 nella seconda, 0 nella terza) distano oltre l'8%; sono frazionamenti, scorpori e dividendi straordinari (HDB, EQT, KDP), dove vale il prezzo corretto.
* `barre_tutte.parquet` non ha tutti i titoli piccoli (`stock/README.md`): tocca poco i primi 1.500.
* L'elenco dei fondi è per nome; 42 simboli fra i primi 500 non hanno una società nel legame (0,8% dei posti), quasi tutte estere o uscite dalla borsa. Un fondo senza nome può essere rimasto.
* Il numero di scambi di Alpaca sul passato non è stato confrontato con un'altra fonte.

## Versioni non previste che proporrei (non eseguite)
Nessuna da eseguire su questi dati: dopo aver visto i risultati sarebbero scelte a posteriori.

## Domande aperte
Nessuna.

## Cosa non è verificato
Esecuzione vera in asta; prestabilità dei titoli nel passato (si conosce solo quella di oggi); test comuni di `stock/` non lanciati; revisione indipendente non fatta.

## Letture delle regole
Sono in `AMBIGUITA.md`, dalla 1 alla 17.
