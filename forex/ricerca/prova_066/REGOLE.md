# Prova 066: il motore di Olsen, ordini in attesa contro il movimento a gradini di prezzo (Alpha Engine)

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Mercato: valute. Si giudica sul 2016-2024.

## Perché dovrebbe funzionare
Chi deve comprare o vendere subito sposta il prezzo e paga chi sta dall'altra parte. La regola lascia ordini in attesa contro ogni movimento di una certa ampiezza, aggiunge a piccoli pezzi uguali e richiude ogni pezzo quando il prezzo torna indietro della stessa ampiezza. Il tempo è contato in movimenti del prezzo, non in ore. Paga chi ha fretta; perde la regola quando il prezzo va a lungo da una parte e non torna.

Fonte: A. Golub, J. Glattfelder, R. Olsen, «The Alpha Engine: Designing an Automated Trading Algorithm», 2017, SSRN 2951348 (Olsen fondatore di Olsen & Associates e di OANDA); codice https://github.com/AntonVonGolub/Code. Letto il 2 gennaio 2027. Lo studio dichiara, su 23 coppie dal 2006 all'inizio del 2014: 21,3% in otto anni senza leva, rapporto guadagno/oscillazione 3,06, discesa 0,71%; con leva 10, circa 10% l'anno negli ultimi quattro anni. **Dubbi dichiarati prima**: risultati a quanto risulta al lordo delle spese (CXO Advisory); lo studio dice di guadagnare anche su un prezzo a caso, cosa che di norma viene dal contare le sole operazioni chiuse; il fondo degli autori ha chiuso nel 2013. Il 2016-2024 è tutto fuori dal periodo dello studio.

**Parenti**: la prova forex 6 (ordini a limite di notte). Domanda diversa: qui a ogni ora, con livelli dati dal movimento del prezzo, posizioni tenute finché non tornano, quote a gradini.

## Dati
Prezzi a un minuto (`forex/ricerca/dati.py`), 2015 solo per avviare gli stati senza posizioni, `forex/ricerca/tassi.csv`. Niente di nuovo da scaricare.

## Gruppo di coppie (deciso prima: le 23 dello studio)
AUDJPY AUDNZD AUDUSD CADJPY CHFJPY EURAUD EURCAD EURCHF EURGBP EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPCHF GBPJPY GBPUSD NZDCAD NZDJPY NZDUSD USDCAD USDCHF USDJPY. Accanto, senza decidere: le 48 e ogni coppia da sola (una sola passa solo contando 48 nella probabilità). Si scrive il netto massimo raggiunto su ogni valuta.

## La regola, per ogni coppia
Quattro soglie d: 0,25%, 0,5%, 1%, 1,5%. Per ogni soglia due operatori indipendenti: uno solo compratore, uno solo venditore. Sotto, il compratore; il venditore è lo specchio.

