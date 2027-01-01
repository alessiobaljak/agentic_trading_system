# Prova 367 — la quota del volume su Coinbase, con una protezione sulle monete vendute (idea 405)

Scritta dalla sessione principale il 1° gennaio 2027, ore 22:00 UTC, **dopo** l'esito e la revisione della 362 (`audits/reports/2027-01-01-PROVA_362.md`) e prima di calcolare qualunque versione di questa. Dove tace vale la 362 (versione A) e `METODO_PROVE.md`.

## Perché una prova nuova, e che cosa si sapeva
La 362 A guadagna in tutti e quattro gli anni ma il 7 giugno 2022 una sola moneta venduta, salita di dodici volte in tre ore, porta il conto a −79%: non si può usare. Qui si chiede se la stessa idea regge con una protezione, non se si può trovare un numero migliore.
**La prova non è vergine**: chi l'ha scritta conosce i risultati della 362, dei suoi 18 vicini e dei due lati presi da soli. I numeri nuovi (50%, tutte le altre monete) vengono da un conto sul rischio, non da una ricerca: con circa 11 monete vendute al 4,5% l'una, fermarsi a +50% costa al conto circa il 2,3%. Versioni provate su questa idea, con le tre di oggi: 6, più i 18 vicini del revisore.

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
Lo riempie la sessione principale dopo la verifica.
