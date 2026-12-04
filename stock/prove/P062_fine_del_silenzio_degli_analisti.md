# Prova 62 — la fine del silenzio degli analisti dopo la quotazione: comprate le azioni appena quotate tre giorni prima della fine dei 25 giorni, coperte con l'IWM

Regole scritte il 4 dicembre 2026 **prima di qualsiasi calcolo** (idea I86 di `REGISTRO.md`, cercata fuori dalle 500 grandi e tenuta dal
revisore il 4 dicembre), committate prima del programma. Si conoscevano le prove 1-61: in particolare la 53 (i giudizi degli analisti
sull'S&P 500: la notizia è nel prezzo prima che si possa entrare) e la 27 (aziende fuori dall'S&P 500: filtri e costi). Contano come
**2 prove** (la strategia da sola, e la miscela con lei). Valgono le regole di `METODO.md`: contanti al tasso dei buoni del Tesoro, Sharpe
oltre i contanti, le tre letture accanto all'esame.

**Cosa si è visto prima di scrivere.** Solo che il calendario delle quotazioni del Nasdaq risponde anche per gli anni passati (marzo
2017: 14 quotazioni con data e simbolo, provato dal revisore). Nessun prezzo, nessun risultato.

## Perché dovrebbe funzionare

Bradley, Jordan e Ritter, «The Quiet Period Goes out with a Bang», Journal of Finance 58 (2003): per 25 giorni di calendario dopo la
quotazione le banche che l'hanno curata non pubblicano analisi; alla scadenza il 76% delle 1'611 aziende del 1996-2000 riceve subito una
copertura, quasi sempre favorevole, e le azioni salgono del +4,1% nei 5 giorni intorno alla scadenza (+0,1% quando la copertura non
arriva). Il guadagno sta quasi tutto **prima** della scadenza: la data si conosce dal primo giorno, quindi si può entrare prima. È
l'opposto della prova 53: lì la notizia arrivava senza preavviso ed era già nel prezzo; qui la data è nota settimane prima.

**Sospetti scritti prima.**
* Lo studio successivo (Bradley, Jordan, Ritter e Wolf, 2004, gennaio 2001 – luglio 2002, 94 quotazioni) trova +1,4%, non distinguibile
  dal caso: chi conosce l'effetto compra prima, e il nostro ingresso a −3 giorni può arrivare tardi.
* Dal 2012 (legge sulle aziende in crescita) le banche possono scrivere subito sulle aziende piccole, e dal 2015 la regola di FINRA è di
  10 giorni; le fonti dicono che la maggior parte delle banche aspetta ancora 25 giorni, ma nessuna lo misura.
* Le azioni appena quotate oscillano molto e costano care da comprare e vendere; molte sono piccole.
* Gli anni 2020-2021 hanno avuto moltissime quotazioni (e moltissime società vuote, escluse qui): un periodo può pesare più degli altri.

## I dati

* **Le quotazioni**: il calendario del Nasdaq (`https://api.nasdaq.com/api/ipo/calendar?date=AAAA-MM`, gratuito, senza chiave), le
  quotazioni «prezzate» di ogni mese dal 2015-12 al 2024-12, con il simbolo, il nome, il prezzo d'offerta e la data. Fuori dal repository.
* **Prezzi** giornalieri di Alpaca, comprese le aziende poi sparite, sul lavoro di GitHub della ricerca (`azioni_ricerca.yml`), che
  committa solo i risultati. **L'IWM** (il fondo delle 2'000 piccole americane) per la copertura; lo SPY per l'esame; il DTB3 di FRED.

## La regola

* **Quali quotazioni**: le aziende quotate per la prima volta in America nel calendario. **Fuori**: le società vuote (nome con
  «Acquisition», «Merger» o «SPAC»), le unità e i diritti (simbolo che finisce in U, W o R dopo almeno quattro lettere, o nome con «Unit»
  o «Units»), i fondi chiusi e i fondi quotati (nome con «Fund» o «ETF»).
* **Il primo giorno** (giorno 0) è la prima barra giornaliera di Alpaca del simbolo dal giorno del prezzo d'offerta in poi (al massimo 5
  giorni di borsa dopo; altrimenti fuori, e si conta).
* **La scadenza** è il 25° giorno di calendario dopo il primo giorno; se non è un giorno di borsa, il giorno di borsa dopo.
* **L'ingresso**: alla chiusura del **terzo giorno di borsa prima** della scadenza si compra l'azione e si vende allo scoperto l'IWM per lo
  stesso valore, se la chiusura dell'azione quel giorno è almeno 5 dollari e lo scambiato medio dal primo giorno è almeno 2 milioni di
  dollari al giorno (i filtri della prova 27).
* **L'uscita**: alla chiusura del **giorno di borsa dopo** la scadenza; prima, se il titolo sparisce (all'ultimo prezzo).
* **Quanto**: il 10% del conto per ogni quotazione, al massimo 10 insieme; se ne arrivano di più lo stesso giorno, prima quelle con lo
  scambiato medio più alto. Azioni intere. Il resto in contanti al tasso dei buoni del Tesoro.
* **Periodo**: le quotazioni con la scadenza dal 4 gennaio 2016 al 31 dicembre 2024. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: i 25 giorni sono quelli dello studio, il −3 e il +1 la finestra dello studio dove sta il guadagno, i
  filtri quelli della prova 27, il 10% e il massimo di 10 fissati qui, prima.