**Eventi**. Stato: verso (su o giù), estremo, riferimento (prezzo dell'ultimo evento). Con verso «su», l'estremo è il massimo; un calo di almeno d_giù dall'estremo è un **cambio di verso** (verso «giù», estremo e riferimento = il livello). Un'ulteriore salita di almeno d_su dal riferimento è un **superamento**. Con verso «giù», specchio. Il livello dell'evento si conosce prima (estremo o riferimento per 1 ∓ d).

**Ordini**. Al prossimo evento al ribasso il compratore ha un ordine a limite di acquisto a quel livello (apre o aggiunge un pezzo). Al prossimo evento al rialzo ha, per ogni pezzo con livello ≥ prezzo d'entrata × (1 + d_su), un ordine a limite di vendita a quel livello (chiude il pezzo in guadagno). Gli ordini si spostano col muoversi dell'estremo. Nessuna protezione (lo studio non ne ha).

**Riempimento** (più severo del README): acquisto eseguito solo se il prezzo d'acquisto (vendita × (1 + differenza)) va **sotto il livello di almeno la differenza**; vendita eseguita solo se il prezzo di vendita va sopra il livello di almeno la differenza; si paga o incassa il livello. Il solo tocco non riempie: l'evento avanza, l'ordine è perso. Niente acquisti eseguiti fra le 16:55 e le 18:00 di New York.

**Ordine dentro il minuto**: prima si guardano gli ordini calcolati con lo stato alla chiusura del minuto prima (gli acquisti sul minimo, le vendite sul massimo), poi si aggiorna lo stato; al massimo un evento per verso per operatore per minuto; un pezzo aperto in un minuto non si chiude nello stesso.

**Sbilancio (soglie storte)**, sui pezzi interi tenuti dall'operatore (I): sotto 15, d_su = d_giù = d, quota intera. Da 15 a meno di 30: per il compratore d_giù = 0,75 d, d_su = 1,5 d, quota 1/2. Da 30: d_giù = 0,5 d, d_su = 2 d, quota 1/4. Venditore a specchio. I = somma delle quote dei pezzi aperti.

**Indicatore di improbabilità L** (per ogni soglia d, serie di eventi a parte con cambio di verso a d e superamento a 2,525729 × d). Sorpresa di un evento: 0,08338161 se cambio di verso, 2,525729 se superamento. Sugli ultimi 50 eventi: Delta = (somma − 50 × H1) / radice(50 × H2), H1 = 0,2788, H2 = 0,439 (calcolati da p = e^(−2,525729); chi calcola li ricalcola con più cifre). L = 1 − Normale(Delta). Quota del pezzo nuovo per 0,5 se L < 0,5, per 0,1 se L < 0,1 (al posto del 0,5). Sotto 50 eventi L = 1.

## Quote, leva, spese
* Un'unità = **0,2% del conto iniziale** (20 $ su 10.000 $; servono quantità libere, come OANDA). Non si reinveste.
* Posizione netta per coppia = somma di tutti gli operatori. Se la somma dei valori netti delle coppie supera **5 volte il conto**, nessun pezzo che la aumenti (ordini saltati, contati). Si scrive il massimo raggiunto.
* Spese: differenza una volta per giro, all'ora in cui si compra (`spese.differenza`; ore con spesa per 3 del README per i pezzi comprati in quelle finestre); commissione dentro; niente scarto sugli ordini a limite. Interessi (`spese.notte`) sulla posizione netta di ogni coppia ogni notte, con il margine.
* Fine settimana: si tiene tutto; alla riapertura un ordine saltato si riempie al livello, non al prezzo migliore. Prezzo mancante: niente eventi. Al 31/12/2024 si chiude tutto a mercato.

## Versioni (tre, la prima è fissata)
* **A (fissata)**: come sopra.
* **B**: senza soglie storte e senza L (la costa nuda).
* **C**: come A, solo soglie 1% e 1,5% (gradini larghi, spesa più piccola rispetto al passo).

## Conteggio dei casi (2 gennaio 2027, senza rendimenti)
Eventi l'anno, soglie 0,25 / 0,5 / 1 / 1,5%, sulle chiusure al minuto: EURUSD 1136 / 312 / 86 / 37; USDJPY 1468 / 423 / 119 / 57; GBPJPY 2242 / 643 / 179 / 85; AUDNZD 803 / 198 / 53 / 23. Programma: `forex/ricerca/dati/p066/tmp/conta.py`. Decine di migliaia di pezzi l'anno su 23 coppie.

## Conto a mente
Un pezzo chiuso rende almeno 0,25% di 20 $ = 5 centesimi, la differenza ne porta via circa 1 su 12 (0,02%) e la regola severa di riempimento ne perde altri. Ma le perdite stanno nei pezzi rimasti aperti, e il conto vero lo dice solo la valutazione di ogni giorno. Dallo studio: circa 1% l'anno per volta il conto negli ultimi quattro anni; con l'esposizione prevista (da 1 a 5 volte) **1-5% l'anno** al netto, se la fonte ha ragione.
**Come può chiudere in guadagno ogni anno**: migliaia di piccole chiusure su 23 coppie poco legate, posizione piccola; un anno di tendenza forte e lunga (yen 2022, dollaro) è il pericolo.
Probabilità di passare l'esame, stima nostra: 0,07.

## Esame
Guadagno netto positivo, nessun anno 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie, contando le 3 versioni (`esame.py`). **La serie è il conto valutato ogni giorno alle 17:00, pezzi aperti compresi** (mai le sole operazioni chiuse).
Accanto: mesi in guadagno su 100, perdita peggiore dentro il giorno, pezzi aperti al massimo, ordini saltati per la leva, spese doppie; 15 gennaio 2015 (conto a parte su EURCHF e USDCHF con pezzi presi nel 2014, senza interessi), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024.

## 2025-2026 (solo se passa e col PASS del revisore)
Stessa versione e codice, stati ripresi dalla fine del 2024 senza pezzi: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita (a posizioni valutate); guadagno che sparisce con la differenza doppia (si scrive in cima); discesa oltre il 25% del conto (si scrive in cima).
