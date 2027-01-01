# Prova 012: candela forte all'ora dei dati economici, seguita fino a sera

Calcolata il 1° gennaio 2027, periodo 2016-2024. Il 2025-2026 non è stato toccato.

## Riepilogo
**Esame intero: no**, in tutte e tre le letture. La regola perde in tutte le versioni, nel gruppo delle 28, nelle altre 20, in tutte le 48 e in ognuna delle coppie che ha fatto operazioni. Già prima delle spese il guadagno medio per operazione è circa zero o negativo; le spese (circa 0,034% a operazione nel gruppo) fanno il resto.

### Lettura 1, il gruppo delle 28 (decide)
| Condizione | A (k=3, protezione) | B (k=5, protezione) | C (k=3, senza) |
|---|---|---|---|
| Netto positivo | no, -21,0% l'anno | no, -11,3% | no, -20,6% |
| Nessun anno in perdita | no: tutti e 9 | no: 8 (solo 2023 in guadagno) | no: 8 (solo 2016 in guadagno) |
| t robusto almeno 3 | no, -6,75 | no, -4,23 | no, -4,46 |
| Probabilità almeno 0,80 (3 versioni) | no, 0,00 | no, 0,00 | no, 0,00 |

### Lettura 2, le altre 20 insieme (versione A)
Netto -16,5% l'anno (no); tutti e 9 gli anni in perdita; t -6,78; probabilità 0,00 (anche contando tre versioni). **Esame intero: no**.

### Lettura 3, ognuna delle 48 da sola (versione A, posizione 1 volta il conto)
**0 coppie su 48 chiudono in guadagno, 0 passano.** 47 hanno operazioni, EURDKK nessuna. La probabilità più alta è 0,0015, il minimo di anni in perdita è 4 (USDJPY).

Tutte le 48 insieme (solo riportato): -28,5% l'anno, 9 anni in perdita, t -8,65, probabilità 0,00.

## La prova come è scritta
Vedi `REGOLE.md` (salvato prima del calcolo) e `AMBIGUITA.md` (letture chiuse prima di ogni rendimento, e dove sta ogni spesa).

## Implementazione
`motore.py` (segnali e operazioni), `analisi.py` (gruppi, coppie, esame), `controllo_mano.py`. Nessun commit fatto. Nessun numero casuale nel calcolo; il seme 12 serve solo a scegliere le operazioni del controllo a mano. Dati di passaggio in `forex/ricerca/dati/p012/` (3 MB). File: `serie_A/B/C.csv` (gruppo delle 28), `serie_altre20_A.csv`, `serie_tutte48_A.csv`, `serie_coppie_A.csv.gz` (ogni coppia da sola), `per_coppia.csv`, `per_coppia_gruppo.csv`, `operazioni_A.csv.gz` (28 e altre 20, colonna gruppo), `operazioni_B.csv.gz`, `operazioni_C.csv.gz`.

## Controllo a mano
Tre segnali a caso di coppie diverse, più due vendite in aggiunta, rifatti dai prezzi senza le funzioni del motore (differenze lette direttamente dalla tabella): il netto coincide fino alla settima cifra. Fa eccezione solo il giudizio "entro 5 minuti da un dato", preso dal motore. Nessuno dei casi passava le 17:00, quindi **gli interessi non sono stati controllati a mano**.

| Coppia | Finestra, ora di Greenwich | Lato | Entrata (prezzo, eseguito) | Uscita (ora, eseguito) | Differenza, scarto | Notti | Netto |
|---|---|---|---|---|---|---|---|
| GBPCAD | New York 19/7/2019 12:30 | comprato | 12:45, 1,63956, 1,640109 | 14:57, 1,633927, protezione | 0,0315%, 0,002% | 0 | -0,377% |
| EURGBP | New York 5/10/2023 12:30 | comprato | 12:45, 0,86731, 0,867503 | 13:18, 0,866383, protezione | 0,0202%, 0,002% | 0 | -0,129% |
| GBPCHF | Londra 25/11/2016 9:30 | comprato | 9:45, 1,26371, 1,264038 | 10:47, 1,261465, protezione | 0,0239%, 0,002% | 0 | -0,204% |

