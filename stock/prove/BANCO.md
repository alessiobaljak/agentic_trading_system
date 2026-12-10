# Il banco di prova: le regole comuni per provare in serie le idee della coda

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo**, dopo la decisione del proprietario dello stesso giorno: «i dati devono
dirci se una strategia è valida oppure no» (`METODO.md`, sezione 6). Servono a provare le 67 idee della coda (`REGISTRO.md`, «La coda
della prova sui dati») con lo stesso programma (`prove/banco.py`) e gli stessi conti. Ogni idea ha poi **una scheda** in
`prove/banco/SCHEDA_Ixxx.md`, scritta e committata prima del suo calcolo, con: il segnale esatto, la forma (A, B, C, D o E qui sotto), i
dati, il verso atteso (chi si compra), la previsione scritta prima (la stima dello scettico, dove c'è) e i punti che la forma lascia
aperti. **Una sola variante per idea**: niente parametri scelti sui dati. Ogni idea conta come **2 prove** (da sola e nella miscela),
come le prove dalla 54. Valgono le regole di `METODO.md`.

## Le quattro forme

**A. Un segnale per titolo, comprati e venduti (come la prova 70).**
* Titoli: l'S&P 500 del giorno della decisione (composizione storica, cambi di simbolo, come le prove 11, 31 e 70).
* Ogni mese, alla chiusura dell'ultimo giorno di borsa, il segnale della scheda per ogni titolo, con i soli dati pubblici a quell'ora.
* Comprato il 20% con il segnale migliore (il verso della scheda) e venduto allo scoperto il 20% peggiore, al massimo 50 per lato, a
  pari valore in ordine alfabetico; con meno di 100 titoli con il segnale il mese resta in contanti.
* 50% del conto nei comprati e 50% nei venduti, pesi uguali, ordini a mercato all'apertura del primo giorno di borsa del mese dopo, tenuti
  un mese; il limite di un conto con margine (2 volte), prima le vendite. Le schede con un segnale settimanale o giornaliero lo dicono
  e cambiano solo il passo (ogni venerdì alla chiusura, o ogni giorno), non il resto.
* I titoli che spariscono come la prova 70 (`liquida_dopo` 5).

**B. L'indice dentro o fuori secondo una variabile (come le prove 15, 16, 49, 50 e 69).**
* Quando il segnale della scheda è acceso, lo SPY per il 98% del conto; spento, contanti al tasso dei buoni del Tesoro.
* Il segnale si legge con i dati pubblici alla chiusura del giorno (o alla data di pubblicazione, per i dati mensili e trimestrali);
  l'ordine va all'apertura del giorno di borsa dopo.

**B, due allargamenti (7 dicembre 2026, prima di qualsiasi calcolo, per le schede del lotto 4).** (1) La scheda può nominare un
fondo diverso dallo SPY (per esempio IWM, SVXY, SHY) e una quota che cambia con il segnale (per esempio legata al VIX), sempre entro
il 98% del conto. (2) Il passo «notte»: si compra all'asta di chiusura e si vende all'asta di apertura del giorno dopo, con i costi
di due ordini a mercato. Dove lo studio usa una regressione per accendere il segnale, la scheda usa la regola della prova 69
(dentro o fuori secondo la mediana delle 60 fine mese prima), scritta nella scheda.

**Precisazione prima del calcolo (8 dicembre 2026, dopo la revisione separata dei lotti 3-5): i costi del passo «notte».** Vince la
regola comune: l'esito si decide **con i costi di due ordini a mercato del banco** (`p011.costi_per`: a ogni ordine metà scarto più
slittamento sul valore, più la commissione; per lo SPY, dalla precisazione sui costi qui sotto, lo scarto misurato), come la prova 73 fa pagare all'asta di chiusura, anche
quando la scheda fissa i costi di un ordine d'asta. I costi d'asta della scheda (per la I9: 2 punti base di slittamento, niente scarto)
si mostrano accanto, da leggere, con l'esame rifatto con quei costi: non cambiano l'esito. **Se un'idea passasse solo con i costi della
scheda, è una domanda aperta per il revisore e per il proprietario**, e i risultati lo scrivono accanto all'esito. Dalla precisazione sui costi dello SPY (stessa sera) i costi del banco per lo SPY sono più bassi di quelli d'asta della I9: se l'idea passasse con i costi del banco ma non con quelli della scheda, anche questo è una domanda aperta, scritta accanto all'esito.

