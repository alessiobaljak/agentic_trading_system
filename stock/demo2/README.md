# Secondo conto demo: 20-vigilia, 50-VIX9D, 56-incertezza

Decisione del proprietario del 17 dicembre 2026: sul secondo conto demo di Alpaca girano le tre strategie promosse su ETF. Tutte e tre tengono
SPY o zero e decidono per la chiusura. **Nessun ordine è ancora partito**: il codice passa prima dal revisore del percorso degli ordini.

## Cosa fa (`esegui.py`)
A ogni giro, pensato per le **15:40 di New York** dei giorni di borsa:
1. legge orologio (`/v2/clock`), conto, posizioni e l'ultimo prezzo di SPY (feed IEX);
2. calcola il peso di SPY (0 o 1) che ognuna deve avere **alla chiusura di oggi**, con le funzioni del paper e delle prove importate senza
   modifiche (`stock/paper/aggiorna.py`: `linea_20`, `futuri`, `_Periodo`, i dati `_yahoo`, `_cboe`, `_fred_epu`; `prova_050`: `su_calendario`,
   `segnale`; `prova_056`: `giorni_decisione`, `giorno_dati`, `serie_e5`, `v5_vix`, `segnali`, `eventi`);
3. quote volute di ogni parte = peso × valore della parte / prezzo; somma arrotondata per difetto a quote intere;
4. manda **un solo** ordine su SPY, a mercato, `time_in_force: "day"` (mai «cls»: sul demo scade, `stock/STATO.md`), per la differenza con la
   posizione vera; aspetta fino a 60 secondi l'esecuzione;
5. scrive una riga in `giornale.csv`, lo stato in `stato.json` e `STATO_DEMO2.md`.

```
python3 -m stock.demo2.esegui --prova   # calcola e stampa cosa farebbe: nessun ordine, nessun file scritto
python3 -m stock.demo2.esegui           # il giro vero (solo dopo il revisore e l'ok del proprietario)
python3 -m pytest stock/demo2 -q        # test senza rete
```

## Sicurezza (costanti in cima a `esegui.py`; revisione `stock/revisioni/2026-12-17-secondo-demo.md`)
* Solo `https://paper-api.alpaca.markets` (e `data.alpaca.markets` per il prezzo): ogni altro indirizzo, in particolare `api.alpaca.markets`
  dei soldi veri, è rifiutato; nessun rimando seguito. Nessuna chiave nel codice: le aggiunge il proxy dell'ambiente.
* **Rifiuto del giro** (nessun ordine, nessun file scritto, uscita 2): conto diverso da quello del primo giro (impronta = hash del numero di
  conto, mai il numero in chiaro, in `stato.json`); al primo giro SPY già nel conto o ordini aperti; `stato.json` mancante ma giornale con
  righe o ordini `demo2-*` passati; posizione corta o non intera.
* **Nessun ordine quel giorno** (scritto nel giornale e stampato a schermo con tutte le note): mercato chiuso; fuori da 5-30 minuti alla
  chiusura; una fonte giù o un calcolo fallito (anche per una sola strategia); la 50 senza il segnale del giorno prima; prezzo di SPY più
  vecchio di 10 minuti; giro già fatto; ordine aperto su SPY; id del giorno (`demo2-AAAA-MM-GG`) già usato; un ordine «in volo» non chiuso;
  il file **`stock/demo2/FERMO`** presente (interruttore manuale). L'attesa normale del dato FRED della 56 **non** ferma le altre.
* **Subito prima dell'ordine** si rileggono orologio, posizione e interruttore: se la finestra è scaduta durante lo scarico dei dati, niente.
* **Ordine in volo**: prima di mandarlo si salva su disco (`in_volo` in `stato.json`); al giro dopo si cerca con l'id del cliente e si chiude
  (parti e riga del giornale). Giornale, stato e `STATO_DEMO2.md` si scrivono con file temporaneo e rinomina, prima il giornale e poi lo stato.
