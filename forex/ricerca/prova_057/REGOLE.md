# Prova 057: la corsa dopo una cifra tonda attraversata (gli ordini di protezione degli altri)

Scritte il 2 gennaio 2027, prima di ogni calcolo. Di questa idea non è stato guardato nessun rendimento: contati solo gli attraversamenti (circa 1.890 l'anno sulle 28 coppie, 3.876 sulle 48).

## Perché dovrebbe funzionare
Gli ordini di protezione («stop») in acquisto si ammassano appena sopra le cifre tonde e quelli in vendita appena sotto. Quando il prezzo passa la cifra scattano insieme e lo spingono ancora. Chi paga: chi aveva la protezione lì ed è costretto a comprare più caro o vendere più basso.
Fonte: Carol Osler, «Stop-loss orders and price cascades in currency markets», Federal Reserve Bank of New York, Staff Report 150 (2002) e Journal of International Money and Finance 2005 (https://www.newyorkfed.org/research/staff_reports/sr150),
dagli ordini veri di una grande banca; Osler, «Currency orders and exchange rate dynamics», Journal of Finance 2003. Dati vecchi (anni Novanta): oggi l'effetto può essere più piccolo.

Parenti: prova 11 (rimbalzo sulle cifre tonde: si entra contro, al tocco); prove 9, 10, 14, 40 (rotture di altri livelli o il loro fallimento). Domanda diversa: qui si segue il prezzo **dopo** il passaggio di una cifra tonda.

## Dati
Minuti 2016-2024 (`dati.minuti`), `spese.py`. Nient'altro.

## Livelli e segnale
* Passo `s`, dal prezzo H: H ≥ 50: 0,50; 5 ≤ H < 50: 0,05; H < 5: 0,005. Cifre tonde = multipli di `s` («00» e «50»).
* Alle **8:00 di Londra** (ora legale di Londra): H e B = massimo e minimo dei prezzi di vendita dalle 17:00 di New York del giorno prima alle 7:59 di Londra (servono almeno 60 minuti, altrimenti la coppia salta il giorno).
* Livello alto = primo multiplo di `s` strettamente sopra H; livello basso = primo strettamente sotto B (per il basso `s` si prende da H, uguale). Sono noti alle 8:00.

## Entrata e uscita
* Ordini a stop validi dalle 8:00 alle 16:00 di Londra. Acquisto quando il massimo di un minuto arriva a livello × 1,00002: si compra a max(livello × 1,00002, apertura del minuto) × (1 + differenza) × (1 + scarto).
  Vendita quando il minimo arriva a livello × 0,99998: si vende a min(livello × 0,99998, apertura) × (1 - scarto).
* Al massimo un acquisto e una vendita per coppia al giorno.
* Protezione: 0,15% contro il livello (per chi ha comprato sul prezzo di vendita, per chi ha venduto sul prezzo d'acquisto); vale anche nel minuto dell'entrata. Nessun obiettivo.
* Uscita: al primo prezzo a 60 minuti dall'entrata, e comunque non oltre le 16:00 di Londra. Nessuna notte (se un buco la provoca, si conta).
* Prezzo mancante: senza i dati prima delle 8:00 non si entra; in uscita il primo prezzo dopo.

## Gruppo, quote, spese
* Gruppo deciso prima: le 28 coppie principali e incroci.
* Ogni operazione 0,5 volte il conto; al massimo 10 aperte (5 volte) e al massimo 4 aperte nella stessa direzione su una stessa valuta (2 volte il conto). Ordine di arrivo per minuto; a pari minuto, alfabetico. Conto del giorno = quello di inizio giornata.
* Differenza all'ora dell'entrata (dell'uscita per chi ha venduto, che lì compra), scarto su ogni ordine; per 3 tutte e due nei 5 minuti dopo 8:30, 10:00 e 14:00 di New York, 12:00 di Londra, 13:45 (fino a giugno 2022) o 14:15 di Francoforte, e nelle riunioni di `banche_centrali.csv`.

## Versioni (tre, fissata la A)
* **A (fissata)**: livelli «00» e «50», uscita a 60 minuti.
* **B**: solo multipli di `2s` (le cifre «00»), uscita a 60 minuti (circa 1.000 l'anno sulle 28).
* **C**: come A, uscita alle 16:00 di Londra.

## Letture accanto
Le 20 coppie fuori dal gruppo, tutte le 48, e ognuna delle 48 da sola a 1 volta il conto (una sola passa solo contando nella probabilità tutte le coppie provate). Lira venduta con 20 punti in più se resta una notte.

## Conto a mente
Spesa di un'operazione sulle 28 coppie (differenza più due scarti): mediana 0,023%, media 0,025%. Lo studio non dà un numero che abbiamo potuto leggere. A 0,5 volte il conto, 1.890 operazioni: con un movimento medio di 0,04% a favore restano **+14% l'anno**; con 0,03% +5%; con 0,015% **-9%**.
Per chiudere ogni anno in guadagno: sette operazioni al giorno, quindi se il vantaggio supera la spesa di almeno 0,01% l'anno è quasi sempre positivo; se è sotto la spesa perde tutti gli anni. Probabilità di passare stimata: 4 su 100.

## Esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie, contando solo le tre versioni (`ricerca/esame.py`). Serie: netto del conto in frazione, un numero per ogni giorno di `calendario()`.
Accanto: mesi in guadagno su 100; guadagno medio per operazione prima e dopo le spese; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; differenza doppia; perdita peggiore dentro il giorno. Controllo a mano di un acquisto, una vendita e una protezione prima del calcolo intero.
Controllo in più, senza decidere: gli stessi conti con i livelli spostati di mezzo passo a metà (multipli di `s` più `s`/2), che non sono cifre tonde.

## 2025-2026 (solo se passa e con PASS del revisore)
Stesso codice, versione A: guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Movimento medio prima delle spese non sopra la spesa; un anno in perdita; i livelli non tondi che rendono quanto quelli tondi (allora il perché è falso e va scritto).