**C. Un evento, il titolo seguito per N giorni, coperto con lo SPY.**
* All'apertura del primo giorno di borsa dopo che l'evento è pubblico (data e ora della pubblicazione: se arriva prima delle 9:30, la
  stessa mattina) si compra il titolo (o si vende allo scoperto, se la scheda dice così) per il 2% del conto e si vende lo SPY allo
  scoperto per lo stesso valore; si chiude tutto all'apertura dopo N giorni di borsa (N nella scheda).
* La copertura con lo SPY di tutti gli eventi dello stesso giorno va in un solo ordine (come la prova 58), non uno per evento
  (precisazione del 7 dicembre 2026, prima di qualsiasi calcolo).
* Al massimo 40 eventi aperti insieme: oltre, gli eventi nuovi si saltano e si contano. Titoli: l'S&P 500 del giorno dell'evento, se la
  scheda non dice altro.

**C, un allargamento (8 dicembre 2026, prima del calcolo, per la scheda I149): l'ingresso e l'uscita all'asta di chiusura.** La scheda
può chiedere gli ordini all'asta di chiusura invece che all'apertura (nel programma `ordini` «asta di chiusura»). Allora:
* **Il giorno dell'ingresso** è il primo giorno di borsa alla cui asta di chiusura l'evento è già pubblico: lo stesso giorno se la
  pubblicazione (data e ora di New York) arriva prima delle 15:50 di un giorno di borsa (l'ultimo momento per un ordine all'asta di
  chiusura della NYSE; la lettura più stretta vale anche per i titoli del Nasdaq), altrimenti il primo giorno di borsa dopo la data; con
  la sola data, come se fosse pubblico dopo la chiusura (il giorno di borsa dopo), come la forma C.
* All'**asta di chiusura del giorno dell'ingresso** si compra il titolo (o si vende allo scoperto, se la scheda dice così) per il 2% del
  conto e si vende lo SPY allo scoperto per lo stesso valore; si chiude tutto all'**asta di chiusura del giorno di borsa N giorni dopo**
  (N nella scheda; con N = 1 il giorno di borsa dopo). Le azioni come la forma C: il 2% del valore del conto alla chiusura del giorno di
  borsa prima dell'ingresso diviso la chiusura del titolo di quel giorno, per difetto, e lo SPY per lo stesso valore (chiusure e valore
  noti prima dell'asta: nessun prezzo del giorno dell'asta entra nella taglia).
* **Lo SPY in un solo ordine al giorno, alla stessa asta di chiusura**: la somma con il segno delle coperture degli eventi aperti dopo le
  entrate e le uscite di quell'asta, meno lo SPY in mano (come la forma C).
* **L'esecuzione** come la prova 73: l'ordine deciso alla chiusura del giorno di borsa prima si esegue al prezzo di chiusura del giorno
  dell'asta, pagando a ogni ordine metà scarto e slittamento come un ordine a mercato (`p011.costi_per`, i costi del banco) più la
  commissione di Interactive Brokers «fisso»; doppi con i costi doppi. Il prestito dello SPY venduto (e del titolo, se venduto) 0,5% l'anno
  ogni notte; i dividendi a chi tiene il titolo alla chiusura prima dello stacco (incassati dal comprato, pagati dal venduto); i contanti
  al tasso dei buoni; i titoli che spariscono, la chiusura del 31 dicembre 2024 (un'uscita che cadrebbe dopo vale quella chiusura) e
  l'esame come la forma C. **Ogni ordine d'asta si esegue**: un ordine d'asta non eseguito nella prova non c'è (un limite, scritto accanto
  ai risultati). Un titolo senza la barra del giorno dell'asta non entra (si conta) e la sua copertura si toglie all'asta dopo, come la
  forma C.
* Il massimo di 40 come la forma C, contato dopo le uscite della stessa asta. Da leggere: il titolo e lo SPY da soli dalla chiusura
  dell'ingresso alla chiusura dell'uscita, prima dei costi.
* **Un limite scritto (8 dicembre 2026, dalla revisione del banco, prima di qualsiasi calcolo di un'idea della forma C all'asta): le
  mezze sedute.** Le 15:50 (`ULTIMA_ORA_ASTA` nel programma) valgono ogni giorno di borsa, anche quando la borsa chiude alle 13 (il
  giorno dopo il Ringraziamento, la vigilia di Natale, a volte il 3 luglio) e gli ordini all'asta di chiusura vanno dati entro le 12:50.
  Un evento pubblicato fra le 12:50 e le 15:50 di una mezza seduta entrerebbe a un'asta già finita: un dato usato prima di essere
  pubblico. Il calendario del banco ha solo i giorni, non le ore di chiusura. **Prima di registrare un'idea della forma C all'asta con
  eventi pubblicati durante la seduta** si prende dal calendario di Alpaca l'ora di chiusura di ogni giorno (la chiusura meno 10 minuti).
  La I149 entra con la pubblicazione alle 00:00 del giorno di borsa prima e non ne è toccata; le sue notizie si guardano fino alle 15:50
  del giorno d'ingresso (la sua scheda), e i casi nella fascia dalle 12:50 alle 15:50 si contano.

**D. Rotazione fra fondi.**
* Ogni mese, alla chiusura dell'ultimo giorno di borsa, fra i fondi dell'elenco della scheda (fissato prima, fondi esistenti nel
  2016) si comprano i k con il segnale migliore (k nella scheda), a pesi uguali, per il 98% del conto; si tiene un mese.

**D, due allargamenti (8 dicembre 2026, prima del calcolo, per le schede I126 e I97).**
* **(1) Il numero dei fondi deciso dal segnale** (nel programma `k` «variabile»): a ogni fine mese il segnale della scheda dà l'elenco dei
  fondi da tenere il mese dopo, da uno a tutti i fondi dell'elenco della scheda (anche «tutti i fondi a pesi uguali»), a pesi uguali,
  **sempre per il 98% del conto**. Il resto come la forma D: la decisione alla chiusura dell'ultimo giorno di borsa del mese (da fine
  gennaio 2016 a fine novembre 2024), gli ordini all'apertura del giorno di borsa dopo, azioni intere, si cambia solo dove cambia il numero
  di azioni. Se il segnale non dà un elenco (o lo dà vuoto), o un fondo dell'elenco della scheda non ha la chiusura del giorno, quel mese
  sta in contanti, e si conta. Un fondo che non è nell'elenco della scheda ferma il programma (un errore del segnale).
