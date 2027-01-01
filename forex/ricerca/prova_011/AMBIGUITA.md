# Prova 011: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 12:09 UTC. Regole salvate in git (commit 1a67284f), senza modifiche in sospeso. Dove la parte finale delle regole dice una cosa diversa da sopra, vale la parte finale.

## Dati e tempi
1. Orari calcolati con l'ora di Londra e di New York (ora legale di ciascuna); i file sono in ora di Greenwich. Solo 2016-2024.
2. Giorno valido per l'ampiezza: giorno feriale con almeno 60 minuti di prezzi fra le 07:00 e le 21:00 di Londra. "14 giorni precedenti": i 14 giorni di calendario() prima del giorno; servono almeno 10 validi; media dei soli validi.
3. Primo prezzo P: apertura del primo minuto con inizio fra 07:00 e 07:15 compresi. Gli ordini valgono da quello stesso minuto.
4. Si scambia in ogni giorno feriale che ha P; un'operazione in un giorno fuori da calendario() si somma al giorno di calendario dopo.
5. Passo della cifra tonda deciso ogni giorno su P: 1,00 da 50 in su, 0,10 da 5 (compreso) a 50, 0,01 sotto 5; versione B metà. "Sopra" e "sotto" in senso stretto.

## Esecuzioni
6. Ordini a limite eseguibili nei minuti che iniziano prima delle 15:00. Uscita di fine giornata: apertura del primo minuto dalle 16:00 in poi (anche di un altro giorno se manca).
7. Se l'uscita cade dopo le 17:00 di New York (solo per buchi nei dati), si contano gli interessi delle notti passate (spese.notte); il guadagno va al giorno dell'uscita. Quei casi si contano. La posizione non occupa i tetti dei giorni dopo.
8. Stessa minuto con i due livelli passati e nessuna posizione: si prende quello più vicino all'apertura del minuto, l'altro è annullato. Il minuto di uscita conta ancora come "posizione aperta" (per l'altro livello e per i tetti).
9. Esecuzione saltata per il tetto: quel livello è consumato per il giorno, l'altro resta.
10. Protezione: se l'apertura del minuto è già oltre (anche nel minuto di entrata), si esce all'apertura (prezzo peggiore).
11. Versione C: candele di 15 minuti 07:00-15:00 sul prezzo del file (vendita). Segnale se la candela arriva al livello e chiude dalla parte di partenza (alto: massimo >= livello e chiusura < livello; basso: minimo <= livello e chiusura > livello), senza condizioni sull'apertura. Entrata all'apertura del primo minuto dopo la candela, entro 5 minuti, altrimenti segnale perso. La distanza di protezione si misura dal prezzo di entrata (senza scarto); se non è positiva non si entra. Il livello toccato (sul prezzo di vendita) mentre c'è una posizione è annullato. Due segnali nello stesso minuto: il livello più vicino all'apertura della candela.

## Quote, tetti, serie
12. Posizione 0,3 del conto (gruppi); 1 volta il conto (coppia da sola). Tetti dentro ogni gruppo. Massimo 4,8 volte, sotto il limite di 5.
13. Conversione in dollari: con il cambio del giorno prima sia all'entrata sia all'uscita, quindi per un'operazione in giornata il guadagno è la frazione del prezzo.
14. serie_coppie_A.csv.gz e per_coppia.csv: ogni coppia da sola con posizione 1 volta il conto.
15. Probabilità: gruppo delle 28, le tre versioni A, B, C; gruppo delle 20, la sola A (la sola provata su quel gruppo); coppia da sola, i 48 Sharpe.
16. "Guadagno prima delle spese": netto più differenza contata, scarti e supplementi (interessi a parte). "Quota riuscita": operazioni con netto positivo; accanto obiettivo diviso (obiettivo più protezione).
17. Differenza doppia: la versione A con la tabella delle differenze per 2 (anche nella condizione di esecuzione). Non è una versione in più; si registra come riga "accanto".

## Dove sta ogni spesa di forex/README.md (motore.py)
* Differenza: spese.differenza minuto per minuto, una volta per giro, dentro i prezzi (il comprato paga al momento dell'acquisto, il venduto al riacquisto; negli ordini a limite anche nella condizione di esecuzione).
* Ricarico dell'intermediario: già dentro spese.differenza.
* Scarto: spese.scarto su ogni ordine a mercato e a stop (protezione, fine giornata, entrata della versione C).
* Notizie e salti: le regole fissano le finestre (primi 5 minuti dopo 07:00, 09:30, 12:00 di Londra e 08:30, 10:00 di New York): si aggiungono 2 differenze e 2 scarti all'ordine eseguito. Non si usa un calendario delle notizie.
* Interessi della notte: spese.notte, solo nel caso 7.
* Lira turca, interesse più alto di 20 punti: si applica solo alle notti del caso 7 su chi è venduto in lire; si riporta se ce ne sono.
* Ordini in attesa: limite eseguito solo oltre il livello di una differenza; stop al livello più scarto o all'apertura se saltato; stop e obiettivo nello stesso minuto: vale lo stop.
* Leva al massimo 5: punto 12; si riporta il massimo raggiunto. Conto 10.000 $: i risultati sono in frazione del conto, composti.
* Interessi sui contanti fermi: non si contano.
