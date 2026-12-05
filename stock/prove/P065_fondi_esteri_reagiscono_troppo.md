# Prova 65 — i fondi dei paesi esteri reagiscono troppo allo SPY quando la loro borsa è chiusa: la posizione contraria fino all'apertura dopo

Regole scritte il 5 dicembre 2026 **prima di qualsiasi calcolo** (idea I87 di `REGISTRO.md`, cercata fuori dalle 500 grandi e tenuta dal
revisore il 4 dicembre), committate prima del programma. Contano come **2 prove** (la strategia da sola, e la miscela con lei). Valgono
le regole di `METODO.md`: contanti al tasso dei buoni del Tesoro, Sharpe oltre i contanti, le tre letture accanto all'esame. Nessun dato
guardato prima di scrivere.

## Perché dovrebbe funzionare

Levy e Lieberman, «Overreaction of country ETFs to US market returns: Intraday vs. daily horizons and the role of synchronized trading»,
Journal of Banking & Finance 37 (2013), dati 2000-2010: i fondi americani che contengono le azioni di un paese estero (EWG per la
Germania, EWL per la Svizzera, EWJ per il Giappone…) seguono il loro valore quando la borsa di casa è aperta; quando è chiusa seguono lo
SPY **più di quanto poi faccia la borsa di casa** il giorno dopo. Il prezzo del fondo si corregge quando la borsa di casa riapre, cioè
prima dell'apertura americana dopo. Comprare il fondo dopo una grande discesa dello SPY (e venderlo dopo una grande salita), coperto con
lo SPY, dalla chiusura all'apertura dopo, raccoglie la correzione.

**Sospetti scritti prima.**
* Dopo il 2010 chi fa mercato su questi fondi li prezza con i future esteri, che si scambiano anche nel pomeriggio americano: l'eccesso può
  essere sparito.
* Una parte dell'eccesso può venire dalla valuta (i fondi sono in dollari).
* Lo scarto all'apertura è largo: l'effetto per operazione è piccolo (decine di punti base nei giorni grandi), i costi possono mangiarlo.
* Lo studio non prova una regola con i costi: che l'eccesso si corregga all'apertura è la lettura degli autori.

## I dati

* **Barre di 30 minuti** (timeframe `30Min`, feed `sip`) e **barre giornaliere** di Alpaca, rettificate per dividendi e frazionamenti
  (`all`), dei fondi e dello SPY, dal 2015-01-02 al 2024-12-31 (il primo anno serve per la soglia dei 12 mesi), sul lavoro di GitHub
  della ricerca (`azioni_ricerca.yml`). Il calendario delle sedute di Alpaca. DTB3 di FRED. Nessun prezzo nel repository.
* **I fondi**, fissati qui: Europa EWG (Germania), EWU (Regno Unito), EWQ (Francia), EWL (Svizzera), EWP (Spagna), EWI (Italia), EWN
  (Paesi Bassi), EWD (Svezia); Asia e Pacifico EWJ (Giappone), EWH (Hong Kong), EWS (Singapore), EWT (Taiwan), EWY (Corea), EWA
  (Australia). Tutti vivi in tutto il periodo (se uno non ha barre per più di 20 giorni di borsa di fila, il programma lo dice e lo toglie).

## La regola

* **La chiusura di casa** (ora locale della borsa del paese, con l'ora legale di quel paese): Europa continentale e Svezia 17:30, Regno
  Unito 16:30; per i fondi dell'Asia e del Pacifico la borsa di casa chiude prima dell'apertura americana.
* **Il movimento dello SPY dopo la chiusura di casa**, ogni giorno di borsa americano a seduta intera (le chiusure anticipate non si
  opera): Europa, dalla chiusura della barra di 30 minuti dello SPY che finisce all'ora della chiusura di casa (convertita all'ora di New
  York; se cade dentro una barra, la barra che la contiene) fino alla chiusura della barra delle 15:00-15:30; Asia e Pacifico,
  dall'apertura della seduta americana (la prima barra) fino alla chiusura della barra delle 15:00-15:30.
* **Il giorno grande**: il valore assoluto del movimento è sopra l'80° percentile dei valori assoluti dello stesso fondo nei 252 giorni di
  borsa prima (solo giorni passati; servono almeno 200 giorni).
