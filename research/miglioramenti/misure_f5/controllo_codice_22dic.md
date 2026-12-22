# «Sei sicuro che non hai cambiato niente nel codice?» (il proprietario, 22 dicembre 2026)

Controllo del 22 dicembre, 07:00 UTC, fra il codice di prima delle versioni con la tendenza (`70200b2`, padre di `4c21f84`, 19 dicembre) e quello di oggi.
1. **Il calcolo di F5, G1, G11 e G1 neutra è identico**: in `bot/portafoglio/f5.py` nessuna riga tolta o cambiata, 197 aggiunte: 193 sono le classi nuove, 4 dentro
   `PaperF5` (un campo in più scritto su Firebase, e la decisione del giorno tenuta in memoria per le versioni con la tendenza). Tolte quelle, l'impronta delle
   classi è la stessa prima e dopo. `demo_binance.py` ed `eventi.py` non sono cambiati. Prima del 19 dicembre `f5.py` era fermo dal 7 dicembre (il 300%).
2. **Gli orari** (registri `0831`-`0867`): G1 compra alle 00:09 come prima (il lunedì alle 00:14), il primo demo subito dopo. **Un effetto c'è**: G11 e G1 neutra
   vengono dopo le versioni nuove, quindi lunedì 21 hanno comprato 75 secondi più tardi del lunedì prima (00:20:11 contro 00:18:53; 00:24:21 contro 00:23:10); gli altri
   giorni niente di misurabile.
3. **Il bot ha contato giusto**: la settimana 14-20 dicembre di F5 rifatta senza il bot (`settimana_f5_controllo.py`, prezzi e funding dell'archivio di Binance)
   dà −2,38%; il bot, da ribilancio a ribilancio, −2,89% (12.282,55 → 11.927,23). Dei 0,5 punti, 0,2 sono gli ordini limite del 14 dicembre (29,76 dollari contro
   5,19 stimati), il resto è compatibile con i minuti diversi (il bot compra alle 00:10, il conto parte dalle 00:00). Domenica 20: −4,23% rifatta contro −4,2% del bot. Il buco di 1,4 punti
   del confronto di gate2 (A26) per F5 si riduce così a circa 0,3 punti in una settimana misurando alle stesse ore; per G1 resta da rifare.
4. **Quello che è cambiato davvero è la leva**: dal 200% al 300% (7 dicembre, decisione del proprietario), per F5 dal 14 dicembre: è la sua prima settimana al 300%. Con
   il 200% la stessa settimana dava −1,59% invece di −2,38%, e domenica −2,64% invece di −3,94% (con il funding).
5. **Trovato guardando** (problema A19 di gate2): lunedì 21 gli ordini limite di F5 sono costati 71,78 dollari contro 16,30 comprando tutto subito a mercato (9 su 65
   non eseguiti nell'ora); il 14 dicembre 29,76 contro 18,18. Dall'inizio 122,92 contro 96,62. La regola è la stessa di prima, non viene dalle versioni nuove.
6. Il 21 dicembre la ricerca ha 50 monete per F5 e il bot 51 (una venduta in più nel bot): le comprate sono uguali, le vendute maggiori pesano il 4,5% in meno. Da capire quale.
7. Il punto 5 misurato su tutti i giri nei registri: i limite di F5 vanno meglio in 4 lunedì su 6 e peggio il 14 e il 21 dicembre; su G1, G11 e G1 neutra (122 notti) risparmiano. Non si cambia (backlog P53).
