# Prova 014: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 12:24 UTC, prima di calcolare qualunque risultato.

## Letture scelte
1. **Giorno stretto**: massimo meno minimo di ieri (prezzi di vendita del file, `dati.giorni`) strettamente più piccolo di ognuno dei 6 giorni di `giorni()` precedenti (3 per la versione C). I giorni con pochi minuti (feste, buchi) restano come li dà `dati.giorni`; si conta quanti segnali vengono da un ieri con meno di 1.000 minuti.
2. **Oggi**: ogni giorno feriale; "ieri" è l'ultimo giorno di `giorni()` prima di oggi.
3. **Finestra**: minuti con inizio da 7:00 di Londra (compresa) a 12:00 di New York (esclusa). Primo prezzo = apertura del primo minuto; se inizia dopo le 7:05 niente.
4. **Livelli**: il bordo alto sul prezzo di acquisto è `massimo × (1 + differenza al primo prezzo della finestra)`, fisso per tutto il giorno; il bordo basso è il minimo di ieri sul prezzo di vendita. Il prezzo di acquisto di un minuto è `prezzo × (1 + differenza di quel minuto)`.
5. **Già fuori**: alle 7:00 apertura in acquisto maggiore o uguale al bordo alto, o apertura in vendita minore o uguale al basso.
6. **Riempimento**: al livello; se l'apertura del minuto è già oltre, all'apertura; in entrambi i casi lo scarto contro.
7. **Due bordi nello stesso minuto**: si prende il lato il cui livello è più vicino all'apertura del minuto; la protezione scatta nello stesso minuto (perdita in ogni caso).
8. **Protezione**: per chi è venduto il bordo alto è lo stesso livello d'acquisto del punto 4. Versione B: metà = (massimo + minimo) / 2, per chi è venduto sul prezzo d'acquisto `metà × (1 + differenza iniziale)`. Nel minuto dell'entrata si esce al livello (l'apertura è prima dell'entrata); nei minuti dopo, se aprono oltre, all'apertura.
9. **Uscita a orario**: apertura del primo minuto dalle 16:00 di New York; fino a quel minuto la protezione resta attiva. Se il primo prezzo è oltre le 17:00, si pagano o incassano gli interessi di ogni notte attraversata e la posizione si valuta alla chiusura di ogni giorno.
10. **Notizie (spesa per 3)**: ogni ordine (entrata, protezione, uscita) il cui minuto inizia entro 5 minuti, compresi, da uno di TUTTI questi orari, ogni giorno senza calendario delle notizie: 8:30, 10:00, 14:00 di New York; 7:00 e 9:30 di Londra; 13:45 e 14:15 di Francoforte, in tutti gli anni (prudente).
11. **Tetto di 4 volte**: somma delle quote aperte; una posizione chiusa libera posto dal minuto dopo. L'ordine che non trova posto si salta e per quella coppia il giorno è finito. Se lo spazio è parziale, la posizione prende quello che resta; a pari minuto parti uguali.
12. **Dollari**: `cambio all'uscita / cambio all'entrata`, ciascuno del giorno prima (dentro la giornata vale 1).
13. **Conto con differenza doppia**: le stesse operazioni, con una differenza in più per giro (e il doppio di quelle in più per le notizie).
14. **Prima delle spese**: stesse operazioni ai prezzi del file, senza differenza, scarto, notizie e interessi.
15. **Esame delle altre 20**: i tre Sharpe usati per la probabilità sono quello del gruppo delle 20 (versione A) e quelli delle versioni B e C sulle 28, la lettura più severa; accanto si scrive la probabilità con la sola versione provata sulle 20.
16. **Quota per valuta**: il netto di ogni operazione conta per tutte e due le sue valute.
17. **Giorni fuori calendario** (25 dicembre, 1 gennaio): il risultato va al giorno di calendario dopo.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita (con ricarico 0,01%) | `spese.differenza`: nel livello o nel prezzo d'entrata di chi compra, nel prezzo d'uscita di chi ricompra (`motore.py`) |
| Scarto di ogni ordine | `spese.scarto` sul prezzo di ogni entrata e uscita (`motore.py`) |
| Notizie per 3 | due differenze e due scarti in più per ordine, colonna `notizie` (`motore.py`) |
| Interessi della notte | `spese.notte`, solo per posizioni ancora aperte alle 17:00 (`motore.py`) |
| Ricarico | già dentro `spese.differenza` |
| Lira turca (+20 punti per chi la vende) | conto accanto, sulle notti tenute comprando USDTRY o EURTRY (`conti.py`) |
| Singapore | dentro `spese.tassi` |
| Interessi sui contanti fermi | non contati |
