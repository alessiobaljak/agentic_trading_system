# Prova 6: La notte fra azioni: ogni notte lunghi i titoli che di notte hanno reso di più e corti quelli che hanno reso di meno (regole scritte prima del calcolo, 12 dicembre 2026)

**Dato: universo azioni singole, in attesa** (l'elenco di tutte le azioni anche uscite: un passo del proprietario).

## L'idea e il perché
Ogni azione ha un suo comportamento di notte e uno di giorno, e lo mantiene per mesi: chi ha reso di più di notte continua a rendere di più di
notte (Lou, Polk e Skouras 2019, *Journal of Financial Economics*, «A tug of war: Overnight versus intraday expected returns»; anche
Hendershott, Livdan e Rösch 2020, *JFE*, «Asset pricing: A tale of night and day»). Chi perde dall'altra parte: chi vende alla chiusura per
non portare rischio di notte e chi compra all'apertura (tira e molla tra investitori istituzionali e privati). Lunghi e corti in pari: guadagna
anche con la borsa in discesa. È la strategia «ogni giorno» più vicina allo scopo del proprietario, ma il costo di due scambi al giorno è alto
(la lezione della prova 1): si misura.

## Il calcolo esatto
* Notte del titolo i al giorno t: apertura aggiustata(t) / chiusura aggiustata(t−1) − 1.
* Segnale alla chiusura di t−1: media delle notti dei W giorni t−1−W+1 ... t−1 (le notti già concluse: l'ultima è quella che finisce all'apertura
  di t−1).
* Lunghi: i 50 membri col segnale più alto; corti: i 50 col più basso (parità: ordine alfabetico). Peso 0,5/50 per titolo. Entrata all'asta di
  chiusura di t−1, uscita all'asta d'apertura di t (venerdì: il fine settimana è una notte sola, un costo solo; il prestito conta i giorni di
  calendario).
* Rendimento del giorno = media pesata delle notti. Costi: ogni notte si entra e si esce da tutti i titoli (anche se restano nello stesso
  lato: il carico è una notte sola), alla metà dei costi (aste). Si scrive anche il risultato con i costi pieni (0,02% e 0,05%).

## Le varianti (tutte e sole queste, famiglia «notte fra azioni»)
1. W = 21 giorni. 2. W = 63 giorni. 3. W = 252 giorni.

## I dati (comuni)
* Universo: i membri dell'S&P 500 giorno per giorno, compresi quelli poi usciti, dal caricatore comune `stock/ricerca/dati_comuni.py`
  (in preparazione dalla sessione principale: le regole non cambiano se l'interfaccia ha un altro nome; se il caricatore non c'è, si scrive
  a mano l'elenco da `stock/ricerca/dati/` e si dice). Un titolo entra nell'universo il giorno in cui è membro e solo se la chiusura
  prima del segnale è almeno 5 $.
* Prezzi: Alpaca, barre giornaliere (apertura, massimo, minimo, chiusura, volume) con aggiustamento per frazionamenti e dividendi
  («all»); apertura aggiustata = apertura × (chiusura aggiustata / chiusura). Anche SPY. Per i volumi si usano i volumi grezzi.
* **Solo fino al 31 dicembre 2024** (`stock/VAULT.md`, `taglia()` e `controlla_serie()` di `stock/ricerca/vault.py`).
* Controlli prima del calcolo: buchi, aperture a zero, salti oltre il 40% in un giorno (si guardano e si scrivono, non si tolgono),
  titoli con meno di 60 giorni di storia (esclusi dal segnale finché non li hanno).

## I costi (da `stock/README.md`, stessi per tutte le varianti)
* Per lato, per ogni cambio di peso: 0,02% sulle 100 azioni più scambiate fra i membri (mediana a 60 giorni del valore scambiato, calcolata
  al giorno del segnale) e su SPY; 0,05% sulle altre. Negli scambi alle aste (apertura e chiusura) si usa la metà (0,01% e 0,025%): ipotesi
  prudente, da confermare col demo.
* Tassa SEC sulle vendite: 0,00206% del valore venduto (anche per le vendite allo scoperto e per i riacquisti no). Tassa FINRA: trascurata
  (sotto 0,0005% a ordine, scritto qui).
* Prestito per vendere allo scoperto: 3% all'anno sul valore venduto, per ogni giorno di calendario in cui la posizione è tenuta (il venerdì
  notte conta 3 giorni). Dividendi: già nei prezzi aggiustati (chi è venduto li paga).
* Se un lato non ha scambi, il costo non c'è; il costo si toglie dal rendimento del giorno dello scambio.

## L'esame (come `stock/ricerca/prova_001/VERIFICA.md`, scritto prima)
* Serie dei rendimenti giornalieri netti dei costi, giorni di borsa 2016-2024 (o dall'inizio dei dati della variante). Una famiglia, quindi
  niente sconto per le prove (decisione dell'11 dicembre 2026 per le azioni; scelta 3 di VERIFICA.md): probabilità che non sia fortuna =
  probabilità che lo Sharpe sia sopra 0 sui giorni efficaci (ritardi di 20 giorni, controllo a 65), soglia **0,80**. Accanto, ma non per il
  verdetto, lo stesso numero contando tutte le famiglie nel registro (oggi 10: notte, giro del mese e le otto nuove di questa serie).
* Anni solari positivi: **tutti** (anche quelli parziali). t robusto (ritardi 20 giorni) **almeno 3**.
* Confronto con lo SPY: una prova neutra al mercato non deve battere lo SPY in rendimento: deve avere Sharpe più alto dello SPY tenuto negli
  stessi giorni (stessa soglia di probabilità 0,80 che la differenza sia sopra zero) **e** beta verso lo SPY fra −0,3 e +0,3 (regressione
  dei rendimenti giornalieri). Si scrivono: rendimento annuo, Sharpe, discesa più grande, beta, alfa con il suo t, giorni in guadagno,
  i 5 anni peggiori, gli ultimi 5 anni (2020-2024) a parte.
* Passa una variante solo se soddisfa tutto. Ogni variante si registra, anche fallita, e il numero delle varianti non si cambia dopo.

## Il periodo chiuso (scritto prima)
Resta chiuso. Si apre una volta sola, per la variante che passa esame e revisione di backtest-auditor, con lo stesso codice: dal 1° gennaio
2025 a oggi rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, battere lo SPY
per Sharpe, beta fra −0,3 e +0,3. Ogni giorno ci sono 100 titoli e 2 scambi: se i costi mangiano più del lordo (come la prova 1), lo si scrive.

## Cosa si consegna
`RISULTATI.md` (tabella per variante con tutti i numeri dell'esame, al massimo 20 righe a schermo), `varianti.csv`, `prova.py`, la serie
dei rendimenti giornalieri in `risultati/`, e `VERIFICA.md` con le ambiguità chiuse (scritto **prima** del calcolo, non insieme).

## Correzione prima del calcolo (sessione principale, 12 dicembre 2026)
L'elenco storico dei membri dell'S&P 500 non è disponibile gratis. **L'universo è sostituito, prima di ogni calcolo, da**
`dati_comuni.universo_mensile(500)`: per ogni mese, le 500 azioni (fondi quotati esclusi) con più scambi in dollari nel mese prima,
chiusura del mese prima almeno 5 $, da tutte le azioni di NYSE, NASDAQ e AMEX nell'elenco di Alpaca, comprese quelle uscite dalla borsa.
Un titolo è nell'universo per tutti i giorni del mese M se è nella lista di M. Prezzi: `dati_comuni.giornalieri_universo(500)` (barre
giornaliere di Alpaca, aggiustate per dividendi e frazionamenti, 2016-2024). Limite noto: i simboli riusati o rinominati da Alpaca
(per esempio «…_DELISTED») sono esclusi. Tutto il resto delle regole resta com'è.
