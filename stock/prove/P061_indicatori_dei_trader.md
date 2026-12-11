# Prova 61 — gli indicatori dei trader: supporti e resistenze, la media di 200 sedute, l'RSI a 2 sedute, sullo SPY e sulle 10 azioni più scambiate

Regole scritte il 3 dicembre 2026 **prima di qualsiasi calcolo** (idea I82 di `REGISTRO.md`; il proprietario, 3 dicembre: «lavorare
sugli indicatori non serve?»), committate prima del programma. Si conoscevano le prove 1-60: in particolare la 16 (la media di 200 sedute
usata per l'ampiezza dell'indice, non per il prezzo), la 2, la 17 e la 23 (regole in giornata sullo SPY, su QQQ e sulle 10 azioni di
allora). Valgono le regole di `METODO.md`: i contanti al tasso dei buoni del Tesoro, lo Sharpe oltre i contanti, i due campioni per lo SPY
e, dalla prova 61, le tre letture accanto all'esame (`stock/simulatore/confronti.py`).

**Nel conto: 12 prove** (3 regole × 2 insiemi, ciascuna da sola e per la miscela). Tutte e sei le serie si salvano per l'asticella.

## Perché dovrebbe funzionare

* **Supporti e resistenze.** Brock, Lakonishok e LeBaron, «Simple Technical Trading Rules», Journal of Finance 47 (1992): sull'indice Dow
  Jones dal 1897 al 1986 i giorni dopo la rottura del massimo delle 50 sedute prima (la resistenza) rendevano più dei giorni dopo la
  rottura del minimo (il supporto), più di quanto il caso spieghi. È la regola dei «canali» che usano i trader.
* **La media di 200 sedute.** Lo stesso studio: sopra la media mobile di 200 sedute l'indice rendeva di più e oscillava meno che sotto;
  Faber («A Quantitative Approach to Tactical Asset Allocation», 2007) la usa per stare fuori dalle discese lunghe.
* **L'RSI a 2 sedute.** Connors e Alvarez («Short Term Trading Strategies That Work», 2008): comprare l'indice quando l'RSI a 2 sedute è
  sotto 10 e il prezzo è sopra la media di 200 sedute, uscire quando chiude sopra la media di 5 sedute (il rimbalzo dopo pochi giorni di
  discesa, dentro una salita lunga). È la regola sull'RSI più usata dai trader sull'indice americano.

**Sospetti scritti prima.**
* Sullivan, Timmermann e White (Journal of Finance 54, 1999): contando tutte le regole che si potevano provare, il vantaggio di supporti,
  resistenze e medie mobili **sparisce dopo il 1986**. Il nostro periodo viene tutto dopo.
* Le tre regole stanno fuori dal mercato una parte del tempo: con il mercato che sale (2016-2024) lo Sharpe può salire solo perché
  oscillano meno, senza bravura: per questo le letture dell'alfa e dello Sharpe come differenza.
* Le 10 azioni più scambiate sono spesso quelle salite molto (Nvidia, Tesla): una regola che segue la salita può sembrare brava solo
  per loro. L'elenco è quello di allora, mese per mese (`stock/universo/dieci_di_allora.csv`), non quello di oggi.
* Gli anni 1994-2015 sono quelli in cui gli studi hanno trovato gli effetti (Connors: 1993-2007): per lo SPY si leggono e basta.

## I dati

* **SPY** rettificato da Yahoo, dal 1993 (la storia per le medie), come la prova 54; nessun prezzo nel repository.
* **Le 10 azioni del mese**: `stock/universo/dieci_di_allora.csv` (le 10 più scambiate per dollari fra i membri dell'S&P 500, mese per
  mese, da maggio 2016 a dicembre 2024: la stessa regola della prima candela del demo). Prezzi giornalieri rettificati di Alpaca, sul lavoro
  di GitHub della ricerca (`azioni_ricerca.yml`), dalla prima data che Alpaca ha (serve la storia per la media di 200 sedute).
* **DTB3** di FRED per i contanti.

## Le regole (le stesse per lo SPY e per ogni azione; tutte con le chiusure rettificate)

Le decisioni si prendono con la chiusura del giorno; gli ordini partono all'apertura del giorno di borsa dopo. Solo comprato o fuori:
niente vendite allo scoperto, niente leva.

* **S — supporti e resistenze (50 sedute).** Dentro dal giorno dopo quello in cui la chiusura supera la chiusura più alta delle 50 sedute
  prima (rompe la resistenza); fuori dal giorno dopo quello in cui la chiusura scende sotto la chiusura più bassa delle 50 sedute prima
  (rompe il supporto). Fra le due rotture si resta come si è.
* **M — la media di 200 sedute.** Dentro se la chiusura è sopra la media semplice delle ultime 200 chiusure (compresa quella del giorno),
  fuori se è sotto o uguale.
* **R — l'RSI a 2 sedute (Connors).** RSI di Wilder a 2 sedute (medie di Wilder dei guadagni e delle perdite delle ultime 2 chiusure).
  Dentro dal giorno dopo quello in cui l'RSI è sotto 10 **e** la chiusura è sopra la media di 200 sedute; fuori dal giorno dopo quello in
  cui la chiusura è sopra la media semplice delle ultime 5 chiusure.