* **(2) La coppia fissa di fondi** (nel programma `coppia`, come la prova 63): un fondo comprato e uno venduto allo scoperto, **ciascuno
  per il 50% del valore del conto**, senza segnale e senza parametri.
  * L'ingresso all'apertura del primo giorno di borsa del 2016, con le azioni calcolate sulle chiusure dell'ultimo giorno di borsa del 2015
    e il valore del conto di allora (tutto in contanti).
  * **All'asta di chiusura dell'ultimo giorno di borsa di ogni mese**, da gennaio 2016 a novembre 2024, le due parti tornano al 50% del
    valore del conto ciascuna: azioni intere, per difetto (verso lo zero), calcolate con le chiusure di quel giorno e il valore del conto a
    quelle chiusure (contanti più il comprato meno il venduto: servono solo alla taglia, come il passo «notte» e la prova 73), con un
    frazionamento che stacca quel giorno tenuto in conto; si scambia solo la differenza. A fine dicembre 2024 non si riporta: vale la
    chiusura di tutto del 31 dicembre. Se uno dei due fondi non ha la chiusura di quel giorno, quel mese non si riporta a metà (le parti
    restano come sono) e si conta.
  * L'esecuzione all'asta come la prova 73 (l'ordine deciso alla chiusura del giorno di borsa prima si esegue al prezzo di chiusura), i
    costi del banco a ogni ordine (`p011.costi_per`: metà scarto e slittamento come un ordine a mercato, più la commissione; doppi con i
    costi doppi), il prestito del fondo venduto 0,5% l'anno ogni notte (1% con i costi doppi), i dividendi incassati dal comprato e pagati
    dal venduto, i contanti (compresi i soldi della vendita allo scoperto) al tasso dei buoni, il limite di un conto con margine (2 volte),
    la chiusura del 31 dicembre 2024 con i costi d'uscita.
  * Le differenze dalla prova 63, scritte prima: i costi del banco (non 1 + 2 punti base fissi), il prestito per notte di borsa diviso 252
    (non per giorno di calendario diviso 360), le azioni intere (non i dollari), la serie dalla prima esecuzione.
  * Da leggere: il fondo comprato, quello venduto e la differenza, mese per mese da chiusura a chiusura, prima dei costi.

**Le forme allargate dell'8 dicembre hanno l'esame di sempre** (qui sotto: contro lo SPY sugli stessi giorni, con la miscela della prova
25 e tutte le serie del conto); le forme senza allargamenti non cambiano.

**E. Coppie (aggiunta il 7 dicembre 2026, prima di qualsiasi calcolo, per le idee I71 e I103).** Come la forma C, ma la copertura è
l'altra azione della coppia (o l'altra classe della stessa azienda) invece dello SPY: si compra quella scesa troppo rispetto all'altra e
si vende l'altra per lo stesso valore, con l'apertura, la chiusura, la taglia e il numero massimo di coppie aperte scritti nella
scheda. Costi, prestito, contanti ed esame come le altre forme.

