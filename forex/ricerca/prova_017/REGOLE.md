# Prova 017 (forex): la candela di rifiuto (pin bar) sul massimo o minimo della settimana prima, chiusa in giornata

Regole scritte il 1° gennaio 2027, prima di ogni calcolo. Idea del proprietario: «fare proprio trading candele, proprio pure day trading».
Non è stato guardato nessun rendimento: i prezzi 2016-2024 sono serviti solo a contare i casi.

## Perché dovrebbe funzionare
* Il massimo e il minimo della settimana prima li vedono tutti. Oltre stanno ordini di protezione e ordini di chi compra la rottura. Se il prezzo li fa scattare e la candela chiude di nuovo dentro, con un'ombra lunga, oltre il livello non c'era domanda vera: chi ha comprato la rottura è intrappolato e deve uscire. Gli ordini di presa di profitto fermano il prezzo ai livelli (Osler, «Support for resistance», 2000; «Currency orders and exchange-rate dynamics», 2003).
* Fonti della figura: Steve Nison, «Japanese Candlestick Charting Techniques», 1991 (ombra lunga); la «pin bar» su un livello insegnata nei video (ombra di almeno due terzi); Raschke e Connors, «Turtle Soup», 1995 (falsa rottura di un estremo). Gli studi sulle figure di candele nelle valute sono deboli e divisi: le spese spesso le annullano.
* Parenti nel registro: forex 9 (finta rottura dell'intervallo all'apertura di Londra), forex 11 (cifre tonde), crypto 111 (pin bar a 1 e 5 minuti), crypto 171 (supporti e resistenze). Domanda diversa: candela di ore che rifiuta l'estremo della settimana prima, a qualunque ora.

## Gruppo e versioni
* **Decidono le 28 coppie** (7 principali e 21 incroci). A parte: le altre 20 insieme e ognuna delle 48 da sola.
* Tre versioni: A 1 ora, B 2 ore, **C 4 ore (fissata, decide)**. Perché C: una figura di 4 ore contiene più scambi ed è quella che i libri considerano affidabile; le spese pesano meno. Nessun'altra versione.

## Le candele
Dai minuti di `ricerca/dati.py`; giornata dalle 17:00 di New York con l'ora legale; candele da N ore da lì; valide con almeno 15×N minuti. Note solo alla fine.

## Segnale (alla chiusura della candela)
* H e L = massimo e minimo di tutte le candele valide della settimana di scambio precedente (domenica 17:00 - venerdì 17:00 di New York).
* A = ampiezza media vera (Wilder, 20 candele) fino alla candela prima. La candela del segnale è ampia almeno A.
* Vendere: massimo > H, chiusura < H, ombra di sopra (massimo meno il più alto fra apertura e chiusura) almeno due terzi dell'ampiezza.
* Comprare: minimo < L, chiusura > L, ombra di sotto almeno due terzi.
* La candela finisce non oltre le 13:00 di New York. Per ogni coppia solo il primo segnale della settimana in ciascun verso. Segnale doppio nella stessa candela: nessuna entrata.

## Entrata e uscita (sempre in giornata)
* A mercato all'apertura del primo minuto dopo la candela (se finisce alle 17:00, dalle 18:00). Primo prezzo in ritardo di oltre 30 minuti: non si entra.
* Protezione (stop): l'estremo dell'ombra più lo scarto. Se il prezzo d'entrata è già oltre, non si entra.
* Obiettivo (limite): 2 volte la distanza fra entrata e protezione (il rapporto insegnato per la pin bar).
* Alle 16:00 di New York dello stesso giorno di scambio si chiude a mercato: nessuna notte, nessun fine settimana. Prezzo mancante: il primo dopo (se attraversa le 17:00 si conta la notte).
* Stop e obiettivo nello stesso minuto: vale lo stop. Salto: stop al primo prezzo.
* Una posizione per coppia.

## Quote e leva
Valore = conto × min(1; 0,5% / distanza della protezione in frazione). Somma aperta al massimo 5 volte, netta per valuta al massimo 2 volte; chi non ci sta si salta, in ordine alfabetico se insieme. Da sola: stessa quota senza limiti fra coppie.

## Prezzi, ordini e spese
* Archivio = prezzo di vendita; acquisto = vendita × (1 + differenza del minuto).
* Comprato: protezione e obiettivo sulla vendita. Venduto: sull'acquisto.
* Stop: livello più scarto nel verso sfavorevole, o apertura del minuto se saltato. Limite: eseguito solo se il prezzo del lato giusto supera il livello di almeno lo scarto, si paga il livello. Un livello in prezzo d'acquisto vale in vendita livello / (1 + differenza).
* Risultato = lato × (vendita uscita / vendita entrata − 1), in dollari con `dati.guadagno`, meno metà di `spese.differenza` all'entrata e metà all'uscita, meno `spese.scarto` per gli ordini a mercato e a stop, più `spese.notte` solo nel caso raro sopra.
* Notizie: ordine riempito entro 5 minuti da 8:30, 10:00, 14:00 di New York, 7:00 o 12:00 di Londra, 14:15 di Francoforte: differenza e scarto per 3.
* Serie dell'esame: netto del conto per ogni giorno di `calendario()`.

## Il conto a mente
* Conteggio sulle 28: circa 260 operazioni l'anno con 1 ora, 190 con 2 ore, **130 con 4 ore**. Protezione tipica a 4 ore 0,33% del prezzo: quota quasi sempre 1.
* Spesa per operazione circa 0,03%: 0,03 × 130 = **3,9% l'anno**. Nessuna notte.
* Ipotesi dichiarata (i libri non danno un numero): 0,2 volte il rischio = 0,066% lordo, 8,6% l'anno, **netto circa 4,5%**. Probabilità di passare: circa 8%.
* Come può chiudere ogni anno in guadagno: perdita limitata all'ombra, vincita fino al doppio, casi sparsi su 28 coppie in anni calmi e mossi.

## L'esame
`ricerca/esame.py`, versione C, 2016-2024: netto positivo dopo tutte le spese; nessun anno in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando le tre versioni. A e B si riportano e non decidono. Accanto: 7/10/2016, 3/1/2019, 5/8/2024 (il 15/1/2015 è fuori dai dati); quota da una sola valuta; differenza doppia. Coppia da sola: probabilità contando tutte le 48 per le tre versioni.

## 2025-2026
Solo dopo esame e PASS del revisore, stesso codice, una volta: netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; guadagno lordo sotto le spese; meno di 500 operazioni in nove anni nella versione C (allora non si giudica: si scrive «casi insufficienti» e non passa); positivo solo in una versione non fissata.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **Coppia da sola**: l'esame di ogni coppia si fa sulla versione fissata; `sharpe_versioni` = gli Sharpe di tutte le 48 coppie nelle tre versioni (144 numeri). Le altre durate di candela si riportano coppia per coppia, senza decidere.
* `per_coppia.csv`, per tutte e 48 e per ognuna delle tre durate (1, 2 e 4 ore): operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t; per la versione fissata anche probabilità e passa o no. Una coppia senza operazioni si scrive lo stesso.
* Le altre 20 insieme: esame suo sulla versione fissata, le altre due durate accanto.
* La differenza intera si paga una volta sola per giro. Se due modi di contarla danno numeri diversi, vale il più caro e si scrive.
