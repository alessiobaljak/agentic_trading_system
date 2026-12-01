# Prova 59 — vendere opzioni sull'indice con la perdita limitata: il «condor» mensile sull'S&P 500 della CBOE

Regole scritte il 1° dicembre 2026 **prima di qualsiasi calcolo** (idea I62 di `REGISTRO.md`, dall'audit del 27 novembre), committate
prima del programma. È la prima prova con lo Sharpe contato **oltre i contanti** (`METODO.md`, sezione 4, regola del 30 novembre).
Contano come **2 prove** (la strategia da sola, e la miscela con lei).

**Cosa si è visto prima di scrivere.** Solo che i file della CBOE si scaricano e quante righe hanno per anno (il CNDR ha tutti i giorni
dal giugno 1986, il PUT solo dal 2007, il WPUT dal 2006, il BXM dal 2002), e il primo e l'ultimo valore del CNDR (100 il 20 giugno 1986,
801,93 il 30 novembre 2026). Nessun rendimento per periodo, nessuno Sharpe. Il regolamento dell'indice è stato letto
(`https://cdn.cboe.com/api/global/us_indices/governance/CNDR_Methodology.pdf`).

## Perché dovrebbe funzionare

Chi compra un'opzione sull'indice paga in media più di quanto l'opzione renda: è il **premio per il rischio di volatilità**, il compenso
per vendere un'assicurazione (Carr e Wu, «Variance Risk Premiums», Review of Financial Studies 22, 2009; Bondarenko, 2016, per la vendita
di put sull'S&P 500 della CBOE). La prova 52 ha visto che il premio c'è, ma vendendolo con SVXY la perdita arrivò al 60%. Qui si vende
**con la perdita limitata**: l'indice CNDR della CBOE vende ogni mese una put e una call fuori dai soldi (delta circa 0,20) e compra le
ali (delta circa 0,05), e tiene in buoni del Tesoro **dieci volte la perdita massima** delle opzioni: un mese non può perdere più del 10%
circa. È una famiglia mai provata sulle azioni (vendita di opzioni).

**Sospetti scritti prima.**
* L'indice prima del suo lancio (2015) è **ricostruito** dalla CBOE sui prezzi di allora, non è stato eseguito da nessuno.
* L'indice entra al **prezzo medio** fra domanda e offerta: i costi veri non ci sono, e per le opzioni lontane dai soldi sono grandi
  rispetto al premio. Qui si stimano con un modello (sotto), fissato prima e senza dati delle opzioni: può sbagliare.
* Il premio è piccolo rispetto al rischio di coda: un anno con due mesi da −10% cancella molti mesi buoni.
* Il «condor» perde se il mercato si muove molto in **tutte e due** le direzioni: la correlazione con lo SPY e con la miscela non si sa
  prima.
