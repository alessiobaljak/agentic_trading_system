# Risultati prova 201: incassare il funding nelle 2 ore del regolamento

### Riepilogo
Non promettente, nessuna delle due varianti. A (corto): netto a evento -13,3 punti base, -13,3% l'anno. B (lungo): netto +5,6 punti base, +2,2% l'anno, t robusto 0,45. Il funding preso (A +14,7, B +21,1 punti base a evento) e mangiato dal prezzo (lordo A -18,5, B -4,3) e dalle spese (circa 9,6 e 11,2). Cancello 0 superato (conteggi e funding); correlazione con F5 sotto 0,5.

### La prova come e scritta e scala di tempo
`DUECENTUNESIMA.md` (regole b75b8d9, chiarimenti 53654ca): A corto se funding precedente (equivalente a 8 ore) >= +0,10%, B lungo se <= -0,10%; regolamenti 00, 08, 16 UTC; entrata 1 ora prima, uscita 1 ora dopo; 150 monete per volume; 5% del conto a evento, al massimo 30 eventi per istante; ordini limite. Scala: orario, serie per giorno di uscita sommata per settimana. Sviluppo: settimane intere dal 4 gennaio 2021 al 29 dicembre 2024.

### Implementazione
`research/programma7/duecentunesima.py` (modi `cancello`, `prova`), commit di base 53654ca (nessun commit mio). Costi, scarto e commissioni come 191 (`costo_limite`: limite 0,02% eseguito nel 98% dei casi, altrimenti mercato).

### Varianti provate
2 (A, B). Registro: `research/trials/duecentunesima.csv`. Seme 201 (nessuna casualita).

### Risultati
| | A | B |
|---|---|---|
| eventi (cancello 0 / eseguiti con candele) | 7.847 / 7.470 | 6.079 / 5.687 |
| prezzo lordo a evento | -18,5 pt | -4,3 pt |
| funding incassato a evento | +14,7 pt | +21,1 pt |
| spese a evento | 9,6 pt | 11,2 pt |
| netto a evento | -13,3 pt | +5,6 pt |
| rendimento composto l'anno | -13,3% | +2,2% |
| su 1.000 USDT l'anno | -125 | +40 |
| discesa piu grande | -48,5% | -29,8% |
| Sharpe su 365 giorni | -0,67 | 0,22 |
| per anno 2021/22/23/24 (composto) | -28,4 / -0,4 / +0,8 / -21,1% | -18,7 / +37,8 / +8,4 / -10,1% |
| eventi per anno | 6.033 / 5 / 144 / 1.288 | 1.042 / 2.011 / 1.478 / 1.156 |
| funding medio per anno (pt) | 17 / -2 / 4 / 6 | 14 / 18 / 32 / 18 |
| prezzo lordo medio per anno (pt) | -16 / -127 / 14 / -34 | -34 / 29 / -12 / -26 |
| netto su 1.000 USDT per anno | -276 / -4 / 9 / -226 | -154 / 336 / 83 / -105 |
| esame (in vigore) | t robusto -1,04, p 0,00, 151 settimane efficaci | t robusto 0,45, p 0,001, 184 settimane efficaci |
| 2023-2024 da solo | -20,5% | -2,6% |
| senza il 2021 (composto) | -20,8% | +34,2% |
| senza i 20 eventi migliori (somma su 1.000) | -598 | -91 |
| correlazione settimanale F5 / G1 | +0,35 / +0,18 | +0,02 / +0,01 |
| beta / correlazione con Bitcoin (giornaliera) | -0,02 | +0,00 |
| ritardo di un'ora (solo prezzo) composto | -70,6% | -56,2% |

Cancello 0: funding medio incassato A 0,143%, B 0,214% (soglia 0,08%); per anno sopra. Per A sotto 0,08% nel 2022-2024 (letto solo come informazione). Eventi con monete a 1 ora: 0.
Promettente: A no (esame, 2023-24, senza 20 migliori, correlazione con F5 0,35 non sotto 0,3). B no (esame, 2023-24, senza 20 migliori).

### Variante migliore e sensibilita
B e meglio di A ma non passa. Nessuna variante vicina prevista; la sensibilita non e stata provata (solo A e B).

### Anomalie e possibili errori di motore o dati
Nessun errore trovato. 377 (A) e 392 (B) eventi tolti perche mancano le candele a 1 ora. 245 monete diverse in totale (l'universo cambia nel tempo). A nel 2022 ha 5 eventi.

### Varianti non previste che proporrei (non eseguite)
Nessuna: il prezzo lordo negativo in tutte e due (compreso il corto con funding alto, dove il prezzo continua a salire) toglie il vantaggio; il ritardo di un'ora mostra che il prezzo da solo perde.

### Domande aperte
Nessuna. Letture scelte (in `VERIFICA.md` e nei chiarimenti 53654ca): ora intera per i regolamenti, intervallo del regolamento precedente, universo con 30 giorni completi, eventi senza candele tolti prima del taglio a 30, correlazione settimanale, ritardo letto alla lettera (nessun regolamento dentro).
