# Prova 047: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 08:20 UTC. Nessun rendimento era stato calcolato. Regole: `forex/ricerca/prova_047/REGOLE.md`, salvate in git (ultimo salvataggio 60c8d763).
Nessuna di queste cambia la domanda.

## Letture scelte
1. **Giorno**: data di Londra, da lunedì a venerdì, presente in `dati.calendario()`. La notte è 00:00-07:59 di quella data (le ore della domenica sera di Londra non contano). Il guadagno va nella riga di quella data.
2. **Dati**: solo 2016-2024. All'inizio del 2016 non si entra finché non ci sono i 20 giorni di A e i 15 della mediana (il 2015 non si usa come storia).
3. **A**: ultimi 20 giorni di scambio di New York (lun-ven) con almeno 600 minuti e data precedente a quella di oggi; ne servono 20.
4. **Mediana di B e C**: W degli ultimi 20 giorni precedenti con la notte completa (almeno 300 minuti), ne bastano 15; non conta se quel giorno aveva passato il filtro. "Più piccolo" è stretto.
5. **Filtro 0,10-0,80**: estremi compresi.
6. **Entrata**: minuti con inizio fra 08:00 e 11:54 di Londra. "Più di 5 minuti": differenza fra l'inizio del minuto che tocca e quello presente prima maggiore di 5; in quel caso quel giorno la coppia non opera.
7. **Distanza e obiettivo**: "entrata" è il prezzo davvero pagato o incassato (con differenza e scarto); "protezione" è il livello D (comprato) o U (venduto, prezzo d'acquisto). Vale sia per la dimensione sia per l'obiettivo, in A, B e C.
8. **Stesso minuto**: se massimo >= U e minimo <= D: acquisto al prezzo della regola, chiuso a D con lo scarto. Se tocca solo D (vendita) e nello stesso minuto il prezzo d'acquisto arriva a U (massimo >= U / (1 + differenza)): chiusa a U con lo scarto.
9. **Protezione del venduto**: la differenza usata è quella di quel minuto (per 3 nelle finestre delle notizie).
10. **Obiettivo**: nessuno scarto sul riempimento (ordine a limite); per considerarlo eseguito il prezzo del lato giusto deve superare il livello di almeno lo scarto di quel minuto.
11. **Uscita a tempo**: apertura del primo minuto presente dalle 16:00 di Londra; protezione e obiettivo si guardano solo nei minuti prima. Se quel minuto è oltre le 17:00 di New York si conta la notte.
12. **C**: candele di 15 minuti con inizio da 08:00 a 11:45, valide con almeno un minuto presente; chiusura oltre il livello in senso stretto; si entra all'apertura del primo minuto presente alla fine della candela, se il minuto presente prima non dista più di 5 minuti (altrimenti quel giorno niente). Se quel minuto apre già oltre la protezione si esce subito all'apertura.
13. **Conto e dimensione**: la posizione è una frazione del conto di inizio giorno (tutte le posizioni si chiudono in giornata). Il tetto di 5 volte si guarda al momento dell'entrata; una posizione chiusa nello stesso minuto di una nuova entrata si considera ancora aperta; a pari minuto ordine alfabetico; chi salta non riprova.
14. **Dollari**: "cambio del giorno prima" per entrata e uscita: il guadagno in frazione della posizione è lato × (uscita / entrata - 1).
15. **Notizie**: differenza del mercato e scarto per 3 nei minuti da t a t+5 dopo le ore fisse, e da t-5 a t+5 attorno alle riunioni di `banche_centrali.csv`, su tutte le coppie (lettura più prudente).
16. **Differenza doppia** (solo accanto): si raddoppia tutta la differenza, commissione compresa, e si rifà tutto il calcolo.
17. **Quota per valuta**: il guadagno di un'operazione va metà a ciascuna delle due valute.
18. **Esposizione per valuta**: gambe sommate con il segno; massimo del valore assoluto e media nel tempo fra le 08:00 e le 16:00 di Londra di tutti i giorni del calendario.
19. **Perdita dentro il giorno**: guadagno chiuso più quello aperto, valutato alla chiusura di ogni minuto (chi ha venduto al prezzo d'acquisto).
20. **Coppia da sola**: 1 volta il conto per operazione, stesse regole; la probabilità si conta con gli Sharpe di tutte le 48 coppie in B. Le coppie da sole si calcolano solo in B (la fissata); i gruppi delle altre 20 e delle 48 in tutte e tre le versioni, senza decidere.
21. **Prima e dopo le spese**: stesse operazioni agli stessi istanti; "prima" usa il prezzo di vendita senza differenza e scarto; "dopo" comprende differenza, scarto e notte.
22. **15 gennaio 2015**: fuori dal periodo dello sviluppo. Si calcola a parte, solo quel giorno, con la storia dei mesi prima e le differenze di gennaio 2016; non entra nella serie né nell'esame.
23. **Lira turca**: paga la notte solo chi resta aperto oltre le 17:00 di New York; se succede con USDTRY o EURTRY comprate, si riporta anche il conto con 20 punti di interesse in più.

## Dove sta ogni spesa di `forex/README.md` (file `forex/ricerca/prova_047/motore.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, una per giro, all'ora in cui si compra, commissione compresa | `spese.differenza` al minuto di entrata (comprato) o di uscita (venduto): funzione `simula` |
| Allargamento fra le 16:55 e le 17:00 di New York | dentro `spese.differenza` (qui si esce di norma prima) |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto` su entrata, protezione, uscita a tempo: funzione `simula`; non sull'obiettivo |
| Notizie forti e salti: differenza e scarto per 3 | maschera `forti` in `motore.py`, passata a `spese.differenza` e allo scarto |
| Interessi della notte con margine e notte tripla | `spese.notte` per ogni giorno di New York che si chiude con la posizione aperta: funzione `simula` |
| Commissione (0,007% a giro) | dentro `spese.differenza`, mai triplicata |
| Lira turca con interesse più alto | solo se ci sono notti comprate su USDTRY o EURTRY (`notti` nelle operazioni) |
| Ordini a limite eseguiti solo se superati dello scarto | obiettivo in `simula` |
| Niente acquisti in attesa fra le 16:55 e le 18:00 di New York | non può succedere: obiettivo e protezione si guardano solo prima delle 16:00 di Londra |
