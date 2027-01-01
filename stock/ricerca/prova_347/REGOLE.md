# Prova 347: madri e figlie quotate, quando la madre si stacca dal valore della sua quota

Scritte il 1° gennaio 2027 dallo scout delle azioni, prima di ogni rendimento. Fatto finora sui dati: solo il conto dei casi del 2019.

## Perché dovrebbe funzionare
Alcune società quotate possiedono una fetta grande di un'altra società quotata. Una parte del loro valore di borsa è quella fetta, e il suo prezzo si vede ogni secondo. Chi compra la madre e chi compra la figlia sono spesso investitori diversi; quando una
delle due si muove molto senza l'altra, una parte dello scarto può essere solo pressione di chi compra o vende in fretta, e rientra. Chi paga: chi deve uscire subito da una delle due. Perché resta: la fetta non si legge nei prezzi, va ricostruita dai moduli; le coppie
sono poche; servono acquisto e vendita allo scoperto insieme.

Fonti: Lamont e Thaler 2003, «Can the Market Add and Subtract? Mispricing in Tech Stock Carve-outs» (Journal of Political Economy); Mitchell, Pulvino e Stafford 2002, «Limited Arbitrage in Equity Markets» (Journal of Finance 57, 551-584: 82 casi
1985-2000 in cui la madre valeva meno della sua fetta; circa il 30% non si è chiuso; https://www.hbs.edu/ris/Publication%20Files/Limited%20Arbitrage%20in%20Equity%20Markets_b0527518-7bfb-435b-a926-7a6d235693db.pdf).
**Detto onestamente:** i due studi guardano scarti estremi e lunghi. Lo scarto di pochi giorni usato qui è un'idea mia sullo stesso meccanismo: nessuno studio ne dà il guadagno. La ricerca fra i video non ha trovato regole.

Parenti nel registro (solo nomi): 99 (due classi della stessa società), 33 (coppie scelte dalla somiglianza dei prezzi), 210 (scambi di azioni fra madre e controllata), 276 (chi ha più attività segue chi ne ha una). Domanda diversa: la coppia nasce dal
possesso dichiarato di una fetta, e il peso della figlia nel confronto è il valore di quella fetta.

## Dati (gratuiti, controllati)
* Moduli degli amministratori e dei grandi soci (3, 4, 5), archivi trimestrali della SEC «insider-transactions-data-sets», dal 2006: 2016-2019 già scaricati in `ricerca/dati/p347/form345/`; servono 2014-2024.
* Prezzi: `ricerca/dati/barre_tutte.parquet` e `legame_tutte.parquet`, con `rettifiche.correggi()`; SPY da `ricerca/dati/SPY.csv`.
* Numero di azioni della madre: `ricerca/dati/azioni_frontespizio.parquet`, usato dopo `depositato`; sotto 1 milione non vale.
* Settore della madre (codice SIC): `data.sec.gov/submissions/CIK##########.json` (è quello di oggi: si scrive).
* Notizie proprie (solo versione B): `ricerca/dati/p184/depositi.parquet`.
* Codice del conteggio: `ricerca/dati/p347/tmp/conta.py`.

## La coppia (rifatta con i soli moduli depositati prima del giorno del segnale)
* Madre: società con prezzi propri che in un modulo 3, 4 o 5 sulla figlia è segnata come socio oltre il 10%. Figlia: l'emittente del modulo, con prezzi propri. Madre diversa dalla figlia.
* Madri finanziarie fuori (codice SIC 6000-6299: banche e gestori di fondi, la fetta spesso è dei clienti).
* Quota posseduta: dall'ultimo modulo, per ogni titolo e modo di possesso vale l'ultima riga, poi il gruppo più grande. Uscita: se una riga di cessione lascia zero e toglie almeno il 90% del massimo mostrato nel modulo, la quota è zero. Ultimo modulo non più vecchio di 730 giorni.
* w = valore di borsa della fetta diviso valore di borsa della madre (prezzi grezzi del giorno). La coppia vale se 0,20 ≤ w ≤ 3, i due prezzi sono da 5 $ e la mediana a 20 sedute degli scambi è da 1 milione di $ per tutte e due.
* Nel calcolo del confronto w si taglia a 1 (chiamato v).

## Segnale (noto alla chiusura del giorno t)
* e5 = rendimento della madre su 5 sedute − [v × figlia su 5 sedute + (1 − v) × SPY su 5 sedute], con i prezzi rettificati.
* z = e5 / (deviazione di e1 su 60 sedute, chiuse 5 sedute prima, × radice di 5); e1 è lo stesso scarto di un giorno.
* Caso: |z| ≥ 2 e |e5| ≥ 3%. Una sola posizione aperta per coppia.

## Entrata, uscita, quote, spese
* Entrata all'asta d'apertura di t+1. Madre rimasta indietro (e5 < 0): si compra la madre e si vendono allo scoperto v di figlia e (1 − v) di SPY. Madre scappata avanti: il contrario.
* Gamba della madre 25% del conto, copertura 25% del conto (v × 25% figlia, il resto SPY). Quote intere; al massimo 4 posizioni (200% fra comprato e venduto); con più segnali lo stesso giorno prima lo |z| più alto. Se il prezzo della figlia non permette una quota intera, quel pezzo va sullo SPY (lo si conta).
* Uscita all'asta d'apertura del giorno dopo la prima chiusura in cui lo scarto accumulato dall'entrata ha recuperato almeno metà di e5, oppure dopo 10 sedute. Titolo che sparisce: ultima chiusura.
* Spese da `stock/README.md`: tasse di vendita SEC e FINRA, 0,0043 $ per azione per lato in asta, scarto zero in asta, dividendi pagati sui corti e incassati sui lunghi, prestito 3% l'anno sui corti (accanto zero e 15%), regole del margine e del debito, regola 201 (la vendita allo scoperto dopo un calo del 10% si salta, e con lei il caso).
  Accanto, solo come informazione: 0,05% per lato; senza i titoli oggi non facili da prestare. Contanti con interessi come in `giudizio.py`.
* Conto di partenza 10.000 $: ogni gamba circa 2.500 $, le quote intere non sono un problema; si riporta quanto è venduto davvero.

## Quanti casi (contati sul 2019, tutti i filtri, con la regola delle madri finanziarie)
631 coppie «socio oltre il 10% quotato» fra il 2016 e il 2019; **46 casi nel 2019**, su 18 coppie e 41 giorni diversi. Senza chi ha un comunicato 1.01, 2.01 o 2.02 di madre o figlia nei 7 giorni prima: 26 casi. Con w ≥ 0,5: 19. Scarto mediano |e5| circa 9% (nei casi senza notizie proprie).
Dieci letti a mano: coppie vere (Marathon Petroleum e MPLX, Cheniere e Cheniere Partners, Cannae e Ceridian, Equitrans ed EQM, iStar e Safehold, Scientific Games e SciPlay, Cellectis e Calyxt). Nella prima prova di conteggio erano passate false coppie di scorpori già distribuiti (Vornado e JBG): la regola dell'uscita le toglie, e il ricercatore lo ricontrolla.
Difetti noti: molte coppie del 2019 sono di oleodotti ed energia (un settore solo); la quota dei moduli può non contare tutte le classi (fetta sottostimata).
**Minimo per leggere la prova: 200 casi nel 2016-2024** per la versione A (circa metà di 46 × 9). Sotto, non si legge.

## Il conto a mente
46 casi l'anno × recupero medio ipotizzato del 2% sulla gamba della madre (ipotesi mia: circa un quarto dello scarto; nessuno studio) × 25% del conto = circa 23% lordo; spese e prestito circa 1 punto; interessi sui contanti a parte. Arriva sopra lo SPY solo se il recupero c'è. Probabilità che passi l'esame: bassa (circa 1 su 10, stima mia).

## Come guadagna un anno in cui la borsa scende
Ogni posizione è comprata e venduta per la stessa somma fra madre, figlia e SPY: il conto non segue la borsa, e lo scarto può rientrare in qualunque anno. Negli anni di panico gli scarti sono più larghi e possono allargarsi ancora.

## Versioni (solo queste tre, fissata la A)
* **A (fissata)**: le regole sopra.
* **B**: come A, senza i casi con un comunicato 1.01, 2.01 o 2.02 di madre o figlia nei 7 giorni prima (lo scarto nato da una notizia propria è informazione).
* **C**: come A, solo coppie con w ≥ 0,5.

## Lettura scritta prima (2016-2024)
1. Criterio del proprietario: la versione A rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`), sia lo Sharpe sopra quello dello SPY sia la serie differenza.
3. Segnale rimescolato: 100 giri con le date dei casi mescolate fra i giorni validi della stessa coppia (stesso verso, stessa durata); il criterio del punto 1 passa al massimo 5 volte.
4. Almeno 200 casi.
5. Esame intero (`ricerca/giudizio.py`): **nessun anno del 2016-2024 in perdita** oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
Tutto obbligatorio.

## 2025-2026 (solo se passa tutto e il revisore dà PASS; stesso codice)
Passa se la versione A rende più dello SPY degli stessi giorni con una discesa non peggiore, è in guadagno oltre gli interessi e fa almeno 50 casi.

## Cosa la fa fallire
Lo scarto dopo i 5 giorni continua invece di rientrare (fusioni, ricompra della figlia, crisi della madre); pochi casi fuori dagli anni degli oleodotti; un anno con pochi casi e uno grande andato male; figlie non vendibili allo scoperto.
