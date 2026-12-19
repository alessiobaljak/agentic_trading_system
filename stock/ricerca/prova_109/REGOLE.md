# Prova 109: i raggruppamenti di azioni (reverse split) venduti allo scoperto e coperti con lo SPY, regole scritte prima del calcolo, 19 dicembre 2026

## Perché
Fonti: Desai e Jain, «Long-run common stock returns following stock splits and reverse splits», *Journal of Business* 1997 (dopo un raggruppamento i rendimenti anormali sono negativi, nell'ordine di molti punti nei 12-36 mesi); Kim, Klein e Rosenfeld, «Return performance surrounding reverse stock splits: Can investors profit?», *Journal of Banking & Finance* 2008 (a memoria, da ricontrollare dal revisore). Idea nostra sul meccanismo: molte società raggruppano le azioni per non essere tolte dalla borsa (prezzo sotto 1 dollaro) e dopo emettono azioni nuove a sconto; chi compra per il prezzo «più alto» paga la diluizione. Chi paga: i compratori che leggono il raggruppamento come ripartenza.
**Cercato nel registro** («raggruppament», «reverse», «frazionament», prove 7, 20, 44, 63, 72, 79): la 20 ignora gli inversi di proposito («gli inversi si ignorano»); la 63 (società zombie), la 79 (avvisi di cancellazione 8-K 3.01) e la 7 (quotazioni nuove) sono vicine ma partono da altri eventi. **Nessuna prova usa il raggruppamento come evento.** Famiglia nuova: «raggruppamenti di azioni».
**Guadagna anche quando lo SPY scende?** Sì: la gamba corta è coperta da SPY lungo (in pari) e i titoli deboli perdono di più nelle discese; il guadagno non dipende dalla direzione della borsa.
Stima nostra, non misura: 10-20% l'anno lordo se regge, ma prestito caro (titoli piccoli), scarto largo e pochi titoli prestabili; probabilità 0,08; **guadagno atteso circa 1,0**.

## Dati e data di uscita
Eventi: Alpaca `https://data.alpaca.markets/v1/corporate-actions` (tipo `reverse_splits`, 2016-01-01 / 2024-12-31; stesso scarico della prova 15, `prova_015/scarica.py`), campi simbolo, data di stacco D (`ex_date`), rapporto vecchio/nuovo. D è nota prima del giorno (annuncio e documenti), e comunque l'ordine parte dopo D. Prezzi: barre giornaliere Alpaca (raw e split) dei simboli degli eventi, più SPY e IWM. Titoli ritirati dalla borsa: se Alpaca non ha le barre, l'evento è «non misurabile» e si conta (**sopravvivenza dichiarata: mancano di più i titoli falliti dopo il raggruppamento, il caso migliore per il corto, quindi l'errore va contro la strategia**).
**Porta di copertura (scritta prima, come nelle prove 70 e 77)**: dopo i filtri sotto servono almeno **200 eventi con prezzi** nel 2016-2024 e almeno 10 per anno; altrimenti la prova si ferma «non misurabile» e si scrive il numero.
Tutto passa da `vault.taglia`: nessun dato dal 2 gennaio 2025.

## Segnale, filtri, tempi
Evento valido se: rapporto di raggruppamento di almeno 1 a 2; prezzo di chiusura del giorno D+1 almeno **2 dollari**; valore medio scambiato negli ultimi 20 giorni prima di D almeno **500.000 dollari** al giorno (si può vendere allo scoperto una posizione piccola: 2.500 dollari). Entrata (vendita del titolo e acquisto dello stesso valore di SPY o IWM) **alla chiusura del giorno D+1**; uscita alla chiusura del giorno D+1+H (H in giorni di borsa). Capitale: ogni evento 5% del conto per gamba, al massimo 20 eventi aperti insieme (gli eventi in più, in ordine di D, si saltano e si contano); il resto in contanti (tasso a 3 mesi, come l'esame).

## Varianti (7, tutte e sole queste)
1. Corto, H = 63, coperto con SPY.
2. Corto, H = 21, coperto con SPY.
3. Corto, H = 126, coperto con SPY.
4. Come la 1, coperto con IWM.
5. Come la 1, solo raggruppamenti di almeno 1 a 10.
6. Come la 1, solo titoli con rendimento negativo di almeno 50% nei 126 giorni prima di D (in difficoltà).
7. **Controllo a caso**: gli stessi simboli della V1, data di entrata spostata a caso (seme 109) di 250-750 giorni di borsa, corto a 63 giorni coperto con SPY (misura se conta il momento dopo il raggruppamento o solo l'essere titoli deboli).
Accanto, senza giudicare: lungo invece di corto (V1 al contrario); numero di eventi per anno e quota saltata; rendimento medio per evento lordo e netto; correlazione con SPY e IWM; anni 2018, 2020, 2022.

## Costi
Commissione 0,05% a mercato per lato (0,02% a limite). Scarto per fascia di valore scambiato (media 20 giorni): da 5 milioni di dollari in su 0,10% per lato; da 0,5 a 5 milioni 0,25% per lato; SPY e IWM 0,01%. Tassa sulle vendite 0,00206%. **Prestito del lato venduto 20% l'anno** (titoli piccoli, caro per prudenza) per giorno di calendario. Sensibilità, non contata come variante: prestito 8% e 40%; scarti più 0,10; un terzo degli eventi non prestabile (seme 109).

## Esame
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024; t robusto da 3 (settimane efficaci); probabilità non fortuna con sconto (N = 7; accanto N = 7 + vicine 20, 63 e 79, e N = tutte) almeno 0,80; ogni anno positivo; batte lo SPY tenuto con probabilità almeno 0,80. Promozione: Sharpe oltre i contanti più alto dello SPY (0,73) nel 2016-2024 e nel 2025-2026 (0,46), rendimento positivo in entrambi; il 2025-2026 si apre una volta sola per chi passa (`stock/ricerca/vault.py`).
**Non passa** se: sotto la porta di copertura (non misurabile, non è una bocciatura dell'idea); un anno non positivo; t robusto sotto 3; V1 sotto il 95° percentile del controllo (V7); il guadagno sparisce con il prestito al 40% (si scrive, la candidata non cade solo per questo ma il revisore lo vede); più del 40% degli eventi saltati per il tetto dei 20.

## Cosa si consegna
`scarica.py` (eventi e barre), `prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (7 righe), test: D e il prezzo del filtro usano solo dati fino a D+1; nessun evento con entrata prima di D+1; seme 109; nessun dato dal 2025; il tetto di 20 non guarda i risultati.
