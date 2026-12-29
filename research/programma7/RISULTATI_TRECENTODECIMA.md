# Prova 310: la rottura dell'escursione di ieri (29 dicembre 2026)

### Riepilogo
**Nessuna delle tre varianti passa l'esame.** Calcolo solo sul 2021-2024; il periodo chiuso non è stato toccato. Il guadagno è quasi tutto del 2021; nel 2022 perdono tutte.
Con la colonna severa sono tutte e tre negative sull'intero periodo.

### La prova come è scritta
`research/programma7/TRECENTODECIMA.md` (ultimo commit `faf3797`): «soglia `apertura[t] + 0,5 × (massimo[t−1] − minimo[t−1])`», «Se `massimo[t] ≥ soglia` si compra **alla soglia**»
(con la tolleranza 1e-9 di «Chiuso prima del calcolo»), «Uscita all'apertura del giorno t+1», «Nessuno stop». Scala di tempo: giornaliera. A: prime 20 monete a 1/20; B: A con
`chiusura[t−1]` sopra la media delle 5; C: BTC ed ETH a 1/2 con il filtro di B.

### Implementazione
`research/programma7/trecentodecima.py`; serie e operazioni in `research/programma7/risultati_trecentodecima/` (`giorni_*`, `settimane_*`, `operazioni_*`, `esame.json`).
Le ultime modifiche al programma non sono committate. Nessun numero casuale. Ricalcolo a ciclo, operazione per operazione: le somme di A, B e C tornano. `tests/test_vault.py` e
`tests/test_prove_indipendenti.py`: 40 passati.

### Varianti provate
Tre (A, B, C). Registro `research/trials/trecentodecima.csv`, nove righe: 3 «NON ESEGUITA» (cancello fallito, conteggi fissati senza la tolleranza: errore mio nella verifica,
corretto nelle regole prima di ogni rendimento); 3 «ERRORE» (errore mio di programma: nome sbagliato della voce «regola di prima» dell'esame; interrotto prima di stampare
numeri, corretta solo quella chiave); 3 con il risultato. Nessun parametro della prova è cambiato fra i tentativi.

### Risultati
Sull'intero 2021-2024 (1.461 giorni). «Somma» = punti di capitale senza comporre (netto = lordo − spese − funding); il funding positivo è pagato.

| misura | A | B | C |
| --- | --- | --- | --- |
| acquisti | 11585 | 5843 | 639 |
| netto composto | +1,4% | +21,6% | -3,3% |
| netto somma | +24,6% | +27,3% | +6,2% |
| lordo somma | +120,2% | +78,3% | +63,8% |
| spese somma | 79,4% | 40,0% | 38,4% |
| funding somma | +16,2% | +11,0% | +19,1% |
| Sharpe 365 giorni / 52 settimane | 0,18 / 0,15 | 0,35 / 0,30 | 0,07 / -0,05 |
| discesa più grande (giorni) | -59,1% | -45,0% | -46,7% |
| **severa**, composto | -46,8% | -13,4% | -27,6% |
| severa, somma (spese; funding) | -40,1% (126,6; 33,7) | -6,8% (63,9; 21,3) | -22,8% (67,1; 19,4) |
| per acquisto: lordo / spese / funding / netto | 0,208 / 0,137 / 0,028 / 0,042 % | 0,268 / 0,137 / 0,038 / 0,093 % | 0,200 / 0,120 / 0,060 / 0,020 % |
| vinte; vincita / perdita media | 44,2%; +4,35% / -3,37% | 43,8%; +4,81% / -3,58% | 45,4%; +2,44% / -1,99% |
| acquisti al giorno; ore di tenuta medie | 7,9; 14,2 | 4,0; 14,9 | 0,4; 13,3 |

**Esame** (208 settimane, 4 gennaio 2021 - 29 dicembre 2024)

|  | A | B | C |
| --- | --- | --- | --- |
| netto annuo (media settimane × 52) | +4,7% | +5,6% | -1,1% |
| t robusto (soglia 3) | 0,34 | 0,61 | -0,10 |
| probabilità che non sia fortuna (0,80) | 0,63 | 0,73 | 0,46 |
| 2021 | +77,9% | +61,6% | -2,9% |
| 2022 | -59,4% | -28,7% | -43,9% |
| 2023 | +2,3% | -2,0% | +26,2% |
| 2024 | -1,9% | -8,6% | +16,4% |
| esito | non promettente | non promettente | non promettente |
| regola di prima (non ufficiale): probabilità | 0,0003, non passa | 0,0029, non passa | 0,0002, non passa |

**Per anno** (anno intero; t e probabilità di un anno solo sono indicativi)

