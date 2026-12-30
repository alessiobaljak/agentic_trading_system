# Prova 264: il rimbalzo al contrario prima dei propri conti

Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Quando i concorrenti pubblicano i conti, il mercato muove anche chi non li ha ancora pubblicati, e ne ricava troppo: ai propri conti la
spinta si corregge. Fonte: Thomas e Zhang, «Overreaction to Intra-Industry Information Transfers?», Journal of Accounting Research 2008
(46/4). **Punto contrario da sapere**: uno studio successivo (Journal of Banking and Finance, 2015, «the dilution of the overreaction
anomaly») trova che l'effetto si è indebolito nei dati recenti (letto solo il riassunto trovato in rete). Per questo è terza.
Parenti nel registro: azioni 91, 219, 94. Domanda diversa: non si segue il balzo del concorrente e non si confronta la sorpresa di ieri; si
va **contro** lo spostamento accumulato dal titolo nei giorni dei conti altrui, intorno ai suoi conti.

Stima (giudizio): se riesce, da 1 a 3 punti l'anno sopra lo SPY; probabilità di superare tutto circa 0,05.

## Dati
8-K voce 2.02 dalla SEC (ora di accettazione; al massimo 2 richieste al secondo, User-Agent generico), società con `legame.py`; SIC dalla SEC
(è quello di oggi: difetto dichiarato); barre giornaliere di Alpaca 2016-2024, SPY da Yahoo, contanti. Circa 1.000 società per 4 trimestri
per 9 anni: fino a circa 36.000 annunci (aritmetica, non contati). Raggiungibilità non ricontrollata in questo giro.

## Universo
A ogni inizio di trimestre le 1.000 azioni ordinarie più scambiate (mediana dei dollari su 60 sedute), prezzo grezzo da 5 $, senza fondi;
gruppi = stesso SIC a quattro cifre con almeno 3 società.

## Segnale
* Giorno di reazione di un annuncio: la seduta stessa se accettato prima delle 16:00, altrimenti la successiva.
* Data attesa di i: la prima seduta a 364 giorni dal suo annuncio dello stesso trimestre dell'anno prima (mai la data vera, che il giorno
  del segnale non si conosce). Primo ingresso nel 2017.
* Alla chiusura della sesta seduta prima della data attesa, se i non ha ancora pubblicato e almeno 2 del suo gruppo sì: SPINTA = somma dei
  rendimenti di i meno SPY nei giorni di reazione di quegli annunci (stagione in corso, ultimi 60 giorni).
* Soglie: terzo alto e terzo basso delle SPINTE dei quattro trimestri precedenti. Sopra: si vende i. Sotto: si compra i. Un valore entro
  0,0001 dalla soglia non entra.

## Esecuzione, quote, spese
Ingresso all'apertura della seduta dopo il segnale; uscita alla chiusura della seconda seduta dopo il giorno di reazione vero; se non
pubblica, alla chiusura della quindicesima seduta dall'ingresso. Scarto 0,02% per lato su SPY e sulle 100 più scambiate, 0,05% sulle altre;
tasse sulle vendite; prestito 3% (accanto a zero, informazione); debito 6,75% su 360 giorni sui lunghi oltre il 100%, non ridotto dai corti;
dividendi; margine di Alpaca. Conto 10.000 $, corti a quote intere (si conta quanti non si aprono). Se i posti sono pieni, precede la SPINTA
più grande in valore assoluto.

## Versioni (tre, in `varianti.csv`)
* **V1, fissata**: 100% SPY + posizioni del 3% del conto, comprate o vendute, al massimo 60% per lato.
* V2: senza corti: ogni acquisto prende il 5% dallo SPY, al massimo 50%.
* V3: come V1 ma ingresso all'apertura della seconda seduta prima della data attesa.

## Lettura scritta prima (V1), 2017 - 31 dicembre 2024
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa massima non peggiore.
2. Due probabilità almeno 0,80: (a) Sharpe sopra quello dello SPY oltre i contanti (`confronto_spy` di `prova_001/esame.py`); (b) serie
   strategia meno SPY in `esame` con `sharpe_versioni=` delle tre differenze e `n_versioni=3`, probabilità con lo sconto.
3. Segnale rimescolato: 200 giri con le SPINTE scambiate a caso fra le occasioni dello stesso trimestre; il punto 1 passa al massimo in 5 su
   100.
4. Esame intero con `contanti=`, `sharpe_versioni=`, `n_versioni=3` e `giudizio.py`: al massimo un anno in perdita oltre gli interessi, t
   robusto da 3, probabilità da 0,80; accanto t e probabilità con i giorni efficaci mai sopra i veri e anni col guadagno composto.

## Periodo chiuso
Solo dopo lettura, esame e PASS del revisore, stesso codice, una volta: nel 2025-2026 più dello SPY con discesa non superiore, netto positivo
e Sharpe almeno metà di quello di sviluppo.

## Cosa la farebbe fallire
L'effetto ormai diluito; la data attesa sbagliata (il ricercatore conta quante volte i conti cadono entro 5 sedute dall'attesa: sotto il 60%
ci si ferma, prima di ogni rendimento); corti che saltano sui buoni conti; costi.
