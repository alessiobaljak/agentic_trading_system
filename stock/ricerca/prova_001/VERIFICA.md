# Prova 1: verifica delle regole (ambiguità e come le ho chiuse)

Nota onesta: ho scritto questo file insieme al calcolo, non prima (la lettura dei risultati non ha cambiato nessuna scelta sotto, che sono state
fissate leggendo le regole). Nessuna ambiguità cambia l'esito (vedi l'ultima riga di ogni punto).

1. **Alpaca**: le regole dicono «dal 2016 quando ci sono le chiavi». Non ci sono: tutto Yahoo (yfinance, auto_adjust=False). Nessuna
   sovrapposizione da confrontare. Prudente: una sola fonte per tutta la serie. Non cambia l'esito.
2. **Date d'inizio**: SPY comincia il 29 gennaio 1993 su Yahoo (non 1° febbraio): si tiene tutto. La prima notte è il 1° febbraio 1993 (serve la
   chiusura prima). QQQ dal 10 marzo 1999, prima notte 11 marzo 1999. Variante 3 e il confronto con lo SPY partono dal 11 marzo 1999.
3. **«Probabilità che non sia fortuna» con una famiglia sola**: la funzione delle crypto con N=1 diventerebbe N=2 (c'è un minimo di 2) e
   richiede una dispersione V di molti Sharpe che qui non c'è. Chiuso come «niente sconto» (decisione dell'11 dicembre per le azioni): soglia
   di confronto 0, cioè la probabilità che lo Sharpe sia sopra zero sui giorni efficaci. Accanto scrivo la probabilità di battere lo SPY tenuto
   (soglia = Sharpe dello SPY). Non cambia l'esito: il t robusto e gli anni negativi bocciano comunque.
4. **Giorni di borsa al posto delle settimane**: 252 giorni l'anno; i 4 ritardi dell'esame sono 20 giorni (4 settimane); controllo a 65 giorni
   (13 settimane). Non cambia l'esito.
5. **Anni positivi**: il metodo delle crypto usa la media per 252 (stesso segno della somma); accanto scrivo l'anno composto. Anni parziali (1993, 1999)
   contati come anni. Entrambi i modi danno gli stessi anni negativi tranne dove scritto. Non cambia l'esito.
6. **Sharpe**: senza togliere il tasso senza rischio, come nelle crypto; vale anche per lo SPY tenuto (confronto alla pari).
7. **Venerdì-lunedì**: la notte del venerdì copre il fine settimana (un solo giorno di borsa, un solo costo).
8. **Costo**: 0,02206% a notte, tolto tutto dal rendimento della notte, anche per la variante 3 (sul capitale intero).
9. **Calendario di borsa**: nessuna libreria di calendari installata; i buchi si cercano come salti di calendario oltre 4 giorni e si confrontano
   a mano con le chiusure note; SPY e QQQ devono avere le stesse date dal 1999.
10. **Variante 3**: metà e metà ribilanciata ogni giorno (media delle due notti). Prudente e semplice.
11. **Il «giorno per confronto»** si calcola senza costi.
