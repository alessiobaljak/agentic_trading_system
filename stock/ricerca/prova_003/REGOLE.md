# Prova 3: La deriva dopo la reazione agli utili (reazione grande sul prezzo e sul volume) (regole scritte prima del calcolo, 12 dicembre 2026)

**Dato: universo azioni singole, in attesa** (l'elenco di tutte le azioni anche uscite: un passo del proprietario).

## L'idea e il perché
Dopo una sorpresa sugli utili il prezzo continua nella stessa direzione per settimane (Bernard e Thomas 1989, *Journal of Accounting
Research*; Chan, Jegadeesh e Lakonishok 1996, *Journal of Finance*, la reazione del prezzo nei giorni dell'annuncio predice i rendimenti
dei 6-12 mesi dopo). Chi perde dall'altra parte: gli investitori che reagiscono troppo piano alle notizie. Guadagna in discesa perché si
vendono allo scoperto le reazioni negative. Lo studio è su anni vecchi e più debole di recente: la prova lo misura. **Non c'è il dato delle
sorprese**: la data dell'annuncio si ricava dal volume (stesso metodo della prova 5); un dato vero delle date costerebbe un abbonamento
(non richiesto).

## Il calcolo esatto
* Giorno di reazione R di un titolo: giorno con volume ≥ 3 volte la mediana del volume dei 60 giorni prima, a distanza di almeno 55 giorni
  dal giorno di reazione precedente dello stesso titolo, che non sia un terzo venerdì di marzo, giugno, settembre o dicembre né il giorno
  di entrata o uscita dall'indice.
* Reazione = (chiusura aggiustata(R) / chiusura aggiustata(R−1) − 1) − (stesso numero per SPY).
* Segnale: lungo se la reazione è ≥ +S, corto se ≤ −S. Entrata all'apertura di R+1 (il segnale si conosce alla chiusura di R), uscita alla
  chiusura del giorno R+H.
* Ogni posizione: azione e, nello stesso valore, SPY dalla parte opposta (lungo azione + corto SPY; corto azione + lungo SPY). Peso di
  ogni posizione 1/50 del capitale per la parte azione e 1/50 per la parte SPY (lordo fino a 2 volte il capitale). Al massimo 50 posizioni
  aperte; se i posti sono finiti, i nuovi eventi del giorno si ordinano per |reazione| decrescente (parità: ordine alfabetico) e quelli oltre il
  posto si saltano.
* Rendimento giornaliero = somma sulle posizioni aperte di peso × (rendimento dell'azione − rendimento di SPY) per i lunghi, il contrario per i corti; costi su azione e su SPY a entrata e uscita (gli SPY opposti
  non si compensano: prudente).

## Le varianti (tutte e sole queste, famiglia «deriva dopo gli utili»)
1. S = 4%, H = 20 giorni. 2. S = 4%, H = 40 giorni. 3. S = 8%, H = 20 giorni. (Perché: soglia e durata sono le due manopole dello studio; tre
bastano.)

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
per Sharpe, beta fra −0,3 e +0,3. Sono poche volte l'anno: se non ci sono almeno 300 eventi nel 2016-2024 per variante, si scrive «non misurabile».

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