* **La posizione**: nei giorni grandi, all'asta di chiusura (le 16:00) si prende la posizione **contraria** nel fondo, coperta con lo SPY
  per lo stesso valore: dopo uno SPY salito, fondo venduto allo scoperto e SPY comprato; dopo uno SPY sceso, fondo comprato e SPY venduto
  allo scoperto. Ogni fondo **10% del conto** (e lo SPY per lo stesso valore). Al massimo 10 fondi insieme: se ne arrivano di più, prima
  quelli con il movimento più raro (il percentile più alto), a parità in ordine alfabetico.
* **L'uscita**: all'asta d'apertura del giorno di borsa dopo (le 9:30), fondo e SPY insieme.
* **Periodo**: le decisioni dal 4 gennaio 2016 al 31 dicembre 2024. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: l'80° percentile e i 252 giorni sono il «quinto più ampio dei 12 mesi» dell'idea, il 10% e il massimo di
  10 quelli delle prove sorelle; la barra delle 15:00-15:30 serve perché la decisione arrivi prima dell'asta di chiusura.

## I costi (fissati prima)

Metà dello scarto misurato di ogni fondo e dello SPY (lo scarto si misura con `stock/dati/scarto.py` su un campione di giorni del
periodo, alle 15:59 e alle 9:31, come le prove 28-61; se non si può misurare per un fondo, 5 punti base di metà scarto), slittamento di 2
punti base per lato (le aste), commissioni di Interactive Brokers «fisso», prestito del lato venduto 0,5% l'anno. Versione con tutti i
costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-64; lo Sharpe oltre i contanti dalla prova 59)

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto; (3) Sharpe sopra zero con i costi doppi; (4) almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i trimestri e
l'asticella oltre i contanti.

**Per entrare nella miscela:** le condizioni di sempre (Sharpe sopra zero anche con i costi doppi; correlazione con la miscela della prova
25 sotto 0,3; miscela nuova ¾ + ¼ più alta della miscela e dello SPY; t della parte almeno 1,3 anche senza marzo 2020; 80% di 2000
campionamenti a blocchi di 20 giorni).

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; per ogni operazione il guadagno della posizione dalla
chiusura all'apertura dopo, prima dei costi (media, t, per fondo, Europa contro Asia, per anno, prima e dopo il 2020); lo stesso nei giorni
non grandi (dovrebbe essere vicino a zero); lo scarto misurato di ogni fondo; quante operazioni per anno; i costi pagati.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la famiglia
«fondi esteri» non l'ha mai usato.

## Ambiguità chiuse il 5 dicembre 2026, prima del calcolo (dalla revisione del programma)

* **Se Alpaca non ha le barre del 2015** (gli scarichi delle altre prove partono tutti dal 2016): la soglia dei 252 giorni si costruisce
  con le barre che ci sono, e le decisioni cominciano dal primo giorno con almeno 200 giorni di movimenti (circa ottobre 2016). Il buco
  iniziale non conta come «fondo senza barre»: i buchi si contano dal primo giorno con le barre dello SPY, che deve essere entro il 4
  gennaio 2016. I risultati dicono da quando partono le decisioni.
* **Il tetto di 10**: il movimento è quello dello SPY, quindi gli 8 fondi europei hanno sempre lo stesso rango, e così i 6 dell'Asia; dentro
  una regione decide l'ordine alfabetico, come scritto (nei giorni grandi per tutte e due restano fuori sempre gli stessi). Si lascia
  così: è la regola scritta prima.
* **Le aste** sono l'apertura e la chiusura delle barre al giorno di Alpaca (come le prove 36 e 45); per lo SPY a volte differiscono dalle
  ufficiali: è rumore, scritto come limite nei risultati.
* **Lo SPY di ogni fondo è un ordine a sé**, con i suoi costi (la lettura più cara). **Lo scarto** si misura su 60 giorni a caso (seme
  65), ai minuti 9:31 e 15:59, con la mediana; sotto 20 misure, 5 punti base. **Le feste delle borse di casa** non si guardano (l'ora è
  fissa): le operazioni in quei giorni restano dentro.
* **Il t delle letture** si dà anche sulla media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti).

