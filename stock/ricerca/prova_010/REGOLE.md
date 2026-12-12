# Prova 10: Il rimbalzo della settimana fra i fondi settoriali: lunghi i perdenti, corti i vincenti (regole scritte prima del calcolo, 12 dicembre 2026)

**Dato: pronto subito (fondi settoriali, Yahoo).**

## L'idea e il perché
Come la prova 4, ma su un universo piccolo e fisso di fondi, pronto subito. Il rimbalzo di breve viene dalla liquidità che si paga (Lehmann 1990,
*Quarterly Journal of Economics*; Nagel 2012, *Review of Financial Studies*: più forte con la borsa agitata). I fondi hanno costi bassi e nessuna
notizia di singola società; ma fra settori domina la continuazione, non l'inversione (Moskowitz e Grinblatt 1999, *Journal of Finance*): la prova
lo misura. Comprati e venduti in pari: guadagna anche quando la borsa scende. Famiglia «rimbalzo a breve», la stessa della prova 4.

## Il calcolo esatto
* Ogni venerdì (ultimo giorno di borsa della settimana) alla chiusura: rendimento della settimana = chiusura aggiustata / chiusura aggiustata di 5 giorni
  di borsa prima − 1, sui 12 fondi.
* Lunghi i K col rendimento più basso, corti i K col più alto (parità: ordine alfabetico). Peso 0,5/K ciascuno (50% lungo, 50% corto).
* Entrata all'apertura del giorno di borsa dopo, uscita all'apertura della settimana dopo (un fondo che resta nello stesso lato non si scambia).

## Le varianti (tutte e sole queste)
1. K = 3. 2. K = 3, solo nelle settimane in cui la deviazione standard dei rendimenti giornalieri di SPY dei 20 giorni fino al venerdì è sopra la sua
mediana dei 252 giorni prima (altrimenti contanti a zero). 3. K = 2.

## I dati (pronti subito, scelta della sessione principale del 12 dicembre 2026)
* Universo fisso scelto prima: 12 fondi, i 9 settoriali SPDR (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, nati il 16 dicembre 1998) più QQQ, IWM e DIA.
  SPY è solo il confronto. Nessuna società sparita: nessun errore di sopravvivenza.
* Prezzi giornalieri Yahoo dal 5 gennaio 1999 (`giornalieri_yahoo` di `stock/ricerca/dati_comuni.py`: apertura aggiustata = apertura × chiusura
  aggiustata / chiusura), tagliati al **31 dicembre 2024** (`stock/VAULT.md`); accanto, su 2016-2024, gli stessi calcoli con i prezzi giornalieri di
  Alpaca, per vedere se le due fonti dicono la stessa cosa (il verdetto è sul periodo Yahoo 1999-2024).
* Controlli: buchi, aperture a zero, salti oltre il 15% in un giorno (si guardano e si scrivono).

## I costi (da `stock/README.md`, stessi per tutte le varianti)
* Per lato, per ogni cambio di peso: 0,02% su tutti i 12 fondi (sono i più scambiati). Negli scambi alle aste (apertura e chiusura) si usa la metà (0,01%): ipotesi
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
per Sharpe, beta fra −0,3 e +0,3. 

## Cosa si consegna
`RISULTATI.md` (tabella per variante con tutti i numeri dell'esame, al massimo 20 righe a schermo), `varianti.csv`, `prova.py`, la serie
dei rendimenti giornalieri in `risultati/`, e `VERIFICA.md` con le ambiguità chiuse (scritto **prima** del calcolo, non insieme).
