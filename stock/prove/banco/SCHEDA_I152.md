# Scheda I152 — l'indagine della Fed sui prestiti alle imprese: fuori dall'indice quando le banche stringono più del solito

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I152 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Ogni trimestre la Fed chiede alle banche se stanno stringendo o allargando le condizioni dei prestiti alle imprese. Quando molte banche
stringono, nei mesi dopo arrivano meno credito, utili più bassi e rendimenti di borsa più bassi.

* Wilson, «Profitable Timing of the Stock Market with the Senior Loan Officer Survey», *Finance Research Letters* 54 (2023) 103733:
  testo non leggibile in copia libera; solo l'abstract (https://ideas.repec.org/a/eee/finlet/v54y2023ics154461232300106x.html: Sharpe
  1,9 contro 0,34, fuori campione 2005-2022) e il riassunto di CXO Advisory (il segnale di un'indagine vale per il trimestre dopo).
* Goyal, Welch e Zafirov, *Review of Financial Studies* 37 (2024), copia dal sito di Amit Goyal, sezione 3.2.3 (la variabile «crdstd»):
  t −1,67 sul 1990-2021; «Since 2003, crdstd performance has been unremarkable».
* Chava, Gallmeyer e Park, *Journal of Monetary Economics* (2015), solo l'abstract: condizioni più strette, rendimenti più bassi.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**; il segnale cambia solo una volta per trimestre.

## 3. Il segnale esatto

* **La variabile:** la percentuale netta delle banche americane che stringono le condizioni dei prestiti commerciali e industriali alle
  imprese grandi e medie (serie **DRTSCILM** di FRED, trimestrale, una riga per indagine regolare).
* **Quale valore vale per un trimestre q** (il riassunto dello studio: l'indagine di gennaio vale per aprile-giugno): quello
  dell'**ultima indagine regolare pubblicata entro l'ultimo giorno di borsa del trimestre q−1** (la data di pubblicazione dall'elenco
  della Fed, sotto). FRED non scrive a quale indagine corrisponde la data di ogni riga: prima del calcolo si confrontano tre righe con le
  tabelle pubblicate dalla Fed (una per anno, 2016, 2020, 2024) e si scrive l'abbinamento nei risultati; se non torna, il programma si
  ferma.
* **Ogni fine mese** si decide per il mese dopo con il valore x del suo trimestre: **dentro** (SPY al 98%) se x ≤ la **mediana dei
  valori dei 20 trimestri prima** (60 mesi; con meno di 20 quelli che ci sono, almeno 4; con meno di 4, fuori); fuori altrimenti. Nei
  mesi in mezzo al trimestre il segnale non cambia e non parte nessun ordine.
* Il verso è quello degli studi: più banche che stringono, rendimenti più bassi.

## 4. I dati

* DRTSCILM di FRED: https://fred.stlouisfed.org/graph/fredgraph.csv?id=DRTSCILM, gratuito, dal secondo trimestre del 1990.
* Le date di pubblicazione dell'indagine (Senior Loan Officer Opinion Survey): pagina della Fed https://www.federalreserve.gov/data/sloos.htm
  e il suo archivio; **caricatore nuovo, piccolo** (`stock/dati/sloos.py`): le date scritte a mano con la fonte, come `fomc.py`; solo le
  quattro indagini regolari dell'anno (le indagini speciali non entrano nella serie trimestrale).
* SPY di Alpaca, DTB3 del banco. Decisioni da fine gennaio 2016 (la mediana chiede la serie dal 2011, già pubblica).

## 5. La famiglia

**«SPY dentro o fuori»** (la forma delle prove 15, 16, 49, 50 e 69), con il ciclo del credito come la I99 e la I109.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 26, e allegato C): t atteso per noi con i costi circa 0,4-0,5 (da
0,3 a 0,9); per la parte della miscela senza marzo 2020 circa 0. Goyal, Welch e Zafirov: quasi tutto il buon risultato viene dai primi
quattro anni del campione; il tempo del mercato guadagna 0,10-0,11 di Sharpe, mai in modo significativo. Lo scettico ha contato sulla
serie FRED che con la regola del segno (fuori se più banche stringono che allargano) si starebbe fuori in 20 trimestri su 36 del
2016-2024 (non è la regola di questa scheda).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il modello di Wilson** (pesi da un modello di rendimento e rischio tarato sui primi 15 anni) non si legge: dentro o fuori con la
  mediana dei 5 anni prima (la regola della prova 69); conta il verso, non il numero.
* **Il ritardo di un trimestre intero** (il valore del trimestre prima): quello del riassunto dello studio; è anche la lettura più
  prudente sulla data di pubblicazione.
* **Il 2016-2022 è dentro il campione di Wilson** (1990-2022): non è una conferma.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, si calcola anche quello prima del
  revisore; sono anni degli studi: si leggono e basta.
