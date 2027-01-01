# Prova 012: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 12:24 UTC, prima di calcolare qualunque guadagno.

## Letture scelte
1. **Mediana della candela**: "stessa finestra" = stessi orari locali di 15 minuti. Per Londra le 9:30-9:45 e le 7:00-7:15 hanno ciascuna la propria storia (dal 1° aprile 2020 la candela delle 7:00 si confronta con le 7:00 dei 60 giorni precedenti, anche di marzo). Servono almeno 40 giorni con la finestra; nessun prezzo 2015, quindi i primi segnali arrivano dopo 40 giorni del 2016.
2. **Apertura e chiusura della finestra**: apertura del primo minuto presente e chiusura dell'ultimo, con almeno 10 minuti su 15.
3. **Differenza nel filtro del segnale**: `spese.differenza` all'istante di inizio finestra, senza moltiplicatore.
4. **Entrata**: apertura del primo minuto presente fra la fine della finestra e 5 minuti dopo (compresi).
5. **Primo segnale**: per coppia e giorno conta solo il primo segnale (Sydney, Londra, New York), anche se poi non si entra (prezzo mancante o spazio finito). Per k = 5 il primo segnale è il primo con k = 5.
6. **Spesa per 3**: ordine entro 5 minuti (compresi) dagli orari elencati, tutti i giorni e tutti gli anni, sia 7:00 sia 9:30 di Londra, sia 13:45 sia 14:15 di Francoforte. Su quell'ordine si aggiungono due differenze e due scarti.
7. **Protezione**: toccare il livello basta. Se il minuto apre già oltre: uscita all'apertura (con scarto), anche nel minuto di entrata. Il venduto guarda il prezzo d'acquisto (vendita per 1 + differenza di quel minuto) e, riempito al livello, non paga un'altra differenza (è già nel prezzo).
8. **Guadagno lordo**: stesse uscite, calcolato sul prezzo del file senza differenza, scarto e interessi (per il venduto fermato dalla protezione: livello diviso 1 + differenza).
9. **Cambio del giorno prima**: lo stesso cambio vale per il valore della posizione e per il guadagno, quindi il guadagno in frazione nella seconda valuta è quello in dollari.
10. **Conto all'apertura**: il conto all'inizio del giorno di scambio; la serie del giorno è la somma di quota per guadagno. Spazio libero = 4 meno le quote delle posizioni ancora aperte all'entrata (una fermata dalla protezione libera il posto). I segnali di una stessa finestra e giorno si dividono lo spazio.
11. **Uscita oltre le 17:00**: interessi per ogni giorno di scambio attraversato; la posizione si valuta all'ultimo prezzo prima delle 17:00 e il resto va al giorno dell'uscita. Se non c'è più nessun prezzo entro il 31/12/2024: ultimo prezzo disponibile.
12. **25 dicembre e 1° gennaio**: il risultato si somma al giorno di calendario seguente.
13. **Altre 20 coppie**: esame con il solo Sharpe della loro versione (una versione). Riporto accanto la probabilità contando i tre Sharpe delle versioni delle 28, senza decidere.
14. **Lira turca**: per chi compra USDTRY o EURTRY, conto accanto con 20 punti l'anno in più sulle notti.
15. **Quota per valuta**: somma del netto di tutte le operazioni su coppie che contengono la valuta, diviso il netto totale (le quote sommano a 200%).

## Dove sta ogni spesa di forex/README.md
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, con ricarico 0,01% | `spese.differenza` nel prezzo di chi compra (`motore.py`, `prezzo_ordine`) e nel prezzo d'acquisto della protezione di chi ha venduto |
| Scarto di ogni ordine | `spese.scarto` in `prezzo_ordine`, entrata e uscita |
| Notizie forti per 3 | `per_tre` in `motore.py` |
| Interessi della notte (margine compreso, notte tripla) | `spese.notte` in `motore.py`, solo se si passano le 17:00 di New York |
| Lira turca +20 punti | colonna `lira` in `motore.py`, conto accanto in `analisi.py` |
| Ordini a limite | non usati |
