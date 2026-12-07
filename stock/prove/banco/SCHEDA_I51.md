# Scheda I51 — i fondi a leva su una sola azione e la notte dopo

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I51 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

I fondi a leva (o al contrario) su una sola azione (Tesla, Nvidia, MicroStrategy...) devono comprare l'azione alla chiusura nei giorni di
salita e venderla nei giorni di discesa, per tenere la leva. Quella spinta di fine giornata dovrebbe tornare indietro nella notte.

* Riga del registro (21 novembre 2026): 48 fondi nati fra luglio 2022 e dicembre 2024 (elenco dell'agente di ricerca, **non salvato** nel
  repository: si rifà, punto 3).
* Contro: Zhao, «Preying on Leveraged ETFs» (arXiv, agosto 2026): su otto azioni con fondi a due volte dal 2024 nessun ritorno indietro
  significativo nella notte; Barbon e altri (2022): la spinta dei fondi a leva sparisce entro l'apertura, Sharpe 0,05 dopo i costi.

## 2. La forma

**Nessuna delle cinque senza cambiarla.** La più vicina è la **C** (2% del conto, SPY dall'altra parte) con l'ingresso all'**asta di
chiusura** e l'uscita all'**asta d'apertura del giorno dopo** (una notte).

## 3. L'evento esatto

* **L'elenco dei fondi**, fissato in un file prima del calcolo: tutti i fondi quotati in America a leva (oltre 1 volta) o al contrario
  (meno 1 volta o oltre) su **una sola azione** americana, con il primo giorno di scambi entro il 31 dicembre 2024, dalle pagine degli
  emittenti (Direxion, GraniteShares, AXS, Tradr, Defiance, REX, Leverage Shares, ProShares e gli altri che ci sono) e dai depositi alla
  SEC; per ognuno l'azione sotto, la leva, il primo e l'ultimo giorno di scambi. I fondi chiusi restano nell'elenco.
* **Quali azioni:** in un giorno, quelle con almeno un fondo dell'elenco vivo quel giorno (anche i fondi al contrario spingono nello stesso
  verso: comprano nei giorni di salita).
* **Il segno:** il rendimento dalla chiusura del giorno prima al prezzo delle **15:45** (chiusura della barra da 1 minuto delle 15:44).
  Positivo: si vende allo scoperto all'asta di chiusura; negativo: si compra all'asta di chiusura; zero: niente.
* **Uscita:** all'asta d'apertura del giorno di borsa dopo. 2% del conto per azione; lo SPY dall'altra parte (un solo ordine per giorno).
  Al massimo 40 aperti.

## 4. I dati

* **L'elenco dei fondi:** da costruire a mano (gratis) dalle pagine degli emittenti e da EDGAR, scritto in un file prima di guardare i
  prezzi.
* Barre da 1 minuto di Alpaca delle azioni e dello SPY alle 15:44, chiusure e aperture giornaliere. Gratis. Il periodo comincia con il
  primo fondo (estate 2022) e finisce il 31 dicembre 2024: circa due anni e mezzo.
* **Dato che manca** (non serve a questa variante): il patrimonio giorno per giorno di ogni fondo, per pesare la spinta (azioni in
  circolazione dei fondi: gli emittenti danno quasi solo l'oggi; lo storico si compra da Bloomberg o ETF Global, prezzo non verificato).

## 5. La famiglia

**«l'ultima mezz'ora e la chiusura»** (prove 1, 45 e 47), con la I92: la spinta dei ribilanciamenti di fine giornata.

## 6. La previsione scritta prima (non decide)

Nessun t stimato. La riga del 21 novembre la chiudeva senza prova per Zhao (nessun ritorno nella notte, nemmeno su Nvidia e AMD) e per
Barbon e altri (Sharpe 0,05 dopo i costi).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Solo il segno, non la taglia della spinta:** senza il patrimonio storico dei fondi; i giorni con una spinta piccola entrano lo stesso
  (lettura semplice, senza soglie scelte).
* **Il segno alle 15:45:** gli ordini per l'asta di chiusura vanno mandati prima delle 15:50; il segno vero della giornata può cambiare
  negli ultimi minuti.
* **Poca storia:** circa due anni e mezzo; l'esame resta quello della forma (dal primo giorno con un fondo).
* **I costi** alle aste della forma (lo scarto misurato) e la versione con i costi doppi.
