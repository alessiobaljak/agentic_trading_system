# Prova 7: Le quotazioni nuove: vendute allo scoperto, coperte con SPY (regole scritte prima del calcolo, 12 dicembre 2026)

**Dato: elenco di tutti i titoli di Alpaca con il primo giorno di barra, in attesa** (stesso passo dell'universo delle azioni singole).

## L'idea e il perché
Le società che si quotano rendono meno del mercato nei 3-5 anni dopo (Ritter 1991, *Journal of Finance*, «The long-run performance of initial
public offerings»; Loughran e Ritter 1995, *Journal of Finance*): chi compra al debutto paga l'entusiasmo. Nei giorni intorno alla fine del
blocco dei venditori interni (di solito 180 giorni) il prezzo scende (Field e Hanka 2001, *Journal of Finance*, «The expiration of IPO share
lockups»). Lungo SPY e corto la nuova quotata: guadagna anche in discesa. **Dato non nel caricatore comune**: l'elenco di tutti i titoli di
Alpaca (anche usciti), con nome, borsa e primo giorno con una barra giornaliera; costa solo il tempo di scaricare (gratuito, API «assets»
e barre). **Limite vero**: molte quotate nuove non si possono vendere allo scoperto (le «difficili» si scartano, `README.md`): se la prova
passa, prima del demo si guarda `shortable` e `easy_to_borrow` oggi dei titoli presi.

## Il calcolo esatto
* Quotazioni: titoli di Alpaca con borsa NYSE o Nasdaq, primo giorno di barra fra il 1° febbraio 2016 e il 30 giugno 2024, chiusura del
  primo giorno ≥ 5 $, valore scambiato il primo giorno ≥ 20 milioni di $, nome senza «Acquisition», «Acquisition Corp», «Capital Corp»,
  «Trust», «Fund», «ETF», «Warrant», «Rights», «Units». I fusi con titoli di società già quotate (spin-off) restano (non si distinguono: scritto).
* Giorno 1 = primo giorno di barra. Posizione: corto il titolo + lungo SPY dello stesso valore. Peso di ogni posizione 1/20 del capitale (azione) e
  1/20 (SPY); al massimo 20 posizioni; i nuovi dopo il limite si saltano (ordine per data, poi alfabetico).
* Costi: 0,10% per lato sul titolo nei primi 30 giorni di vita, poi 0,05% (titoli freschi e agitati); SPY 0,02%; tassa SEC; **prestito 10% all'anno**
  (nuova quotata costa di più: ipotesi della sessione, da ricontrollare con Alpaca), per ogni giorno di calendario.

## Le varianti (tutte e sole queste, famiglia «quotazioni nuove»)
1. Entrata alla chiusura del giorno 21, uscita alla chiusura del giorno 250 (circa un anno). 2. Entrata alla chiusura del giorno 120, uscita
alla chiusura del giorno 130 (intorno ai 180 giorni di calendario, fine del blocco). 3. Entrata all'apertura del giorno 2, uscita alla chiusura del
giorno 21 (dopo il rialzo del debutto).

## I dati (comuni)
* Universo: i membri dell'S&P 500 giorno per giorno, compresi quelli poi usciti, dal caricatore comune `stock/ricerca/dati_comuni.py`
  (in preparazione dalla sessione principale: le regole non cambiano se l'interfaccia ha un altro nome; se il caricatore non c'è, si scrive
  a mano l'elenco da `stock/ricerca/dati/` e si dice). Un titolo entra nell'universo il giorno in cui è membro e solo se la chiusura
  prima del segnale è almeno 5 $.
* Prezzi: Alpaca, barre giornaliere (apertura, massimo, minimo, chiusura, volume) con aggiustamento per frazionamenti e dividendi
  («all»); apertura aggiustata = apertura × (chiusura aggiustata / chiusura). Anche SPY. Per i volumi si usano i volumi grezzi.
* **Solo fino al 31 dicembre 2024** (`stock/VAULT.md`, `taglia()` e `controlla_serie()` di `stock/ricerca/vault.py`).
* Controlli prima del calcolo: buchi, aperture a zero, salti oltre il 40% in un giorno (si guardano e si scrivono, non si tolgono),
  titoli con meno di 60 giorni di storia (esclusi dal segnale finché non li hanno).

## I costi (da `stock/README.md`, stessi per tutte le varianti)
* Per lato, per ogni cambio di peso: 0,02% sulle 100 azioni più scambiate fra i membri (mediana a 60 giorni del valore scambiato, calcolata
  al giorno del segnale) e su SPY; 0,05% sulle altre. Negli scambi alle aste (apertura e chiusura) si usa la metà (0,01% e 0,025%): ipotesi
  prudente, da confermare col demo.
* Tassa SEC sulle vendite: 0,00206% del valore venduto (anche per le vendite allo scoperto e per i riacquisti no). Tassa FINRA: trascurata
  (sotto 0,0005% a ordine, scritto qui).
* Prestito per vendere allo scoperto: 3% all'anno sul valore venduto, per ogni giorno di calendario in cui la posizione è tenuta (il venerdì
  notte conta 3 giorni). Dividendi: già nei prezzi aggiustati (chi è venduto li paga).
* Se un lato non ha scambi, il costo non c'è; il costo si toglie dal rendimento del giorno dello scambio.

## L'esame (come `stock/ricerca/prova_001/VERIFICA.md`, scritto prima)
* Serie dei rendimenti giornalieri netti dei costi, giorni di borsa 2016-2024 (o dall'inizio dei dati della variante). Una famiglia, quindi
  niente sconto per le prove (decisione dell'11 dicembre 2026 per le azioni; scelta 3 di VERIFICA.md): probabilità che non sia fortuna =
  probabilità che lo Sharpe sia sopra 0 sui giorni efficaci (ritardi di 20 giorni, controllo a 65), soglia **0,80**. Accanto, ma non per il
  verdetto, lo stesso numero contando tutte le famiglie nel registro (oggi 10: notte, giro del mese e le otto nuove di questa serie).
* Anni solari positivi: **tutti** (anche quelli parziali). t robusto (ritardi 20 giorni) **almeno 3**.
* Confronto con lo SPY: una prova neutra al mercato non deve battere lo SPY in rendimento: deve avere Sharpe più alto dello SPY tenuto negli
  stessi giorni (stessa soglia di probabilità 0,80 che la differenza sia sopra zero) **e** beta verso lo SPY fra −0,3 e +0,3 (regressione
  dei rendimenti giornalieri). Si scrivono: rendimento annuo, Sharpe, discesa più grande, beta, alfa con il suo t, giorni in guadagno,
  i 5 anni peggiori, gli ultimi 5 anni (2020-2024) a parte.
* Passa una variante solo se soddisfa tutto. Ogni variante si registra, anche fallita, e il numero delle varianti non si cambia dopo.

## Il periodo chiuso (scritto prima)
Resta chiuso. Si apre una volta sola, per la variante che passa esame e revisione di backtest-auditor, con lo stesso codice: dal 1° gennaio
2025 a oggi rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, battere lo SPY
per Sharpe, beta fra −0,3 e +0,3. L'elenco dei titoli vendibili allo scoperto oggi (`shortable`, `easy_to_borrow`) dei titoli presi: se meno della metà lo è, la prova si scrive «non fattibile» anche se il passato è buono.

## Cosa si consegna
`RISULTATI.md` (tabella per variante con tutti i numeri dell'esame, al massimo 20 righe a schermo), `varianti.csv`, `prova.py`, la serie
dei rendimenti giornalieri in `risultati/`, e `VERIFICA.md` con le ambiguità chiuse (scritto **prima** del calcolo, non insieme).
