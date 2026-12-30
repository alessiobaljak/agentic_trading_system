# Prova 229: comprare dopo l'annuncio di una giornata con gli investitori (regole scritte il 30 dicembre 2026, prima di ogni rendimento)

## Perché dovrebbe funzionare
La società decide da sola di organizzare una giornata con analisti e investitori (piani a più anni) e ne annuncia la data settimane prima. Chi vende nell'attesa ignora che la scelta di farla è già un segnale, e la società ha interesse a
far salire il titolo prima dell'evento. A pagare è chi vende durante l'attesa e chi compra il giorno dell'evento sull'entusiasmo.
* Fonte principale: Cabrera, Kolokolova, Zhang, «Save The Date: Analyst/Investor Days as a Trading Signal», revisione del 17 dicembre 2025, `https://wp.lancs.ac.uk/fofi2026/files/2026/03/FoFI-2026-079-Olga-Kolokolova.pdf`
  (letto: pagine 1-20). Campione 2011-2022, rialzo sopra società simili fra annuncio ed evento, effetto concentrato sul lato comprato. È uno studio non ancora pubblicato e il suo campione si sovrappone al nostro 2016-2022.
* Fonte di appoggio: Kirk e Markov, «Come on Over: Analyst/Investor Days as a Disclosure Medium», The Accounting Review (`https://papers.ssrn.com/ab_id=2144972`; visto il solo riassunto).
* Differenze dallo studio, che tolgono guadagno: qui si entra dopo l'annuncio (il balzo del giorno dell'annuncio è perso); l'annuncio si trova solo nei depositi SEC (lo studio ha un elenco a pagamento delle giornate); la copertura è lo SPY, non società gemelle.

