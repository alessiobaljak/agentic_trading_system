# Prova 016: letture chiuse prima di ogni rendimento

Scritte alle 12:32 UTC del 2027-01-01, prima di eseguire qualsiasi programma sui prezzi. Nessuna cambia la domanda della prova.

## Candele e indicatori
1. Tempo di lavoro: ora di New York più 7 ore (il giorno di scambio comincia alle 00:00 di questo orologio); le candele di N ore partono da lì. Una candela con meno di 15×N minuti non entra nella serie (né negli indicatori né nei conteggi di candele); i suoi minuti restano per ordini e uscite.
2. Media esponenziale di 20 sulle chiusure (peso 2/21), ampiezza media vera e ADX di Wilder (peso 1/14), partenza dal primo valore. «Almeno 100 candele»: il segnale può nascere dalla centesima in poi.
3. «Più alto di 3 candele prima»: ADX della candela del segnale maggiore di quello di 3 candele valide prima.

## Ordine di entrata
4. Vale dalla chiusura del segnale fino alla chiusura della terza candela valida successiva. Il livello (numero del grafico, prezzo di vendita) si confronta con il prezzo d'acquisto per chi compra, di vendita per chi vende; a ogni chiusura può solo avvicinarsi al prezzo (minimo fra il livello e il massimo dell'ultima candela; specchio).
5. La cancellazione per chiusura oltre media meno (più) 1 ampiezza media vera si guarda sulle candele dopo quella del segnale.
6. Livello oltre (o uguale) all'obiettivo: in quella candela l'ordine non può scattare; torna valido se il livello poi scende sotto.
7. Fascia vietata all'entrata: venerdì dalle 16:00 di New York, e ogni giorno dalle 16:55 alle 18:00 (quindi la domenica si può entrare dalle 18:00). Nella fascia l'ordine non si riempie; dopo, se il prezzo è già oltre il livello, si riempie all'apertura del minuto.
8. Buchi dei dati (forex/README.md, «se manca il prezzo dell'entrata non si entra»): se il minuto dello scatto arriva dopo più di 60 minuti senza prezzi (fine settimana a parte) e apre già oltre il livello, l'ordine si annulla. Si contano.
9. Un segnale che nasce mentre c'è un ordine in attesa o una posizione sulla stessa coppia si ignora. Se il gruppo scarta un'entrata per i limiti di leva, quel segnale è perso e la coppia torna libera.

## Uscita
10. Protezione: minimo (massimo) delle candele valide dalla candela del segnale all'ultima chiusa prima del minuto di entrata. Nel minuto di entrata, se toccata, si esce al suo livello.
11. Obiettivo: massimo (minimo) delle 20 candele valide prima di quella del segnale.
12. «Dopo 20 candele»: si esce al primo prezzo dopo la chiusura della ventesima candela valida successiva alla candela dell'entrata.
13. Chiusura finale: ultimo prezzo del giorno di scambio 31/12/2024.

## Quote, serie, cambi
14. Distanza della protezione: |prezzo di riempimento − protezione| / prezzo di riempimento. Conto «quando si apre»: valore alle 17:00 del giorno prima. Limite di 5 volte sulla somma dei valori in dollari; 2 volte sul netto di ogni valuta, dollaro compreso. Entrate nello stesso minuto in ordine alfabetico; una posizione che esce in quel minuto conta ancora come aperta.
15. Cambio in dollari della seconda valuta: chiusura del giorno prima all'entrata, chiusura del giorno all'uscita e alle valutazioni (dati.in_dollari). Valutazione alle 17:00 sul prezzo di vendita. I giorni fuori dal calendario si sommano al giorno dopo.
16. Quota di una sola valuta: somma dei guadagni netti in dollari delle operazioni sulle coppie che la contengono.
17. Le altre 20 insieme: stessi limiti del gruppo, esame con i tre Sharpe delle sue tre durate.

## Spese (dove sta ciascuna voce di forex/README.md)
18. Differenza fra i prezzi (spese.differenza, ricarico di 0,01% compreso): calcolo.py, colonna «sp». Per ogni operazione si prende la più cara fra: metà all'entrata più metà all'uscita, e quella intera del lato che compra (entrata per chi compra, uscita per chi vende). Serve anche a costruire il prezzo d'acquisto di ogni minuto.
19. Scarto (spese.scarto): calcolo.py, colonna «sc», per l'ordine di entrata, per la protezione, per l'uscita a tempo e finale; non per l'obiettivo a limite, che però si esegue solo se superato di uno scarto.
20. Notizie (per 3 differenza e scarto, ordine riempito fra 5 minuti prima e 5 dopo): calcolo.py, funzione «notizie». Orari delle regole (8:30, 10:00, 14:00 di New York; 7:00 e 12:00 di Londra; 14:15 di Francoforte, ogni giorno) più due scritti in forex/README.md, per prudenza: 13:45 di Francoforte il giovedì fino a giugno 2022, 8:15 di New York il primo mercoledì del mese. Il per 3 vale anche per il prezzo d'acquisto di quei minuti.
21. Interessi della notte (spese.notte, margini, notte tripla mercoledì o giovedì): calcolo.py, colonne «int_pag» e «int_inc», una notte per ogni 17:00 attraversata.
22. Ricarico: già dentro spese.differenza. Nessun'altra commissione. Interessi sui contanti fermi: non contati. Singapore: la stima è già in tassi.csv.
23. Lira turca: 20 punti in più su USDTRY ed EURTRY comprate, conto a parte in conto.py.
24. Accanto: differenza doppia = stesse operazioni, una seconda volta la differenza di ognuna.
25. 15/1/2015 fuori dai dati.
