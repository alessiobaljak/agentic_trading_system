# Prova 17: Prima della riunione sui tassi della banca centrale americana (regole scritte prima del calcolo, 12 dicembre 2026)

## L'idea e il perché
Nelle 24 ore prima dell'annuncio dei tassi la borsa americana sale in modo anomalo: +0,49% in media sull'S&P 500, 1994-2011, quasi tutto il premio
azionario di quegli anni (Lucca e Moench 2015, *Journal of Finance* 70, «The pre-FOMC announcement drift»). Studi successivi dicono che dopo la
pubblicazione si è indebolito (non verificato qui: lo dirà il t). Spiegazione degli autori: calo dell'incertezza prima della decisione; chi perde
dall'altra parte è chi vende prima per liquidità. **Ragione per riprovare**: periodo nuovo (2016-2024), costi veri. Tipo: a eventi (8 volte l'anno), solo 16
giorni di mercato l'anno: rischio piccolo. Non è nel registro (cercato: «Fed», «FOMC», «Lucca»). Limite detto: è solo lungo, quindi in un anno brutto può
perdere; gli anni si leggono uno a uno.

## Il calcolo esatto
* Date: le riunioni **programmate** (8 l'anno, 72 nel 2016-2024) dal calendario storico del comitato pubblicato dalla Federal Reserve (pagine «FOMC
  historical materials», gratis); si escludono le riunioni non programmate (per esempio marzo 2020). Controllo dai dati: nel giorno dell'annuncio la barra
  al minuto delle 14:00 di SPY deve avere un volume almeno doppio della mediana delle barre del giorno; le date che falliscono si scrivono e si tengono
  (vale la data della Fed).
* Annuncio alle 14:00 di New York. Dati: SPY e QQQ, barre al minuto di Alpaca (aggiustate «all»), 2016-2024.
* Posizione: lungo SPY (QQQ nella variante 3) con peso **2** (la leva fuori seduta è 2: `README.md`), solo nella finestra; fuori, contanti a zero.
  Si scrive anche con peso 1.
* Rendimento della finestra = Open della barra di entrata → Close della barra di uscita.

## Le varianti (tutte e sole queste, famiglia «prima della Fed»)
1. Entrata alle 14:00 (Open della barra) del giorno prima, uscita alle 13:59 (Close) del giorno dell'annuncio (24 ore, come l'articolo).
2. Entrata alla chiusura del giorno prima (barra delle 15:59), uscita alle 13:59 del giorno dell'annuncio. 3. Come 1 su QQQ.

## I costi
0,02% per lato su SPY e QQQ (`stock/README.md`), due lati per riunione, sul peso 2; il denaro preso a prestito per la leva (1 volta il capitale)
costa 5% l'anno [ipotesi della sessione, da ricontrollare con Alpaca] per i giorni di calendario; si scrive anche senza leva.

## L'esame
* Rendimenti giornalieri netti; fuori finestra zero. Probabilità che non sia fortuna (giorni efficaci come in `prova_001/VERIFICA.md`, niente sconto per
  le prove) almeno 0,80; **t robusto almeno 3 sulle 72 riunioni**; anni solari positivi **tutti** (8 riunioni per anno).
* Confronto con lo SPY tenuto: guadagno per unità di rischio e rendimento medio per giorno di finestra, accanto a quello dei giorni fuori finestra
  nello stesso periodo. Si scrivono: rendimento medio per riunione, quota di riunioni positive, rendimento annuo con e senza leva, 5 peggiori,
  2020-2024 a parte.
* Stima onesta scritta prima: 72 eventi con media 0,3% e deviazione 1% danno t circa 2,5: la soglia 3 può non essere raggiungibile anche se l'effetto
  c'è; se fallisce solo per questo si scrive «effetto non provabile con 72 eventi» e non si cambia la soglia.
* Passa una variante solo se soddisfa tutto; ogni variante si registra, anche fallita.

## Il periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`); si apre una volta sola per la variante che passa esame e revisione, con lo stesso codice: dal 2025 (circa 15
riunioni) rendimento medio per riunione positivo e almeno metà di quello di sviluppo.

## Cosa si consegna
`RISULTATI.md`, `varianti.csv`, `prova.py`, `date_fomc.csv` (72 date con la fonte), serie in `risultati/`, `VERIFICA.md` scritto prima. **Dato che serve**:
l'elenco delle date della Fed, dal sito pubblico (gratis; la sessione principale lo mette in `ricerca/dati/`).
