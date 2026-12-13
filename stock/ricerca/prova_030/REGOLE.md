# Prova 30: lo scarto vero (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
`stock/METODO_REVISIONE.md`, punto 3: i costi delle prove (0,02% per lato sulle prime 100 azioni, 0,05% sulle altre) sono una **stima
prudente**, mai misurata. Con 60 varianti su 111 positive senza costi e negative con i costi (prova 18), il numero giusto conta: se lo
scarto vero è la metà, molte strategie cambiano segno; se è il doppio, le prove 18-29 erano ottimiste. Non è una strategia: è una misura.
Non aggiunge famiglie e non cambia N (nessuno sconto: non c'è un esame di rendimento).

## Dati
Quotazioni storiche denaro-lettera di Alpaca, `GET data.alpaca.markets/v2/stocks/quotes` (più simboli per chiamata, `feed=sip`; le chiavi le
aggiunge il proxy, mai nel codice). **Solo il flusso SIP** (tutte le borse): il flusso IEX mostra solo le quotazioni di una borsa e dà scarti
molto più larghi, quindi falsi. Prima chiamata dello script: una prova su un simbolo; se Alpaca rifiuta SIP per il piano, **lo script si
ferma e lo dice** (nessun ripiego su IEX). Orari in ora di New York convertiti in UTC con il fuso giusto (ora legale compresa).

## Campione (fissato ora, prima di ogni dato)
* **Giorni**: un giorno di borsa ogni 20, dal primo giorno di borsa del 2016 (4 gennaio) al 31 dicembre 2024, contando i giorni di borsa dal
  calendario di `ricerca/dati/SPY.csv` (il giorno n. 1, 21, 41, ...). Elenco esatto e conto in `griglia.py`. Mezze sedute (chiusura alle
  13:00: giorno dopo il Ringraziamento, 24 dicembre, a volte 3 luglio): **non si sostituiscono**; la cella senza quotazioni alle 15:30 resta
  vuota e si conta.
* **Finestre** (ora di New York): ogni finestra dura **10 secondi** dall'inizio: 10:00:00, 12:00:00, 15:30:00, 15:55:00 e 15:59:50 (le ultime
  due sono «gli ultimi 5 minuti»: l'ingresso all'asta di chiusura della prova 18 si guarda a 15:59:50). Perché 10 secondi: in un minuto le
  quotazioni dei titoli grandi sono migliaia (stima nostra) e il campione sarebbe enorme; 10 secondi bastano per decine di quotazioni.
* **Titoli**: le 500 azioni più scambiate in dollari nel mese prima (`dati_comuni.universo_mensile(500)`, la stessa lista delle prove 18-29),
  non i fondi. Quando la prova 31 sarà fatta, gli stessi dati si ritagliano **senza riscaricare** anche per fasce di valore di borsa (solo i
  titoli presenti in entrambe le liste).
* **Fasce** (per posto nella classifica degli scambi in dollari del mese prima): 1-25, 26-100, 101-250, 251-500 (4); seconda lettura per
  prezzo non aggiustato del mese prima: sotto 20 $, 20-100 $, sopra 100 $ (3).
* **Periodo**: giorni 2016-2024 = sviluppo. I giorni dal 1° gennaio 2025 (circa 24, stessa regola, il conteggio continua; il calendario del 2025-2026 viene dal calendario di Alpaca, perché `SPY.csv` finisce il 31 dicembre 2024) lo script li **scarica e salva** in un
  file a parte; la tabella 2016-2024 si scrive per prima; poi il file 2025-2026 si legge **una volta** come conferma dei costi «di oggi» (non
  è una prova di strategia e non sceglie niente).
* **Limite di pagine**: al massimo 20 pagine per gruppo di 50 simboli e finestra; se si supera, il gruppo si rifà con 10 simboli; se ancora
  troppo, la cella è «troncata» e si conta. Le chiamate possono essere circa 15.000-25.000 (stima nostra): lo script riprende da dove si è
  fermato (un file per giorno) e rispetta il limite di richieste del piano.

## Cosa si misura (per titolo, giorno e finestra)
Si scartano le quotazioni con denaro o lettera a zero, lettera sotto il denaro, condizioni non regolari (codici di apertura, chiusura,
sospensione) e scarto relativo sopra 5% (errore, ma si **contano**).
1. **Mezzo scarto** = (lettera − denaro) / (lettera + denaro): il costo di un acquisto o di una vendita a mercato rispetto al prezzo di mezzo.
   Per cella: mediana nella finestra. Poi per fascia, finestra e anno: media, mediana, 90° percentile.
2. **Quota non coperta** per ordini da 1.000, 10.000 e 100.000 dollari: la parte dell'importo che supera la quantità mostrata al denaro o alla
   lettera (media delle dimensioni nella finestra, in lotti da 100); costo aggiunto **prudente** = quota non coperta × scarto intero (si
   suppone che il resto si compri un passo più in là). È una stima dichiarata: il fondo del libro non è nelle quotazioni.
3. **Differenza con l'asta di chiusura**: chiusura giornaliera di Alpaca / mezzo prezzo dell'ultima quotazione prima delle 16:00 − 1, con il
   segno e in valore assoluto: l'ordine all'asta paga questa differenza più il mezzo scarto. La differenza all'apertura **non si misura**
   (limite dichiarato: le prove che entrano all'apertura usano i valori delle 10:00).
4. **Costo per lato** di una prova futura = mezzo scarto medio della fascia e dell'anno (finestra 15:59:50 per ingressi alla chiusura, 10:00
   per ingressi all'apertura) + costo di dimensione per l'importo della prova + tassa SEC sulle vendite; la commissione del broker non si
   misura (zero su Alpaca) e si dichiara.

## Regola di sostituzione (scritta ora)
* La misura **sostituisce** la stima 0,02% / 0,05% nelle prove future se, per una fascia, ci sono almeno 200 celle valide in almeno 7 anni su
  9; per una fascia senza dati sufficienti vale la fascia più larga vicina. La sostituzione vale **in entrambi i sensi** (anche se il costo
  vero è più alto della stima).
* `risultati/costi_per_fascia.csv` (fascia, anno, finestra, costo per lato) è il solo punto d'ingresso: il motore delle prove future lo legge
  se presente. Le prove già chiuse non si ricalcolano da sole: la sessione decide se rifare le **bocciate per i costi** (positive senza costi,
  negative con) con i costi veri, dichiarando che sono varianti già viste.

## Varianti
Nessuna strategia: 1 misura (5 finestre × circa 113 giorni × 500 titoli). Nessuna famiglia nuova.

## Cosa si consegna
`griglia.py` (giorni, finestre, fasce: conto esatto), `scarica.py` (un file per giorno), `prova.py`, `RISULTATI.md` con: tabella per fascia ×
finestra × anno (media, mediana, 90°, celle valide, troncate, scartate), confronto con 0,02% e 0,05% delle prove (rapporto vero / stima),
costo di dimensione per i tre importi, differenza d'asta, e quali varianti della prova 18 cambiano segno con i costi veri (solo un conto di
controllo, non una nuova selezione).
