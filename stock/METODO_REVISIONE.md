# Revisione del metodo delle azioni (12 dicembre 2026, sera)

Il proprietario: «rivedi anche come stai generando le strategie provandole etc, non posso davvero credere che non sei stato in grado di
trovarne manco una valida, questa è la tua missione». Dopo circa 1.700 strategie in 28 prove, nessuna passa. Diagnosi della sessione:

## Cosa abbiamo sbagliato nel modo di cercare
1. **Un segnale alla volta.** Ogni prova ha messo un solo segnale (o una griglia di segnali presi uno per uno) contro un'asticella che
   con lo sconto chiede uno Sharpe di 1,3-1,5. Nessun segnale singolo pubblico ci arriva: i fondi professionali **combinano** decine di
   segnali deboli e poco legati fra loro. Dieci segnali da 0,3 poco correlati possono dare insieme 1 o più. Non l'abbiamo mai fatto (una
   sola «combinazione semplice» nella prova 18, con pesi fissi a mano).
2. **Troppi cambi.** Molte strategie erano positive senza costi (60 su 111 nella prova 18, 68 su 108 nella 22) e negative con i costi:
   abbiamo ricomprato tutto a ogni giro. I professionisti cambiano solo quando il segnale cambia abbastanza (controllo dei cambi).
3. **Costi stimati, non misurati.** 0,02-0,05% per lato sulle 500 azioni più scambiate è una stima prudente; lo scarto vero si può
   misurare dalle quotazioni denaro-lettera di Alpaca. Se è la metà, molte strategie cambiano segno.
4. **Esame con poca potenza su 9 anni** (`ricerca/CONTROLLO_ESAME.md`): una strategia vera con Sharpe 1,0 passa 1 volta su 5. Proposta
   al proprietario in `PROPOSTA_ANNI_NEGATIVI.md` (regola comune: la cambia la sessione custode su sua richiesta).
5. **Niente esposizione neutra per settore e per rischio.** I lati comprati e venduti erano pesi uguali: i corti più volatili hanno
   pesato di più (le discese oltre −100% della prova 21).

## Cosa cambia da oggi
* **Prova 29: la combinazione dei segnali**, imparata solo sul passato e rifatta ogni mese (pesi stimati sugli anni prima, usati sul mese
  dopo), con controllo dei cambi, pesi per rischio, neutrale per settore e per mercato. È una prova sola, con le sue varianti contate.
* **Prova 30: lo scarto vero**: le quotazioni denaro-lettera di Alpaca su un campione di giorni, per sostituire la stima dei costi.
* **Paper (lo decide la sessione, 12 dicembre)**: le quasi-vincenti si seguono ogni giorno in avanti, a tavolino, senza ordini, per
  avere giorni che nessuno ha visto: vigilie di festa (prova 20), prima della Fed (prova 17), rimbalzo della settimana fra azioni (prova 4,
  variante 3), miscela SPY, obbligazioni e oro (prova 28). Non è una promozione: è una misura.
* Le protezioni restano: regole scritte prima, ogni variante registrata, sconto per le prove, revisore, periodo chiuso una volta sola.

## Controllo dei dati (12 dicembre 2026, sera)
* I prezzi di Alpaca coincidono con Yahoo giorno per giorno (AAPL 1,0000, MSFT 0,9993, XOM 0,9963; nessuno spostamento di un giorno).
* La media a pesi uguali del nostro universo segue il fondo a pesi uguali dell'S&P 500 (RSP) con correlazione 0,948, ma in alcuni anni
  si scosta molto (2020: +30,6% contro +12,7%; 2021: +14,2% contro +29,4%; 2022: −19,5% contro −11,6%). **Il nostro universo, scelto
  per scambi in dollari, è pieno di titoli speculativi** (Tesla, titoli dei social, cinesi, a leva di fatto), dove i segnali degli studi
  (fatti sulle società grandi e stabili) si comportano diversamente. Da provare: l'universo per **valore di borsa** (azioni in
  circolazione da EDGAR × prezzo non aggiustato), come negli studi.
