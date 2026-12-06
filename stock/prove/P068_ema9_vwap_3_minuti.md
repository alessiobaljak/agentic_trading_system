# Prova 68 — la media esponenziale a 9 contro il VWAP sulle candele da 3 minuti (la strategia del video del proprietario), sui fondi degli indici e sulle 10 azioni più scambiate

Regole scritte il 6 dicembre 2026 **prima di qualsiasi calcolo**, dalla richiesta del proprietario (6 dicembre: un video di
«algo.jan» con il trader «austin.daytrades», «This trader's strategy has a 86% prop firm…»; le regole le ha scritte il proprietario:
«3 minutes timeframe, indicatori EMA (length 9, source close) e VWAP (anchor period session, source O+H+L+C/4); entry: EMA 9 crosses below
VWAP buy puts, EMA 9 crosses above VWAP buy calls; exit: if candle breaches EMA 9 on 3 minute tf exit position; if a fakeout exit at
−25%/−30%»; la seconda immagine del video: «EMA crosses ABOVE VWAP → bullish regime», «first pullback after cross», «signal candle»,
«closes through EMA»). Committate prima del programma. **Allargate prima di qualsiasi calcolo** il 6 dicembre, su richiesta del proprietario («prova però anche altre azioni o indici non solo quei due»): due gruppi, i fondi di quattro indici e le 10 azioni più scambiate. Contano come **8 prove** (due gruppi × due varianti, ciascuna da sola e per la miscela).
Valgono le regole di `METODO.md`. Il proprietario ha chiesto anche le crypto: quelle sono dell'area crypto (`AREE.md`), che questa
sessione non tocca.

## Perché potrebbe funzionare, e perché probabilmente no

* **Per:** il VWAP della seduta è il prezzo medio a cui si è scambiato oggi; molti operatori lo usano come riferimento. Quando il
  prezzo medio recente (la media esponenziale a 9 candele, circa 27 minuti) passa sopra il VWAP, chi ha comprato oggi è in media in
  guadagno e la giornata tende a salire (la stessa idea delle prove 1 e 2: il movimento della giornata continua).
* **Contro, scritto prima:** «86% prop firm» non è una prova: nessun numero controllato, nessun conto dei costi, nessun periodo. Gli
  incroci di medie sono la famiglia più battuta (la prova 61 sui giorni; in giornata le prove 1, 2, 17, 23, 35 sono morte sui costi: sullo
  SPY un'operazione deve rendere più di circa 0,7 punti base solo per pareggiare). Su candele da 3 minuti gli incroci sono molti al giorno:
  i costi saranno la prova vera.
* **Le opzioni del video non si possono riprodurre**: i prezzi storici delle opzioni di Alpaca partono solo dal febbraio 2024. Si prova la
  **direzione** sul fondo stesso (comprato al posto della call, venduto allo scoperto in giornata al posto della put): se la direzione non
  guadagna sul fondo, la call e la put (che costano lo scarto dell'opzione e perdono valore col tempo) non possono guadagnare. Lo stop del
  −25%/−30% è sul prezzo dell'opzione: sul fondo non ha un equivalente senza scegliere un numero, quindi **non si usa** (resta l'uscita
  sulla media, che è la regola principale del video).

## I dati

* **I due gruppi** (ognuno un conto a sé, giudicato a sé):
  * **gli indici**: SPY (S&P 500), QQQ (Nasdaq-100), IWM (Russell 2000), DIA (Dow Jones), un quarto del capitale ciascuno;
  * **le azioni**: le 10 azioni più scambiate dell'S&P 500 di allora, mese per mese (`stock/universo/dieci_di_allora.csv`, lo stesso
    elenco delle prove 23 e della prima candela: usa solo dati fino al mese prima), un decimo del capitale ciascuna.
