# Scheda I92 — fare da controparte ai fondi indice all'asta di chiusura

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I92 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

All'asta di chiusura comprano e vendono soprattutto i fondi indice e chi non ha fretta di informazioni: il prezzo d'asta si allontana da
quello di un attimo prima, e nella notte torna indietro. Chi fa da controparte a quello scarto incassa il ritorno.

* Bogousslavsky e Muravyev, «Who Trades at the Close? Implications for Price Discovery, Liquidity, and Disagreement» (versione di lavoro,
  testo intero), pagine 3-4 e tabella 4: scarto medio del prezzo d'asta dal punto medio delle 16:00 di 8,1 punti base (2,66 nelle grandi),
  oltre 0,63% nell'1% dei giorni; lo scarto **torna indietro del tutto nella notte** per le grandi, da un terzo a metà nella prima mezz'ora
  dopo la chiusura.

## 2. La forma

**Nessuna delle cinque senza cambiarla.** Lo scarto si conosce solo dopo l'asta: si entra nella seduta della sera e si esce all'apertura.
La più vicina è la **C** (2% del conto, SPY dall'altra parte), con l'ingresso alle **16:15** e l'uscita all'**apertura del giorno dopo**.

## 3. L'evento esatto

* **Cos'è:** in un giorno di borsa, per un membro dell'S&P 500, lo **scarto d'asta** = prezzo ufficiale di chiusura / ultimo prezzo prima
  delle 16:00 (chiusura della barra da 1 minuto delle 15:59) − 1. Conta se il suo valore assoluto è **almeno 0,5%** (la soglia
  dell'idea del 5 dicembre, scritta prima dei dati).
* **Il verso:** scarto positivo: venduto allo scoperto; negativo: comprato. 2% del conto; lo SPY dall'altra parte (un solo ordine).
* **Ingresso:** alle 16:15, al prezzo di chiusura della barra da 1 minuto delle 16:14 (seduta della sera). Senza quella barra il titolo
  quel giorno non entra.
* **Uscita:** all'asta d'apertura del giorno di borsa dopo. Al massimo 40 eventi in un giorno: oltre, i più grandi in valore assoluto
  dello scarto; gli altri si saltano e si contano.

## 4. I dati

* **Il prezzo ufficiale di chiusura:** la stampa dell'asta di chiusura negli scambi di Alpaca (`alpaca.scambi`, fra le 16:00:00 e le
  16:01:00, con la condizione d'asta); senza quella stampa il titolo quel giorno non conta (le chiusure giornaliere di Alpaca possono
  differire da quelle ufficiali, prova 25c).
* Barre da 1 minuto di Alpaca della seduta regolare e della sera (15:59 e 16:14) per i membri e lo SPY: si chiedono solo quei minuti.
  Caricatore nuovo piccolo (scambi e barre di pochi minuti per giorno, per molti titoli). Gratis. Dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**«l'ultima mezz'ora e la chiusura»** (prove 1, 45 e 47), con la I51.

## 6. La previsione scritta prima (non decide)

Il revisore del 5 dicembre l'aveva scartata così: nelle grandi l'impatto all'asta è di circa 1 punto base (tabella 4 dello studio); una
soglia dello 0,5% scatterebbe per il movimento di borsa, non per l'asta; e il demo non può verificarla.

## 7. I punti che la forma lascia aperti, chiusi prima

* **I costi della sera:** **20 punti base per lato** fuori seduta (misura 36b sull'S&P 500), 40 nella versione con i costi doppi;
  all'apertura i costi della forma.
* **L'ultimo prezzo e non il punto medio delle 16:00** dello studio: le quotazioni per tutti i titoli e tutti i giorni sarebbero troppe.
* **Il riempimento alle 16:15:** nella seduta della sera Alpaca accetta solo ordini limite; si suppone eseguito al prezzo della barra
  più il costo della sera (lettura ottimista, scritta qui).
* **Lo scarto torna in parte prima delle 16:15:** quella parte si perde; è il prezzo di non avere i dati dello squilibrio d'asta (a
  pagamento: le informazioni sugli squilibri di NYSE e Nasdaq, abbonamenti alle borse, prezzo non verificato).
