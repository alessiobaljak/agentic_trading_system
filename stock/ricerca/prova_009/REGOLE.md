# Prova 9: L'entrata e l'uscita dall'indice S&P 500 (azione contro SPY, nei giorni prima del cambio) (regole scritte prima del calcolo, 12 dicembre 2026)

**Dato: l'elenco storico dei membri dell'S&P 500 oggi NON esiste** (la fonte pubblica non ha più la tabella dei cambi). Senza prova finché non c'è; costo: l'elenco dei cambi con le date, da una fonte a pagamento o dai comunicati S&P a mano (decide il proprietario).

## L'idea e il perché
Chi replica l'indice compra i nuovi membri e vende gli usciti alla chiusura del giorno prima del cambio: Harris e Gurel 1986 (*Journal of
Finance*), Shleifer 1986 (*Journal of Finance*); l'effetto si è ridotto molto negli anni (Patel e Welch 2017, *Journal of Index Investing*).
Qui si guarda se resta qualcosa dopo i costi. **Dato non completo**: la data dell'annuncio (S&P la dà alcuni giorni prima, a mercato chiuso)
non è nel caricatore comune, che (quando ci sarà) dà solo la data del cambio E (primo giorno da membro per le entrate, primo giorno fuori per le uscite). Si
usa un'entrata prudente, 3 o 2 giorni di borsa prima di E; una data di annuncio vera (comunicati S&P) costerebbe tempo manuale: si rimanda.
Poche occasioni all'anno (circa 20-25): il guadagno atteso è piccolo, la prova serve a chiudere la domanda.

## Il calcolo esatto
* Entrate: lungo il titolo, corto SPY dello stesso valore. Uscite: corto il titolo, lungo SPY (solo se il titolo ha ancora barre per almeno 60 giorni
  dopo E; gli acquisiti si scartano). Peso 1/10 per posizione (azione) e 1/10 (SPY), al massimo 10 aperte.
* Entrata e uscita alle chiusure indicate. Costi della prova 3 (0,02/0,05% per lato; chiusure = aste, metà dei costi), prestito al 3% per le
  uscite.

## Le varianti (tutte e sole queste, famiglia «indice S&P 500»)
1. Entrate: entrata alla chiusura di E−3, uscita alla chiusura di E−1. 2. Entrate: entrata alla chiusura di E−2, uscita alla chiusura di E−1.
3. Uscite dall'indice (corto): entrata alla chiusura di E−3, uscita alla chiusura di E+1.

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
per Sharpe, beta fra −0,3 e +0,3. Con meno di 100 eventi nel 2016-2024 per variante si scrive «non misurabile»; la data di annuncio vera se si volesse un'entrata senza dubbi.

## Cosa si consegna
`RISULTATI.md` (tabella per variante con tutti i numeri dell'esame, al massimo 20 righe a schermo), `varianti.csv`, `prova.py`, la serie
dei rendimenti giornalieri in `risultati/`, e `VERIFICA.md` con le ambiguità chiuse (scritto **prima** del calcolo, non insieme).
