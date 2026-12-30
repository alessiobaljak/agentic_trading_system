# Prova 220: ambiguità chiuse prima di ogni rendimento

## 2026-12-30 10:54 UTC (prima dello scarico)
Le regole non citano risultati di altre prove né numeri del 2025-2026 (le parenti sono nominate senza numeri): si procede.
1. Ricerca della SEC: frasi `"convertible senior notes" "pricing of"`, moduli 8-K (la ricerca restituisce il corpo e gli allegati), un mese alla volta. Un mese non scaricato per intero ferma la prova.
2. Entrata: ora di accettazione del deposito in ora di New York; entro le 15:45 di una seduta (12:45 nelle mezze sedute: 15 minuti prima della chiusura) si entra quel giorno, altrimenti la seduta dopo.
3. «Chiusura del giorno prima del segnale» e «20 sedute prima»: le sedute prima di quella di entrata (e-1 per il prezzo, da e-20 a e-1 per la mediana degli scambi in dollari).
4. Data del comunicato: la data in testa al comunicato del prezzo; se non c'è, la data della frase che racconta il prezzo fissato; se non c'è, il periodo del modulo (period_ending). «Più di 5 sedute dopo»: fra la data del comunicato e la seduta del deposito.
5. Società: il numero SEC del deposito si porta alla serie di prezzi con la tabella di `legame.py` (le stesse righe che usa `attacca()`), letta al contrario; se la società non è nel legame l'evento si scarta e si conta. Con più serie valide: prima le righe «forte», poi «confermato», poi «simbolo».
6. Fondi chiusi: comprese le società di sviluppo d'impresa (business development company), che per legge sono fondi chiusi.
7. Borsa: si scarta solo se risulta un'altra borsa (elenco di Alpaca = AMEX, o testo «NYSE American/MKT», o fuori borsa); molte società uscite non sono nell'elenco.

## 2026-12-30 11:31 UTC (classificazione e conti, prima di scaricare qualsiasi prezzo)
Controlli dei dati: 108 mesi scaricati per intero; documenti per anno identici al conteggio scritto nelle regole (2022: 162); 1421 depositi tutti con l'ora; `acceptanceDateTime` è UTC (confrontato con la pagina «Accepted» del deposito su 18 casi, scarto zero).

8. Evento: vale anche il primo 8-K che contiene il prezzo fissato senza annunciarlo come «pricing» (modulo di chiusura o di contratto di collocamento), perché il segnale è «il primo 8-K che contiene il prezzo fissato». Data del comunicato = data del contratto di collocamento; se non si ricava, l'evento si scarta. Poi vale la regola delle 5 sedute.
9. Più depositi della stessa società entro 10 sedute dal primo tenuto sono la stessa emissione: conta il primo (ora, data e riacquisto).
10. Riacquisto: è scritto che la società ricompra azioni proprie, anche se solo come uno degli usi possibili dei soldi. Non contano: ricompra di obbligazioni, coperture (capped call), acquisti di azioni fatti da chi ha le vecchie obbligazioni o dalle controparti.
11. Controllo a mano (100 depositi a caso, seme 220, senza prezzi): 6 sbagliati, sotto il limite di 10; le regole di testo sono congelate. Dettaglio in `controllo_100.csv`. In più, i moduli di sola chiusura senza data del contratto (circa 8 su 100) restano fuori per la regola 8.
12. Il conto parte da 10.000 $ (stock/README.md, 30 dicembre), con quote frazionate (solo acquisti).
13. Prezzo d'entrata e d'uscita: asta di chiusura ufficiale di Alpaca (`/v2/stocks/auctions`), riportata sulla serie corretta con il rapporto del giorno; se l'asta manca, la chiusura della barra del giorno. Il conto si valuta ogni giorno alle chiusure delle barre.
14. Costi di stock/README.md e dove stanno (`conto.py`): commissione Alpaca 0; scarto 0 nelle aste; 0,0043 $ per azione per lato su azioni e SPY, con il prezzo non corretto del giorno; tassa SEC 20,60 $ per milione sulle vendite; FINRA 0,000166 $ per azione venduta (il tetto di 8,30 $ non scatta con ordini da circa 1.000 $); dividendi dentro le serie corrette; nessun debito, nessun corto, quindi nessun interesse, prestito o margine. Solo informazione: 0,05% per lato in più sulle azioni.
15. Fondi e borsa: come ai punti 6 e 7.
16. «Senza il 2020-2021»: si tolgono quei giorni dalle due serie (strategia e SPY) e si ricompone il resto.
17. «Evento meno SPY a 5, 10, 20 sedute»: media su tutti gli eventi validi dell'universo di quella versione, senza tetto dei 10 posti, al lordo delle spese. Beta: sulle 250 sedute prima dell'entrata (almeno 60), media sulle posizioni prese.
18. Segnale rimescolato: si rimescolano gli eventi validi di V1; «lontana almeno 20 sedute dai suoi eventi» = da tutti i depositi validi di quella società, anche scartati; la seduta a caso è uniforme fra quelle che passano i filtri; nello stesso giorno l'ordine è casuale; seme 220.
19. Esame: `esame()` sulla serie giornaliera del conto con `contanti=`, confronto SPY, `sharpe_versioni` = i tre Sharpe oltre i contanti, `n_versioni` = 3. Il secondo numero della condizione 2 è la probabilità con lo sconto della serie (strategia meno SPY), con gli Sharpe delle tre serie differenza.

## 2026-12-30 11:41 UTC (trascritte dopo il calcolo; erano già nel codice prima, nessuna è stata cambiata dopo aver visto i numeri)
20. Asta lontana più del 15% dalla chiusura della barra dello stesso giorno: si usa la barra (3 giorni). 
21. Titolo senza più barre prima dell'uscita: si esce all'ultima barra disponibile (3 eventi a 10 sedute nell'universo V3).
22. Nella lettura 3 le sedute a caso usano gli stessi prezzi (asta) del conto vero; un evento senza nessuna seduta ammissibile nel suo anno salta il giro (1 evento).
