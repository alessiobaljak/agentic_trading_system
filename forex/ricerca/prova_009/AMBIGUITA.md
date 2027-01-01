# Prova 009: letture chiuse prima di ogni rendimento (2027-01-01 12:09 UTC)

Vale sempre: le ultime due sezioni delle regole («Chiuso prima del calcolo», «Tutte le 48 coppie») prevalgono su quello che sta sopra.

## Versioni e gruppi
1. Versione A (fissata): soglie in proporzione all'ampiezza (0,35 / 0,14 / 0,28 / 0,56). La protezione che segue sta a 0,28 ampiezze (la protezione stessa, come i 20 pip del libro). La versione B ha le stesse soglie, obiettivo unico a 0,56 e nessuna protezione che segue. La versione C è la regola in pip solo su GBPUSD.
2. A si calcola sulle 48 coppie; B sulle 28 (gruppo che decide); C su GBPUSD. Nella probabilità del gruppo delle 28 si contano gli Sharpe delle tre versioni: A sulle 28, B sulle 28, C.
3. Gruppo delle altre 20: «esame suo», versione A. Si scrive la probabilità con la sola sua serie e anche contando pure le tre versioni; passa solo se passa in tutti e due i modi.
4. Coppia da sola: probabilità con gli Sharpe delle 48 coppie.
5. Gruppo = media giorno per giorno delle serie delle coppie (ognuna col suo conto, rischio 0,5%, tetto 4 volte).

## Segnale
6. Ampiezza: massimo meno minimo fra le 01:00 e le 12:00 di New York, media degli ultimi 14 giorni feriali PRIMA di quello (oggi escluso) che hanno almeno 300 minuti in quella fascia. I primi 14 giorni del 2016 non si scambiano.
7. Fascia: minuti che iniziano fra 01:00 e 01:59 (almeno 45); poi 02:00-10:59 (almeno 300). La regola sui 300 minuti guarda il resto della giornata: è scritta così e si segue; si contano i giorni saltati.
8. Finta: massimo (o minimo) del prezzo del file strettamente oltre la soglia, in un minuto fra 02:00 e 10:59. L'ordine vale dal minuto dopo, fino alle 10:59 compreso. Se ci sono tutte e due le finte, restano due ordini e vale il primo che scatta; se scattano nello stesso minuto, quello col livello più vicino all'apertura del minuto.
9. Se al momento di piazzare l'ordine il prezzo è già oltre il livello, si esegue all'apertura del minuto (peggiore del livello).

## Uscite
10. Protezione e obiettivo si misurano dal prezzo d'entrata davvero pagato o ricevuto (differenza e scarto compresi).
11. Nel minuto d'entrata conta solo la protezione. Se è toccata, si esce al livello, o al prezzo di mercato del momento dell'entrata se è già peggiore del livello (coppie con protezione più stretta della differenza): mai un riempimento migliore del mercato.
12. Obiettivo (ordine a limite): eseguito solo se il prezzo dal lato giusto passa oltre il livello di almeno una differenza; riempito al livello, mai meglio.
13. Protezione che segue: parte solo dopo la chiusura della metà; si aggiorna alla fine delle candele di 15 minuti dell'orologio (:00, :15, :30, :45); prezzo migliore raggiunto dall'entrata in poi (dal lato dell'uscita: vendita per chi ha comprato, acquisto per chi ha venduto); mai peggiore di quella di partenza. Fino al primo aggiornamento resta quella di partenza.
14. Chiusura: all'apertura del primo minuto dalle 12:00 di New York in poi. Se manca e si finisce oltre le 17:00, si contano le notti con spese.notte.

## Quote e valuta
15. Valore della posizione = min(0,005 x prezzo d'entrata / distanza della protezione; 4) volte il conto della coppia.
16. Guadagno in dollari con il cambio del giorno prima, lo stesso per entrata e uscita (dentro la giornata): in frazione del valore resta il rendimento del prezzo.

## Dove sta ogni spesa di forex/README.md
17. Differenza fra acquisto e vendita (ricarico 0,01% compreso): spese.differenza al minuto dell'ordine d'acquisto (chi compra paga prezzo x (1+differenza), chi vende riceve il prezzo): una intera per giro, dentro i prezzi, come in «Chiuso prima del calcolo» (prevale sulla divisione a metà).
18. Scarto: spese.scarto su ogni ordine a stop o a mercato (entrata, protezione, chiusura delle 12:00); non sull'obiettivo.
19. Notizie forti: 2 differenze e 2 scarti in più a ogni ordine (obiettivo compreso, per prudenza) eseguito nei primi 5 minuti dopo 07:00 e 09:30 di Londra, 08:30 e 10:00 di New York, tutti i giorni. Le riunioni di banca centrale e i dati di altri paesi non sono nell'elenco congelato delle regole: accanto, senza decidere, un conto con la spesa per 3 anche dopo le 12:00 di Londra e le 13:45 e 14:15 di Francoforte.
20. Interessi della notte: spese.notte, solo nel caso del punto 14. Lira turca (interesse più alto di 20 punti per chi vende lire): riguarda solo quelle eventuali notti.
21. Ordini in attesa: punti 9, 11, 12; protezione e obiettivo nello stesso minuto: vale la protezione. Se il minuto apre oltre la protezione si esce all'apertura.
22. Ricarico dell'intermediario: già dentro spese.differenza. Nessun'altra commissione. Interessi sui contanti fermi: non contati.
23. Accanto: differenza doppia = differenza x 2 in tutto il calcolo (entrate, uscite, soglia dell'obiettivo).

## Giorni
24. Calendario comune (dati.calendario): feriali senza 25 dicembre e 1° gennaio; un'operazione in quei giorni si somma al giorno dopo.
