# Secondo conto demo: 20-vigilia, 50-VIX9D, 56-incertezza, 88-IEF-fine-mese, 96-volatilità

Decisioni del proprietario del 17 e del 18 dicembre 2026: sul secondo conto demo di Alpaca girano le strategie promosse su ETF, ognuna con
**10.000 $ al massimo** («ognuno usi 10k al massimo»). 20, 50, 56 e 96 tengono SPY o zero, 88 tiene IEF o zero. Il resto del conto resta in
contanti e non si usa. **Nessun ordine è ancora partito**: il codice passa prima dal revisore del percorso degli ordini.

## Cosa fa (`esegui.py`)
A ogni giro, pensato per le **15:40 di New York** dei giorni di borsa:
1. legge orologio (`/v2/clock`), conto, posizioni e l'ultimo prezzo di SPY e IEF (feed IEX);
2. calcola il peso del suo simbolo (0 o 1) che ognuna deve avere **alla chiusura di oggi**, con le funzioni del paper e delle prove importate senza
   modifiche (`stock/paper/aggiorna.py`: `linea_20`, `futuri`, `_Periodo`, i dati `_yahoo`, `_cboe`, `_fred_epu`; `prova_050`: `su_calendario`,
   `segnale`; `prova_056`: `giorni_decisione`, `giorno_dati`, `serie_e5`, `v5_vix`, `segnali`, `eventi`; `prova_088`: `finestre`; `prova_096`:
   `segnale_soglia`, `PESO`, `posizioni`, con `_fine_mese_96` e `_soglia_96` del paper);
3. quote volute di ogni parte = peso × valore della parte / prezzo (mai oltre il valore della parte: 10.000 $ più il suo guadagno); una
   strategia ferma oggi (sotto, «Una fonte giù») tiene le sue quote. **Quote frazionarie** (decisione del proprietario del 18/12: «Frazioni di
   quota»; SPY e IEF hanno `fractionable: true` sul demo): ogni parte investe il 100% di quanto dice la regola, non più le sole quote intere
   (con le quote intere la 50 da sola ne comprava 13 su 13,91, il 93,5% della parte: revisione del 18/12, Basso 4, ora chiuso);
4. manda **al massimo un ordine per simbolo** (SPY netto delle parti 20, 50, 56 e 96; IEF della 88), a mercato, `time_in_force: "day"` (mai
   «cls»: sul demo scade, `stock/STATO.md`; le frazioni Alpaca le accetta solo a mercato «day» in orario di borsa: va bene con il giro delle
   15:40), per la differenza con la posizione vera, con la quantità come testo: acquisti e vendite parziali **per difetto a 4 decimali** (mai
   oltre la somma voluta), e quando la somma voluta è zero la **vendita di tutta la posizione con la quantità esatta** letta da
   `/v2/positions` (fino a 9 decimali); una differenza sotto **1 $** (resti degli arrotondamenti) non si ordina, tranne la vendita di tutto;
   aspetta fino a 60 secondi l'esecuzione;
5. scrive una riga per simbolo in `giornale.csv`, lo stato in `stato.json` e `STATO_DEMO2.md`.

```
python3 -m stock.demo2.esegui --prova   # calcola e stampa cosa farebbe: nessun ordine, nessun file scritto
python3 -m stock.demo2.esegui           # il giro vero (solo dopo il revisore e l'ok del proprietario)
python3 -m pytest stock/demo2 -q        # test senza rete
```

## Sicurezza (costanti in cima a `esegui.py`; revisione `stock/revisioni/2026-12-17-secondo-demo.md`)
* Solo `https://paper-api.alpaca.markets` (e `data.alpaca.markets` per il prezzo): ogni altro indirizzo, in particolare `api.alpaca.markets`
  dei soldi veri, è rifiutato; nessun rimando seguito. Nessuna chiave nel codice: le aggiunge il proxy dell'ambiente.
* **Rifiuto del giro** (nessun ordine, nessun file scritto, uscita 2): conto diverso da quello del primo giro (impronta = hash del numero di
  conto, mai il numero in chiaro, in `stato.json`); al primo giro SPY o IEF già nel conto, o ordini aperti; conto sotto i 50.000 $; `stato.json` mancante ma giornale con
  righe o ordini `demo2-*` passati; posizione corta o illeggibile (una posizione frazionaria va bene: dal 18/12 le quote sono frazionarie).