Le due vendite aggiunte (una è GBPUSD, Sydney, 12/1/2017, netto -0,158%; l'altra netto -0,347%) coincidono anch'esse.

## Versioni provate
Tre (A, B, C), nessuna in più. Registro: `varianti.csv`. Il primo giro di `analisi.py` si è fermato per un errore del programma sulla coppia senza operazioni: c'è la riga "interrotta da errore" e le righe di A, B, C, altre 20 e tutte 48 compaiono due volte, uguali.

## Risultati per versione
| | A | B | C | altre 20 (A) | tutte 48 (A) |
|---|---|---|---|---|---|
| Operazioni | 12.543 | 5.268 | 11.788 | 4.180 | 16.698 |
| Rendimento l'anno | -21,0% | -11,3% | -20,6% | -16,5% | -28,5% |
| Conto finale da 10.000 $ | 1.198 | 3.394 | 1.262 | 1.971 | 488 |
| Discesa più grande | -88,7% | -69,0% | -89,9% | -81,0% | -95,6% |
| Sharpe (260 giorni) | -2,45 | -1,55 | -1,49 | -2,26 | -2,96 |
| Medio per operazione prima delle spese | -0,0091% | -0,0137% | -0,0138% | -0,0085% | -0,0090% |
| Medio dopo le spese | -0,0432% | -0,0493% | -0,0475% | -0,0815% | -0,0527% |
| Operazioni in guadagno | 29% | 35% | 45% | 29% | 29% |
| Fermate dalla protezione | 62% | 51% | - | 60% | 62% |
| Differenza e scarto, in parte del conto l'anno | 19,3% | 9,0% | 17,1% | 15,8% | 28,5% |
| Notti: pagate / incassate (somma 9 anni, parte del conto) | -0,11% / +0,04% | -0,10% / +0,02% | -0,37% / +0,15% | -0,73% / +0,41% | -0,59% / +0,38% |
| Operazioni oltre le 17:00 | 49 | 23 | 128 | 97 | 145 |
| Con differenza doppia, l'anno | -33,0% | -18,1% | -31,7% | -26,7% | -43,9% |
| Segnali senza spazio (tetto 4 volte) | 51 | 4 | 806 | 0 | 76 |

Esposizione massima totale: 4 volte il conto. Massima netta su una sola valuta: 3,5 volte, per tutte le otto valute.

## Per anno
Rendimento del conto (%):
| Anno | A | B | C | altre 20 | tutte 48 |
|---|---|---|---|---|---|
| 2016 | -5,9 | -2,3 | +3,6 | -1,9 | -5,4 |
| 2017 | -28,2 | -17,1 | -25,3 | -24,3 | -37,1 |
| 2018 | -28,9 | -17,5 | -26,5 | -21,8 | -36,0 |
| 2019 | -21,6 | -13,6 | -27,0 | -16,4 | -30,7 |
| 2020 | -33,4 | -15,8 | -36,6 | -17,4 | -38,7 |
| 2021 | -7,5 | -3,4 | -15,7 | -13,7 | -22,4 |
| 2022 | -26,3 | -17,0 | -31,5 | -20,7 | -35,4 |
| 2023 | -10,5 | +4,2 | -6,9 | -6,8 | -15,5 |
| 2024 | -21,8 | -16,5 | -10,7 | -22,8 | -28,7 |

Gruppo delle 28, versione A: operazioni e medio per operazione in centesimi di punto percentuale (prima / dopo le spese): 2016 1.423 (+1,5 / -1,7); 2017 1.852 (-1,4 / -4,7); 2018 1.592 (-2,0 / -5,1); 2019 1.289 (-1,4 / -4,6); 2020 990 (-5,7 / -10,3); 2021 1.030 (+1,3 / -1,8); 2022 1.422 (-2,1 / -5,9); 2023 1.382 (+2,5 / -1,2); 2024 1.563 (-1,3 / -4,5).

## Per finestra (gruppo delle 28, prima / dopo le spese, centesimi di punto percentuale)
| Finestra | A: casi, medio | B: casi, medio |
|---|---|---|
| Sydney | 3.446, -0,7 / -4,0 | 1.609, -1,2 / -4,7 |
| Londra 9:30 (fino a marzo 2020) | 1.808, -1,6 / -4,6 | 609, +0,3 / -3,0 |
| Londra 7:00 (da aprile 2020) | 1.541, +1,4 / -1,7 | 490, +3,2 / -0,1 |
| New York | 5.748, -1,5 / -5,1 | 2.560, -2,7 / -6,5 |

La finestra delle 7:00 di Londra è la meno cattiva ma resta negativa dopo le spese: il dubbio sulla data del 1° aprile 2020 non cambia l'esito.

## Per coppia
Dettaglio di tutte le 48 in `per_coppia.csv`; contributi dentro il gruppo in `per_coppia_gruppo.csv` (in guadagno nel gruppo: A nessuna, B una, C nessuna). 13 coppie da sole hanno un medio positivo prima delle spese, nessuna dopo.

Prime cinque da sole, fra quelle con operazioni (rendimento l'anno): USDHKD -0,03% (4 operazioni), EURCZK -0,05% (25), EURHUF -0,58% (35), USDJPY -0,71% (612), EURPLN -0,80% (52). EURDKK è a zero perché non ha operazioni.

Ultime cinque: NZDUSD -4,10%, EURTRY -3,79%, CADJPY -3,68%, USDZAR -3,60%, ZARJPY -3,60%.

Lira turca con 20 punti in più sulle notti: USDTRY -3,19% (contro -3,15%), EURTRY -3,81% (contro -3,79%). Non cambia niente.

## Per valuta e giorni particolari
Somma dei contributi (parte del conto, 9 anni), versione A: USD -0,45, EUR -0,44, GBP -0,50, JPY -0,53, CHF -0,47, AUD -0,50, NZD -0,61, CAD -0,66. La perdita è distribuita: nessuna valuta pesa più del 32% (A) o 37% (B).
Giorni (A / B / C): 7/10/2016 -2,2% / -2,4% / +0,2%; 3/1/2019 -0,8% / -0,9% / -2,9%; 5/8/2024 -1,6% / -1,5% / +0,4%. Il 15/1/2015 è prima del periodo. Togliendo i 10 giorni migliori la somma dei giorni di A passa da -208% a -239%.

## Sensibilità alle versioni vicine
Alzare la soglia (B) o togliere la protezione (C) non cambia l'esito.

## Anomalie e possibili errori
* Nessun errore trovato nei dati o negli strumenti comuni. I 432 file (48 coppie per 9 anni) ci sono.
* Finestre senza almeno 10 minuti, gruppo delle 28: 1.865 su 196.224; nel 2023 il 7,3% (i buchi noti, quasi tutti nella finestra di New York), negli altri anni sotto lo 0,3%. Nelle 48: 13.739 su 336.384, soprattutto EURDKK, EURHUF, EURCZK.
* Nessun segnale è rimasto senza prezzo d'entrata entro 5 minuti.
* I casi contati (A circa 1.400 l'anno, B 590) sono vicini a quelli scritti nelle regole (1.530 e 610).
* La differenza del filtro e delle spese viene da un mese a campione dell'anno stesso, quindi contiene un piccolo sguardo avanti.

## Non verificato
Data del cambio d'orario dei dati britannici; interessi controllati a mano; il riempimento delle protezioni rispetto a uno vero (al livello con 0,002% o 0,01% di scarto); nessuna revisione indipendente.

## Versioni non previste che proporrei
Nessuna. Il guadagno prima delle spese è circa zero: ritoccare soglie o orari sarebbe cercare il risultato bello. Girare il verso (andare contro la candela) sarebbe un'altra domanda, e da questi numeri il lordo non basterebbe a pagare le spese.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (15 punti più la tabella delle spese).
