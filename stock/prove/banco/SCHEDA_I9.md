# Scheda I9 — tenere lo SPY solo di notte, con gli ordini d'asta

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I9 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quasi tutto il guadagno delle azioni americane arriva fra la chiusura e l'apertura del giorno dopo; durante la seduta è vicino a zero. La
prova 4 lo ha visto (senza costi Sharpe 0,90-0,98, vicino al tenere sempre) ma i costi degli ordini a mercato (circa 2 punti base al
giorno) lo hanno portato a 0,54-0,60. Con gli ordini all'asta di chiusura e all'asta di apertura non si paga lo scarto fra domanda e
offerta: restano lo slittamento e la commissione.

* Lou, Polk e Skouras, «A tug of war: overnight versus intraday expected returns», *Journal of Financial Economics* 134 (2019); Cliff,
  Cooper e Gulen, «Return differences between trading and non-trading hours: like night and day» (2008): gli studi della prova 4
  (`prove/P004_notte.md`).

## 2. La forma

**B con un passo diverso, «notte»**, da aggiungere al banco: ogni giorno di borsa si compra all'asta di chiusura e si vende all'asta di
apertura del giorno dopo; di giorno si sta fuori. Il segnale è sempre acceso: non c'è una variabile, c'è solo l'orario.

## 3. Il segnale esatto

* **Ogni giorno di borsa D** (tranne l'ultimo del periodo): ordine all'**asta di chiusura** di D per comprare SPY per il 98% del valore
  del conto (azioni intere), eseguito alla chiusura ufficiale di D; ordine all'**asta di apertura** del giorno di borsa dopo per vendere
  tutto, eseguito all'apertura ufficiale.
* **I prezzi:** apertura e chiusura ufficiali dello SPY di Yahoo (come la prova 25c, che ha trovato le chiusure giornaliere di Alpaca
  diverse da quelle ufficiali), non rettificate; i dividendi a parte.
* **I dividendi:** il giorno di stacco il dividendo spetta a chi ha tenuto la notte prima (si compra alla chiusura del giorno prima dello
  stacco): si accredita all'apertura dello stacco, prima della vendita.
* **I costi** (fissati qui, come gli ordini d'asta della prova 69): **2 punti base di slittamento per lato** (anche all'apertura) più le
  commissioni di Interactive Brokers «fisso»; nessuno scarto. Costi doppi: 4 punti base per lato e commissioni doppie.
* **Precisazione prima del calcolo (8 dicembre 2026)**, dopo la revisione separata dei lotti 3-5: le regole comuni (`BANCO.md`,
  secondo allargamento della forma B: «con i costi di due ordini a mercato») e questa scheda non dicevano la stessa cosa. **Vince la
  regola comune**: l'esito si decide con i costi di due ordini a mercato del banco per lo SPY (`p011.costi_per`: a ogni ordine 5 punti
  base di metà scarto più 2 di slittamento, più la commissione; doppi con i costi doppi), come la prova 73 fa pagare all'asta di
  chiusura. I costi d'asta di questa scheda (2 punti base, niente scarto) si mostrano accanto, da leggere, con l'esame rifatto con
  quei costi. **Se la I9 passasse solo con i costi di questa scheda, è una domanda aperta per il revisore e per il proprietario**: non
  è un sì.
* **I contanti:** il tasso dei buoni del banco sul contante della chiusura (il 2% che resta); il contante di giorno non rende.

## 4. I dati

* SPY di Yahoo con apertura e chiusura (`stock/dati/yahoo.py`, già nostro), DTB3 del banco. Nessun caricatore nuovo; serve il passo
  «notte» nel banco. Dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**«la notte»** (prova 4).

## 6. La previsione scritta prima (non decide)

Dalla riga del registro (25 novembre): dai numeri della prova 4 ogni punto base di costo al giorno toglie circa 0,18 allo Sharpe; con le
aste restano slittamento e commissione, circa 1,3 punti base, quindi circa 0,67 contro 0,87 del tenere lo SPY; anche con la sola
commissione circa 0,85, un pari. Sul conto demo gli ordini all'asta d'apertura del 12 novembre 2026 sono scaduti senza esecuzione
(`avanti/MISCELA.md`).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Solo lo SPY** (la riga dice SPY e QQQ): una sola variante, l'indice della forma B.
* **2 punti base per lato all'asta**: la regola della prova 69 per l'asta di chiusura, usata anche per quella di apertura; copre anche
  la differenza fra l'apertura di Yahoo e il prezzo d'asta vero.
* **Il fine settimana e le feste** si tengono (la notte dal venerdì al lunedì è una notte).
* **Gli ordini d'asta non eseguiti** (visti sul demo) nella prova non esistono: ogni ordine si esegue. Si scrive nei risultati come limite.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, si calcola anche quello prima del
  revisore; sono gli anni degli studi: si leggono e basta.