* Gli anni 1994-2015 sono quelli in cui gli studi hanno trovato il premio: si leggono e basta (`METODO.md`, sezione 4). La famiglia
  «volatilità» ha già aperto il periodo chiuso (prova 15, come scritto nell'idea): se passa, la conferma viene solo dai giorni in avanti
  dal 1° ottobre 2026, misurati a tavolino (idea I75). **Decide il 2016-2024.**

## I dati (tutti gratuiti, scaricati senza chiavi; nessun valore entra nel repository)

* **CNDR**, **PUT**, **WPUT**, **BXM**, **SPX** e **VIX**: chiusure giornaliere della CBOE,
  `https://cdn.cboe.com/api/global/us_indices/daily_prices/{SIMBOLO}_History.csv` (il server rimanda a `cdn-api.cboe.com`).
* **SPY** rettificato per dividendi e frazionamenti, da Yahoo (come la prova 54, `p054.spy`).
* **DTB3** di FRED, il tasso dei buoni del Tesoro a tre mesi (come la prova 54, `p054.dtb3`).
* La serie della miscela della prova 25 (`prove/serie/P025_miscela.csv`) e tutte le serie del conto (`carica_serie`).

## La regola

* **La strategia** è il CNDR così com'è: il rendimento di ogni giorno è quello dell'indice (comprende già l'interesse dei buoni del
  Tesoro sul conto), meno i costi del giorno del cambio (sotto).
* **Il giorno del cambio** è il terzo venerdì di ogni mese (il giorno di borsa prima, se è festa), come il regolamento; si prende dai
  giorni di borsa del file del CNDR. Le opzioni vecchie scadono in contanti al prezzo d'apertura (nessun costo), le nuove si vendono e si
  comprano quel giorno.
* **Periodo che decide: dal 4 gennaio 2016 al 31 dicembre 2024.** Da leggere con lo stesso esame: dal 3 gennaio 1994 al 31 dicembre 2015.
  Il periodo chiuso (2025-settembre 2026) non si usa. Da leggere anche i giorni dal 1° ottobre 2026 all'ultimo disponibile.
* Nessun numero scelto sui dati: delta, ali, dieci volte la perdita massima e giorno del cambio sono quelli del regolamento della CBOE.

## I costi (fissati prima, senza dati delle opzioni)

Per ogni giorno del cambio, con le chiusure **del giorno di borsa prima** (niente sguardo al futuro):
* **Il modello delle opzioni**: la formula di Black senza tassi né dividendi, con la volatilità σ = VIX/100 per tutte e quattro le
  opzioni (si ignora la differenza fra le volatilità delle put e delle call: le ali delle put sono in realtà più larghe, quindi il conto
  è più piccolo del vero e i costi qui sono un po' più alti del vero, a sfavore della strategia) e T = i giorni di calendario fino al
  cambio dopo / 365. I prezzi d'esercizio sono quelli con il delta esatto: put −0,20 e −0,05, call 0,20 e 0,05.
* **La perdita massima** W = la più larga delle due ali (put −0,20 meno put −0,05; call 0,05 meno call 0,20), in punti dell'indice. Il
  conto vale 10 × W, come il regolamento.
* **Lo scarto**: per ognuna delle quattro opzioni, metà di uno scarto fra domanda e offerta pari al **5% del prezzo** dell'opzione, con un
  minimo di **0,10 punti** (il passo minimo delle opzioni sull'S&P 500 sopra i 3 dollari; sotto è 0,05: si tiene 0,10, a sfavore).
* **Le commissioni**: chi ha 100'000 dollari non può vendere un condor sull'S&P 500 (servirebbero circa 10 × W × 100 dollari); si usano le
  opzioni XSP (un decimo dell'indice). **1 dollaro per opzione** (Interactive Brokers più la borsa), quattro opzioni per condor: in punti
  dell'indice per condor, 4 × 1 / 10 = 0,4 punti dell'S&P 500 per ogni condor da 10 × W (un condor XSP vale un decimo di uno SPX).
* **Il costo del giorno del cambio**, come parte del conto: (somma dei quattro mezzi scarti + 0,4) / (10 × W). Si toglie dal rendimento
  del giorno del cambio. Versione con tutti i costi raddoppiati.
* Le azioni intere (pochi condor XSP con 100'000 dollari) non si contano: si scrive accanto quanti condor XSP servirebbero in media.

## L'esame (uguale alle prove 28 e 30-58, con lo Sharpe oltre i contanti dalla prova 59)

Ogni Sharpe, il t e l'asticella si calcolano sui rendimenti **meno il rendimento dei contanti dello stesso giorno** (DTB3 del giorno
prima /360 per i giorni di calendario dalla chiusura prima, `riesame_contanti.oltre_i_contanti`), per la strategia, lo SPY, la miscela e
la miscela nuova; per l'asticella anche tutte le serie del conto. I trimestri contano il guadagno oltre i contanti.

**Da sola, sul 2016-2024:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con
tutte le serie del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i
costi doppi; (4) almeno il 60% dei trimestri in guadagno.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** il 1994-2015 con lo stesso esame; i giorni dal 1° ottobre 2026; lo Sharpe senza costi e
con i contanti a zero (come le prove prima della 54); PUT, WPUT e BXM lordi negli anni che hanno, con lo Sharpe oltre i contanti; la
correlazione con lo SPY; il mese peggiore e la perdita massima dal picco; i costi per anno e la loro parte del premio; W e il numero di
condor XSP medi; l'anno per anno; febbraio 2018, marzo 2020 e il 2022 a parte; il confronto con la prova 52 (SVXY) sugli stessi giorni.

**Se passa uno dei due esami:** revisore separato, poi la misura a tavolino sui giorni in avanti (la famiglia ha già usato il periodo
chiuso); prima del demo servono i prezzi veri delle opzioni XSP per misurare lo scarto.

## Ambiguità chiuse il 1° dicembre 2026, prima del calcolo (dalla verifica del programma)

* **Un terzo venerdì che manca solo nel file del CNDR** (il 16 ottobre 2020: giorno di borsa normale, c'è nei file dello SPX e del VIX)
  resta il giorno del cambio, come il regolamento: è un buco del file, non una festa. Le chiusure sono quelle del giorno di borsa prima
  (il 15), e il costo si toglie dal primo rendimento del file dopo, che comprende il venerdì. «Il giorno di borsa prima» vale solo per le
  feste vere (i venerdì santi).
* **Gli altri buchi del file del CNDR** (31 gennaio 1997, 3 dicembre 2018, 5 luglio 2019): il rendimento del giorno dopo copre due
  giorni; lo SPY e i contanti si prendono sugli stessi giorni del CNDR, la miscela sui giorni in comune.
* **«Sharpe senza costi e con i contanti a zero»** si legge come due righe: lo Sharpe senza costi oltre i contanti, e lo Sharpe sui
  rendimenti grezzi (l'interesse dei buoni è dentro l'indice).
* **«La loro parte del premio»**: il premio è l'incasso netto del condor nello stesso modello di Black, diviso 10 × W.
* **La correlazione** con la miscela e con lo SPY si calcola sui rendimenti grezzi (le regole chiedono oltre i contanti solo Sharpe, t,
  asticella e trimestri).