| variante e anno | acquisti | netto composto | lordo | spese | funding | severa | discesa | t | probabilità |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A 2021 | 2972 | +107,4% | +121,6% | 20,5% | +19,6% | +81,3% | -17,2% | 2,50 | 1,00 |
| A 2022 | 2695 | -47,3% | -42,6% | 18,4% | -2,9% | -54,9% | -48,7% | -3,10 | 0,00 |
| A 2023 | 2958 | +0,9% | +19,0% | 20,2% | -5,5% | -18,7% | -18,8% | 0,11 | 0,54 |
| A 2024 | 2960 | -8,0% | +22,3% | 20,3% | +5,1% | -19,9% | -22,6% | -0,09 | 0,47 |
| B 2021 | 1598 | +86,4% | +89,0% | 11,0% | +13,1% | +73,3% | -7,0% | 3,84 | 1,00 |
| B 2022 | 1228 | -25,4% | -20,0% | 8,4% | -0,4% | -30,0% | -32,1% | -2,77 | 0,00 |
| B 2023 | 1518 | -2,9% | +4,0% | 10,4% | -5,0% | -15,1% | -20,2% | -0,12 | 0,45 |
| B 2024 | 1499 | -9,9% | +5,4% | 10,2% | +3,3% | -15,9% | -20,4% | -0,58 | 0,29 |
| C 2021 | 171 | +5,0% | +31,2% | 10,3% | +12,6% | -2,8% | -15,9% | -0,14 | 0,45 |
| C 2022 | 135 | -36,7% | -34,7% | 8,1% | +0,8% | -40,5% | -37,6% | -2,55 | 0,01 |
| C 2023 | 162 | +28,0% | +38,2% | 9,7% | +2,0% | +19,0% | -9,6% | 2,01 | 0,98 |
| C 2024 | 171 | +13,7% | +29,1% | 10,3% | +3,8% | +5,3% | -17,3% | 0,76 | 0,78 |

**Senza le 5 settimane migliori** (sulle 208)

|  | A | B | C |
| --- | --- | --- | --- |
| composto con tutte | -1,0% | +16,8% | -12,2% |
| composto senza le 5 | -48,1% | -22,4% | -40,0% |
| annuo senza le 5 | -12,8% | -5,2% | -11,2% |

**Mesi del Bitcoin** (27 in salita, 21 in discesa; rendimento medio al mese della variante, mesi positivi)

|  | A | B | C |
| --- | --- | --- | --- |
| il Bitcoin sale | +3,70% (18 su 27) | +1,48% (14 su 27) | +2,23% (16 su 27) |
| il Bitcoin scende | -3,98% (5 su 21) | -0,72% (9 su 21) | -2,65% (8 su 21) |

### Variante migliore e varianti vicine
B (t 0,61, probabilità 0,73), comunque lontana dalla soglia: tre anni su quattro negativi. Il filtro della media a 5 giorni dimezza gli acquisti e riduce la discesa (da −59% a −45%).
C non migliora: netto dell'esame negativo. Non si sceglie una variante da portare avanti.

### Anomalie e cose che non tornano
* **I 5 giorni fuori dall'esame pesano.** L'1-3 gennaio 2021 e il 30-31 dicembre 2024 valgono insieme +2,5% in A, +4,1% in B, +10,2% in C (composto). Per questo il netto
  sull'intero periodo (tabella in alto) è più alto di quello sulle 208 settimane: A +1,4% contro −1,0%; B +21,6% contro +16,8%; C −3,3% contro −12,2%. C nel 2021 è +5,0%
  sull'anno intero e negativa nell'esame. Nessun verdetto cambia.
* **Un acquisto solo pesa molto in A**: DOGEUSDT il 28 gennaio 2021, +359% lordo, cioè circa 18 punti di capitale su 24,6 di somma netta dell'intero periodo. Il prezzo è quello
  del pannello; non l'ho ricontrollato su un'altra fonte. La perdita più grande è XRPUSDT il 1° febbraio 2021, −34%.
* Composto e somma sono molto diversi (A: +1,4% contro +24,6%) per le forti oscillazioni.
* Uscite alla chiusura invece che all'apertura dopo: 19 in A, 7 in B, 1 in C. Funding stimato: 44, 23, 0 acquisti. Restano i buchi del 26-28 febbraio e 1-2 aprile 2022.
* Il funding del giorno intero comprende regolamenti prima dell'acquisto (vedi `verifica_trecentodecima.md`).

### Varianti non previste che proporrei
Nessuna.

### Domande aperte
Nessuna.

### Letture scelte
Quelle di «Chiuso prima del calcolo». In più, per i soli numeri di contorno: mese del Bitcoin «in salita» se l'ultima chiusura del mese supera quella del mese prima; ore di tenuta
dalla mezz'ora del primo tocco (candele a 1 ora, giorni con 24 ore) alle 00:00; «senza le 5 settimane migliori» = settimane tolte, annuo sulle 203 rimaste.
