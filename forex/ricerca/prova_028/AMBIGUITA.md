# Prova 028: ambiguità chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 14:22 UTC. Regole salvate, file invariato (testa 3d9c3494).

## Letture scelte
1. **Riunione cancellata.** `banche_centrali.csv` elenca il 18 marzo 2020; il sito della banca americana la segna «March 17-18 (cancelled)» (controllato oggi). Regola: una riunione cancellata non si scambia. Quindi 71 decisioni nel 2016-2024 e non 72. La tabella comune non è stata toccata.
2. **Giorno di scambio prima** = il giorno precedente di `dati.calendario()` (lun-ven senza 25 dicembre e 1° gennaio).
3. **Entrata**: apertura del primo minuto dalle 16:00 di New York, al massimo alle 16:05; se manca la coppia si salta e le quote delle altre non cambiano (un terzo del conto ciascuna).
4. **Uscita**: apertura del primo minuto dalle 16:00 (versione C: 13:55) del giorno della decisione. Se arriva dopo le 17:00 si contano le notti in più.
5. **Spesa per 3** (differenza e scarto) se l'ordine cade a 5 minuti o meno (estremi compresi) da una riunione di `banche_centrali.csv` (tutte le banche) o da un'ora fissa di `forex/README.md` (8:30, 10:00, 14:00 di New York; 7:00 dal 2020, 9:30 prima, 12:00 di Londra; 13:45 o 14:15 di Francoforte). L'uscita delle 13:55 (versione C) è quindi per 3.
6. **Guadagno in dollari**: cambio del giorno prima (all'entrata e all'uscita), come in `forex/README.md`.
7. **Valutazione alle 17:00** del giorno dell'entrata: ultimo prezzo prima delle 17:00, senza le spese dell'uscita (si pagano il giorno dell'uscita); la notte va nel giorno dell'entrata. Non cambia i totali.
8. **Versione B**: tasso di `spese.tassi()` nel giorno dell'entrata (già noto il giorno prima), strettamente maggiore di quello americano; peso per coppia min(3/n, 1) sulle n valute ammesse; la quota di una coppia senza prezzo non viene redistribuita.
9. **Coppie da sole**: le 18 coppie con il dollaro, 1 volta il conto, calcolate nelle tre versioni (in B entrano solo quando il tasso della valuta estera è più alto). `sharpe_versioni` = i 54 Sharpe (lettura più prudente della riga «Coppia da sola»); in `per_coppia.csv` l'esame è sulla versione A. Per il gruppo contano solo le 3 versioni.
10. **Altri giorni**: tutti i giorni di `calendario()` che non sono fra le 71 decisioni, stesse 9 coppie, stesse ore e spese.
11. **2013-2015**: 24 decisioni programmate dal sito della banca (secondo giorno di ogni riunione, senza quelle straordinarie); differenza = media di `spese.differenza` allo stesso giorno della settimana e alla stessa ora di New York nei 108 mesi 2016-2024; tassi scaricati per il 2013-2015 dalle stesse due fonti di `prepara_tabelle.py` (la tabella comune comincia il 28 dicembre 2015), in `dati/p028/`.

## Dove sta ciascuna spesa (`motore.py`)
| Spesa di `forex/README.md` | Dove |
|---|---|
| Differenza, all'ora in cui si compra (entrata se si compra la coppia, uscita se si vende) | funzione `operazione`, `spese.differenza` |
| Ricarico 0,01% a giro | già dentro `spese.differenza` |
| Allargamento 16:55-17:00 | già dentro `spese.differenza` |
| Scarto per ogni ordine | funzione `operazione`, `spese.scarto` |
| Per 3 vicino a notizie e riunioni | funzione `per_tre` |
| Interessi della notte e notte tripla | funzione `operazione`, `spese.notte` |
| Singapore (stima) | dentro i tassi |
| Lira turca più cara per chi è venduto | non si applica: in USDTRY qui si vendono dollari e si comprano lire |
| Interessi sui contanti fermi | non contati |
