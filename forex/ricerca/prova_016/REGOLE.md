# Prova 016 (forex): il primo ritorno dentro una tendenza forte (il «Santo Graal» di Raschke) su candele da 1 a 4 ore

Regole scritte il 1° gennaio 2027, prima di ogni calcolo. Idea del proprietario: «Prova candele da 1 ora a 4», «proprio trading candele».
Non è stato guardato nessun rendimento: i prezzi 2016-2024 sono serviti solo a contare i casi.

## Perché dovrebbe funzionare
* Quando una tendenza è forte, il primo ritorno verso la media lo fanno soprattutto le prese di profitto di chi era già dentro. Chi deve ancora comprare (esecuzioni a pezzi, coperture di imprese e fondi) approfitta del ribasso. Dall'altra parte c'è chi vende il ritorno pensando che la tendenza sia finita. Gli ordini di presa di profitto e di protezione delle valute stanno raggruppati e muovono il prezzo in modo riconoscibile (Osler 2003).
* Fonte della regola: Linda Raschke e Larry Connors, «Street Smarts», 1995, schema «Holy Grail» (ADX sopra 30 e in salita, ritorno alla media esponenziale di 20, ordine a stop oltre la candela del ritorno, obiettivo il massimo precedente). La usano i trader su forum e video; non c'è uno studio che ne dimostri il guadagno sulle valute: è la parte debole.
* Nel registro nessun nome di Raschke sulle valute. Parenti: crypto 39 e 54 (ritorno dentro la tendenza con altre regole), crypto 343 (stessi autori, altro schema). Domanda diversa: lo schema con l'ADX sulle valute.

## Gruppo e versioni
* **Decidono le 28 coppie** (7 principali e 21 incroci). A parte: le altre 20 insieme e ognuna delle 48 da sola.
* Tre versioni: A 1 ora, B 2 ore, **C 4 ore (fissata, decide)**. Perché C: la distanza della protezione è quasi il doppio che con 1 ora, quindi le spese pesano la metà. Nessun'altra versione.

## Le candele
Dai minuti di `ricerca/dati.py`; giornata dalle 17:00 di New York con l'ora legale; candele da N ore da lì; valide con almeno 15×N minuti, le altre non si contano. Note solo alla fine.

## Segnale (alla chiusura della candela; descritto per chi compra, specchio per chi vende)
* ADX di 14 candele (Wilder) sopra 30, più alto di 3 candele prima, e linea di salita sopra quella di discesa.
* La candela tocca la media esponenziale di 20 (minimo ≤ media) ed è la prima a toccarla: le 5 precedenti avevano il minimo sopra la media.
* Almeno 100 candele di storia.

## Entrata
* Ordine a stop d'acquisto sul massimo (di vendita: sul minimo) della candela del segnale, valido dalla candela dopo, per al massimo 3 candele. Se non scatta, a ogni chiusura il livello scende al massimo dell'ultima candela.
* Si cancella se una candela chiude sotto la media di 20 meno 1 ampiezza media vera (14), o dopo 3 candele.
* Non si entra se il livello è già oltre l'obiettivo, fra venerdì 16:00 e la domenica, o fra le 16:55 e le 18:00 di New York (differenza larga).

## Uscita
* Protezione (stop): il minimo più basso dalla candela del segnale a quella prima dell'entrata (per chi vende il massimo più alto).
* Obiettivo (ordine a limite): il massimo più alto delle 20 candele prima del segnale (per chi vende il minimo più basso).
* Dopo 20 candele dall'entrata, a mercato. Si resta aperti più giorni se serve, anche il fine settimana.
* Stop e obiettivo nello stesso minuto: vale lo stop. Nel minuto dell'entrata si guarda solo lo stop. Salto: lo stop al primo prezzo. Prezzo mancante all'uscita a tempo: il primo dopo. Al 31/12/2024 si chiude tutto.
* Una posizione per coppia.

## Quote e leva
Valore = conto × min(1; 0,5% / distanza della protezione in frazione). Somma aperta al massimo 5 volte, netta per valuta al massimo 2 volte; chi non ci sta si salta, in ordine alfabetico se insieme. Da sola: stessa quota senza limiti fra coppie.

## Prezzi, ordini e spese
* Archivio = prezzo di vendita; acquisto = vendita × (1 + differenza del minuto).
* Comprato: si entra sul prezzo d'acquisto, stop e obiettivo sulla vendita. Venduto: si entra sulla vendita, stop e obiettivo sull'acquisto.
* Stop: livello più scarto nel verso sfavorevole, o apertura del minuto se saltato. Limite: eseguito solo se il prezzo del lato giusto supera il livello di almeno lo scarto, e si paga il livello (niente scarto). Un livello in prezzo d'acquisto vale in vendita livello / (1 + differenza).
* Risultato = lato × (vendita uscita / vendita entrata − 1), in dollari con `dati.guadagno`, meno metà di `spese.differenza` all'entrata e metà all'uscita, meno `spese.scarto` per gli ordini a mercato e a stop, più `spese.notte` per ogni 17:00 attraversata.
* Notizie: ordine riempito entro 5 minuti da 8:30, 10:00, 14:00 di New York, 7:00 o 12:00 di Londra, 14:15 di Francoforte: differenza e scarto per 3.
* Lira turca: chi compra USDTRY o EURTRY riporta anche il conto con 20 punti di interesse in più.
* Serie dell'esame: netto del conto per ogni giorno di `calendario()`, posizioni valutate alle 17:00 di New York.

## Il conto a mente
* Conteggio sulle 28: circa 380 operazioni l'anno con 1 ora, 220 con 2 ore, **110 con 4 ore**. Protezione tipica a 4 ore 0,28% del prezzo: quota quasi sempre 1.
* Spesa per operazione circa 0,035% (differenza, scarto, uno o due giorni di interessi): 0,035 × 110 = **3,9% l'anno**.
* Gli autori non pubblicano un guadagno medio. Ipotesi dichiarata: 0,2 volte il rischio per operazione = 0,056% lordo, 6,2% l'anno, **netto circa 2,3%**. Probabilità di passare: circa 7%.
* Come può chiudere ogni anno in guadagno: obiettivo vicino e molte vincite piccole in tutte le tendenze forti delle 28 coppie, senza dipendere da un movimento grande.

## L'esame
`ricerca/esame.py`, versione C, 2016-2024: netto positivo dopo tutte le spese; nessun anno in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando le tre versioni. A e B si riportano e non decidono. Accanto: 7/10/2016, 3/1/2019, 5/8/2024 (il 15/1/2015 è fuori dai dati); quota da una sola valuta; differenza doppia. Coppia da sola: probabilità contando tutte le 48 per le tre versioni.

## 2025-2026
Solo dopo esame e PASS del revisore, stesso codice, una volta: netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; guadagno lordo sotto le spese; risultato che dipende da una valuta; positivo solo in una versione non fissata.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **Coppia da sola**: l'esame di ogni coppia si fa sulla versione fissata; `sharpe_versioni` = gli Sharpe di tutte le 48 coppie nelle tre versioni (144 numeri). Le altre durate di candela si riportano coppia per coppia, senza decidere.
* `per_coppia.csv`, per tutte e 48 e per ognuna delle tre durate (1, 2 e 4 ore): operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t; per la versione fissata anche probabilità e passa o no. Una coppia senza operazioni si scrive lo stesso.
* Le altre 20 insieme: esame suo sulla versione fissata, le altre due durate accanto.
* La differenza intera si paga una volta sola per giro. Se due modi di contarla danno numeri diversi, vale il più caro e si scrive.