## I costi (come la prova 70)

* `p011.costi_per` per ogni titolo e fondo: metà della mediana dello scarto misurato più 0,5 punti base dove c'è, altrimenti 5 punti base
  più 2 di slittamento; commissioni di Interactive Brokers «fisso».
* Prestito dei titoli venduti allo scoperto 0,5% l'anno, ogni notte; contanti al tasso dei buoni del Tesoro (DTB3 di FRED).
* Versione con tutti i costi raddoppiati (prestito all'1%).
* Le posizioni aperte il 31 dicembre 2024 si chiudono a quella chiusura pagando i costi d'uscita.
* **Precisazione dell'8 dicembre 2026 (dalla taratura con la prova 15, prima dei calcoli delle idee non ancora provate): lo scarto misurato dello SPY e del QQQ.** «Lo scarto misurato dove c'è» vale anche per i due fondi misurati in `dati/ESITO_CONTROLLI.md` (SPY 0,37 punti base di mediana, QQQ 0,56): metà della mediana più 0,5 punti base di slittamento, come le prove 15, 16 e 25. Vale per ogni simbolo misurato in quel file e assente da `dati/ESITO_CONTROLLI_UNIVERSO.md`: oggi SPY, QQQ e **BRK.B** (precisazione del 10 dicembre 2026, dopo la revisione separata: lo scarto di BRK.B è misurato, quindi si usa). Fino a qui il banco leggeva solo `dati/ESITO_CONTROLLI_UNIVERSO.md` (i titoli), dove i due fondi non ci sono, e li faceva pagare 5 punti base più 2 a ordine, circa dieci volte lo scarto vero: non è una soglia più bassa, sono i costi veri. Gli altri fondi senza misura (IWM, SHY, SVXY, i fondi di ProShares e di settore) restano a 5 + 2, la lettura più cara: è un limite scritto nei risultati. **Le 18 idee provate prima** (lotto 1, I13, I80 e le 7 del 7 dicembre) restano come sono: per nessuna il cambio può girare l'esito, perché anche senza costi lo Sharpe oltre i contanti è sotto quello dello SPY (il più alto: I128 0,84 senza costi contro 0,78, ma è della forma A, dove lo SPY non si compra; I71 0,72 contro 0,72, forma A).

## Il periodo e i dati

* Dal 2016 al 31 dicembre 2024; i dati dal 2 gennaio 2025 si tolgono appena letti. Prezzi di Alpaca nel lavoro di GitHub (mai nel
  repository), dati gratuiti (SEC, FRED, CBOE, Yahoo, French) dove la scheda li chiede.
* Un segnale che chiede più storia di quella che c'è (per esempio 12 mesi di prezzi dal 2016) comincia quando la storia basta, come la
  prova 13; i mesi prima stanno in contanti.

## L'esame (uguale alla prova 70, oltre i contanti)

**Da sola**: Sharpe oltre i contanti con i costi più alto dello SPY sugli stessi giorni; Sharpe corretto almeno 0,80 con tutte le serie
del conto; Sharpe oltre i contanti con i costi doppi sopra zero; almeno il 60% dei trimestri in guadagno oltre i contanti.

**Per entrare nella miscela**: costi doppi sopra zero; correlazione con la miscela della prova 25 sotto 0,3; miscela nuova (tre quarti
la miscela, un quarto la parte) più alta della miscela e dello SPY; t della parte almeno 1,3, anche senza marzo 2020; 80% dei 2.000
campionamenti.

**Accanto, senza cambiare l'esito**: l'alfa contro lo SPY con il suo t e il beta; i due lati da soli; anno per anno; i costi pagati; lo
Sharpe corretto contato anche come le crypto dal 27 novembre 2026 (dispersione simmetrica: fuori dalla varianza anche i gruppi con il t
sopra +3; il t con l'errore di Newey e West), finché il proprietario non decide se quel conto diventa la regola anche qui.

**Se una idea passa uno dei due esami:** revisore separato sui conti, poi il periodo chiuso (2 gennaio 2025 - 30 settembre 2026), una
volta per famiglia; poi la proposta al proprietario per il demo.

## Le famiglie

L'asticella conta le famiglie di prove simili, non le prove una per una. Ogni scheda dice in quale famiglia sta (una di quelle già nel
registro, o una nuova).
