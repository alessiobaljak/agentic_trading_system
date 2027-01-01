# Prova 367 — la quota del volume su Coinbase, con una protezione sulle monete vendute (idea 405)

Scritta dalla sessione principale il 1° gennaio 2027, dopo la revisione della 362 e prima di calcolare qualunque versione di questa. Dove tace vale la parte ricopiata qui sotto e `METODO_PROVE.md`.

**In attesa del sì del proprietario (domanda `coinbase-quasi`): fino ad allora non si calcola.** Motivo: è la stessa idea della 362 riscritta dopo averne visto l'esito, e la regola di pietra vuole che una strategia nuova si scriva senza vedere risultati. Lo ha fatto notare il ricercatore, che si è fermato.

## Perché una prova nuova
La 362 tiene monete vendute senza nessun limite: una moneta sola che sale di molte volte in poche ore può rovinare il conto. Qui si chiede se la stessa idea regge con una protezione.
La prova non è vergine: chi l'ha scritta conosce l'esito della 362 e dei suoi vicini. I numeri nuovi (una volta e mezza, tutte le altre monete) vengono da un conto sul rischio: con circa 11 monete vendute al 4,5% l'una, fermarsi a +50% costa al conto circa il 2,3%.

## Fonte e perché, dati, universo, segnale, ordini del lunedì, spese, funding, abbinamento
Come la 362, versione A: finestre 7 e 60 giorni, dati di Coinbase già in casa, stesso programma del segnale.
Ricopiato qui per non dover aprire altri file:
* **Perché**: il denaro americano al dettaglio entra quasi solo dalle borse regolate, prima fra tutte Coinbase. Se la parte di volume fatta lì cresce rispetto a Binance, arriva un compratore diverso, a ondate e lentamente (sfondo: Makarov e Schoar 2020; l'uso come segnale è un'idea nostra).
* **Dati**: candele giornaliere di Coinbase e pannello di Binance, lette con le funzioni di `research/programma7/trecentosessantaduesima.py`; il conto di partenza è `trecentosessantaduesima_conto.py`. Il codice si legge e si importa; non si modifica.
* **Universo**: ogni lunedì le 100 monete con la mediana del volume in USDT più alta nei 30 giorni fino alla domenica compresa; entrano nel segnale quelle con i dati di Coinbase; servono tutti i 67 giorni con volume sopra zero sulle due borse; con meno di 25 monete con il segnale si resta in contanti.
* **Segnale**: q = volume di Coinbase in dollari (volume in monete × chiusura del giorno), sommato su 7 giorni, diviso (lo stesso + volume in USDT del perpetuo di Binance sui 7 giorni); q di prima = lo stesso sui 60 giorni precedenti ai 7; segnale = ln(q) − ln(q di prima).
* **Ordini**: lunedì all'apertura, a mercato, spese e funding veri; si scambia la sola differenza. Compro il quinto più alto (per difetto), 50% del conto a pesi uguali; vendo il quinto più basso, 50% a pesi uguali.
* **Abbinamento**: mediana del rapporto dei prezzi nei primi 7 giorni comuni fra 0,9 e 1,1, colonna per colonna. Una moneta in posizione che il lunedì non ha più il segnale si chiude. IOTX resta.

## La protezione
* **Livello**: 1,5 volte il prezzo d'apertura del lunedì in cui la posizione è stata aperta o riportata al suo peso; ogni lunedì il livello riparte dal prezzo di quel lunedì.
* **Quando scatta**: al primo minuto, dopo l'entrata, in cui il massimo degli scambi del contratto passa il livello.
* **Prezzo**: si ricompra a mercato al peggiore fra il livello e la chiusura di quel minuto, con commissione 0,05% e scarto 0,10% (in quei minuti il libro è sottile).
* **Dopo**: la quota resta in contanti fino al lunedì. Il lato comprato non si tocca.
* **Minuti**: servono solo i giorni in cui una moneta venduta ha il massimo del giorno oltre il livello; quelli che mancano si scaricano da `data.binance.vision` (candele a 1 minuto, un file al giorno, mai dal 2025). Se il file non esiste si usa la candela a 1 ora e si ricompra al suo massimo.