* Niente corti, niente leva: quantità finale fra 0 e quanto si compra con il 99,5% del contante; valore dell'ordine ≤ 110% del conto.

## Dove gira
Una routine nel cloud lancia **`stock/demo2/giro.sh`** ogni giorno di borsa verso le 15:40 di New York, in una copia nuova del repository:
fetch e merge del branch `claude/brave-albattani-1b12fv`, il giro, poi commit e push (fino a 4 tentativi, mai forzati) dei **soli**
`stato.json`, `giornale.csv` e `STATO_DEMO2.md`, con il trailer fisso della sessione «trading stock». Stato e giornale vivono quindi nel repository: un giro
che non riesce a salvarli lo scrive a schermo. Per fermare gli ordini senza toccare il codice: committare un file `stock/demo2/FERMO`.
**Chiusure anticipate** (24/12/2026, 26/11/2027: borsa chiusa alle 13:00): la finestra di 5-30 minuti si conta dall'orario di chiusura dato
da `/v2/clock`, quindi il giro delle 15:40 trova la borsa chiusa e salta; i cambi di quei giorni slittano al giorno di borsa dopo.

## Letture scelte (da confermare)
* **Capitale**: al primo giro (non in `--prova`) il valore del conto si divide in tre parti uguali, tutte in contanti, salvate in `stato.json`.
  Poi ogni parte è un conto virtuale (contanti + quote frazionarie di SPY) che segue solo i suoi ordini: dopo ogni giro le quote volute delle
  parti si scalano perché la somma sia la posizione vera, e la differenza si paga al prezzo eseguito. I dividendi di SPY entrano nel conto vero
  ma non nelle parti (si vedono come differenza fra il valore del conto e la somma delle parti).
* **Partenza**: come il paper, dal **18/12/2026** (prima di quel giorno tutte a zero): la 20 entra alla prima finestra del paper (Capodanno,
  entrata alla chiusura del 23/12/2026); la 50 alla chiusura del 18/12 usa il segnale del 17/12; la 56 alla prima decisione (venerdì 18/12).
* **20**: le finestre sono quelle di `linea_20` (calendario pubblicato `FESTIVI` del paper); peso 1 se entrata ≤ oggi < uscita. Quando
  un'uscita coincide con l'entrata dopo (8/1/2027) il demo non fa niente; la prova vende e ricompra (paga due volte i costi).
* **50**: peso = segnale della chiusura del giorno di borsa prima. Se il Cboe non l'ha ancora pubblicato, tiene il peso di prima e lo scrive.
* **56**: la decisione del venerdì usa il dato fino al giovedì, che FRED di solito pubblica **dopo** la chiusura del venerdì. Il demo tiene
  il peso di prima e lo scrive; al primo giro in cui il dato c'è, prende la decisione (lo stesso peso del paper) e la esegue a quella chiusura,
  cioè di solito **lunedì o martedì invece che venerdì**. Una decisione presa non cambia più (`decisioni_56` in `stato.json`).
* Un giro bloccato (mercato chiuso, fuori orario) scrive la riga nel giornale ma non cambia pesi, decisioni né parti.

## Limiti
* L'ordine parte alle 15:40 a mercato, **non all'asta di chiusura** delle prove: il prezzo è diverso. La differenza si misura nel giornale
  (`chiusura_del_giorno` e `scarto_pb_su_chiusura`, in punti base, positivo = costo), riempite al giro dopo con la chiusura di Yahoo.
* Il peso della 56 arriva in ritardo rispetto al paper (vedi sopra); il paper resta il confronto.
* Prezzi ed esecuzioni del demo di Alpaca sono simulati: non misurano il costo vero di un conto con soldi veri.
* Il calendario delle feste (`FESTIVI` nel paper) finisce il 31/12/2027: il programma si ferma 45 giorni prima.
