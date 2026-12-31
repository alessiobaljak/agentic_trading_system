# Prova 277: le società dove si lavora meglio (soddisfazione dei dipendenti)
Regole scritte il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Nessuna parente trovata nel controllo dei doppioni per nome (Edmans, Boustanifar, soddisfazione, Fortune, Great Place, dipendenti).

## Perché dovrebbe funzionare
La soddisfazione di chi lavora è un bene che non sta nel bilancio: il mercato la vede (la classifica è pubblica) ma la paga poco, perché conta come costo quello che invece trattiene le persone e alza i risultati negli anni.
Chi perde dall'altra parte: chi valuta la società solo sui numeri di bilancio e vende quando le spese per il personale sembrano alte.

Fonti:
* A. Edmans, «Does the stock market fully value intangibles? Employee satisfaction and equity prices», Journal of Financial Economics, 2011.
* H. Boustanifar e Y. D. Kang, «Employee Satisfaction and Long-Run Stock Returns, 1984-2020», Financial Analysts Journal 78(3), 2022, https://rpc.cfainstitute.org/research/financial-analysts-journal/2022/employee-satisfaction-long-run-stock-returns
  (riassunto letto con la ricerca web: portafoglio a quote uguali delle società in classifica, rifatto dopo l'annuncio di ogni anno, con un vantaggio di circa 2-2,7 punti l'anno; testo intero a pagamento).

## Dato
* Classifica annuale «100 Best Companies to Work For» (Fortune e Great Place to Work), anni 2016-2024: nomi delle società e **data di annuncio**, ognuna con l'indirizzo della pagina da cui viene.
* Prezzi: `stock/ricerca/serie_complete.py` (`barre_complete.parquet`, `attacca_serie()`), `o_a` e `c_a` passati da `correggi()` di `stock/ricerca/rettifiche.py`. SPY con i dividendi da `stock/ricerca/dati/SPY.csv`.
* **Disponibilità non verificata**: il controllo delle pagine è stato fermato da un blocco del codice e non è stato rifatto per altra via. Primo passo del ricercatore: raccogliere le 9 classifiche da fonti pubbliche gratuite, senza registrazioni.
  **Fermata obbligatoria**, prima di ogni rendimento, se manca anche un solo anno, o la data di annuncio di un anno, o se di un anno si legge meno dell'80% dei nomi: la prova resta «dato non disponibile».
* La classifica si legge com'era quell'anno: niente elenchi rifatti dopo.

## Universo
Le società in classifica con azioni (o ADR) quotate negli Stati Uniti alla data di annuncio. Una controllata conta con la capogruppo solo se la classifica nomina la capogruppo. Una società conta una volta sola. Fuori le private e le non quotate (si scrive quante, anno per anno). Il legame nome-società si fa a mano, con la data, e si salva in un file prima di calcolare.

## Segnale e ora in cui è noto
La classifica dell'anno è nota il giorno dell'annuncio. Si usa dal **quinto giorno di borsa dopo l'annuncio**, all'apertura.

## Entrata, uscita, quote, spese
* Si compra all'asta d'apertura, si tiene fino alla classifica dell'anno dopo, poi si passa alla nuova nello stesso modo. Prima della classifica 2016 si è in contanti (non si usa quella del 2015).
* Chi esce dalla borsa: si vende all'ultimo prezzo e i soldi restano in contanti fino al cambio successivo.
* Conto da 10.000 $, quote frazionarie (solo comprati, nessuna vendita allo scoperto, nessun debito).
* Spese di `stock/README.md`: scarto 0,02% per lato sulle 100 azioni più scambiate, 0,05% sulle altre, 0,0043 $ per azione per lato, tassa SEC e FINRA sulle vendite, dividendi incassati. Contanti agli interessi dei contanti (`stock/ricerca/contanti.py`).

## Versioni (due, nessun'altra)
* **V1, fissata**: quote uguali su tutta la classifica quotata, cambiata una volta l'anno.
* **V2**: solo le società presenti anche nella classifica dell'anno prima (per il 2016 serve la 2015, che si raccoglie solo per questo), quote uguali.

## Lettura scritta prima (V1)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni, con una discesa massima non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`stock/README.md`): Sharpe sopra quello dello SPY, e serie differenza V1 meno SPY con lo sconto per le 2 versioni.
3. Segnale rimescolato: 1.000 panieri a caso, ogni anno con lo stesso numero di società prese fra quelle con scambi medi simili (stessa fascia di un decimo, con `barre_complete`) e con le stesse date e spese. Il criterio 1 passa al massimo in 5 giri su 100 (cioè V1 sta nel 5% migliore).
4. Esame intero: `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` (V1 e V2), `n_versioni=2`, giudizio di `stock/ricerca/giudizio.py`: al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Si riporta anche, solo come informazione: anno per anno contro lo SPY, discesa, numero di società per anno, peso dei settori.

## Periodo chiuso
Solo se passano lettura, esame e revisione. Stesso codice, classifiche 2025 e 2026. Passa se il netto è positivo, rende più dello SPY degli stessi giorni con discesa non peggiore, Sharpe almeno la metà di quello del 2016-2024 e discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Due anni o più in perdita oltre gli interessi (è un paniere sempre investito: negli anni in cui la borsa scende scende anche lui); vantaggio di 2 punti l'anno troppo piccolo per arrivare a t 3 in nove anni; risultato che viene solo dal peso dei titoli tecnologici (allora i panieri rimescolati non lo distinguono o la discesa è peggiore).

## Stima onesta, prima del calcolo
Vantaggio atteso sullo SPY: 0-3 punti l'anno (dallo studio, al netto del fatto che dopo la pubblicazione di solito si riduce). Probabilità di battere il criterio del proprietario circa 0,3; di passare anche l'esame intero circa 0,03.

## Cosa si consegna
`AMBIGUITA.md`, classifiche e legami in file, codice, `varianti.csv`, `RISULTATI` con lettura, esame intero e tabella delle versioni contro lo SPY.
