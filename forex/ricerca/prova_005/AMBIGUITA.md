# Prova 005: letture chiuse prima di ogni rendimento

Scritte il 01/01/2027 alle 10:55 UTC (orologio della macchina), prima di eseguire qualsiasi calcolo di rendimenti. Controlli dei dati fatti prima (`controllo_dati.csv`, 28 coppie per 9 anni): nessun doppione, nessuna candela incoerente, al massimo 5 prezzi sbagliati tolti per file, apertura della domenica alle 17 di New York in ogni anno, buchi noti del 2023; tabella delle differenze completa per 28 coppie e 9 anni.

## Letture
1. **Giorni**: si usa `dati.calendario()`. `P` = chiusura (`dati.giorni`) del giorno di calendario precedente; se quel giorno non c'è, la coppia non opera. Non si chiede che l'ultimo minuto sia vicino alle 17:00 (si contano i casi in cui è prima delle 16:00).
2. **50 rendimenti**: gli ultimi 50 giorni di calendario finiti; il rendimento manca se manca una delle due chiusure. Deviazione standard campionaria (n-1), media sui rendimenti presenti. Si opera dal 51° giorno del 2016.
3. **Prezzo delle 19:00**: apertura del minuto delle 19:00; se manca, ultima chiusura fra le 17:00 e le 19:00; se manca anche quella, `P`. Lato non messo se quel prezzo è già al livello o oltre.
4. **Ordini**: attivi sui minuti che iniziano fra le 19:00 e prima delle 15:00 di New York. Toccato = massimo (o minimo) al livello o oltre; se il minuto apre oltre, si riempie all'apertura. Se nello stesso minuto si toccano i due livelli: il lato oltre cui il minuto apre, altrimenti il lato con il risultato peggiore.
5. **Stop a P**: anche per il venduto scatta quando il prezzo di vendita tocca `P` ("Chiuso prima del calcolo").
6. **Tetti**: ordine di riempimento, a parità di minuto alfabetico. Un ordine rifiutato chiude la giornata di quella coppia (annullati tutti e due i lati). Un posto liberato da uno stop torna libero dal minuto dopo. Ogni posizione conta per le due valute.
7. **Quota**: 0,5 volte il conto di inizio giornata. Rendimento del giorno = somma di 0,5 x guadagno di ogni posizione.
8. **Differenza** (il testo dice "metà all'entrata e metà all'uscita", il blocco finale dà le formule "chi compra paga"): vale il blocco finale, più tardo e preciso: la differenza intera è quella dell'ora in cui si compra (entrata per il comprato, uscita per il venduto). Accanto, il conto con metà e metà e quello con la più cara delle due ore.
9. **Finestre per 3** (8:30-8:35 e 14:00-14:05, minuti che iniziano da :00/:30 a prima di :05/:35): scarto per 3 sull'esecuzione dentro la finestra; differenza per 3 se una delle due esecuzioni del giro è nella finestra.
10. **Uscita**: apertura del primo minuto dalle 16:00; se è dopo le 17:00, lo stop resta attivo sui minuti fino a lì, si contano gli interessi della notte (`spese.notte`) e la posizione è valutata all'ultimo prezzo di ogni giorno in mezzo.
11. **Dollari**: guadagno nella seconda valuta riportato in dollari con la chiusura del giorno prima (entrata) e del giorno di uscita.
12. **25 dicembre e 1° gennaio**: si opera se ci sono minuti; il risultato va al giorno di calendario dopo.

## Dove sta ciascuna spesa di `forex/README.md` (tutte in `prova005.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | funzione `costi`, `spese.differenza` sulla gamba che compra |
| Ricarico 0,01% a giro | già dentro `spese.differenza` |
| Scarto a ogni ordine a stop o a mercato | funzione `costi`, `spese.scarto` su entrata e uscita |
| Notizie e salti (per 3) | funzione `costi`, lettura 9; accanto per 3 su tutte le entrate |
| Interessi della notte | funzione `risultato`, `spese.notte` solo se l'uscita passa le 17:00 |
| Lira turca | non serve: nessuna coppia con la lira |
| Singapore, interessi sui contanti fermi | non servono / non contati |
| Ordini in attesa (stop: livello più scarto o apertura; stessa candela, vale lo stop) | funzione `cerca` |
