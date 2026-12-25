# Prova 72 bis: letture scelte, scritte prima di qualunque rendimento (25/12/2026)

## Elenco degli scorpori
1. Date dei moduli della SEC: giorno di New York dell'ora di deposito. «10-12B» comprende «10-12B/A»; così «S-1/A» vale come «S-1». La società entra se ha almeno un 10-12B fra 1/7/2015 e 31/12/2023. «Primo 10-12B» = il più vecchio nei dati (dal 2014); «ultimo» = il più recente nei dati (fino al 31/12/2024).
2. «Primo modulo 3/4/5»: il primo della società depositato dal giorno del primo 10-12B in poi, con un simbolo scritto. Più moduli lo stesso giorno: il simbolo più frequente (in parità il primo in ordine alfabetico).
3. Simbolo scritto male: maiuscole, via il prefisso di borsa («NYSE.ACA»), parentesi e punti interrogativi, via «WI» (in attesa di emissione), più simboli nello stesso campo: il primo; «X.YYY» con coda di più lettere: X. «NONE», «NA», «N.A», «TBD» = nessun simbolo (si passa al modulo dopo). Nessun altro aggiustamento a mano.
4. Barre: caricatore ufficiale `barre_alpaca`, «raw» e «all», dal 2015 al 31/12/2024, senza `asof` (il caricatore non lo prevede). I dati di Alpaca cominciano il 4/1/2016: un simbolo con la prima barra quel giorno è scartato (non si sa quando è nato), come ogni simbolo con barre precedenti al giorno 1.
5. Giorno 1: prima barra con volume sopra zero, fra ultimo 10-12B meno 10 e più 120 giorni di calendario. Il modulo del simbolo deve essere depositato entro giorno 1 + 30.
6. I giorni si contano in sedute dello SPY dal giorno 1. Vuoto: fra due barre consecutive del titolo, dal giorno 1 alla prima barra dalla seduta 21 in poi, più di 20 sedute.
7. 25-NSE: si usa l'ultimo depositato dalla società (una società può depositarne per obbligazioni prima di quello delle azioni); scartato se ci sono barre con volume oltre 30 giorni di calendario dopo.
8. Due società con lo stesso simbolo e giorno 1: se ne tiene una (primo 10-12B più vecchio).
9. S-1, 424B1, 424B4: nessuno con giorno di deposito prima del giorno 1 (i dati cominciano nel 2014).

## Copertura
10. Denominatore: società del punto 1 con almeno un 10-K o 10-Q dopo il primo 10-12B. Soglia del 60%: quante di queste hanno simbolo e giorno 1 validi (anche se poi hanno un S-1: per le non valide il giorno 1 non esiste, quindi il filtro S-1 non si può applicare a tutte).
11. Soglia dei 100: lettura più severa, cioè scorpori veri (validi e senza S-1 prima del giorno 1) con giorno 1 nel 2016-2023.
12. Scorpori con 10-12B fino al 2023 e giorno 1 nei primi mesi del 2024: entrano nello sviluppo (la regola limita la data del 10-12B, non l'entrata). Si dice quanti sono.

## Regola e conto
13. Filtri: mediana di (chiusura non aggiustata × volume) delle barre nelle sedute 1..k, almeno 2 milioni; chiusura non aggiustata all'ultima barra fino alla seduta k almeno 3 $.
14. Ordine all'apertura della seduta k+1 (prezzo di apertura della barra, non l'asta); se quel giorno non ha barra, alla prima apertura dopo; se non ce ne sono più, non si compra. Uscita alla chiusura della seduta k+H, con H = 252 (V1: 126) contato dalla seduta k come nella 72 (V0: seduta 273; V2: k = 63, seduta 315; V1: seduta 147). Se l'ultima barra del titolo (dati fino al 31/12/2024) viene prima, si esce a quella chiusura. Posizioni ancora aperte il 31/12/2024: valutate all'ultima chiusura, senza spesa di uscita.
15. Ribilancio nelle sole aperture con un'entrata e chiusure con un'uscita: tutti gli scorpori aperti tornano a `min(tetto, somma/n)` e il resto va in SPY (chi non ha barra in quel momento resta com'è). Spese pagate dal conto prima di fissare i pesi: mai contanti negativi.
16. SPY: prezzi Yahoo già in casa (`giornalieri_yahoo`, dividendi compresi, apertura rettificata); il confronto è lo SPY comprato il 4/1/2016 e tenuto. Il conto parte tutto in SPY alla chiusura del 4/1/2016; spese sullo SPY 0,01% per lato; tassa SEC 20,60 $ per milione venduto (scorpori e SPY). Versione 0,15%: solo la spesa degli scorpori cambia.

## Lettura
17. Criterio del proprietario: rendimento annuo composto più alto e discesa massima non peggiore dello SPY degli stessi giorni (rendimenti totali, non al netto dei contanti).
18. Anni: rendimento composto dell'anno del conto meno quello dello SPY, almeno 6 su 9 positivi. «Ancora positiva»: si rifà il conto senza i 3 scorpori con il guadagno più alto sullo SPY e, da quella serie, si toglie l'anno migliore; la media giornaliera della differenza deve restare positiva (le due cose insieme; separate si riportano).
19. t robusto della differenza giornaliera (conto meno SPY), 20 ritardi.
20. «Probabilità di battere lo SPY, con lo sconto»: `esame` sulla serie delle differenze, con gli Sharpe delle differenze delle 4 versioni e `n_versioni=4` (campo `sconto.probabilita`). Si riportano accanto l'esame intero del conto contro lo SPY oltre i contanti e la probabilità con N = 12.

## Rimescolati
21. Universo: i titoli delle barre in casa `dati/p176d_barre.parquet` (2016-2024, anche usciti), senza i fondi riconosciuti dal nome. Decimo di valore scambiato: mediana delle sedute k-20..k (l'ordine è il giorno dopo), fra tutti i titoli con barra alla seduta k. Candidati: stesso decimo dello scorporo, con gli stessi due filtri (2 milioni e 3 $), con barra il giorno dell'entrata.
22. Stessa entrata e stessa data di uscita dello scorporo vero (anche se uscito prima); se il sostituto smette prima, esce alla sua ultima chiusura. 20 giri, semi 7200-7219; in ogni giro si calcolano le 4 versioni e le condizioni 1-4 della V0.

## Aggiunta dopo il primo lancio (le 4 versioni erano già calcolate; riguarda solo i rimescolati)
23. Se nel decimo dello scorporo nessun titolo passa i due filtri (un caso: MURA nella V2, sotto i 2 milioni nelle sedute 43-63), si sorteggia nel decimo senza filtri, come dice la regola. Il primo lancio si era fermato lì.
