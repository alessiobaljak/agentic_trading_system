# Prova 144: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte prima di calcolare qualunque rendimento. Visti fino a qui: la copertura dei simboli (`copertura.py`, rilanciato: stessi numeri),
i nomi dei 50 eventi del controllo a mano, la presenza delle barre.

## Regole del portafoglio
1. **Capitale diviso, nessun accordo saltato.** Si applica alla lettera `peso = min(tetto, quota della gamba / numero di accordi aperti)`:
   entrano tutti gli accordi validi e, oltre `quota / tetto` accordi, il peso di ognuno scende. La 70 aveva in più «oltre L/tetto si saltano i più
   recenti»: le regole della 144 rimandano alla 70 per evento, prezzo inchiodato, ingresso, uscita, scarti e frazionamenti, **non** per il
   capitale diviso, e con quel salto la divisione scritta non avrebbe mai effetto (lettura 10 della 70). Resta un solo accordo aperto per
   simbolo (è lo stesso titolo). La lettura con il salto **non** si calcola: è una domanda aperta.
2. **V3 non ha un tetto scritto**: 10% (come la V2, di cui è la versione a debito).
3. **Ribilancio mensile**: all'apertura della prima seduta di ogni mese (e il primo giorno del conto) le parti in fondi tornano al peso
   scritto del valore del conto (SSO; SSO e SPY nella V4; SPY nella V3). La parte accordi si ribilancia come nella 70: all'apertura in cui
   un accordo entra, e il giorno dopo un'uscita alla chiusura. Il peso è sul valore di tutto il conto, non della gamba.
4. **V5**: la parte in SPY vale `quota della parte accordi − somma dei pesi voluti degli accordi` (mai sotto zero), aggiustata ogni volta
   che si ribilanciano gli accordi e ogni mese.
5. **Contanti**: se positivi rendono il DTB3 del giorno prima / 252 (lo stesso numero che l'esame sottrae); se negativi (debito) costano
   6,75% l'anno su 360 giorni di calendario. Il debito può comparire anche nelle V1, V4, V5 quando la parte in fondi è salita.
6. **Limite di 2 volte il conto**: se a una chiusura la somma dei lunghi supera 2 volte il conto, all'apertura dopo si ribilancia tutto ai
   pesi voluti.
7. **Costi**: accordi 0,05% + 0,02% per lato (scritto nelle regole); SPY 0,02% per lato; SSO 0,05% (non è fra SPY, QQQ, IWM né fra le 100
   azioni più scambiate); nessuna commissione sui fondi (Alpaca); tassa SEC 20,60 $ per milione su ogni vendita in borsa, non sull'incasso.
8. **Uscita** (lettura 13 della 70): «uscito dalla borsa» = ultimo prezzo prima degli ultimi 20 giorni di borsa del periodo, incasso alla
   chiusura di quel giorno senza costo; altrimenti chiusura di `D+6+180` con costo; aperta al 31/12/2024 = valutata a quella chiusura.
9. **Controlli sui prezzi** (a-e) e frazionamento: la funzione della 70, senza cambi. Le barre di Alpaca partono da gennaio 2016, quindi
   il controllo dei 60 giorni di storia scarta gli eventi dei primi tre mesi del 2016 (`copertura.py` li contava coperti).
10. Eventi 2016-2023, conto 2016-2024: nel 2024 la parte accordi si svuota (tenuta massima 180 giorni). È la regola.

## Dati
11. SPY e SSO: Yahoo (apertura e chiusura rettificate), per la trappola 48. Confronto «SPY»: chiusure rettificate, senza costi.
12. Accordi: barre Alpaca `raw` e `all` per simbolo (quelle della 70 se ci sono, altrimenti `prova_144/dati/barre/`). Come trattare una
    serie che non è la società confermata dalle fonti: vedi il punto 15, scritto dopo il confronto dei soli prezzi.
13. «V1 sui soli eventi con simbolo dei fails» = eventi con la colonna `ftd` piena.

## Controllo a mano (passo 2)
14. 50 eventi a caso (`sample(50, random_state=144)`): 48 hanno il nome del tempo che corrisponde al simbolo; 2 (ZNB nel 2018, allora CADC;
    SUNE nel 2021, allora JCS) portano il simbolo di **oggi** della stessa società. Contati nel modo stretto sono 48 su 50 (soglia 48),
    contati per società 50 su 50. In tutti e due i modi la prova prosegue.

## Dopo il confronto dei soli prezzi (`controllo_dati.py`, sempre prima dei rendimenti)
15. Delle 1.294 serie valide nessuna si scosta oltre il 5% dalla chiusura della 134 nel giorno D (2 si scostano appena oltre il 5% dal
    prezzo dei «fails», ma concordano con la 134): nessun trattamento speciale dei simboli riusati. Limite: per i simboli che la 134 non aveva
    scelto, il confronto con la 134 usa le stesse barre Alpaca, quindi lì vale la conferma dei «fails» o del nome.
16. **Società veicolo (SPAC)**: i loro moduli sono gli stessi (`PREM14A`, `DEFM14A`) e il prezzo resta fermo vicino al valore del conto
    vincolato: entrano, perché le regole (come la 70) lasciano decidere al prezzo inchiodato. Non sono accordi di acquisto per contanti; la
    loro quota si scrive nei risultati, senza toglierle.
