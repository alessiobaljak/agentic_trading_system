# Prova 321: risultati

## Riepilogo
**Non passa. Esame intero: no.** La versione fissata (A) perde il 15,7% l'anno contro il 14,4% dello SPY degli stessi giorni, con una discesa dell'82,5% contro il 33,7%. Anni in perdita oltre gli interessi: 2016, 2018, 2019, 2020, 2021, 2022, 2023.
Perdono anche B e C. Anche prima delle spese i protetti non fanno meglio degli sfiorati dopo le 11:00. Il periodo chiuso (dal 2025) non è stato aperto né scaricato.

## La prova come è scritta
`REGOLE.md` (compresa la nota della sessione): comprare le azioni Nasdaq appena finite sotto il divieto di vendita allo scoperto e vendere quelle scese fra il 7% e il 10%. A dalle 11:00 alla chiusura; B dalla chiusura alla chiusura del giorno dopo; C come A ma vendendo IWM.

## Implementazione
File in `stock/ricerca/prova_321/`: `scarica_elenco.py`, `scarica.py`, `comune.py`, `segnali.py`, `conto.py`, `controlli.py`, `ordinarie_a_mano.csv`. Nessun salvataggio in git (li fa la sessione). Dati in `stock/ricerca/dati/p321/` (171 MB). Seme 321.
Per rifare: `python3 -m stock.ricerca.prova_321.conto conta` e poi `... conto rendi`.

Controlli dei dati: 2.264 sedute, nessuna senza file dell'elenco; 100 casi a caso, il minimo al minuto torna 100 volte su 100; simboli senza prezzi per anno in `controlli.json` (al massimo 66 casi su 41.825). Scarico dell'elenco: 24 risposte rifiutate (5 con errore 403), mai tre di fila, ogni volta attesa di 10 minuti.

## Versioni provate
Tre (A, B, C), tutte in `varianti.csv`. Sei righe: il primo giro aveva un errore di calcolo nella C (tetto del 20% applicato anche a IWM), corretto e scritto in `AMBIGUITA.md`; valgono le ultime tre.

## Risultati per versione (2016-2024, da 10.000 $)
| | Operazioni | Giorni con operazioni | L'anno | Discesa più grande | Rapporto rendimento e oscillazione | Spese in dollari | Comprato e venduto medi | Conto finale |
|---|---|---|---|---|---|---|---|---|
| A | 14.085 | 1.209 | -15,7% | -82,5% | -0,82 | 6.774 | 65% e 65% | 2.153 |
| B | 22.297 | 1.634 | -26,3% | -95,7% | -0,88 | 5.308 | 68% e 68% | 645 |
| C | 6.611 | 1.209 | -19,9% | -89,3% | -1,16 | 5.588 | 69% e 69% | 1.358 |
| SPY | | 2.264 sedute | +14,4% | -33,7% | +0,84 | | | |

Esposizione netta media: zero (conto sempre pari). Vendite non aperte per le quote intere: A 284 su 8.967, B 1.172 su 14.139.

## La lettura, condizione per condizione
| Condizione | A | B | C |
|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | no | no | no |
| 2. Probabilità che il rapporto batta lo SPY (almeno 0,80) | 0,00 | 0,00 | 0,00 |
| 2. Probabilità della serie differenza con lo sconto (almeno 0,80) | 0,00 | 0,00 | 0,00 |
| 3. Probabilità dell'esame con lo sconto | 0,00 | 0,00 | 0,00 |
| 3. Valore t robusto (almeno 3) | -2,80 | -3,06 | -4,03 |
| 3. Anni in perdita | 7 | 8 | 8 |
| 4. Rimescolato: giri su 1.000 in cui il criterio passa (al massimo 50) | 0 | 0 | non previsto |

Con i giorni efficaci mai sopra i giorni veri: t = -2,78, -2,84, -3,81; le probabilità restano 0,00. Gli anni in perdita contati col guadagno composto sono gli stessi, tranne la C che ne ha 9 (anche il 2018).
Il vero risultato batte il 34% dei giri rimescolati per la A e il 10% per la B.

## Per anno (conto / SPY, in percento; operazioni della A)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | -4,1 | 1,3 | -8,4 | -15,1 | -36,2 | -22,4 | -32,3 | -26,4 | 15,6 |
| B | 3,7 | -4,7 | -28,6 | -8,3 | -51,2 | -27,7 | -22,5 | -47,8 | -30,2 |
| C | -2,9 | -6,2 | 0,6 | -23,0 | -38,2 | -49,4 | -21,2 | -17,7 | -5,1 |
| SPY | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| Giorni operativi A | 51 | 68 | 138 | 98 | 185 | 199 | 170 | 130 | 169 |

Giorni operativi della A: 1.208 in tutto (B 1.635). Titoli medi al giorno nella A fra 3,1 e 5,5 protetti e fra 4,9 e 8,9 sfiorati (`conteggi_A.csv`, `conteggi_B.csv`).

## Differenza fra i due gruppi prima delle spese (protetti meno sfiorati, punti percentuali per giorno)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Tutto |
|---|---|---|---|---|---|---|---|---|---|---|
| Dopo le 11:00 (A) | 0,01 | 0,26 | -0,03 | -0,16 | -0,22 | -0,05 | -0,22 | -0,18 | 0,38 | -0,04 |
| Chiusura e giorno dopo (B) | 0,30 | 0,06 | -0,17 | -0,13 | -0,26 | -0,12 | -0,16 | -0,41 | -0,19 | -0,16 |
| Dall'apertura alle 10:55 | -0,49 | -0,07 | -0,20 | -0,18 | -0,37 | -0,90 | -1,10 | -0,77 | -0,47 | -0,57 |

Calo minimo medio alle 10:55: protetti -11,1%, sfiorati -8,2%.

## Sensibilità (solo informazione, non decide; nessuna cambia l'esito)
| Rendimento l'anno | Prestito zero | Prestito 15% | Senza i titoli oggi difficili | Scarto 0,15% |
|---|---|---|---|---|
| A | -15,2% | -18,2% | -14,4% | -26,6% |
| B | -25,7% | -29,0% | -28,9% | -38,3% |
| C | -19,6% | -22,7% | -19,9% | -31,4% |

## Anomalie e possibili errori
* Il file dell'elenco porta righe con ora prima dell'apertura (ereditate): trattate come tali.
* Aste di chiusura mancanti: 37 righe di uscita con ripiego sulla chiusura giornaliera; 5 righe della B senza alcun prezzo di uscita e 52 della A senza barra delle 11:00 non si trattano.
* Nessun guadagno concentrato nel marzo 2020 (A: +0,7% oltre gli interessi in quel mese).
* Il costo delle spese è grande rispetto all'effetto: molte operazioni, comprato e venduto in giornata.

## Versioni non previste
Nessuna proposta: il segno prima delle spese non è quello atteso.

## Domande aperte
Nessuna.

## Cosa non è verificato
* Nessuna revisione indipendente del codice; il conto non è stato rifatto a mano su singole operazioni.
* Prezzi a 5 minuti invece che al minuto (il controllo al minuto è solo sui 100 casi del minimo).
* Prestabilità dei titoli nel passato: non nota. Il segno di oggi di Alpaca è solo informazione.
* Se in pratica la vendita allo scoperto degli sfiorati sarebbe sempre stata eseguita.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`.
