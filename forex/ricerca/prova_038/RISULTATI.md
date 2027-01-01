# Prova 038: risultati

1° gennaio 2027, calcolo delle 18:05-18:07 UTC. Periodo 2016-2024, conto 10.000 $.

## Riepilogo
**Esame intero: no** (netto non positivo; in perdita tutti gli anni dal 2016 al 2024; t robusto -5,58 sotto 3; probabilità 0,00 sotto 0,80).
Prima delle spese un'operazione della versione A rende in media +0,0075%; dopo le spese -0,0280%. Nessuna versione e nessuna delle 20 coppie da sola chiude in guadagno.

| Condizione (versione A, 17 coppie) | Numero | Esito |
|---|---|---|
| Guadagno netto dopo le spese | -48,2% in tutto, -7,06% l'anno | no |
| Nessun anno in perdita | 9 anni su 9 in perdita | no |
| t robusto almeno 3 | -5,58 | no |
| Probabilità almeno 0,80 (tre versioni) | 0,00 | no |

## La prova come è scritta
`REGOLE.md`: dopo una scossa di petrolio (Brent, aggiunta in fondo alle regole) od oro si segue la valuta legata rimasta ferma. Commit al momento del calcolo: 75b63d2f.

## Implementazione
`motore.py`, `calcolo.py`, `controllo_mano.py`, `scarica_materie.py` (programmi non salvati in git). Nessun seme nel calcolo (non c'è caso); seme 38 per il controllo a mano.
Uscite: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_controllo.csv`, `serie_doppia.csv`, `operazioni_*.csv.gz`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `esposizione_A.csv` (netto per valuta, giorno per giorno).
Riassunto completo dei numeri in `forex/ricerca/dati/p038/risultati.json`.

## Controllo a mano (fatto prima del calcolo intero)
Quattro operazioni rifatte dai minuti grezzi, senza le funzioni del motore (tre richieste più una sul petrolio, perché le prime tre sono uscite tutte su AUDJPY). **Tutte coincidono** su verso, ora di entrata e uscita, protezione e netto.

| Operazione | Scossa / coppia (deviazioni) | Entrata - uscita (New York) | Differenza | Scarto | Lordo | Netto |
|---|---|---|---|---|---|---|
| AUDJPY acquisto, 17 giugno 2016 | +2,29 / +0,75 | 07:06 - 11:06 | 0,0201% | 0,002% + 0,002% | -0,1933% | -0,2173% |
| AUDJPY vendita, 13 giugno 2024 | -2,96 / -0,78 | 08:06 - 12:06 | 0,0193% | 0,002% + 0,002% | +0,4548% | +0,4316% |
| AUDJPY acquisto con protezione, 6 febbraio 2017 | +2,08 / -0,68 | 07:06 - 08:01 | 0,0209% | 0,002% + 0,002% | -0,2933% | -0,3181% |
| USDCAD acquisto, 21 aprile 2020 | -4,15 / +0,72 | 03:06 - 07:06 | 0,0221% | 0,002% + 0,002% | +0,2890% | +0,2628% |

Interessi della notte: zero nelle quattro (chiuse in giornata). Nessuna notte è stata controllata a mano.

## Versioni provate
Tre (A, B, C), più due conti che informano (contro il caso, differenza doppia). Registro: `varianti.csv` (restano sopra le tre righe «non eseguita» del primo passaggio).

## Risultati per versione (gruppo di 17 coppie)
| | A (fissata) | B (4 ore) | C (senza filtro) | Contro il caso | A, differenza doppia |
|---|---|---|---|---|---|
| Operazioni | 9.297 | 7.457 | 14.001 | 10.994 | 9.297 |
| Rendimento l'anno | -7,06% | -7,76% | -11,64% | -9,77% | -16,31% |
| Discesa più grande | -49,0% | -53,0% | -69,2% | -60,7% | -80,1% |
| Sharpe (260 giorni) | -1,91 | -1,76 | -2,04 | -2,32 | -4,50 |
| t robusto | -5,58 | -4,73 | -6,09 | -6,64 | -11,26 |
| Probabilità | 0,00 | 0,00 | 0,00 | non si calcola | non si calcola |
| Anni in perdita | 9 | 9 | 9 | 9 | 9 |
| Mesi in guadagno su 100 | 28 | 37 | 27 | 25 | 12 |
| Lordo medio per operazione | +0,0075% | -0,0042% | +0,0041% | +0,0018% | +0,0061% |
| Netto medio per operazione | -0,0280% | -0,0384% | -0,0313% | -0,0333% | -0,0685% |
| Differenza pagata l'anno (sul conto) | 8,09% | 6,26% | 12,16% | 9,45% | 18,15% |
| Scarto l'anno | 1,09% | 0,84% | 1,65% | 1,29% | 1,16% |
| Notti pagate / incassate, in 9 anni | 0,003% / 0 | 0,032% / 0,001% | 0 / 0 | 0 / 0 | 0,003% / 0 |
| Protezioni scattate | 1.740 | 440 | 2.819 | 1.978 | 2.451 |
| Peggior punto dentro il giorno | -1,93% | -2,46% | -2,81% | -1,71% | -1,96% |
| Leva massima | 4,25 | 4,25 | 4,25 | 4,25 | 4,25 |

### Per anno
| Anno | A | B | C | Contro il caso | Differenza doppia |
|---|---|---|---|---|---|
| 2016 | -4,20% | -3,88% | -8,06% | -11,62% | -10,13% |
| 2017 | -9,74% | -7,66% | -13,53% | -7,28% | -16,86% |
| 2018 | -12,04% | -5,24% | -12,24% | -19,72% | -23,11% |
| 2019 | -9,00% | -3,95% | -15,12% | -10,33% | -17,91% |
| 2020 | -7,52% | -16,41% | -15,77% | -2,21% | -17,73% |
| 2021 | -11,41% | -3,35% | -13,67% | -5,95% | -20,15% |
| 2022 | -0,98% | -10,96% | -14,78% | -14,92% | -13,58% |
| 2023 | -4,37% | -9,74% | -5,72% | -7,32% | -9,93% |
| 2024 | -3,55% | -7,74% | -4,97% | -7,20% | -16,27% |

### Petrolio e oro, senza il 2020
| | A | B | C |
|---|---|---|---|
| Solo petrolio: l'anno; operazioni; lordo / netto medio | -2,20%; 3.673; +0,0147% / -0,0215% | -3,68%; 2.928; -0,0101% / -0,0456% | -3,77%; 5.503; +0,0114% / -0,0248% |
| Solo oro: l'anno; operazioni; lordo / netto medio | -4,97%; 5.624; +0,0028% / -0,0323% | -4,24%; 4.529; -0,0003% / -0,0338% | -8,17%; 8.498; -0,0006% / -0,0356% |
| Senza il 2020: l'anno; Sharpe | -7,00%; -1,97 | -6,62%; -1,52 | -11,11%; -2,04 |

### Giorni ricordati (versione A)
15 gennaio 2015: non calcolato (fuori dal periodo). 7 ottobre 2016: -0,37%. 3 gennaio 2019: 0,00%. 5 agosto 2024: -0,62%.

### Per valuta (versione A, somma dei netti sul conto; ogni operazione conta nelle sue due valute)
NZD -24,1%, AUD -21,2%, EUR -16,3%, CHF -15,8%, CAD -15,3%, GBP -12,5%, USD -11,0%, JPY -9,6%, NOK -4,5%.
La quota del guadagno da una sola valuta non si calcola: il totale è una perdita.
Netto massimo aperto insieme su una valuta: 1,25 volte il conto (AUD, CAD, NZD).

### Coppie da sole (1 volta il conto, versione A, rendimento l'anno)
In guadagno: **0 su 20** (0 anche in B e in C). Prima delle spese il guadagno medio è sopra zero in 16 coppie su 20.
* Prime cinque: GBPCAD -0,96%, AUDJPY -0,98%, EURNOK -0,99%, USDNOK -1,08%, USDCAD -1,14%.
* Ultime cinque: ZARJPY -6,70%, USDMXN -5,51%, USDZAR -4,98%, GBPNZD -2,70%, EURAUD -2,60%.

## Sensibilità alle versioni vicine
Candele di 4 ore (B) e nessun filtro (C) danno lo stesso esito. La A ha un lordo per operazione un po' più alto di C (+0,0075% contro +0,0041%) e del controllo contro il caso (+0,0018%); non ho misurato se le differenze superano il caso. In tutti i casi il lordo è molto più piccolo delle spese (circa 0,036% a operazione nella A).

## Anomalie e possibili errori
* Materie prime: la pulizia dei prezzi isolati (`dati.pulisci`) ha tolto 110 minuti dal Brent e 1 dall'oro. Quella pulizia guarda anche i 5 minuti dopo, come per le valute.
* Giorni senza segnali da qualche ora in poi per una candela con meno di 15 minuti (entro mezzogiorno di New York): Brent 185 su 2.340, oro 145. Comprendono le feste.
* Segnali senza prezzo entro il minuto 30, versione A, sulle 20 coppie: 6 su 11.037.
* Il blocco delle prove indipendenti ha fermato alle 18:00 un comando che nominava `REGOLE.md` senza percorso (esiste un file omonimo in `research/programma5/`): falso allarme; ripreso con il via della sessione principale, con i percorsi interi. Il difetto del blocco resta.
* Primo passaggio: il petrolio americano (WTIUSD) di HistData finisce il 1° dicembre 2023.

## Non verificato
Brent contro una seconda fonte; l'ora e la completezza del Brent le ha controllate la sessione principale (`controllo_brent.py`), non le ho rifatte. Notti di interessi e loro valutazione alle 17:00 non controllate a mano. Nessuna revisione indipendente del programma.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna sulla prova.

## Fatti per la scheda
1. HistData a un minuto, petrolio: l'americano (WTIUSD) finisce il 1° dicembre 2023; il Brent (BCOUSD) copre 2016-2024.
2. HistData, Brent: la pausa giornaliera va dalle 17 alle 20 di New York (fino alle 21 a marzo 2019), più lunga di quella dell'oro (17-18).
3. HistData 2016-2024: fino a mezzogiorno di New York, 185 giorni su 2.340 hanno per il Brent (dalle 21) almeno un'ora con meno di 15 minuti di prezzi, 145 per l'oro (dalle 18), feste comprese.

## Letture delle regole
In `AMBIGUITA.md` (1-12).
