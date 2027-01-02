# Prova 61: letture scelte prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 09:48 UTC. Nessun prezzo era stato letto per questa prova dal programma di calcolo (solo i nomi, i valori e i giorni del calendario, e i primi dati pubblicati dagli enti).

## Controlli sul calendario
1. «10 uscite di occupazione americana e canadese»: 10 americane e 10 canadesi, estratte fra il 2016 e il 2024 con seme 61. Vale «al massimo 1 fallita su 10» in ciascuno dei due gruppi e per ciascuno dei due controlli.
2. Primo dato pubblicato: americano dall'archivio delle versioni di St. Louis (PAYEMS com'era il giorno dell'uscita), canadese dal bollettino del giorno dell'ente di statistica. Coincide se differisce solo per l'arrotondamento.
3. Giorno giusto: ampiezza (massimo meno minimo diviso il prezzo iniziale) dei 15 minuti dalle 8:30 di New York, su EURUSD per gli Stati Uniti e USDCAD per il Canada, almeno 2 volte la mediana della stessa ora nei 5 giorni di scambio prima e 5 dopo. Mai il verso. Soglia scritta qui prima di guardare i prezzi.

## Segnale
4. Suffissi K M B T: si tolgono come scritto. Una sola riga (un dato sulle case canadesi) ha suffissi diversi fra dato e previsione; il segno non cambia comunque. Una riga illeggibile: saltata.
5. Giorno = data di (ora di Teheran + 1 ora). Si taglia al 31/12/2024 sia sull'istante sia sul giorno.
6. La finestra finisce sempre il venerdì prima del lunedì della settimana, anche se si entra il martedì. 91 giorni = [venerdì − 90, venerdì]; 28 giorni (B) = [venerdì − 27, venerdì].
7. Pareggi: le medie si arrotondano a 12 decimali. Prima si scelgono le 3 più alte (prima chi è già comprata, poi l'ordine USD, EUR, GBP, JPY, AUD, NZD, CAD, CHF), poi le 3 più basse fra le 5 rimaste (prima chi è già venduta, poi lo stesso ordine).
8. Versione C: «posto» da 1 (il più basso) a 8 (il più alto), pareggi con il posto medio; si comprano le 3 con la differenza «posto del punteggio meno posto del movimento» più alta. Prezzo: l'ultimo noto alle 8:00 di Londra (apertura del minuto delle 8:00, altrimenti l'ultima chiusura prima), di vendita, oggi e 28 giorni di calendario prima del giorno della decisione. Il dollaro ha movimento zero; togliere la media delle 8 non cambia i posti.
9. Coppia da sola: 28 coppie, punteggio a 91 giorni. Punteggi uguali: si tiene la posizione che c'è (nessuna all'inizio). Si chiude e si riapre (con quota rimisurata a 1 volta il conto) solo quando cambia il lato.

## Esecuzione
10. «Festa» = giorno che non è in `calendario()` (25 dicembre, 1 gennaio): la decisione passa al giorno dopo.
11. Entrata e uscita: apertura del primo minuto dalle 8:05 di Londra. Se quel giorno di scambio (fino alle 17:00 di New York) non ne ha, il primo dalle 8:05 del giorno dopo. Si contano i ritardi oltre 0 e oltre 5 minuti.
12. Quota: 0,5 volte il conto al momento della decisione (conto valutato dopo le chiusure di quella decisione), poi la quantità resta ferma fino alla chiusura.
13. Chiusura finale: ultimo prezzo del giorno di scambio del 31/12/2024, con tutte le spese di chiusura.
14. Sera: posizioni valutate all'ultimo prezzo di vendita prima delle 17:00 di New York (anche vecchio, se mancano minuti); la differenza di chi ha venduto si paga alla chiusura. Giorni non in `calendario()`: il movimento va nel giorno dopo.
15. Conversione in dollari del guadagno: coppie col dollaro davanti, al prezzo della coppia nello stesso momento; incroci, al prezzo della coppia col dollaro della seconda valuta nello stesso momento (decisione o sera).
16. Quota per valuta: il guadagno di ogni coppia col dollaro va alla valuta diversa dal dollaro.

17. (2 gennaio 2027, 09:55 UTC, prima di ogni rendimento) Versione C nelle prime quattro settimane del 2016: il prezzo di 28 giorni prima è del 2015, preso dai minuti del 2015 (solo storia del segnale).
18. (09:55 UTC) Il controllo sul giorno segue la «Correzione del controllo sul giorno» scritta dalla sessione principale in fondo alle regole: sostituisce i punti 2 e 3 per la parte sull'ampiezza, che resta informazione.

## Dove sta ogni spesa di `forex/README.md` (programma `calcolo.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita (con la commissione 0,007% per giro), all'ora in cui si compra, solo sulla parte mossa | `spese.differenza` nella funzione `prezzo_eseguito`: sul prezzo d'entrata di chi compra, sul prezzo d'uscita di chi ha venduto |
| Fascia 16:55-17:00 di New York | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato (entrata e uscita) | `spese.scarto` in `prezzo_eseguito` |
| Notizie forti e salti: differenza del mercato e scarto per 3, commissione no | funzione `forti`: 5 minuti attorno a 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020) o 9:30 (prima) e 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; riunioni di `banche_centrali.csv` |
| Interessi della notte: differenza dei tassi meno margine 0,75% nei due versi, tripla il mercoledì (giovedì per USDCAD) | `spese.notte` a ogni sera; differenza dei tassi (`spese.tassi`) e margine salvati separati |
| Cambio in dollari del momento | punto 15 |
| Lira turca, ordini a limite e a stop, protezioni | non ci sono in questa prova |
| Interessi sui contanti fermi | non si contano |
| Accanto, senza decidere | differenza doppia (`spese doppie`), senza interessi, senza nessuna spesa |
