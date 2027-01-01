# Prova 347: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 14:28 (ora universale), senza aver calcolato nessun rendimento. Aggiunte successive: in fondo, con l'ora.

## Coppia
1. Moduli: depositati strettamente prima del giorno del segnale t; quota, uscita e 730 giorni come in `conta.py` (il codice del conteggio scritto nelle regole).
2. Numero di azioni della madre: `azioni_frontespizio.parquet`, ultimo `depositato` strettamente prima di t, sopra 1 milione. Nessuna correzione per frazionamenti fra il deposito e t (regole: prezzi grezzi del giorno).
3. Serie di una società con più titoli: a ogni t quella con la mediana a 20 sedute degli scambi più alta (nota a t); i rendimenti si calcolano sempre dentro la stessa serie. Serie valide solo nei giorni del legame.
4. Titoli di prova della borsa (CBX, IGZ, ZBZX, IBO fino al 2018) fuori. Fondi registrati (società che depositano N-CSR alla SEC), madre o figlia, fuori: `stock/README.md` vieta di venderli allo scoperto.
5. Madri finanziarie: codice SIC 6000-6299 di oggi (`submissions`). Senza codice: la madre resta.

## Segnale
6. v di ogni giorno dentro la finestra di 60 sedute, come in `conta.py`; e5 usa v del giorno t. SPY: `Adj Close` di `SPY.csv`. Prezzi delle azioni `c_a` passati da `correggi()`.
7. «Caso» (anche per il minimo di 200): segnale su una coppia che, secondo la propria posizione teorica (uscita per recupero o 10 sedute), è libera; contato prima del limite di 4 posizioni; i casi saltati (regola 201, prezzo mancante, titolo escluso) non contano. Si riporta anche quante posizioni si aprono davvero e il conteggio alla maniera di `conta.py` (blocco fisso di 10 sedute).

## Entrata, uscita, quote
8. Prezzo d'asta ufficiale di Alpaca (`v2/stocks/auctions`); se manca, l'apertura della barra giornaliera (si conta). Prezzo corretto = asta grezza per `c_a`/`c_r` dello stesso giorno.
9. Quote intere decise alla chiusura di t (conto e prezzi di chiusura di t), anche per chi compra. Se la parte in figlia dà zero quote, tutto il 25% della copertura va sullo SPY. Se con una nuova posizione comprato più venduto supera il 200% del conto, la nuova si rimpicciolisce.
10. Le gambe in SPY di posizioni diverse non si compensano fra loro.
11. Recupero: rendimento dall'asta d'entrata alla chiusura x della madre meno [v × figlia + (1 − v) × SPY], v fissato al segnale; si esce se ha segno opposto a e5 ed è almeno |e5|/2. Alla chiusura della decima seduta si esce comunque. Uscita all'asta d'apertura dopo.
12. Coppia libera per un segnale alla chiusura del giorno dell'uscita o dopo. Più coppie con la stessa madre possono essere aperte insieme.
13. Titolo che sparisce (la serie finisce): tutta la posizione all'ultima chiusura. Un giorno senza barra su una gamba nel giorno d'uscita: si esce alla prima apertura in cui ci sono tutte. A fine 2024 si chiude all'ultima chiusura.
14. Regola 201: per ogni gamba venduta (anche SPY) il caso si salta se in t il minimo è stato 10% o più sotto la chiusura di t−1, o se l'asta di t+1 è 10% o più sotto la chiusura di t.

## Spese (dove sta ciascuna, in `conto.py`)
15. Commissione Alpaca 0. Tassa SEC 20,60 $ per milione venduto e FINRA 0,000166 $ per azione (massimo 8,30) sulle vendite; 0,0043 $ per azione per lato: funzione `spese`.
16. Scarto 0 nelle aste (0,05% per lato solo nella riga «accanto»): funzione `spese`.
17. Dividendi: incassati dai lunghi e pagati dai corti dentro il prezzo corretto (`c_a`).
18. Prestito 3% l'anno su 360 sul valore dei corti di ogni notte (accanto 0% e 15%); debito 6,75% l'anno su 360 sui comprati oltre il conto, senza compensare col ricavato dei corti (accanto, compensato); margine e chiusura forzata come in `stock/README.md`: ciclo giornaliero di `gira`.
19. Interessi sui contanti: accreditati ogni seduta al tasso di `contanti.py` su (conto − valore comprato), se positivo. L'esame toglie lo stesso tasso su tutto il conto, come sempre.
20. Nessuna operazione volontaria (100 $ di adesione): non si aderisce a niente. La regola di ribilancio mensile non serve (posizioni di al massimo 10 sedute).

## Versioni e lettura
21. B: comunicato 8-K o 8-K/A con voce 1.01, 2.01 o 2.02 di madre o figlia accettato fra t−7 giorni di calendario e le 16 di New York di t (`p184/depositi.parquet`); società che nel file mancano: il caso resta e si conta.
22. C: w non tagliato almeno 0,5 il giorno del segnale.
23. Rimescolato: ogni caso della A va su un giorno valido (filtri della coppia veri) preso a caso fra il 2016 e il 2024 della stessa coppia, stesso verso, stessa durata in sedute, v di quel giorno, senza sovrapporsi nella coppia; priorità con lo |z| originale; stesse spese e regola 201. Seme 347.
24. Le due probabilità: lo Sharpe sopra quello dello SPY (`probabilita_di_battere_lo_spy`, giorni efficaci mai sopra i giorni veri nella riga accanto) e l'esame della serie differenza con `sharpe_versioni` delle differenze e `n_versioni=3`.
25. Titoli «non facili oggi» (riga accanto): il caso si salta se il titolo venduto non è segnato facile in `titoli_alpaca.csv`, compresi quelli che non ci sono; accanto anche la lettura che salta solo quelli segnati non facili.
26. SPY di confronto: chiusura su chiusura con dividendi (`SPY.csv`), dal 5 gennaio 2016 al 31 dicembre 2024, anche i mesi iniziali in cui la strategia aspetta i dati.

## Aggiunte dopo la prima corsa
27. (14:42, dopo aver visto i risultati della prima corsa) Correzione di un errore di dati, non di una regola: tre serie (AM, SPB, WES prima del 2018-2019) hanno un simbolo che oggi è di un'altra società, e senza `asof` Alpaca dava aste e minimi di quella. Il controllo previsto da `stock/README.md` (la chiusura deve tornare) lo ha trovato. Richieste di nuovo con `asof` (`scarica_correzioni.py`); dove la chiusura di Alpaca dista oltre il 10% da quella di casa non si usano né asta né minimo. I risultati della prima corsa restano in `varianti.csv` e sono superati.
