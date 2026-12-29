# Prova 216: letture scelte

## Scritte il 29 dicembre 2026 (ora UTC nel file `risultati/ora_letture.txt`), prima di ogni prezzo e rendimento
1. **Ricerca.** «reverse stock split», mese per mese 2016-2024, moduli SC 13E3, DEF 14A, PRE 14A, 8-K. I quattro abbinamenti delle regole («fractional», «cash», «odd lot», «reverse/forward») danno decine di migliaia di documenti; la scelta di quali scaricare è scritta al punto 14.
2. **Prezzo e soglia definitivi** = scritti come numeri decisi (prezzo unico, non in bianco, non una media futura; soglia unica o intervallo dichiarato). Vale il primo deposito così, di qualunque dei moduli cercati, anche PRE 14A o SC 13E3.
3. **Quotato** = il documento (o la copertina della società in quel periodo) indica azioni ordinarie o ADS su NYSE, Nasdaq o NYSE American. Fuori dal listino (OTC) si esclude.
4. **Intermediario.** Si esclude solo se il documento dice che le azioni tenute presso un intermediario non sono pagate; «dipende dall'intermediario» o «trattate allo stesso modo» resta dentro (e si annota).
5. **Entrata.** Chiusura della prima seduta la cui chiusura viene almeno un'ora dopo l'accettazione (accettato entro le 15:00 di New York in giorno di borsa: stesso giorno). Premio = prezzo fisso / chiusura grezza - 1, >= 3% (V1) o 8% (V2). Poi ogni chiusura fino a 2 sedute prima dell'efficacia (o fino all'annuncio di annullamento).
6. **Efficacia** = prima seduta in cui il titolo tratta dopo il raggruppamento (o la data di efficacia scritta dalla società, portata alla seduta). Quel giorno si incassa il prezzo fisso, senza spese di vendita; 10 sedute a zero; alla chiusura della decima i soldi tornano in SPY.
7. **Annullata o non approvata**: vendita alla chiusura della prima seduta dopo il giorno dell'annuncio.
8. **Conto fisso**: quantità = min(soglia - 1, parte intera di 1.000 $ / chiusura); il rendimento di ogni giorno è il guadagno in dollari diviso 10.000, con il resto (10.000 meno il valore impegnato) in SPY. Con il conto da 100.000 $ il tetto è 10.000 $ e si divide per 100.000.
9. **Spese**: 0,0043 $ per azione per lato (anche sullo SPY venduto e ricomprato); 0,10% se la seduta non ha un'asta di chiusura leggibile; sulle vendite tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (massimo 8,30 $). Dividendi in contanti incassati durante il possesso.
10. **Esame**: `esame.py` con contanti=, versioni V1 e V2, n_versioni=2. Le due probabilità: (a) Sharpe di V1 sopra quello dello SPY; (b) serie differenza V1 meno SPY con lo sconto per 2 versioni. Punto 1: rendimento composto e discesa peggiore sull'intero 4 gennaio 2016 - 31 dicembre 2024.
11. **Rimescolato**: il titolo a caso ha, alla seduta prima dell'entrata, prezzo fra 0,5 e 2 volte e scambio medio in dollari (20 sedute) fra 0,5 e 2 volte quello vero; stessa somma in dollari, stessi giorni di entrata e uscita (comprese le 10 sedute a zero), uscita alla chiusura di mercato; rendimento dai prezzi corretti. I titoli a caso si prendono dalle barre giornaliere già scaricate nell'area. Seme 216.
12. **Posizioni aperte** al 31/12/2024: valutate al mercato.
13. **Controllo di git** sul file di regole: non eseguito (l'incarico vieta di leggere la storia di git).

## Aggiunte il 2026-12-29 12:30:16 UTC, dopo la lettura dei documenti e prima di ogni prezzo
14. **Scarico.** Scaricati 6.834 documenti: tutti gli SC 13E3 con «reverse stock split», tutti quelli con «odd lot» e «reverse/forward», e quelli con una frase di soglia («holders of fewer than», «own less than», «cashed out», «cash out» e simili: `scarica.py`). «fractional» e «cash» da soli non sono stati scaricati per intero (decine di migliaia). Controllo dei casi sfuggiti: sei frasi in più, 772 documenti di 575 società mai viste, nessun caso nuovo.
15. **Prima del 2016.** Un caso il cui primo documento è del 2015 è fuori (Kansas City Life, China Housing).
16. **Soglia che cambia dopo il segnale** (solo Parker). Si entra con la soglia nota quel giorno (8-K, 100). Quando la società deposita un intervallo (PRER14A del 21/10/2019, da 5 a 100), alla chiusura della seduta dopo si vende l'eccesso sopra il minimo meno 1 (4 azioni). La lettura opposta (segnale solo sul DEF 14A, con 4 azioni) si riporta accanto come informazione.
17. **Prezzo «almeno»** (media futura, «il maggiore fra X e la media», «valore equo»): non è fisso, fuori.
18. **Efficacia**: se la società scrive un'ora dopo la chiusura, la seduta dopo; se scrive solo il giorno, quel giorno.
19. **Titolo che smette di trattare prima dell'efficacia** (tolto dal listino): si tiene, valutato all'ultima chiusura disponibile, fino al pagamento.

## Dopo i primi rendimenti (2026-12-29 12:38:00 UTC): solo una correzione di programma
20. Il primo avvio si è fermato nel segnale rimescolato: DYSL non è nell'elenco dei titoli di Alpaca. Prezzo e scambio del titolo vero si prendono ora dalle sue barre. Nessuna regola cambiata.
21. **Da sapere:** nessuno dei sette casi è nell'elenco di Alpaca usato per i titoli a caso, quindi a quell'universo mancano società uscite dalla borsa (effetto dei sopravvissuti sul punto 3).
