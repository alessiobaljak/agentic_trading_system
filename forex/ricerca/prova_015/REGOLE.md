# Prova 015 (forex): la rottura del canale delle tartarughe sulle candele da 1 a 4 ore

Regole scritte il 1° gennaio 2027, prima di ogni calcolo. Idea del proprietario: «Prova candele da 1 ora a 4», «tutti i tipi di pair e monete».
Non è stato guardato nessun rendimento: i prezzi 2016-2024 sono serviti solo a contare i casi.

## Perché dovrebbe funzionare
* Si segue la tendenza. Dall'altra parte c'è chi scambia per obbligo o per frenare il prezzo (banche centrali che rallentano un movimento, fondi e imprese che eseguono a pezzi) e chi ha messo gli ordini di protezione appena oltre i massimi e i minimi: quando scattano spingono ancora nella stessa direzione (Osler, «Currency orders and exchange-rate dynamics», 2003; «Stop-loss orders and price cascades in currency markets», 2005).
* La regola è quella pubblicata delle tartarughe, sistema lungo: entrata sulla rottura di 55 candele, uscita sulla rottura opposta di 20, protezione a 2 volte l'ampiezza media (Faith, «Way of the Turtle», 2007). Non si ritocca nessun numero.
* Studi a favore: Levich e Thomas (1993), Hsu, Taylor e Wang («Technical trading: is it still beating the foreign exchange market?», 2016). Contro, e da sapere: Neely e Weller (2003), con le candele in giornata le regole tecniche non superano le spese.
* Parenti nel registro: azioni 237 (tartarughe sulle azioni, candele giornaliere), crypto 34 e 325; forex 14 (rottura in giornata dopo un giorno stretto). Domanda diversa: rottura di canale tenuta per giorni, sulle valute, con candele di ore.

## Gruppo e versioni
* **Decidono le 28 coppie** (7 principali e 21 incroci di `ricerca/coppie.py`). A parte: le altre 20 insieme e ognuna delle 48 da sola.
* Tre versioni: A candele da 1 ora, B da 2 ore, **C da 4 ore (fissata, decide)**. Perché C: fa meno operazioni e ogni movimento è più grande rispetto alle spese. Nessun'altra versione.

