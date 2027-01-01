# Prova 018 (forex): la valuta più forte contro la più debole all'apertura di Londra, chiusa in giornata

Regole scritte il 1° gennaio 2027, prima di ogni calcolo. Idea del proprietario: «di tutti i pair possibile tra le varie valute», «pure day trading», candele da 1 a 4 ore.
Non è stato guardato nessun rendimento: i prezzi 2016-2024 sono serviti solo a contare i casi.

## Perché dovrebbe funzionare
* È il «misuratore di forza delle valute» dei trader (molti video: si compra la più forte contro la più debole). Il perché economico: le banche eseguono gli ordini grandi dei clienti a pezzi lungo la giornata e il mercato impara l'informazione poco alla volta (Evans e Lyons, «Order flow and exchange rate dynamics», 2002). Una valuta che si muove contro tutte le altre insieme, quando apre Londra, ha dietro un flusso di quella valuta, non rumore di una coppia; dall'altra parte c'è chi le fa resistenza troppo presto.
* Studio sulla tendenza in giornata nelle valute: Elaut, Frömmel e Lampaert, «Intraday momentum in FX markets», 2018 (sul rublo, non sulle principali). Contro, e da sapere: Krohn, Mueller e Whelan (2021) trovano ritorni indietro attorno ai cambi di riferimento e guadagni mangiati dalle spese.
* Parenti nel registro: forex 10 (uscita dal movimento normale per l'ora, coppia per coppia), forex 12 (candela forte ai dati), forex 13 (ritorno dopo il riferimento di Londra). Domanda diversa: la classifica fra valute, fatta con tutte le coppie insieme.

## Gruppo e versioni
* **Decidono le 28 coppie** fra otto valute: dollaro, euro, sterlina, yen, franco, australiano, neozelandese, canadese.
* Tre versioni: la forza si misura sulla candela che finisce alle 5:00 di New York, lunga A 1 ora (4-5), **B 2 ore (3-5, fissata, decide)**, C 4 ore (1-5). Perché B: sono proprio le prime due ore di Londra, quando arriva il flusso europeo. Nessun'altra versione.

## Le candele
Dai minuti di `ricerca/dati.py`; giornata dalle 17:00 di New York con l'ora legale; la candela vale con almeno 15×N minuti. Nota solo alle 5:00 (di norma le 9 o le 10 di Londra).

## Segnale (ogni giorno di scambio, alle 5:00 di New York)
1. Per ogni coppia: mossa = chiusura / apertura della candela − 1, divisa per la media delle mosse in valore assoluto della stessa candela nei 20 giorni validi prima.
2. Forza di una valuta = media delle mosse delle sue 7 coppie, col segno più se è la prima della coppia e meno se è la seconda (almeno 5 coppie valide, altrimenti la valuta salta).
3. Si prende la più forte e la più debole (servono almeno 7 valute). Si opera **solo se la differenza è almeno 3** (soglia scelta prima contando i giorni: con 3 restano i giorni in cui qualcosa si è mosso davvero, circa 2 su 5).
4. Si compra la più forte contro la più debole nella coppia che esiste fra le due.

## Entrata e uscita
* A mercato all'apertura del primo minuto dalle 5:00; primo prezzo oltre le 5:30: non si entra.
* Protezione (stop): distanza pari all'ampiezza media vera degli ultimi 14 giorni (`dati.giorni`, fino a ieri) della coppia.
* Nessun obiettivo. Alle 16:00 di New York si chiude a mercato: nessuna notte. Prezzo mancante: il primo dopo (se attraversa le 17:00 si conta la notte). Salto: stop al primo prezzo.
* Una sola posizione al giorno.

## Quote e leva
Valore = conto × 1 (una posizione, una volta il conto). Massimo 1 volta.

## Prezzi, ordini e spese
* Archivio = prezzo di vendita; acquisto = vendita × (1 + differenza del minuto). Comprato: stop sulla vendita. Venduto: stop sull'acquisto.
* Stop: livello più scarto, o apertura del minuto se saltato. Un livello in prezzo d'acquisto vale in vendita livello / (1 + differenza). Non c'è obiettivo, quindi il caso «stop e obiettivo insieme» non esiste.
* Risultato = lato × (vendita uscita / vendita entrata − 1), in dollari con `dati.guadagno`, meno metà di `spese.differenza` all'entrata e metà all'uscita, meno `spese.scarto` per ogni ordine.
* Notizie: ordine riempito entro 5 minuti da 8:30, 10:00, 14:00 di New York, 7:00 o 12:00 di Londra, 14:15 di Francoforte: differenza e scarto per 3.
* Serie dell'esame: netto del conto per ogni giorno di `calendario()`, 0 nei giorni fermi.

## Le altre coppie, a parte
* Le altre 20 insieme e ognuna delle 48 da sola: punteggio della coppia = forza della prima valuta meno forza della seconda. La forza delle otto è quella sopra; per le altre valute = media, sulle loro coppie con le otto, di (forza dell'altra valuta meno la mossa della coppia vista dalla valuta nuova). Si opera nel verso del punteggio quando il suo valore è almeno 3, con le stesse entrata e uscita, una volta il conto.
* Le altre 20 insieme: quota 1 / numero di segnali del giorno (totale 1). Lira turca: chi la vende e passa una notte riporta anche 20 punti in più.

## Il conto a mente
* Conteggio: differenza almeno 3 in circa **98 giorni l'anno** (uguale per le tre lunghezze).
* Spesa per operazione circa 0,03% (differenza 0,025, scarto 0,004): **2,9% l'anno**.
* Lo studio non riguarda queste valute: ipotesi dichiarata 0,05% lordo per operazione = 4,9% l'anno, **netto circa 2%**. Probabilità di passare: circa 5%.
* Come può chiudere ogni anno in guadagno: nessun interesse da pagare, ogni anno ha giorni di flusso forte su qualche valuta; basta che la continuazione superi lo 0,03% medio.

## L'esame
`ricerca/esame.py`, versione B, 2016-2024: netto positivo dopo tutte le spese; nessun anno in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando le tre versioni. A e C si riportano e non decidono. Accanto: 7/10/2016, 3/1/2019, 5/8/2024 (il 15/1/2015 è fuori dai dati); quota da una sola valuta; differenza doppia. Coppia da sola: probabilità contando tutte le 48 per le tre versioni.

## 2025-2026
Solo dopo esame e PASS del revisore, stesso codice, una volta: netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; guadagno lordo sotto le spese; guadagno quasi tutto da una valuta; positivo solo in una versione non fissata.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **Coppia da sola**: l'esame di ogni coppia si fa sulla versione fissata; `sharpe_versioni` = gli Sharpe di tutte le 48 coppie nelle tre versioni (144 numeri). Le altre durate di candela si riportano coppia per coppia, senza decidere.
* `per_coppia.csv`, per tutte e 48 e per ognuna delle tre durate (1, 2 e 4 ore): operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t; per la versione fissata anche probabilità e passa o no. Una coppia senza operazioni si scrive lo stesso.
* Le altre 20 insieme: esame suo sulla versione fissata, le altre due durate accanto.
* La differenza intera si paga una volta sola per giro. Se due modi di contarla danno numeri diversi, vale il più caro e si scrive.

## Dopo il calcolo (sessione principale, 1° gennaio 2027)
Confermata la lettura usata da chi ha calcolato, scelta prima di ogni rendimento: la forza di una valuta fuori dalle otto è la forza dell'altra valuta **più** la mossa della coppia vista dalla valuta nuova. Il «meno» nella sezione «Le altre coppie» era un errore di segno di chi ha scritto. Non tocca le 28 coppie che decidono.