* **Nessun ordine quel giorno, per tutte** (scritto nel giornale e stampato a schermo con tutte le note): mercato chiuso; fuori da 5-30 minuti
  alla chiusura; prezzo più vecchio di 10 minuti; giro già fatto; ordine aperto su SPY o IEF; id del giorno e del simbolo
  (`demo2-AAAA-MM-GG-SPY`, `...-IEF`) già usato; un ordine «in volo» non chiuso; il file **`stock/demo2/FERMO`** presente (interruttore
  manuale); una fonte che nessuna strategia dichiara. I controlli del conto, dell'orologio, delle posizioni e dell'interruttore restano per tutti.
* **Una fonte giù ferma solo le strategie che la usano** (revisione del 18/12, Medio 2; prima fermava tutte e cinque e le uscite a calendario
  slittavano di un giorno). Quel giorno la strategia ferma tiene le sue quote e non ordina (nel giornale: `50=1 ferma`); le altre vanno
  avanti con il loro ordine. Lo stesso per un calcolo fallito di una strategia e per la 50 senza il segnale del giorno prima. Se sono ferme
  tutte le strategie di un simbolo (per esempio la 88 sull'IEF), su quel simbolo nessun ordine. L'attesa normale del dato FRED della 56 non
  ferma nemmeno la 56 (tiene il peso di prima).

  | strategia | fonti (`FONTI` in `esegui.py`) |
  |---|---|
  | 20-vigilia | nessuna: solo il calendario (SPY di Yahoo se c'è, altrimenti il calendario pubblicato `FESTIVI`) |
  | 50-VIX9D | VIX9D e VIX del Cboe (calendario come la 20) |
  | 56-incertezza | indice dell'incertezza di FRED e VIX di Yahoo (calendario come la 20) |
  | 88-IEF-fine-mese | SPY di Yahoo (calendario; serve la chiusura di ieri) |
  | 96-volatilità | SPY di Yahoo (segnale; serve la chiusura di ieri) |

  L'IEF di Yahoo serve solo alla misura del giornale e non ferma niente.
* **Subito prima dell'ordine** si rileggono orologio, posizione e interruttore: se la finestra è scaduta durante lo scarico dei dati, niente.
* **Ordine in volo**: prima di mandarlo si salva su disco (`in_volo` in `stato.json`); al giro dopo si cerca con l'id del cliente e si chiude
  (parti e riga del giornale). Giornale, stato e `STATO_DEMO2.md` si scrivono con file temporaneo e rinomina, prima il giornale e poi lo stato.
* Simboli in una lista chiusa (`SIMBOLI = ("SPY", "IEF")`): ogni altro simbolo è rifiutato prima di qualsiasi chiamata.
* Niente corti, niente leva: quantità finale fra 0 e quanto si compra con il 99,5% del contante (i due simboli insieme); una vendita non
  supera mai la posizione (la vendita di tutto usa la quantità esatta del conto); valore di un ordine ≤ 110% del conto.

## Dove gira
Una routine nel cloud lancia **`stock/demo2/giro.sh`** ogni giorno di borsa verso le 15:40 di New York, in una copia nuova del repository:
fetch e merge del branch `claude/brave-albattani-1b12fv`, il giro, poi commit e push (fino a 4 tentativi, mai forzati) dei **soli**
`stato.json`, `giornale.csv` e `STATO_DEMO2.md`, con il trailer fisso della sessione «trading stock». Stato e giornale vivono quindi nel repository: un giro
che non riesce a salvarli lo scrive a schermo. Per fermare gli ordini senza toccare il codice: committare un file `stock/demo2/FERMO`.
**Chiusure anticipate** (24/12/2026, 26/11/2027: borsa chiusa alle 13:00): la finestra di 5-30 minuti si conta dall'orario di chiusura dato
da `/v2/clock`, quindi il giro delle 15:40 trova la borsa chiusa e salta; i cambi di quei giorni slittano al giorno di borsa dopo.

## Letture scelte (da confermare)
* **Capitale** (18/12): al primo giro (non in `--prova`) ogni strategia riceve una parte fissa di **10.000 $** in contanti (`CAPITALE_PARTE`),
  salvata in `stato.json`; il resto del conto non si usa. Poi ogni parte è un conto virtuale (contanti + quote frazionarie del suo simbolo) che
  segue solo i suoi ordini: dopo ogni giro le quote volute delle parti di un simbolo si scalano perché la somma sia la posizione vera, e la
  differenza si paga al prezzo eseguito. Una parte investe al massimo il suo valore (10.000 $ più il suo guadagno, meno le sue perdite). I
  dividendi entrano nel conto vero ma non nelle parti.
* **Partenza**: come il paper, dal **18/12/2026** (prima di quel giorno tutte a zero): la 20 compra alle 15:40 del 18/12 (finestra di Natale,
  sotto); la 50 alla chiusura del 18/12 usa il segnale del 17/12; la 56 alla prima decisione (venerdì 18/12); la 88 alla prima finestra (entrata alla chiusura del 28/12, uscita alla chiusura del 31/12);
  la 96 alla prima decisione (chiusura del 18/12), eseguita il 21/12.
* **20** (correzione del 18/12, revisione `stock/revisioni/2026-12-18-regole-paper-demo.md`, Alto 1): le finestre sono quelle di
  `linea_20` del paper, contate su un calendario che parte dal 2/11/2026 (solo date): come la regola, **Natale tenuta (17/12/2026 →
  4/1/2027), Capodanno saltata** (23/12 → 8/1, si sovrappone), poi 8/1 → 25/1/2027. Peso 1 se entrata ≤ oggi < uscita. **Differenza di un
  giorno sull'entrata**: la regola entra alla chiusura del 17/12, prima della partenza; il demo entra alla prima chiusura possibile, alle
  **15:40 del 18/12**, ed esce alle **15:40 del 4/1/2027**, il giorno dell'uscita della regola. Prima della correzione il demo teneva
  Capodanno (23/12 → 8/1), una finestra che la regola non tiene mai. L'8/1 non c'è più un'uscita che coincide con un'entrata: il demo
  compra quel giorno. (Il testo di prima diceva che lì la prova «vende e ricompra»: non era vero, il motore della prova paga solo la
  differenza di quote, `prova_018/fabbrica.py`.)
* **50**: peso = segnale della chiusura del giorno di borsa prima. Se il Cboe non l'ha ancora pubblicato, tiene il peso di prima e lo scrive.
* **56**: la decisione del venerdì usa il dato fino al giovedì, che FRED di solito pubblica **dopo** la chiusura del venerdì. Il demo tiene
  il peso di prima e lo scrive; al primo giro in cui il dato c'è, prende la decisione (lo stesso peso del paper) e la esegue a quella chiusura,
  cioè di solito **lunedì o martedì invece che venerdì**. Una decisione presa non cambia più (`decisioni_56` in `stato.json`).
* **88**: finestre di `P88.finestre` (variante 3) sul calendario pubblicato: IEF comprato alle 15:40 di T−3 (3 giorni di borsa prima
  dell'ultimo del mese) e venduto alle 15:40 di T0 (l'ultimo); la prova compra e vende all'asta di chiusura di quei giorni.
* **96**: la prova decide l'ultimo giorno di borsa del mese dopo la chiusura e ordina all'**apertura** del giorno dopo; qui l'ordine va alle
  **15:40 del primo giorno di borsa del mese nuovo** (per la prima decisione del 18/12: il 21/12). Differenza: il demo resta col peso vecchio
  per quasi tutto quel giorno (dall'apertura alle 15:40), la prova no.
* Un giro bloccato (mercato chiuso, fuori orario) scrive la riga nel giornale ma non cambia pesi, decisioni né parti.

## Limiti
* L'ordine parte alle 15:40 a mercato, **non all'asta di chiusura** delle prove: il prezzo è diverso. La differenza si misura nel giornale
  (`chiusura_del_giorno` e `scarto_pb_su_chiusura`, in punti base, positivo = costo), riempite al giro dopo con la chiusura di Yahoo.
* Il peso della 56 arriva in ritardo rispetto al paper, quello della 96 di quasi un giorno (vedi sopra); il paper resta il confronto.
* **La 13 non è sul demo** (resta nel paper a tavolino): sul demo di Alpaca i prezzi delle aste sono simulati e gli ordini alla chiusura
  («cls») scadono senza esecuzione (`stock/STATO.md`, 14/12); e la 13 avrebbe bisogno anche di un giro all'apertura, cioè nell'orario in cui le
  routine del cloud partono in ritardo (le mattine di New York sono le ore più cariche). Il demo non misurerebbe la strategia provata.
* Prezzi ed esecuzioni del demo di Alpaca sono simulati: non misurano il costo vero di un conto con soldi veri.
* Il calendario delle feste (`FESTIVI` nel paper) finisce il 31/12/2027: il programma si ferma 45 giorni prima.
