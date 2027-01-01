# Prova 034 - letture chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 15:15 UTC, regole al commit f94787d9. Nessun rendimento era stato calcolato.

## Segnale
1. «Negli ultimi N giorni di calendario di lavoro prima di d (righe)»: le righe sono tutti i giorni da lunedì a venerdì (data di Londra), feste comprese; un valore mancante lascia la riga e non conta in n. Finestra = le N righe prima di d.
2. Scarto tipo con n-1; con scarto zero l'ora è spenta.
3. Un'ora esclusa (16, 17, 18 di New York) in un dato giorno non entra né nella statistica né nel segnale di quel giorno.
4. Rendimento dell'ora: primo e ultimo dei minuti che cominciano da H:05 a H:54; almeno 15 minuti presenti.
5. Il blocco nasce solo dal segnale; se un'ora di mezzo del giorno d non ha prezzi, la posizione resta aperta (non si può sapere il giorno prima).
6. Il 2015 serve solo per la storia; i file 2013-2014 non si caricano.

## Entrata, uscita, quote
7. Entrata: apertura del primo minuto che comincia fra H:05 e H:10 comprese; altrimenti il blocco si salta. Uscita: apertura del primo minuto da H:55 dell'ultima ora in poi. Se i dati finiscono, ultima chiusura.
8. Lo spazio libero (5 volte meno il già aperto) si misura all'istante di entrata effettivo; le chiusure allo stesso istante o prima lo liberano. Il tetto vale separatamente per ogni conto calcolato (28, altre 20, 48).
9. Coppia da sola: 1 volta il conto (`forex/README.md`, «Coppia da sola»); nei gruppi 0,5 volte.
10. Guadagno in dollari con il cambio della seconda valuta del giorno di scambio prima (dell'entrata e dell'uscita). Il guadagno di un'operazione va nel giorno di scambio dell'uscita; se passa le 17:00 di New York si valuta al prezzo di vendita di quell'ora (spese dell'uscita nel giorno dell'uscita). Un giorno fuori calendario si somma al successivo.
11. Perdita peggiore dentro il giorno: valore delle posizioni aperte e chiuse nel giorno, alla chiusura di ogni minuto.
12. «Per ora di Londra»: ora della prima ora del blocco.
13. Probabilità: per i gruppi le tre versioni dello stesso gruppo; per la coppia da sola gli Sharpe delle 48 coppie con la V1.

## Dove sta ogni spesa di `forex/README.md` (file `motore.py` e `conto.py`)
- Differenza fra acquisto e vendita, ricarico e allargamento 16:55-17:00: `spese.differenza` all'istante in cui si compra (entrata per chi compra, uscita per chi vende): `motore.py`, colonne `dif`.
- Scarto di ogni ordine: `spese.scarto` su entrata e su uscita: `motore.py`.
- Per 3 su differenza e scarto: 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020), 9:30 (prima), 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 (da luglio 2022) di Francoforte; e le riunioni di `banche_centrali.csv` per le coppie che contengono quella valuta. Finestra da T (compreso) a T+5 minuti (escluso): `motore.py`, `notizie`.
- Interessi della notte con margine e notte tripla: `spese.notte` per ogni giorno di scambio feriale attraversato (comprese le notti di Natale e Capodanno: più prudente): `motore.py`.
- Lira turca con 20 punti in più quando si compra USDTRY o EURTRY: `conto.py`, conto a parte.
- Ricarico dell'intermediario: già dentro `spese.differenza`.
- Interessi sui contanti fermi: non contati.
- Ordini in attesa, protezioni e obiettivi: la prova non ne ha.
- Conto con differenza doppia: `conto.py` (differenza, anche quella per 3, moltiplicata per 2; scarto invariato).
