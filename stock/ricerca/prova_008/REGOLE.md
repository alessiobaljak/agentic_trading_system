# Prova 8: La mezz'ora finale dello SPY segue la prima mezz'ora (lungo o corto, ogni giorno) (regole scritte prima del calcolo, 12 dicembre 2026)

**Dato: pronto subito (barre al minuto di SPY, Alpaca, dal 2016).**

## L'idea e il perché
Il rendimento della prima mezz'ora (dalla chiusura di ieri) e quello della penultima mezz'ora predicono quello dell'ultima mezz'ora dello
SPY: Gao, Han, Li e Zhou 2018, *Journal of Financial Economics*, «Market intraday momentum» (1993-2013, più forte nei giorni agitati).
Spiegazione: chi deve ribilanciare (fondi a leva, ETF a leva, assicuratori di portafoglio) compra dopo i rialzi e vende dopo i ribassi, tutti
alla chiusura. Si va lungo o corto per mezz'ora sola: guadagna anche quando la borsa scende, e il rischio è solo di 30 minuti.

## I dati
Barre al minuto di SPY, Alpaca, dal 2016 al 31 dicembre 2024, seduta normale 09:30-16:00 (ora di New York); i giorni di mezza seduta (chiusura
alle 13:00) e quelli con barre mancanti nella finestra 09:30-10:00 o 15:00-16:00 si saltano. Chiusura di ieri = chiusura della barra delle 15:59
del giorno prima. (Resto: controlli come la prova 3.)

## Il calcolo esatto
* r1 = chiusura della barra delle 09:59 / chiusura di ieri − 1. r12 = chiusura della barra delle 15:29 / apertura della barra delle 15:00 − 1.
* Segnale: lungo se S > 0, corto se S < 0, dove S = r1 (variante 1 e 3) o r1 + r12 (variante 2).
* Entrata all'apertura della barra delle 15:30, uscita alla chiusura della barra delle 15:59 (≈ asta di chiusura). Capitale intero su SPY, senza leva.
* Costi: 0,02% all'entrata (in seduta), 0,01% all'uscita (asta), tassa SEC 0,00206% sulla vendita (alla chiusura se lungo, all'entrata se corto);
  nessun prestito (meno di un giorno, SPY facile). Fuori da quella mezz'ora: contanti a zero.

## Le varianti (tutte e sole queste, famiglia «intraday SPY»)
1. S = r1. 2. S = r1 + r12. 3. S = r1, ma solo quando |r1| è sopra la mediana di |r1| dei 252 giorni prima (i primi 252 giorni sono fuori).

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
per Sharpe, beta fra −0,3 e +0,3. Sono 9 anni di dati (Gao: 21): il t robusto sarà basso; si scrive anche il numero di giorni di borsa.

## Cosa si consegna
`RISULTATI.md` (tabella per variante con tutti i numeri dell'esame, al massimo 20 righe a schermo), `varianti.csv`, `prova.py`, la serie
dei rendimenti giornalieri in `risultati/`, e `VERIFICA.md` con le ambiguità chiuse (scritto **prima** del calcolo, non insieme).
