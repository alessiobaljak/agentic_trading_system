# Prova 39: letture delle regole, scritte prima del calcolo (13 dicembre 2026)

Nessuna di queste cambia le regole: sono scelte dove le regole tacciono. Per ognuna, dopo il calcolo, si misura se cambia l'esito (punto 16).

1. **`varianti.csv` di prova_039 non esiste.** Le 486 varianti sono quelle dei cinque file d'origine (4: 3, 6: 3, 18: 111, 21: 252, 31: 117 = 486).
   Il registro di prova_039 si crea al lancio, in sola aggiunta: una riga per variante e per modo (stima, costo misurato).
2. **Commit delle regole (465aaae)**: non verificabile da me (il comando sulla storia di git è bloccato per l'area azioni). Si prende il commit dal brief.
3. **Finestre del file dei costi**: chiusura = colonna `15:59:50`, apertura = colonna `10:00:00` (la prova 30 stessa chiede se va segnata come apertura; qui sì).
   Valore = media delle 9 righe annuali della fascia, colonna `costo_per_lato` (mezzo scarto + dimensione 10.000 $). Tassa SEC, prestito e resto restano come nelle regole di ogni prova.
4. **Fascia di ogni titolo (prove 4, 6, 18)**: posto nell'elenco `universo_mensile(500)` del mese del giorno dello scambio (è il posto per scambi del mese prima,
   come nella prova 30): 0-24 = «rango 1-25», 25-99 = «26-100», 100-249 = «101-250», 250-499 = «251-500». Un titolo non nell'elenco di quel mese (per esempio uno che esce)
   paga il valore di 251-500 (nessun moltiplicatore: il 1,5 è solo per la prova 21). Si conta quante volte succede.
5. **Prova 31**: l'universo è per valore di borsa; la fascia è il suo posto (`rango` di `universo.npz`, 0-499), perché un posto per scambi non è definito nel suo pannello.
   Fuori dall'elenco: come al punto 4. I punteggi delle combinazioni (parte B) non dipendono dai costi: si riusano quelli in `prova_031/risultati/cache` (sola lettura).
6. **Prova 21**: titoli dal 501° in giù: un solo valore per le tre fasce di costo = valore di 251-500 alla chiusura × 1,5. Il costo della gamba SPY (0,01%) e la tassa SEC non cambiano
   (lo SPY non è una delle fasce misurate; la regola cambia «il costo per lato» dei titoli). Sensibilità dopo: SPY a 0,0152% (primi 25 alla chiusura).
7. **Prova 4**: tutti gli ordini sono all'apertura del lunedì (entrata e uscita): colonna apertura. Stima di controllo = 0,01% prime 100 per scambi a 60 giorni e 0,025% altre (come il codice).
8. **Prova 6**: entrata all'asta di chiusura del giorno prima, uscita all'apertura: per titolo costo = chiusura + apertura della sua fascia (nella stima: 2 × la metà-costo).
   La «stima» è la riga «metà costi (verdetto)»; con costo misurato si rifanno le tre righe di costo: «misurati» sostituisce «metà» (la riga «costi pieni» e «senza costi» restano quelle di prima, non si riportano).
9. **Rendimento di confronto e verdetto di ogni prova**: quello del suo codice d'origine (prova 4: passa se non ci sono motivi, compresi beta e probabilità contro lo SPY; prova 6: `passa_tutto`;
   prove 18, 21, 31: `candidata` con lo sconto della propria prova; prova 21 anche le sue sensibilità). «Cambia esito» = passa/non passa o candidata/non candidata.
10. **Sconto con N = 486**: per ogni variante la probabilità con N = 486 e la dispersione V degli Sharpe delle 486 varianti con costo misurato (formula di `prova_018/conto.py`); una variante è «candidata a 486» se
    passa tutti i controlli della sua prova (esame, beta, SPY) e la probabilità a N = 486 è almeno 0,80. Le prove 4 e 6 non hanno sconto d'origine: il solo verdetto d'origine più quello a 486.
11. **Controllo con la stima**: stesso codice con i costi d'origine; si confronta lo Sharpe a precisione piena con quello salvato nei risultati d'origine (`risultati/*.json`; per la prova 4 il secondo lancio, quello valido).
12. **Registro d'origine della prova 4**: ha 6 righe (primo lancio con errore nella classe di costo, secondo valido): vale il secondo, come scrive la nota.
13. **Modo di riuso del codice**: i file d'origine non si toccano. Il motore comune (`prova_018/fabbrica.simula`) viene sostituito in memoria da una copia identica che accetta una matrice di costo per titolo e giorno
    (senza matrice: identica); per la prova 21 si imposta `motore.LATI` in memoria. Le prove 4 e 6 si copiano in `prova_039/prove_4_6.py` cambiando solo il costo.
14. **Ordine dei lanci in parallelo**: più processi (uno per prova) con seme fisso; i file di risultati d'origine non si scrivono, i registri d'origine nemmeno.
15. **Sconti d'origine e N = 486 per la 31**: la prova 31 conta già N = 234 con le Sharpe «vecchie» (prove 18 e 29): resta com'è (lette dai loro file d'origine).
16. **Quali ambiguità possono cambiare l'esito**: 3 (apertura/chiusura), 4-5 (fascia dei titoli fuori elenco), 6 (SPY e moltiplicatore 1,5). Dopo il calcolo si rifanno le sole varianti vicine alla soglia con l'altra lettura;
    se una cambia un esito, si scrive nel rapporto e non si sceglie.
