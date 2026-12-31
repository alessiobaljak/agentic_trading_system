# Prova 293: i reclami dei clienti come allarme sui conti futuri (regole scritte prima, 31 dicembre 2026)

## Perché dovrebbe funzionare
L'autorità americana per la tutela dei consumatori finanziari (CFPB) pubblica ogni giorno i reclami ricevuti, società per società. Un aumento insolito dei reclami di una banca, di un emittente di carte, di un gestore di mutui o di prestiti
dice prima dei bilanci che qualcosa si sta rompendo (clienti in difficoltà, pratiche che portano multe, sistemi che non funzionano). Chi guarda solo prezzi e bilanci arriva tardi; pochi investitori ordinano questo archivio per società quotata.
Perché forte: **dato mai usato** nella ricerca. Studi vicini (guardano la reazione alla pubblicazione, non la previsione a un mese: nessuno trovato che provi la previsione): Dou e Roh, «Public Disclosure and Consumer Financial Protection»,
Journal of Financial and Quantitative Analysis; Kleymenova e altri, bozza FDIC 2024 (https://www.fdic.gov/system/files/2024-09/kleymenova-paper-090324.pdf). I reclami non sono verificati dall'autorità.

## Dati e disponibilità
- https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/ (gratuito, senza registrazione; risposta 200 il 31/12/2026: 6.735.056 reclami 2016-2024, 6.500 nomi di società). Si scaricano solo i conteggi per società e mese
  di ricevimento (un filtro `date_received_min`/`max` per mese, lettura del gruppo `company`; scarico dal 2015 per la base di confronto).
- Legame nome-società quotata fatto a mano prima di ogni rendimento, in `legame_reclami.csv`: per ogni nome con almeno 100 reclami nel 2015-2024 il simbolo quotato negli Stati Uniti, con le date di inizio e fine (fusioni, cambi di nome, uscite dalla borsa: per esempio le banche
  sparite restano fino all'ultimo giorno). Controllate le prime 40: circa 25 sono quotate; si stima fra 40 e 70 società in tutto (si scrive il numero).
- Prezzi: `dati/barre_complete.parquet` con `correggi()` di `ricerca/rettifiche.py`; SPY da `dati/SPY.csv`.

## Universo
Ogni fine mese: le società del legame con almeno 30 reclami ricevuti nei 12 mesi precedenti la finestra, prezzo almeno 5 $, scambi mediani di 20 giorni almeno 5 milioni $. Sotto 20 società il mese si passa in contanti.

## Segnale (noto all'ultima chiusura del mese m)
Reclami **ricevuti** nei mesi m-3, m-2, m-1 (l'ultimo è chiuso da un mese: l'archivio pubblica con fino a 15 giorni di ritardo). Il mese m non si usa.
- **V1 (fissata)**: media mensile dei reclami in m-3..m-1 divisa per la media mensile dei 12 mesi prima (m-15..m-4), poi il posto in classifica fra le società del mese (così un'ondata che colpisce tutti si annulla).
- **V2**: reclami di m-3..m-1 divisi per la capitalizzazione (azioni dal frontespizio già depositato, `dati/azioni_frontespizio.parquet`), stessa classifica.
Si vende allo scoperto il terzo con il segnale più alto e si compra il terzo con il più basso.

## Entrata, uscita, quote, spese
- Entrata e uscita nell'asta di chiusura del primo giorno del mese m+1, si tiene un mese. Pesi uguali dentro ogni lato.
- **V1 e V2**: lunghi 100% e corti 100% del conto (10.000 $); azioni intere per i corti (si dice quante posizioni non si aprono). **V3**: V1 al 150% per lato (debito 6,75% l'anno sui lunghi oltre il 100%, margine minimo di `stock/README.md` controllato ogni giorno).
- Spese: aste 0 di scarto più 0,0043 $ per azione per lato; prestito 3% l'anno sui corti (accanto, solo come informazione, a zero); dividendi incassati e pagati; tassa SEC e FINRA sulle vendite; interessi sui contanti con `ricerca/contanti.py`.

## Lettura scritta prima (su 2016-2024)
1. Criterio del proprietario: la versione fissata rende più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra lo SPY; serie differenza con lo sconto per le 3 versioni di questa prova).
3. Segnale rimescolato: 100 giri con i valori del segnale mescolati fra le società dello stesso mese; il criterio 1 passa al massimo 5 volte su 100.
4. **Esame intero, obbligatorio**: `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, giudicato con `ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto almeno 3, probabilità almeno 0,80.
   Accanto: t e probabilità con i giorni efficaci mai sopra i veri, anni col guadagno composto.

## Secondo periodo (2025-2026, solo se passa tutto e dopo il PASS del revisore)
Stesso codice e stesso legame (allungato solo per fusioni e cambi di nome): la versione fissata rende più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Poche società (15-25 per lato); i reclami seguono le notizie già nei prezzi; le tre agenzie di credito e l'ondata dei reclami dal 2020 dominano i conteggi; l'archivio di oggi può differire da quello visto allora (reclami tolti o corretti: non si può ricostruire, si dichiara).
Probabilità di passare stimata: molto bassa (circa 0,02), perché per battere lo SPY senza mercato serve un effetto grande. Guadagno se riesce: medio.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
I nomi da legare a mano sono quelli con almeno 30 reclami in una qualunque finestra di 12 mesi fra il 2015 e il 2024 (non «almeno 100 in tutto»): così la scelta è la stessa dell'universo mensile e nessuna società sparita presto resta fuori.
Nient'altro cambia.
