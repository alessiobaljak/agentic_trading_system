# Prova 022: un programma che impara dalle candele di 4 ore e di 1 ora, su tutte le 48 coppie (in giornata)

Scritta il 1° gennaio 2027 (giro delle 13:35 UTC), prima di ogni calcolo. Nessun rendimento guardato. Richiesta del proprietario:
«candele da 1 ora a 4», «tutti i tipi di pair e monete», «pure day trading». Dove qui non si dice altro valgono le «Scelte fisse» di `forex/README.md`.
Parenti per metodo in un'altra area (nome soltanto): azioni 166 e 196. Domanda diversa: 48 coppie che si dividono le stesse valute, candele di ore, tre piazze nel giorno.

## Perché dovrebbe funzionare
- Nel cambio molti scambiano per necessità e a ore fisse (importatori, coperture, fondi). Lascia movimenti piccoli e ripetuti che dipendono da ora, giorno, movimento appena fatto e forza delle due valute. Chi paga: chi deve scambiare a quell'ora.
- Una figura di candela scelta a mano guarda una cosa sola; un programma le pesa tutte insieme e impara solo dagli anni già passati.
- Contro, detto prima: Neely e Weller, «Intraday technical trading in the foreign exchange market», Journal of International Money and Finance, 2003, non trovano guadagno dopo le spese; Sokolovski (tesi, Università di Città del Capo, 2011, undici cambi a un'ora) trova che servirebbero spese più basse di quelle vere. Probabilità stimata di passare l'esame: 0,07.

## Dati
- Prezzi a un minuto di HistData, 2016-2024 (`dati.minuti`). Per imparare prima del 2016 servono anche **2013, 2014 e 2015**, gratuiti: controllato il 1° gennaio 2027 che la pagina esiste per USDZAR, EURCZK, USDHKD e AUDCHF 2013 (non per tutte le 48). Si scaricano in `forex/ricerca/dati/p022/` con le funzioni di `scarica.py`.
- L'orologio della fonte prima del 2016 **non è mai stato misurato**: si controlla con l'apertura della domenica e i dati delle 8:30 di New York, prima di tutto il resto. Se non torna e non si corregge, ci si ferma.
- Una coppia che non ha gli anni vecchi entra nell'insegnamento da quando i dati ci sono.

## Candele
- Ore di New York, con la sua ora legale, a partire dalle 17:00. Da 4 ore: 17-21, 21-01, 01-05, 05-09, 09-13, 13-17. Da 1 ora: ogni ora piena. Una candela si conosce solo alla sua fine.
- Si scambiano le candele da 4 ore che cominciano alle 21, 1, 5, 9 e 13 (da 1 ora: quelle che cominciano fra le 21 e le 15). Mai la prima dopo le 17: la spesa è larga. Nessuna posizione passa le 17:00 di New York.
- Valgono le candele con almeno 15 minuti presenti per ogni ora.

## Che cosa guarda il programma (tutto noto alla fine della candela prima)
Grandezza di riferimento: media dell'ampiezza delle ultime 30 candele (30 giorni di candele della stessa durata se da 1 ora: 720), chiamata «passo».
1. Per ognuna delle ultime 6 candele: corpo, ombra sopra, ombra sotto, ampiezza, divisi per il passo.
2. Movimento delle ultime 1, 2, 6, 30 e 120 candele diviso per il passo.
3. Posto della chiusura fra minimo e massimo delle ultime 6 e 30 candele; distanza dal massimo e dal minimo del giorno di scambio prima.
4. Per ognuna delle due valute: media dei movimenti (ultime 1 e 6 candele, divisi per il passo) delle altre coppie che la contengono, col segno giusto.
5. Ora di inizio e giorno della settimana (indicatori 0/1).
Obiettivo da prevedere: movimento della candela successiva diviso per il passo, tagliato a ±5.
Ogni esempio si inserisce due volte, una con la coppia rovesciata (segni dei dati con direzione e dell'obiettivo cambiati, ombre scambiate): il programma non può imparare «questa coppia sale sempre».
Nessun prezzo d'acquisto e nessuna tabella delle differenze nel segnale.

## Come impara
- Una sola regressione con freno (detta «di cresta») per tutte le coppie insieme: dati standardizzati con media e scarto del solo periodo di insegnamento, freno pari a 0,01 per il numero degli esempi, si scrive con numpy.
- Si rifà ogni 1° gennaio con tutto ciò che c'è dal 2013 al 31 dicembre prima. Mai un esempio dell'anno che si sta scambiando.
- Soglia: il valore assoluto di previsione superato solo dal 3 per cento degli esempi di insegnamento delle 28 coppie del gruppo.

## Gruppo
Giudicato: le **28 coppie principali e incroci** (`PRINCIPALI + INCROCI`), deciso prima perché sono le meno care. Le altre 20 si calcolano con lo stesso modello e la stessa soglia e si riportano a parte; ogni coppia da sola anche. Una coppia da sola passa solo contando nella probabilità tutte le coppie provate.

## Entrata, uscita, quote
- Si entra al primo prezzo della candela (entro 5 minuti), dal lato della previsione, se supera la soglia. Se alla stessa ora sono più di 4, si prendono le 4 più forti.
- Ogni posizione vale 1 volta il conto; mai più di 4 insieme (leva massima 4). Si scrive l'esposizione massima su ogni valuta.
- Uscita alla fine della candela (quella delle 13 si chiude alle 16:50).
- Protezione a 3 passi dal prezzo d'entrata; per chi ha comprato si guarda sul prezzo di vendita, per chi ha venduto su quello d'acquisto.
- Spese: `spese.differenza` all'ora in cui si compra, `spese.scarto` per ogni ordine, per 3 nei minuti delle notizie. Nessuna notte.

## Versioni (tre; fissata la A)
- **A (fissata)**: candele da 4 ore, tutti i dati sopra.
- **B**: candele da 1 ora, stessi dati.
- **C**: candele da 4 ore, solo i gruppi 1 e 5 (la sola forma delle candele e l'ora).

## Il conto a mente
Il 3 per cento di 28 coppie per 5 candele per 260 giorni è circa 1.100 operazioni l'anno (meno col limite di 4 e per previsioni raccolte alla stessa ora; da contare). Spesa media di un giro circa 0,025% (da `candele_spese.csv`: 0,017% euro-dollaro, più larga sugli incroci). Non c'è uno studio che dica il guadagno: con 0,05% lordo a operazione restano circa 1.100 × 0,025% = 27% l'anno; con 0,025% lordo resta zero. Serve più di 0,025% a operazione.
Come può chiudere ogni anno in guadagno: centinaia di operazioni piccole in ore e coppie diverse, e il modello si aggiorna ogni anno.

## Esame (2016-2024)
Guadagno netto dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla serie della strategia, contando le 3 versioni; `esame.esame`. Si riporta senza decidere: mesi in guadagno su 100, guadagno lordo e netto a operazione, le altre 20 coppie, il conto con differenza doppia, i giorni 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, la perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa esame e revisore)
Stesso codice (il modello continua a rifarsi il 1° gennaio): guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Guadagno lordo a operazione sotto la spesa; guadagno concentrato in una valuta o nelle ore con prezzi mancanti o sbagliati (controllare i minuti presenti all'entrata e all'uscita); un solo anno in perdita; qualunque dato dell'anno scambiato finito nell'insegnamento.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. Accanto all'esame, `mesi_in_guadagno`. I rendimenti delle coppie da sole si scrivono **all'anno**, non sui nove anni.
* **Coppia da sola**: versione A, posizione 1 volta il conto, `sharpe_versioni` = gli Sharpe di tutte le coppie calcolate nelle tre versioni; `per_coppia.csv`.
* I prezzi 2013-2015 sono già scaricati in `forex/ricerca/dati/minuti/` con l'orologio controllato dalla sessione principale (`scarica.controlla_ora`): si leggono con `dati.minuti(coppia, [2013, 2014, 2015])` e servono **solo a insegnare**. Una coppia senza quegli anni entra nell'insegnamento dal 2016.
* Gruppi: le 28 decidono con le tre versioni; le altre 20, versione A, esame loro.
* «Per 3 nei minuti delle notizie»: gli orari di `forex/README.md`. La candela che comincia alle 9 di New York entra alle 9:00, quella delle 13 alle 13:00.
