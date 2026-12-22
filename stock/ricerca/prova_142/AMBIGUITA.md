# Prova 142: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte prima di scaricare i prezzi: a questo punto non ho visto nessun prezzo né rendimento di questi fondi per questa prova.

## Dati
1. **Fonte**: Yahoo principale («Adj Close», dividendi dentro; apertura rettificata = Open x AdjClose / Close), come chiede l'incarico
   (trappola 48); Alpaca solo controllo (e prezzo delle 15:45 di V2). Le regole nominano Alpaca per il 2016-2024: vale l'incarico.
2. **Controllo, quando fermarsi** (le regole non danno una soglia numerica): la prova si ferma se la serie principale (Yahoo) ha un salto
   falso, cioè un giorno di frazionamento, o un giorno con scarto fra Yahoo e Alpaca sul rendimento da chiusura a chiusura oltre 5 punti
   (dividendi e frazionamenti rettificati) che risulti un errore di Yahoo; o se mancano giorni. Lo scarto annuo per fondo si scrive e non
   ferma (la differenza nota fra le chiusure dei due fornitori è la trappola 43/48). Si conta anche in quanti giorni il segnale calcolato
   su Alpaca è diverso da quello su Yahoo (solo controllo, nessun rendimento).

## Indicatori e regole
3. RSI di Wilder a 10: primo valore = media semplice delle prime 10 variazioni, poi media con peso 1/10, sulle chiusure rettificate, con
   tutta la storia scaricata (dal 2009 o dalla nascita del fondo). Medie semplici a 200 e 20 giorni, chiusura di oggi compresa.
4. Disuguaglianze strette come scritte (>, <); a parità con la media vale il ramo «altrimenti» (SPY non sopra = ramo 2; TQQQ non sotto =
   TQQQ). Parità di RSI fra SQQQ e TLT: SQQQ.
5. **V6**: «stessa struttura senza leva» = la sostituzione vale dappertutto, segnali e fondi tenuti: RSI e media di QQQ al posto di TQQQ,
   RSI di SPY al posto di SPXL, RSI di PSQ contro TLT; UVXY diventa contanti, TECL XLK.

## Esecuzione e conti
6. Segnale alla chiusura di t; se il fondo cambia, all'apertura di t+1 si vende tutto e si compra il nuovo (la notte è del vecchio, il
   giorno del nuovo). Se non cambia, non si scambia. Costo per lato: 0,02% SPY e QQQ, 0,05% gli altri; tassa SEC 20,60 $ per milione sulle
   vendite. Contanti (V4, V6): tasso dei buoni del Tesoro a 3 mesi, sul denaro tenuto dalla chiusura prima. Mai debito.
7. Un conto continuo dal primo ordine (apertura della prima seduta del 2012); i periodi sono fette di questo conto. **Esame e criterio sul
   2016-2024** («dal 2016», le regole scrivono il 2012-2015 a parte).
8. **V2**: «prezzo delle 15:45» = ultimo scambio prima delle 15:45 (12:45 nei giorni a metà orario, dal calendario di Alpaca), preso
   come chiusura della barra da 15 minuti di Alpaca che comincia 30 minuti prima della chiusura: è lo stesso prezzo dell'ultima barra al
   minuto, con molte meno richieste (le richieste al minuto hanno superato il limite di Alpaca; cambiato prima di ogni calcolo). Prezzo rettificato = AdjClose Yahoo del giorno x (prezzo delle
   15:45 Alpaca, rettificato solo per i frazionamenti / Close Yahoo). Sostituisce la chiusura di oggi in RSI e medie (la storia resta di
   chiusure). Scambio alla chiusura dello stesso giorno, stessi costi (nessuno sconto da asta). V2 esiste solo dal 2016. Se quel giorno
   manca la barra di un fondo, per quel fondo si usa la chiusura del giorno prima (si conta e si scrive).
9. **V3 e V5**: due parti, SPY e la base (V1); si riportano a 50/50 (75/25) all'apertura della prima seduta di ogni mese; fra un mese e
   l'altro i pesi vanno da soli. Costi sugli importi spostati.

## Controllo a caso, confronto, periodo chiuso
10. «Stesse quote di giorni per fondo, a blocchi di 10 giorni spostati a caso»: la sequenza dei fondi scelti da V1 nel 2016-2024 si taglia
    in blocchi di 10 giorni, si rimescola l'ordine dei blocchi (500 volte, seme 142) e si esegue con gli stessi costi. Lo stesso
    rimescolamento si applica alla parte «base» di V3. Si scrive il percentile di V1 e V3 (rendimento annuo, discesa, Sharpe oltre i
    contanti). È informazione, non cambia l'esame.
11. SPY di confronto: comprato e tenuto, dividendi compresi, senza costi. Criterio del proprietario: annuo composto sul conto > SPY e
    discesa massima non peggiore, sugli stessi giorni. Correlazione con le promosse: oltre i contanti, giorni comuni (serie di
    `prova_120/serie.py`, come la 141).
12. **Periodo chiuso** (2/1/2025 - 11/12/2026): si apre solo se **V3** passa il criterio del proprietario sul 2016-2024, anche se non passa
    l'esame (incarico). Si calcola solo V3 (con il suo SPY), conto nuovo all'apertura del 2/1/2025 con il segnale del 31/12/2024, stesso
    codice. Accanto la regola di base di `VAULT.md` (netto positivo, Sharpe almeno metà, discesa non oltre 1,5 volte).
