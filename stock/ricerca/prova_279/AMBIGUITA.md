# Prova 279: letture scelte prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 04:15 ora universale. A quest'ora non e' stato calcolato nessun rendimento ne' stimato nessun modello: sono stati letti solo le regole,
`stock/README.md`, `contanti.py`, `prova_001/esame.py`, `giudizio.py`, le intestazioni di 14 file e due file di notizie (per tempi e peso).

## Primo passo: ora di pubblicazione, peso, durata
* 12 file a caso (seme 279), `orari_campione.csv`: tutti pubblicati il giorno dopo (D+1) fra le 02:01 e le 03:43 di New York. Si usa l'apertura di D+1.
* I file del 2013 hanno l'intestazione riscritta in blocco (il file 20130401 segna 15 febbraio 2014): non dice niente. Servono solo alla stima, la prima si fa a gennaio 2016.
* File per file: chi ha l'intestazione oltre le 9:00 di New York di D+1 (ritardo vero o riscrittura, non si distingue) vale solo dall'apertura di D+2 (regola prudente delle regole). Si contano.
* Un file: 16-67 MB (media circa 37), 0,5-1,2 s di scarico e 1,0-1,4 s di lettura. Tutto lo scarico: circa 160 GB, meno di 2 ore con due file insieme. Sotto le 12 ore.

## Notizie
1. Riga di un paese: il codice e' il terzo campo di una voce di LOCATIONS. Riga economica: almeno un tema che comincia per `ECON_`. Tono del giorno = somma(tono x NUMARTS) / somma(NUMARTS).
2. Le righe contano per il file in cui stanno, anche se la colonna DATE fosse diversa (si contano). Righe con un numero di colonne sbagliato o NUMARTS/TONE illeggibili: scartate e contate.
3. Gruppo di una seduta S: i file che diventano disponibili a S, cioe' la prima seduta con data >= D+1 (>= D+2 se in ritardo). Di solito lunedi' = venerdi', sabato, domenica; dopo una festa anche il giorno di festa.
   Il tono del gruppo e' pesato sulle somme. Da esso si toglie la media semplice dei toni giornalieri dei 30 file disponibili prima del primo file del gruppo (file di prima del primo, non 30 giorni di calendario).
4. Seduta senza nessun file: nessun segnale, si tiene la posizione. Un file mancante dentro un gruppo di piu' file: si usano gli altri. Paese senza righe in un gruppo: la variabile vale 0 (pari alla media), si conta.
5. File mancante = il server risponde 404; "rotto" = lo zip non si apre: trattato come mancante. Il 3% si conta per anno di calendario (nel 2013 dal 1 aprile).
6. Si legge fino al file del 30 dicembre 2024 (quello del 31 esce nel 2025 e non serve a nessun rendimento).

## Stima
7. Il rendimento della seduta s va dall'apertura di s all'apertura di s+1, con il dividendo se s+1 e' il giorno di stacco, meno i contanti di un giorno (`contanti.py`, data s).
8. Alla mattina di S (l'ordine parte prima dell'apertura) l'apertura di S non si conosce: si stima solo con s <= S-2 (l'ultimo bersaglio chiuso e' quello che finisce all'apertura di S-1).
   "Prima stima con i dati fino al 31/12/2015": il bersaglio del 31/12/2015 si chiude il 4 gennaio 2016 e quindi resta fuori.
9. Prima stima alla prima seduta del 2016, poi ogni 20 sedute. `max_features="sqrt"` (5 variabili su 28; 1 su 2 per A). Scikit-learn, parametri non scritti lasciati ai valori di partenza. B e C usano le stesse previsioni.
10. Previsione "positiva" = sopra +0,01%; "negativa" = sotto -0,01%; in mezzo (estremi compresi) si tiene la posizione. All'inizio comprati.
11. Periodo di giudizio: dalle aperture del 4 gennaio 2016 all'apertura del 31 dicembre 2024 (il rendimento dopo richiederebbe il 2025). Gli anni sono quelli della data d'inizio del rendimento.

## Conto, costi (dove sta ciascuna voce di `stock/README.md`; codice in `calcolo.py`)
12. 10.000 $, quote intere decise sulla chiusura del giorno prima (l'apertura non si conosce quando si manda l'ordine); se l'apertura e' piu' alta e si compra oltre il conto, il debito paga il 6,75% su 360 giorni (funzione `conto`).
13. Il denaro proprio non investito rende i contanti di `contanti.py`; il ricavato della vendita allo scoperto no (quindi allo scoperto rende il valore del conto, non il ricavato).
14. Commissione 0; SEC 20,60 $ per milione venduto su tutto il periodo; FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine; aste: scarto 0 piu' 0,0043 $ per azione per lato (tutto in `conto`, riga delle spese).
    Accanto: scarto 0,02% per lato in piu' (solo informazione).
15. Prestito 3% l'anno sul valore di chiusura delle quote vendute, per i giorni di calendario, su 360 (un po' piu' caro che su 365); accanto prestito 0 (solo informazione, fuori dall'esame).
16. Dividendi di SPY ricavati dal rapporto fra `Adj Close` e `Close` di Yahoo; chi e' comprato li incassa, chi e' venduto li paga, al giorno di stacco.
17. Margine: a ogni chiusura si controlla valore del conto / valore dei corti (minimo 30%, o 5 $ a quota) e 30% sui lunghi; sotto il minimo, chiusura forzata a quella chiusura.
18. Debito con gamba corta, operazioni volontarie, scelta delle societa' da vendere: non si applicano (solo SPY, mai lunghi e corti insieme).
19. Ordine «opg» solo quando il segnale cambia la posizione; fra un cambio e l'altro le quote restano quelle (i dividendi restano in contanti).

## Lettura
20. SPY di confronto: rendimento totale apertura-apertura con dividendi reinvestiti, senza spese.
21. Criterio 1: rendimento composto del conto (totale, contanti compresi) sopra quello dello SPY, e discesa massima del conto non peggiore.
22. Criterio 2: (a) `probabilita_di_battere_lo_spy` di `esame` (strategia e SPY oltre i contanti); (b) la serie differenza strategia meno SPY passata a `esame` con le tre Sharpe delle serie differenza di A, B, C e `n_versioni=3`: la probabilita' con lo sconto.
23. Rimescolato: le posizioni di B (la serie comprati/venduti per seduta) ruotate di k sedute, k a caso fra 60 e N-60, 100 giri, seme 279; stesso conto e stesse spese.
24. Esame intero: `giudizio(esame(B, SPY, contanti, tre Sharpe, 3))`. Accanto: t e probabilita' con giorni efficaci mai sopra i giorni veri, e anni in perdita col guadagno composto del conto meno quello composto dei contanti.
25. `varianti.csv`: una riga per A, B, C; il commit non si scrive (all'incaricato e' vietato leggere la storia di git, quindi non e' verificato nemmeno che le regole siano salvate).