## Parenti nel registro
Azioni 215 e 225 (salita prima di una data nota: conti trimestrali; decisione dell'autorità dei farmaci). La domanda qui è diversa: la data è scelta e annunciata dalla società per presentare i propri piani, in ogni settore.
Cercate senza esito: «investor day», «analyst day», «giornata con gli investitori», «conferenza», «incontro con gli analisti», autori.

## Dati (gratuiti)
* Eventi: ricerca a testo intero della SEC (`https://efts.sec.gov/LATEST/search-index`), moduli 8-K con i loro allegati, frasi: «will host an investor day», «will host its investor day», «announces investor day», «will host an analyst day»,
  «will hold an investor day», «to host investor day», «investor day will be held», e le stesse cinque forme con «analyst and investor day» (l'elenco non si allarga dopo aver visto un rendimento).
* Provato il 30 dicembre con `conta_casi.py` (solo conteggi): con le prime sette frasi 50 coppie società-mese nel 2017, 59 nel 2019, 90 nel 2023. Attesi dopo i filtri: forse 300-600 eventi nel 2016-2024 [stima, non verificata]. La ricerca della SEC
  risponde a volte «errore 500»: si riprova; al massimo 1 o 2 richieste al secondo, User-Agent generico del codice.
* Ora dell'annuncio: ora di accettazione del deposito (indice del deposito su EDGAR). Data dell'evento: letta dal testo dello stesso deposito.
* Prezzi: barre giornaliere di Alpaca (frazionamenti corretti con `ricerca/rettifiche.py`, dividendi compresi, volume zero buttato), società agganciata con `ricerca/legame.py`, simboli da `ricerca/simboli.py`. SPY totale da `ricerca/dati/SPY.csv`; contanti da `ricerca/contanti.py`.
* Solo giorni fino al 31/12/2024.

## Universo
Azioni ordinarie americane su NYSE, Nasdaq e NYSE American; prezzo non corretto almeno 5 $; mediana dei dollari scambiati nelle 20 sedute prima almeno 5 milioni. Fuori, come nello studio: servizi di pubblica utilità (codice di settore 4900-4999) e finanziari
(6000-6999, che comprende le società veicolo 6770). Fuori fondi quotati e certificati di deposito esteri.

## Segnale
Il primo deposito in cui la società annuncia una giornata con gli investitori (o con gli analisti) con un giorno preciso, almeno 5 sedute dopo la prima entrata possibile e al massimo 120 sedute dopo. Non valgono: giornate già passate, conferenze organizzate da altri,
assemblee, giornate senza data. Un secondo annuncio della stessa giornata non si conta; se la data cambia o l'evento è annullato, si esce all'apertura dopo il deposito che lo dice. La data si estrae con una regola di codice fissata prima dei rendimenti; prima di calcolare si
controllano a mano 50 eventi presi a caso: se più di 5 sono sbagliati, si corregge la regola e si ricontrolla (sempre senza rendimenti).

## Entrata, uscita, quote, spese
* Entrata: all'apertura della prima seduta che inizia dopo l'ora di accettazione del deposito.
* Quota: ogni posizione vale 1/8 del valore del conto all'entrata; al massimo 8 insieme. A conto pieno l'evento nuovo si salta (nello stesso giorno: prima i più scambiati).
* Uscita: alla chiusura della seduta indicata dalla versione. Titolo che sparisce: ultimo prezzo disponibile con volume.
* Spese (`stock/README.md`): scarto 0,02% per lato su SPY e sulle 100 azioni più scambiate, 0,05% sulle altre; tassa SEC e FINRA sulle vendite; nelle chiusure anche 0,0043 $ per azione se si usa l'asta. Conto 10.000 $, azioni frazionate per il lato comprato.
* Lato corto (versioni 1 e 2): SPY per lo stesso valore dei titoli comprati, a quote intere arrotondate per difetto, rifatto solo nei giorni di entrate o uscite; prestito 3% l'anno; dividendi pagati; il ricavato non rende e non riduce il debito; margine come da `stock/README.md`.
  Si riporta quanto lo scarto delle quote intere lascia scoperto.
* I contanti fermi rendono quanto i buoni del Tesoro. Nessun debito.

## Versioni (tre, non se ne aggiungono)
1. **V1, fissata**: coperta con lo SPY; uscita alla chiusura della quinta seduta dopo il giorno dell'evento (la regola di base dello studio).
2. V2: come V1, uscita alla chiusura della seduta prima dell'evento.
3. V3: come V1 senza lato corto, al posto di una parte dello SPY: il conto è tutto in SPY e ogni posizione prende 1/8 dallo SPY (resta esposto al mercato).

## Lettura scritta prima (su V1; V2 e V3 si riportano tutte)
1. **Criterio del proprietario**: 2016-2024, rendimento composto netto più alto dello SPY totale sugli stessi giorni, con discesa massima non peggiore.
2. **Due probabilità di battere lo SPY, almeno 0,80 tutte e due**: (a) `confronto_spy.probabilita_di_battere_lo_spy` di `prova_001/esame.py` chiamato con `confronto=` SPY, `contanti=`, `sharpe_versioni=` (le tre di questa prova), `n_versioni=3`;
   (b) la serie differenza strategia meno SPY data a `esame` con `sharpe_versioni=` delle tre differenze e `n_versioni=3`, letta in `esame.sconto.probabilita`.
3. **Segnale rimescolato**, 100 giri: stesse date di entrata e uscita, al posto di ogni titolo uno preso a caso dall'universo di quel giorno nello stesso quinto di dollari scambiati (universo da `simboli_noti()`). Il criterio 1 passa al massimo in 5 giri su 100.
4. **Esame intero** con `ricerca/giudizio.py`: al massimo un anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità con lo sconto da 0,80. Accanto, gli anni contati col guadagno composto.

Tutte e quattro, o la prova non passa e il 2025-2026 non si apre. Si riporta anche: eventi per anno, posizioni medie aperte, eventi saltati a conto pieno, guadagno medio per evento sopra lo SPY, i soli anni 2023-2024 (dopo il campione dello studio, a metà).

## Cosa serve nel 2025-2026 (solo se passa e il revisore scrive PASS)
Stesso codice, stessa V1: rende più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la farebbe fallire
* Il rialzo sta tutto nel balzo dell'annuncio, che qui si perde.
* Pochi eventi nei depositi SEC: conto spesso mezzo vuoto, mentre per battere lo SPY restando coperti serve un guadagno di circa 2 punti per evento [stima].
* L'effetto nelle società che depositano l'annuncio alla SEC è diverso da quello dell'elenco dello studio.
* Costi del lato corto (prestito 3%) e coperture imperfette con titoli più mossi del mercato.

## Stima onesta (prima del calcolo)
Probabilità di passare tutta la lettura: circa 8 su 100. Se passa: nell'ordine di 15-20% l'anno con oscillazioni inferiori allo SPY, e guadagno possibile anche quando il mercato scende [stima, nessun calcolo fatto].

## Cosa si consegna
`AMBIGUITA.md` (con l'ora), `eventi.csv`, `varianti.csv`, codice, `RISULTATI.md`. Dati in `stock/ricerca/dati/p229/`.
