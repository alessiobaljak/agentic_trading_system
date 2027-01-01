# Prova 001: risultati (1° gennaio 2027, solo 2016-2024)

## Riepilogo
Versione A, quella che si giudica: **esame intero: no** (anni in perdita 2016 e 2018; t robusto 0,70 sotto 3; probabilità 0,50 sotto 0,80).
Dopo le spese resta un guadagno piccolo (1,43% l'anno, discesa massima 12,6%). Neanche B e C passano.

## La prova come è scritta
USDJPY, giorni di scadenza giapponesi (5, 10, 15, 20, 25 e ultimo giorno lavorativo). A: compra alle 8:00 di Tokyo, esce alle 9:55. B: come A, poi vende dalle 9:55 alle 11:00.
C: compra alle 9:00, esce alle 9:55. Posizione 5 volte il conto di 10.000 $, nessuno stop. Regole in `REGOLE.md` (salvate in git prima del calcolo).

## Implementazione
`prova.py` e `dati_controllo.py` in questa cartella; strumenti comuni `dati.py`, `spese.py`, `esame.py`, `vault.py` non toccati. Codice di partenza: commit 5394f16a; i file nuovi non sono ancora salvati in git.
Rifare: `python3 -m forex.ricerca.prova_001.prova controllo` poi `... calcolo` (seme 1). Feste giapponesi e file privati in `forex/ricerca/dati/p001/` (40 KB).

## Controllo a mano di tre giorni scelti a caso (prima del calcolo intero)
I prezzi sono letti dal file grezzo e le spese rifatte dalla tabella delle differenze; i prezzi stanno in `dati/p001/controllo_a_mano.txt` (fuori dal repository). pb = centesimi di punto percentuale.

| versione | giorno | verso | entrata (Tokyo) | uscita (Tokyo) | ora dell'acquisto a New York | lordo pb | differenza pb | scarto pb | interessi pb | netto a mano pb | netto programma pb |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2016-11-25 | compra | 25/11 08:00 | 09:55 | Thu 18:00 | +39.30 | 1.759 | 0.40 | 0.00 | +37.15 | +37.15 |
| B | 2017-11-30 | compra | 30/11 08:00 | 09:55 | Wed 18:00 | +1.16 | 5.407 | 0.80 | 0.00 | -5.05 | -5.05 |
| B | 2017-11-30 | vende | 30/11 09:55 | 11:00 | Wed 21:00 | -2.68 | 4.559 | 0.80 | 0.00 | -8.04 | -8.04 |
| C | 2024-02-20 | compra | 20/02 09:00 | 09:55 | Mon 19:00 | +3.33 | 1.514 | 0.40 | 0.00 | +1.41 | +1.41 |

Interessi: zero in tutti i casi (dentro lo stesso giorno di scambio). Il 30 novembre 2017 le spese sono triple perché è l'ultimo giorno del mese (dato cinese).
Il primo giro del controllo si è fermato per un **errore mio**: contavo una notte di interessi anche senza passare le 17:00 di New York. Corretto prima del calcolo intero; riga in `varianti.csv`.

## Versioni provate: 3 (A, B, C), più l'interruzione del controllo. Registro: `varianti.csv`

| Versione | operazioni | giorni saltati | % l'anno | discesa massima | Sharpe (260 giorni) | t robusto | probabilità | anni in perdita | lordo medio pb | differenza pb | scarto pb | netto pb | esame |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A (giudicata) | 624 | 21 | +1,43 | -12,6% | 0,24 | 0,70 | 0,50 | 2016, 2018 | 3,02 | 2,10 | 0,44 | +0,48 | no |
| B | 1248 | 21 | +4,25 | -14,0% | 0,53 | 1,49 | 0,79 | 2018 | 3,08 | 1,99 | 0,44 | +0,65 | no |
| C | 644 | 1 | -0,40 | -20,5% | -0,04 | -0,10 | 0,21 | 2018, 2019, 2020, 2021, 2023, 2024 | 2,32 | 1,93 | 0,44 | -0,06 | no |

Giorni con rendimento: 2336 (efficaci: A 2166, B 2047, C 2143). Interessi della notte: pagati 0, incassati 0. Una coppia sola: tutto il risultato viene dallo yen (100%).
Nella B il secondo tratto (venduto, 9:55-11:00) ha lordo 3,14 pb e netto 0,83 pb per operazione.

## Rendimento per anno (conto composto)
| Anno | A % | A lordo pb | A netto pb | A saltati | B % | C % |
|---|---|---|---|---|---|---|
| 2016 | -1,78 | 2,06 | -0,38 | 0 | +4,88 | +3,15 |
| 2017 | +8,56 | 4,93 | 2,37 | 1 | +9,18 | +12,36 |
| 2018 | -5,73 | 0,80 | -1,59 | 0 | -5,47 | -3,03 |
| 2019 | +3,02 | 3,21 | 0,87 | 0 | +1,88 | -2,04 |
| 2020 | +2,91 | 3,93 | 0,90 | 0 | +7,16 | -1,25 |
| 2021 | +1,33 | 2,77 | 0,39 | 0 | +0,88 | -2,33 |
| 2022 | +1,54 | 3,32 | 0,50 | 0 | +6,53 | +2,06 |
| 2023 | +3,27 | 3,81 | 1,32 | 20 | +5,32 | -8,30 |
| 2024 | +0,36 | 2,59 | 0,19 | 0 | +8,66 | -2,92 |

## Accanto, senza decidere
| | A | B | C |
|---|---|---|---|
| Differenza doppia: % l'anno | -5,70 | -9,19 | -7,06 |
| Differenza doppia: anni in perdita | tutti tranne 2017 | tutti | tutti tranne 2017 |
| 7 ottobre 2016 (è giorno di scadenza, precede il 10 festivo) | -1,22% | -0,60% | -0,26% |
| 3 gennaio 2019 | non si scambia | non si scambia | non si scambia |
| 5 agosto 2024 | -3,66% | -3,16% | -1,15% |
| Peggior movimento contro dentro la durata, per 5 | -14,0% (24 giugno 2016) | -14,0% (24 giugno 2016) | -4,2% (8 dicembre 2023) |
| Giorno peggiore | -4,09% (8 dicembre 2023) | -5,14% (8 dicembre 2023) | -4,12% (8 dicembre 2023) |

15 gennaio 2015: fuori periodo, non calcolato.

Scadenze contro gli altri giorni lavorativi giapponesi, stesse ore (lordo per operazione, pb; serve solo a capire):

| Tratto | scadenze | altri giorni |
|---|---|---|
| compra 8:00-9:55 | 3,02 (624) | 0,45 (1502) |
| vende 9:55-11:00 | 3,14 (624) | 1,20 (1501) |
| compra 9:00-9:55 | 2,32 (644) | 0,75 (1555) |

Il verso nei giorni di scadenza c'è, ma è più piccolo dei 4 pb ipotizzati e le spese (2,54 pb) ne mangiano quasi tutto. La regola diceva: fallisce sotto circa 3,5 pb lordi.

## Sensibilità (alle versioni vicine e alle letture)
* Entrata un'ora dopo (C): il risultato sparisce.
* Maggiorazione per il dato cinese (lettura 8): toglie in media 0,37 pb a operazione. Rifacendo le somme senza (somma semplice, 5 volte): 2016 da -1,38% a -0,08%, 2018 da -5,74% a -4,60%. L'esito non cambia.
* 25 dicembre (lettura 3): 2018 pesa -1,59% (senza: -4,14%, ancora in perdita); 2024 pesa +0,74% (senza: -0,06%, quindi il segno del 2024 dipende da quel giorno).
* «Metà differenza all'entrata e metà all'uscita» (README): differenza media all'entrata 1,73 pb e all'uscita 1,59 pb, quindi circa 0,07 pb di spesa in meno a operazione. Non cambia l'esito (calcolo a mente, non eseguito).

## Anomalie e possibili errori
* 2023: 20 giorni di scadenza saltati da A e B per i buchi noti alle 8:00 di Tokyo (52 operazioni invece di 72).
* `dati.calendario()` non ha il 25 dicembre, che in Giappone è giorno di scadenza: il risultato è sommato al giorno dopo (6 volte). Quel giorno il mercato è quasi fermo e le spese vere sarebbero probabilmente più alte della tabella.
* `forex/README.md` e le regole dicono in modo diverso come dividere la differenza fra i prezzi (vedi lettura 2).
* Orologio dei dati: nessun problema trovato (picco di ampiezza alle 9:54-9:55 di Tokyo tutti gli anni, estate e inverno).

## Non verificato
Ora degli annunci della banca del Giappone e del dato cinese giorno per giorno; differenze fra i prezzi misurate su un mese per anno e all'ingrosso; scarto stimato; nessuna revisione indipendente; 2025-2026 non visto.

## Versioni non previste che proporrei
Nessuna: ogni ritocco scelto ora sarebbe fatto guardando il risultato.

## Domande aperte
Nessuna.

## Letture delle regole
Tutte in `AMBIGUITA.md`, chiuse alle 10:43 UTC prima dei rendimenti.
