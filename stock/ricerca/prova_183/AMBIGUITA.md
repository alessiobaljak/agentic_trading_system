# Prova 183: punti a più letture (scritto il 24/12/2026, prima di ogni risultato della 183)
Scritto dopo aver visto la 182 (le regole della 183 lo dichiarano).
1. **Dati ed esclusioni**: quelli della 182 dopo la sua correzione (stesse funzioni `stacchi` e `notti`, stessi file), senza cambiarli.
2. **Finestra**: dalla seconda barra esistente con scambi dalle 16:00 (13:00) fino alle barre che iniziano entro le 8:55 (finiscono alle 9:00).
3. **Limite**: asta di chiusura × (1 + 3%) per i comprati, × (1 - 3%) per i venduti. Per dire se è eseguito si usa il limite arrotondato al centesimo lontano dal mercato (più difficile); il guadagno accreditato è esattamente la soglia (mai meglio).
4. **Eseguito**: barra con almeno 100 azioni e massimo >= limite × 1,0005 (comprati) o minimo <= limite × 0,9995 (venduti). Vale la prima.
5. **`giorni` vuoto** (ultima notte della tavola): 1 giorno, sia nella base sia nelle versioni. La base può quindi differire di pochissimo dalla 182.
6. **Controllo a caso**: per ogni uscita vera, stessa notte, una posizione a caso (senza ripetere) non esclusa con una barra nella finestra a quell'ora (se nessuna, la prima dopo), uscita alla **chiusura** di quella barra ("prezzo vero"). 200 giri, seme 183, soglia 3%. «Sopra il 95%»: il guadagno annuo vero supera il 95° percentile.
7. **Lettura**: «più alti di almeno 2 punti e sopra 60»: differenza >= 2,0 e valore > 60; «non più bassi», «non peggiore»: uguale va bene; «non più basso di oltre N punti»: differenza >= -N. Per 2% e 4% «giorni buoni più alti» in senso stretto.
8. **Guadagno annuo**: composto, su 252 giorni (`riga` di `conto_vero.py`).