* **Barre da 1 minuto** di Alpaca (feed `sip`), di tutti questi titoli, dal 4 gennaio 2016 al 31 dicembre 2024, solo la seduta (dalle 9:30 alla
  chiusura, anche le chiusure alle 13:00), come la prova 2 (`p002.py`, archivio fuori dal repository sul lavoro di GitHub). Il calendario
  delle sedute di Alpaca. La chiusura del giorno (l'asta) dalla barra al giorno di Alpaca. DTB3 di FRED per i contanti. Nessun prezzo nel
  repository.
* **Le candele da 3 minuti**: blocchi fissi dalle 9:30 (9:30-9:32, 9:33-9:35, …), apertura del primo minuto, massimo, minimo,
  chiusura dell'ultimo minuto, volume sommato; un blocco senza minuti non c'è.

## Gli indicatori

* **EMA a 9 sulle chiusure delle candele da 3 minuti**, continua da un giorno all'altro (come un grafico della sola seduta): α = 2/10; parte
  dalla prima chiusura del 2016; le decisioni cominciano dal 1° febbraio 2016 (prima, solo il riscaldamento).
* **VWAP della seduta**: Σ (apertura + massimo + minimo + chiusura)/4 × volume / Σ volume delle candele da 3 minuti della giornata, fino
  alla candela compresa; riparte ogni giorno.
* **L'incrocio** si guarda alla chiusura di ogni candela, **dalla seconda candela della giornata**: «sopra» se l'EMA è sopra il VWAP alla
  chiusura di questa candela e non lo era (minore o uguale) alla chiusura della candela prima dello stesso giorno; «sotto» al contrario.

## Le due varianti (le due cose che il video dice)

* **A — all'incrocio** (le regole scritte dal proprietario): alla chiusura della candela dell'incrocio «sopra» si compra (al posto della
  call), dell'incrocio «sotto» si vende allo scoperto (al posto della put). Se si è già dentro nell'altra direzione, prima si esce.
* **B — al primo ritorno dopo l'incrocio** (la seconda immagine): dopo un incrocio «sopra», si compra alla chiusura della **prima candela**
  il cui minimo tocca o passa la EMA (minimo ≤ EMA) e che chiude sopra la EMA, se nel frattempo non c'è stato l'incrocio contrario; al
  contrario per le vendite (massimo ≥ EMA, chiusura sotto la EMA). Un solo ingresso per incrocio.
* **L'uscita, uguale per tutte e due**: alla chiusura della prima candela **dopo quella dell'ingresso** che chiude dall'altra parte della
  EMA (per chi ha comprato: chiusura sotto la EMA; per chi ha venduto: sopra). Comunque tutto chiuso alla **chiusura del giorno** (l'asta):
  niente posizioni la notte.
* **Gli ordini**: ogni decisione si prende alla chiusura della candela e si esegue **all'apertura del minuto dopo** (prezzo d'apertura
  della barra da 1 minuto che segue); l'uscita di fine giornata all'asta di chiusura. Nessun ingresso alla chiusura dell'ultima candela
  della giornata.
* **Il conto**: 100'000 dollari per gruppo, diviso in parti uguali fra i titoli del gruppo (un quarto per gli indici, un decimo per le
  azioni), ogni posizione il 98% della sua parte; le parti si rimettono uguali ogni giorno (nessuna posizione passa la notte); i contanti al tasso dei buoni del Tesoro fuori dalla giornata e nelle ore senza posizione (per giorno di calendario,
  come le altre prove).
* **Periodo**: decide dal 1° febbraio 2016 al 31 dicembre 2024. Il periodo chiuso non si usa.

## I costi (fissati prima, come le prove 1 e 2)

A ogni compravendita: metà della mediana dello scarto misurato di ciascun titolo (SPY e QQQ: le misure delle prove 1 e 2; le azioni: le
misure della prova 23, `stock/dati/ESITO_CONTROLLI_UNIVERSO.md`; IWM e DIA: misurate allo stesso modo, sotto 20 misure 1 punto base di
metà scarto), slittamento di 0,5 punti base, commissioni di Interactive Brokers «fisso» sulle azioni arrotondate per eccesso. La vendita allo scoperto in giornata non paga
prestito. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle ultime prove)

Per **ciascun gruppo e ciascuna variante**: **da sola** (Sharpe oltre i contanti con i costi più alto del tenere lo SPY;
Sharpe corretto ≥ 0,80 con tutte le serie del conto; costi doppi sopra zero; 60% dei trimestri) e **per entrare nella miscela** (costi
doppi sopra zero; correlazione con la miscela della prova 25 sotto 0,3; miscela nuova tre quarti più un quarto più alta della miscela e
dello SPY; t della parte almeno 1,3 anche senza marzo 2020; 80% dei 2000 campionamenti).

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; quante operazioni al giorno, quota delle vincenti,
guadagno medio per operazione prima dei costi in punti base e il suo t (sulla media di ogni giorno), comprate contro vendute, ogni
titolo a sé, per anno, per ora del giorno (prima ora, metà giornata, ultima ora), il 2020 e il 2022, i costi pagati; quante uscite sulla media e
quante alla chiusura del giorno.

**Se passa uno dei due esami:** revisore separato. **Il periodo chiuso non c'è**: è una regola in giornata che segue il movimento
dell'indice, la famiglia della prova 2, che il periodo chiuso l'ha già usato (decisione del proprietario del 24 ottobre: il periodo chiuso
si riusa per famiglie diverse, «non per altre regole in giornata che seguono il movimento dell'indice»); e le barre al minuto prima del
2016 non ci sono. La conferma verrebbe solo dai giorni in avanti (sul demo, con l'ok del proprietario) e dalle opzioni vere dal 2024.

## Ambiguità chiuse il 6 dicembre 2026, prima del calcolo (dalla revisione del programma)

* **Il conto** è in dollari, con le **frazioni di azione** (ogni ingresso usa il 98% del valore della parte in quel momento): è un conto di
  ricerca, la direzione è quello che si misura.
* **Le 10 azioni** decidono dal 2 maggio 2016 (l'elenco delle 10 di allora parte da maggio 2016); gli indici dal 1° febbraio 2016.
* **Lo scarto di IWM e DIA** si misura come le prove 1-23 (primo giorno di ogni trimestre, finestre di 5 minuti alle 10:00, 12:30 e
  15:30, la mediana, metà per lato); sotto 20 fotografie, 1 punto base.
* **Il minuto dopo** è il primo minuto con la barra; se nella seduta non c'è, niente ingresso e l'uscita va all'asta di chiusura.
* **Un incrocio** è stretto (l'EMA sopra o sotto il VWAP, non uguale); una candela con il volume del giorno fino a lì zero non fa incroci.
* **Variante B**: il ritorno si cerca dalla candela dopo l'incrocio, solo nello stesso giorno; un incrocio nuovo azzera l'attesa.
* Le altre scelte sono scritte nel programma (`p068.py`, AMBIGUITA) e nei risultati.