## Le candele
Dai minuti di `ricerca/dati.py`. La giornata comincia alle 17:00 di New York (con l'ora legale); le candele da N ore partono da lì. Una candela vale solo se ha almeno 15×N minuti con prezzo; quelle che non valgono non si contano (i «55» e «20» sono candele valide). La candela si conosce solo alla sua fine.

## Segnale, entrata, uscita (coppia per coppia)
* Comprare: la chiusura di una candela supera il massimo delle 55 candele precedenti. Vendere: chiude sotto il loro minimo.
* Entrata a mercato all'apertura del primo minuto dopo la fine della candela. Se la candela finisce alle 17:00 di New York, al primo minuto dalle 18:00. Se il primo prezzo arriva più di 30 minuti dopo, o è fine settimana, non si entra.
* Protezione fissa: prezzo d'entrata meno (per chi compra) 2 × ampiezza media vera delle ultime 20 candele (media di Wilder), nota alla candela del segnale.
* Uscita di canale: la candela chiude sotto il minimo delle 20 precedenti (per chi vende: sopra il massimo); si esce a mercato al primo minuto dopo.
* Si resta aperti quanto serve, anche il fine settimana. Dopo un salto la protezione si riempie all'apertura del primo minuto. Manca il prezzo dell'uscita: si esce al primo dopo. Al 31/12/2024 si chiude tutto all'ultimo prezzo.
* Una sola posizione per coppia; dopo l'uscita serve un segnale di una candela successiva. Niente aggiunte.
* I primi segnali quando ci sono 55 candele di storia.

## Quote e leva
* Valore della posizione = conto al momento × min(1; 0,15% / distanza della protezione in frazione del prezzo). Così ogni protezione costa circa lo 0,15% del conto.
* Somma dei valori aperti al massimo 5 volte il conto; esposizione netta su ogni singola valuta al massimo 2 volte. Se non ci sta, il segnale si salta (non si riduce). Segnali insieme: in ordine alfabetico di coppia. Si scrive quanti se ne saltano e l'esposizione media per valuta.
* La lettura di ogni coppia da sola usa la stessa quota, senza limiti fra coppie.

## Prezzi, ordini e spese
* L'archivio è il prezzo di vendita; acquisto = vendita × (1 + differenza del minuto). Chi è comprato: la protezione si guarda sulla vendita. Chi è venduto: sull'acquisto.
* Ordine a stop: riempito al livello più lo scarto nel verso sfavorevole, o all'apertura del minuto se il prezzo ha saltato. Se un livello è un prezzo d'acquisto, in prezzo di vendita vale livello / (1 + differenza).
* Risultato = lato × (vendita all'uscita / vendita all'entrata − 1), cambiato in dollari con `dati.guadagno`, meno metà di `spese.differenza` all'ora dell'entrata e metà a quella dell'uscita, meno `spese.scarto` per ogni ordine, più `spese.notte` per ogni 17:00 di New York attraversata.
* Notizie: se un ordine si riempie entro 5 minuti dalle 8:30, 10:00 o 14:00 di New York, dalle 7:00 o 12:00 di Londra o dalle 14:15 di Francoforte (ogni giorno, per prudenza), differenza e scarto di quell'ordine per 3.
* Lira turca (lettura delle altre 20 e di ogni coppia): chi è comprato su USDTRY o EURTRY riporta anche il conto con 20 punti l'anno di interesse in più.
* Serie dell'esame: guadagno netto del conto, un numero per ogni giorno di `calendario()`, posizioni valutate ogni giorno alle 17:00 di New York.

## Il conto a mente
* Conteggio sulle 28: circa 2.800 operazioni l'anno con 1 ora, 1.430 con 2 ore, **710 con 4 ore**; durata media circa 31 candele (cinque giorni di borsa con 4 ore). Protezione tipica a 4 ore: 0,59% del prezzo, quindi quota 0,25; circa 14 posizioni insieme, esposizione 3,5 volte.
* Spesa per operazione: differenza circa 0,025%, scarto 0,004%, interessi contro circa 0,015% (margine 0,75% l'anno per 7 notti): 0,044% per 0,25 di quota = 0,011% del conto, **7,8% l'anno**.
* Se gli studi favorevoli hanno ragione (3% l'anno lordo per ogni unità di conto sempre in posizione): 3% × 3,5 = 10,5%, meno 7,8 = **circa 2-3% l'anno**. Probabilità di passare l'esame: circa 7%.
* Come può chiudere ogni anno in guadagno: 28 coppie hanno quasi sempre almeno una valuta in tendenza lunga che ripaga le tante uscite piccole. Anni piatti la farebbero perdere.

## L'esame
Con `ricerca/esame.py`, sulla serie della versione C, 2016-2024: guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando le tre versioni di questa prova. A e B si riportano e non decidono. Accanto, senza decidere: 15/1/2015 non è nei dati (dirlo), 7/10/2016, 3/1/2019, 5/8/2024; quota del guadagno da una sola valuta; conto con la differenza doppia.
Per una coppia da sola: stesso esame, ma la probabilità conta tutte le 48 coppie per le tre versioni.

## 2025-2026 (solo se passa e il revisore dice PASS)
Stesso codice, una volta: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa massima non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; le spese e gli interessi più grandi del guadagno lordo; il guadagno che viene quasi tutto da una valuta o da pochi giorni; risultato positivo solo nella versione non fissata (allora non passa).

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **Coppia da sola**: l'esame di ogni coppia si fa sulla versione fissata; `sharpe_versioni` = gli Sharpe di tutte le 48 coppie nelle tre versioni (144 numeri). Le altre durate di candela si riportano coppia per coppia, senza decidere.
* `per_coppia.csv`, per tutte e 48 e per ognuna delle tre durate (1, 2 e 4 ore): operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t; per la versione fissata anche probabilità e passa o no. Una coppia senza operazioni si scrive lo stesso.
* Le altre 20 insieme: esame suo sulla versione fissata, le altre due durate accanto.
* La differenza intera si paga una volta sola per giro. Se due modi di contarla danno numeri diversi, vale il più caro e si scrive.