## Versioni (tre, fisse)
* **A (principale)**: la 362 A con la protezione.
* **B**: comprato il quinto più alto (50%); venduto, al posto del quinto più basso, **tutte le altre monete con il segnale** a pesi uguali (50% in tutto), senza protezione. Una moneta sola pesa circa l'1% e un salto di dodici volte costa circa un decimo del conto.
* **C**: come B, con la protezione.

## Casi
Gli stessi della 362 A per il lato comprato. Da contare prima dei rendimenti: quante volte scatta la protezione, anno per anno; quante monete vendute in B e C restano sotto il minimo d'ordine con 1.000 USDT.

## Esame
Come da metodo. In più, **detto prima**: la discesa che conta è quella ai prezzi peggiori del giorno, riletta al minuto nei dieci giorni peggiori di ogni versione che passa.

## Controlli scritti prima (informano, non bloccano)
1. Con lo stop del conto dei demo (−35% dal massimo, segnato ogni ora, ripartenza il lunedì dopo): passa ancora l'esame? Se no, si scrive accanto al verdetto.
2. Protezione a 1,3 e a 2 volte: solo per sapere se il 50% sta su un picco.
3. 200 estrazioni a caso come nella 362, con la stessa protezione, seme 367.
4. Entrata alle 00:05 invece che alle 00:00 (i dati di Coinbase del giorno sono definitivi dopo circa tre minuti).
5. Senza la settimana migliore; senza i cinque giorni migliori; conto severo; i due lati separati; correlazione con il Bitcoin.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (punto 12), una versione sola: la principale se passa, altrimenti quella con lo Sharpe più alto fra quelle che passano. Prima il PASS del revisore. Lo scarico di Coinbase del 2025-2026 si fa solo a prova aperta, con lo stesso programma.

## Che cosa la farebbe fallire
La protezione scatta spesso e vende sul massimo; il guadagno del lato venduto stava proprio nelle monete più agitate; in B e C troppe monete sotto il minimo d'ordine; il voto resta sotto 3 com'era.

## Chiuso prima del calcolo
(Punti trovati dal ricercatore prima di ogni calcolo; conteggi ancora da fare.)
1. La protezione scatta con il massimo **strettamente** sopra il livello.
2. Il livello riparte dall'apertura di ogni lunedì anche se il ritocco è saltato perché piccolo; moneta ferma il lunedì: resta il livello di prima.
3. Funding fino all'apertura del minuto in cui scatta, compreso.
4. Ai prezzi peggiori del giorno la moneta ricomprata vale il prezzo di ricompra.
5. Minuti: prima quelli in casa, poi il file del giorno; se manca o non arriva al livello che il giorno supera, si usa l'ora e si conta.
6. Scarico autorizzato solo dopo il sì, in `research/data/p367/`.
7. Stop del conto (controllo 1): valore alla chiusura di ogni ora; a −35% dal massimo si chiude tutto all'apertura dell'ora dopo; si riparte il lunedì dopo con il massimo azzerato a quel valore.
8. Entrata alle 00:05: tutti gli ordini all'apertura di quel minuto, livello a una volta e mezza quel prezzo.
9. Si riporta anche il ritardo di un'ora (metodo, punto 46).
10. Lati separati: due conti a sé al 50%, più la divisione nel conto unito.
11. A caso in B e C: si estrae il quinto comprato e si vendono tutte le altre con il segnale.
12. Correlazione con il Bitcoin settimanale, da apertura a apertura.
13. 2018-2020: senza (dati di Coinbase da luglio 2020).
14. La discesa ai prezzi peggiori è un numero da riportare, non una condizione in più.
