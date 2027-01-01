# Prova 040: ambiguità chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 17:55 UTC (orologio di sistema), prima di scrivere il programma e prima di calcolare qualunque guadagno. Regole al salvataggio 67cf3843. Nessuna cambia la domanda.

## Letture scelte
1. **Giornate**: stesso raggruppamento di `dati.giorni` (17:00-17:00 di New York, lun-ven, almeno 60 minuti), rifatto sui minuti 2015-2024 per avere la storia. «Ieri» è la giornata valida prima, anche se corta (per esempio una festa). `A20` usa le 20 giornate valide prima di oggi, ieri compreso.
2. **Minuto precedente**: l'ultimo minuto presente prima di quello guardato, nella stessa giornata, anche se dopo un buco. «Chiusura sotto L» è stretta.
3. **Finestra**: minuti che cominciano dalle 8:00 di Londra in poi e prima delle 12:00 di New York.
4. **Uscita a tempo**: apertura del primo minuto che comincia alle 15:55 di New York o dopo. Se in quello stesso minuto la protezione è toccata (ma l'apertura non è oltre), vale la protezione.
5. **Livello della protezione di chi ha venduto**: «differenza dell'entrata» è la differenza della tabella al minuto d'entrata, senza il per 3 (il livello non è un'esecuzione). Il tocco usa la differenza del minuto guardato, per 3 se quel minuto cade in una notizia; il prezzo pagato anche.
6. **Notizie**: minuto d'inizio distante al massimo 5 minuti, prima o dopo, dall'orario. Le decisioni di `banche_centrali.csv` (ora del posto di ciascuna banca) valgono per tutte le coppie. Il per 3 moltiplica la differenza intera (ricarico compreso) e lo scarto.
7. **Protezione spostata (C)**: distanza = prezzo pagato all'entrata (incassato per chi vende) meno il livello della protezione. A favore: per chi ha comprato il massimo (di vendita) del minuto arriva a entrata più distanza; per chi ha venduto il minimo, moltiplicato per (1 + differenza del minuto), arriva a entrata meno distanza. Si guarda anche il minuto d'entrata; la protezione nuova vale dal minuto dopo.
8. **Limiti di esposizione**: in multipli del conto alle 17:00 del giorno prima (la quota di ogni posizione aperta). Se il primo segnale di una coppia nel giorno viene saltato per un limite, quella coppia non fa altro quel giorno.
9. **Guadagno in dollari**: «cambio del giorno prima» applicato sia all'entrata sia all'uscita, quindi il guadagno in frazione della posizione è la variazione del prezzo (l'effetto del cambio dentro la giornata su un guadagno di pochi decimi di punto è trascurabile).
10. **Più notti**: se l'uscita passa le 17:00, ogni giorno intermedio vale al prezzo dell'ultimo minuto (di vendita per chi ha comprato, d'acquisto per chi ha venduto) e si somma la notte di quel giorno.
11. **25 dicembre e 1° gennaio**: il guadagno di quel giorno si somma al giorno di calendario dopo.
12. **Lordo per operazione** (solo per il rapporto): stesso percorso, senza differenza e senza scarto.
13. **Perdita dentro il giorno**: posizioni valutate alla chiusura di ogni minuto (lato giusto), contro il conto alle 17:00 del giorno prima.
14. **Gruppo delle 48**: stessi limiti di esposizione del gruppo delle 28. Ogni coppia da sola: quota 1, senza altri limiti.
15. **Lira**: il conto con 20 punti in più si fa solo sulle notti di chi vende lire (compra USDTRY o EURTRY), se ce ne sono.

## Dove sta ogni spesa nel calcolo (programma `motore.py`)
| Spesa del `README.md` | Dove |
|---|---|
| Differenza fra acquisto e vendita, all'ora in cui si compra, con ricarico e allargamento 16:55-17:00 | `spese.differenza` su ogni minuto; pagata da chi compra: entrata (acquisto), uscita o protezione (vendita) |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto` su entrata, protezione e uscita a tempo |
| Per 3 su differenza e scarto in notizie e banche centrali | funzione `notizie`, moltiplicatore per minuto |
| Interessi della notte (margine, notte tripla) | `spese.notte`, solo per le operazioni che passano le 17:00 |
| Ricarico dell'intermediario | già dentro `spese.differenza` |
| Lira, 20 punti in più | in `conti.py`, solo se ci sono notti di chi vende lire |
| Interessi sui contanti fermi | non contati (come da scheda) |
| Ordini a limite fra 16:55 e 18:00 | non ci sono ordini a limite |