* **Senza storia** (meno di 200 sedute per M e R, meno di 51 per S) si resta fuori.

**Lo SPY:** il 98% del conto quando la regola è dentro, contanti al tasso dei buoni del Tesoro quando è fuori.

**Le 10 azioni:** ogni azione dell'elenco del mese ha un posto da un decimo del 98% del conto; la regola si calcola sulla storia
dell'azione anche da prima che entri nell'elenco (lo stato «dentro» o «fuori» si sa già il primo giorno del mese). Il primo giorno di
borsa del mese si vendono le azioni uscite dall'elenco e si comprano quelle entrate che la regola dà dentro. Il posto si riporta a un
decimo ogni volta che un'azione entra (non ogni giorno). Azioni intere. I contanti al tasso dei buoni del Tesoro.

**Periodi:** per lo SPY decide dal 4 gennaio 2016 al 31 dicembre 2024, da leggere dal 3 gennaio 1994 al 31 dicembre 2015; per le 10 azioni
dal primo giorno di borsa di maggio 2016 al 31 dicembre 2024. Il periodo chiuso non si usa. Nessun numero scelto sui dati: 50, 200, 2,
10 e 5 sono quelli degli studi.

## I costi (fissati prima)

Ordini a mercato all'apertura. Lo SPY: metà dello scarto misurato e lo slittamento come la prova 58; le azioni: come le prove 31-60
(metà dello scarto misurato, slittamento, commissioni di Interactive Brokers «fisso»). Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-60; lo Sharpe oltre i contanti dalla prova 59)

Per ognuna delle sei serie (S, M, R sullo SPY e sulle 10 azioni), sul periodo che decide:

**Da sola:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con tutte le serie
del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi doppi; (4)
almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe` (alfa contro lo SPY, Sharpe come differenza, senza il
mese migliore); per le 10 azioni anche il confronto con le stesse 10 azioni tenute sempre (un decimo ciascuna, stessi cambi di elenco); la
parte dei giorni dentro; quante entrate l'anno; i costi pagati; l'anno per anno; marzo 2020 e il 2022 a parte; lo SPY nel 1994-2015 con lo
stesso esame.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) **una volta**: la
famiglia «indicatori sul prezzo» non l'ha mai usato (la prova 16 era l'ampiezza dell'indice, bocciata prima del periodo chiuso).

## Ambiguità chiuse il 3 dicembre 2026, prima del calcolo (dalla verifica del programma)

* **Un decimo del 98% e niente leva**: se le azioni già in mano sono salite, i contanti possono non bastare per un decimo intero. Vince
  «niente leva»: si comprano le azioni intere che i contanti pagano (contanti più le vendite dello stesso giorno, al prezzo della chiusura
  più l'1%), nell'ordine dell'elenco del mese; le entrate ridotte si contano. Un'azione voluta e non comprata si riprova ogni giorno; una
  comprata ridotta non si completa.
* **L'asticella** conta tutte e 12 le prove (le sei serie e le sei miscele) più le serie salvate prima: ogni esame vede lo stesso insieme.
* **La storia di Alpaca** si chiede dal 2010; se parte dal 2016, M e R sulle 10 azioni restano fuori finché non ci sono 200 sedute, come
  le regole, e i mesi senza storia si contano.
* **Lo SPY** passa dal simulatore con le barre di Yahoo (ordine all'apertura dopo, dividendi pagati, 98% all'entrata senza riporto ogni
  giorno), con i costi della prova 58.


## Il periodo chiuso: ambiguità chiuse l'11 dicembre 2026, prima del calcolo

Apertura scritta in `stock/vault/aperture.json` (chiave «P061»), per la serie `P061_M_dieci` che passa il punto 1 della regola del
proprietario dell'11 dicembre (`RICONTO_SPY.md`). Programma `p061_chiuso.py`, stesso codice della prova; lavoro `azioni_ricerca.yml`,
prova=p061_chiuso.
1. **L'elenco del mese 2025-2026** si costruisce con lo stesso procedimento di `universo/costruisci.py`; la composizione dell'S&P 500 del
   tempo viene dal file storico pubblico più recente di fja05680/sp500 (fuori dal repository); se non arriva almeno al 1° giugno 2026 il
   programma si ferma. L'elenco (solo mese, posizione, simbolo) va in `universo/dieci_di_allora_chiuso.csv`.
2. **I prezzi** si scaricano una volta fino al 30 settembre 2026; le chiusure rettificate della media di 200 sedute usano i dividendi fino a
   quella data (differenza piccola, accettata e scritta).
3. **I titoli nuovi** senza scarto misurato pagano i costi dei non misurati di `p011.costi_per`; si contano nel rapporto.
4. **L'esame**: lo Sharpe annuo oltre i contanti, con i costi, **strettamente** più alto di quello dello SPY oltre i contanti, sugli stessi
   giorni. Solo da leggere: costi doppi, i 7 trimestri di calendario, perdita massima, le stesse 10 azioni tenute sempre, lo z di
   Jobson-Korkie e Memmel.
5. Un lavoro fermato da Alpaca o dal tempo massimo si rilancia uguale; non è una seconda apertura.