## I costi (fissati prima)

Le azioni appena quotate: metà scarto di 15 punti base e slittamento di 5 per lato (la stima della prova 27), commissioni di Interactive
Brokers «fisso». L'IWM: metà dello scarto misurato se c'è (`dati/ESITO_CONTROLLI_UNIVERSO.md`), altrimenti 1 punto base, slittamento
come lo SPY della prova 58, prestito 0,5% l'anno. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-61; lo Sharpe oltre i contanti dalla prova 59)

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; per ogni quotazione il titolo meno l'IWM dall'ingresso
all'uscita (media, mediana, t, parte positiva), per anno e prima e dopo il 2020; lo stesso dal giorno −5 e dal giorno 0 al giorno −3 (se il
guadagno arriva prima del nostro ingresso); quante quotazioni nel calendario, quante fuori per ogni motivo, quante prese e quante saltate
per il tetto di 10; i costi pagati; l'anno per anno.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) **una volta**: la
famiglia «analisti» (prova 53) non l'ha mai usato.

## Ambiguità chiuse il 4 dicembre 2026, prima del calcolo (dalla revisione del programma)

* **L'esecuzione**: si decide alla chiusura del −3 e si compra all'apertura del −2; si decide alla chiusura del +1 e si esce all'apertura
  del +2 (il simulatore delle prove 30-61 non ha ordini alla chiusura: così nessun prezzo è usato prima di conoscerlo). Accanto, da
  leggere, il titolo meno l'IWM dalla chiusura del −3 alla chiusura del +1.
* **Il calendario** dei giorni di borsa (giorno 0, i 5 giorni, −5, −3, +1) è quello di Alpaca (`alpaca.calendario`) dal 2015-11-01; il
  programma si ferma se comincia dopo il 2015-11-30. Una quotazione la cui finestra (dal −5 al +1) esce dal calendario è fuori, e si conta:
  nessun indice all'indietro.
* **Le società vuote senza unità**: fuori anche le quotazioni con il prezzo d'offerta di **esattamente 10,00 dollari** (quasi tutte le
  società vuote si quotano a 10 dollari, e il nome di oggi può essere quello dell'azienda nata dopo la fusione); si perdono poche aziende
  vere, contate. Le unità nella forma della Borsa di New York (`XXX.U`, `XXX.WS`, `XXX.RT`) sono fuori come le altre unità; le classi
  (`XXX.A`, `XXX.B`) restano dentro. Le parole del nome si cercano intere, maiuscole o minuscole, anche al plurale; una riga con più motivi
  si conta sotto il primo, nell'ordine delle regole.
* **Le quotazioni dirette** (senza banche e senza silenzio): fuori se il calendario dà zero azioni offerte o nessun prezzo d'offerta;
  altrimenti restano dentro (non si distinguono), e quelle note si contano nelle letture.
* **Un simbolo con barre di Alpaca nei 5 giorni di borsa prima del giorno del prezzo** è fuori (data del calendario sbagliata o simbolo
  usato prima da un'altra azienda), e si conta. Lo stesso simbolo con la stessa data o con lo stesso giorno 0 conta una volta sola.
* **Lo scambiato medio** è la media di chiusura × volume, come scambiati, dal giorno 0 al −3 compresi (come scritto: «dal primo giorno»);
  la stessa misura decide la precedenza per il tetto. I 5 dollari si guardano sulla chiusura come scambiata.
* **Il tetto di 10** si conta dopo gli ordini di quella chiusura (chi esce lascia il posto); le saltate non aspettano; a parità di
  scambiato, l'ordine alfabetico. Un titolo sparito tiene il posto fino all'uscita prevista. Se l'acquisto non parte o il titolo sparisce,
  l'IWM si ricompra alla chiusura dopo.
* **L'IWM**: metà scarto di 1 punto base per lato e le commissioni di Interactive Brokers «fisso», come lo SPY della prova 58.
* **La fine del periodo**: il periodo si applica alla scadenza; una posizione con l'uscita che cadrebbe nel 2025 si valuta alla chiusura
  del 31 dicembre 2024, senza costi d'uscita.
* **Le letture**: «dal giorno −5 e dal giorno 0 al giorno −3» sono due finestre che finiscono alla chiusura del −3, con le stesse divisioni
  (per anno, prima e dopo il 2020, secondo l'anno della scadenza); «dall'ingresso all'uscita» si misura sulle sole operazioni eseguite
  davvero. Nei risultati anche il numero di quotazioni del calendario per anno (per confrontarlo con i totali noti).
* **Controllo**: con più di 3 mesi senza quotazioni prezzate il programma si ferma (il server avrebbe rifiutato le richieste).
* **Aggiunte dopo il ricontrollo** (prima del calcolo): una quotazione con la scadenza il 31 dicembre 2024 è fuori (il suo +1 cade nel
  2025, fuori dal calendario), e si conta; «si valuta alla chiusura del 31 dicembre» vale per le posizioni il cui ordine d'uscita (il +2)
  cadrebbe nel 2025. La voce «quotazione diretta» comprende anche i prezzi d'offerta che non si leggono come numero (contati insieme).
  L'elenco scritto a mano delle quotazioni dirette note (Spotify, Slack, Palantir…) serve solo alle letture.

