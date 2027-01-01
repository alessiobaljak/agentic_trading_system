# Prova 017: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 12:32 UTC, prima di qualunque calcolo di rendimenti.

## Candele e segnale
1. Ore di New York con l'ora legale; «ora di scambio» = ora di New York + 7 (il giorno comincia a mezzanotte di questa ora). Le candele da 1, 2 e 4 ore partono da lì.
2. Settimana precedente = la settimana di calendario subito prima. Se non ha candele valide, quella settimana non ha segnali.
3. A: media di Wilder delle ampiezze vere (20) sulle candele valide, avviata con la media semplice delle prime 20, presa alla candela prima. L'ampiezza vera usa la chiusura della candela valida precedente, anche attraverso il fine settimana. L'«ampiezza» della candela del segnale è massimo meno minimo.
4. «Finisce non oltre le 13:00»: ora di fine fra le 17:00 del giorno prima e le 13:00 comprese. Il caso «finisce alle 17:00» quindi non capita mai.
5. «Primo segnale della settimana in ciascun verso»: la prima candela che soddisfa tutte le condizioni (ora compresa) consuma il posto, anche se poi non si entra (prezzo in ritardo, protezione già oltre, limiti, posizione aperta). Il segnale doppio consuma tutti e due i versi.

## Entrata, uscita, ordini
6. Entrata al primo minuto che comincia dalla fine della candela in poi; ritardo oltre 30 minuti: niente. Il prezzo d'entrata è quello del lato giusto (comprato: acquisto; venduto: vendita); su questo si misurano «già oltre», distanza, obiettivo e quota.
7. Livello di protezione = estremo dell'ombra (prezzo di vendita dell'archivio) per 1 più o meno lo scarto, letto così com'è sul lato che chiude (comprato: vendita; venduto: acquisto). È la lettura letterale, più stretta per chi è venduto.
8. Stop: toccato quando il prezzo del lato giusto arriva al livello. Se l'apertura del minuto è già oltre, esecuzione all'apertura; altrimenti al livello peggiorato di uno scarto, e in più si sottrae lo scarto dell'ordine a stop (le due frasi delle regole prese tutte e due: la più cara; il conto con uno scarto solo si riporta accanto).
9. Anche il minuto dell'entrata conta per stop e obiettivo. Stop prima dell'obiettivo. L'obiettivo si paga al livello anche se il prezzo salta oltre.
10. 16:00: apertura del primo minuto dalle 16:00 in poi. Se cade dopo le 17:00 si contano le notti e la posizione si valuta alla chiusura di ogni giorno in mezzo.
11. Posizione ancora aperta se esce nello stesso minuto di una nuova entrata (sulla stessa coppia o per i limiti).
12. Limiti: somma e netto per valuta calcolati con le quote (frazioni del conto); il conto non cambia in modo apprezzabile dentro il giorno. Netto per valuta: comprare la coppia è più sulla prima valuta e meno sulla seconda. A pari minuto, ordine alfabetico. «Da sola» = nessun limite fra coppie.
13. Serie del gruppo: somma, giorno per giorno, di quota per netto delle operazioni. Il 25 dicembre e il 1° gennaio si sommano al giorno di calendario dopo.
14. In dollari: dati.guadagno, col cambio in dollari dell'ultimo minuto chiuso prima dell'entrata e prima dell'uscita.

## Spese (dove sta ciascuna)
15. Differenza fra acquisto e vendita, ricarico compreso: spese.differenza al minuto, in motore.py. Per operazione si paga il più caro fra «metà all'entrata più metà all'uscita» e «tutta la differenza del minuto in cui si tocca il prezzo d'acquisto» (entrata per chi compra, uscita per chi vende).
16. Ricarico 0,01% per giro: già dentro spese.differenza.
17. Scarto: spese.scarto per ogni ordine a mercato o a stop (entrata, uscita delle 16:00, stop; obiettivo no) in motore.py. Nella distanza richiesta oltre il livello dell'obiettivo si usa lo scarto del minuto.
18. Notizie e salti: 8:30, 10:00, 14:00 di New York, 7:00 e 12:00 di Londra, 14:15 di Francoforte, più o meno 5 minuti, ogni giorno feriale: differenza e scarto per 3 su ogni minuto della finestra (anche nel passaggio da vendita ad acquisto). In motore.py.
19. Interessi della notte: spese.notte (tassi e margini), solo se si attraversa le 17:00; in motore.py. Lira turca: se capitasse una notte venduta in lire, si riporta anche con 20 punti in più.
20. Differenza doppia: tutto il calcolo rifatto con la differenza per 2 (non è una versione).

## Esame
21. Gruppo delle 28 e gruppo delle 20: sharpe_versioni = i tre del proprio gruppo. Coppie da sole: i 144. Una coppia senza operazioni ha Sharpe 0 e non passa.
22. Anni e casi: «casi insufficienti» se la versione fissata ha meno di 500 operazioni fatte sulle 28.
23. Quota da una sola valuta: guadagno netto delle operazioni delle coppie che contengono la valuta, diviso il totale (ogni operazione conta per due valute).
