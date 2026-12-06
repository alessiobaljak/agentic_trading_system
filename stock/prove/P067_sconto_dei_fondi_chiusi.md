# Prova 67 — lo sconto dei fondi chiusi rispetto alla loro storia: comprati i 20 più a sconto (aggiustato per la volatilità), venduto PCEF

Regole scritte il 6 dicembre 2026 **prima di qualsiasi calcolo** (idea I101 di `REGISTRO.md`, dalla ricerca chiesta dal proprietario il
5 dicembre: «passare da chart e news a modelli matematici, pricing models, adjusting for volatility e for order flow»; tenuta dal
revisore), committate prima del programma. Contano come **2 prove** (la strategia da sola, e la miscela con lei). Valgono le regole di
`METODO.md`: contanti al tasso dei buoni del Tesoro, Sharpe oltre i contanti, le tre letture accanto all'esame. Nessun rendimento
guardato prima di scrivere (il revisore dell'idea ha controllato solo che i dati rispondano).

## Il modello di prezzo e perché dovrebbe funzionare

Un fondo chiuso tiene titoli (azioni, obbligazioni, prestiti) che hanno un valore pubblicato ogni sera: il **valore netto**. In borsa il
fondo si scambia a un prezzo diverso, a sconto o a premio. Il modello dice: il prezzo giusto è il valore netto, corretto per lo sconto
abituale **di quel fondo**; quando lo sconto è molto più largo del solito, rispetto alla sua oscillazione, tende a tornare indietro.
Nessuno lo chiude con un arbitraggio sicuro (il fondo non si riscatta al valore netto): lo muovono soprattutto i piccoli risparmiatori.

* Patro, Piccotti e Wu, «Exploiting Closed-End Fund Discounts: The Market May Be Much More Inefficient Than You Thought», Journal of
  Financial Research 40(2), 2017, pp. 223-248 (letto dal revisore dell'idea): 377 fondi americani 1984-2011, prova in avanti dal
  febbraio 1998: comprato il quinto più a sconto e venduto il quinto più a premio, +14,9% l'anno (t 5,67, Sharpe 1,52), ricambio 2,3
  volte l'anno; lo sconto torna verso la media dell'8,6% al mese (metà in 7,7 mesi); le due metà del periodo in avanti uguali. Prima:
  Thompson (JFE 1978), Pontiff (JFE 1995).
* **Perché il vantaggio può restare per un piccolo conto**: fondi da 100 milioni a 2 miliardi, pochi milioni scambiati al giorno: i grandi
  fondi quantitativi non ci entrano.

**Sospetti scritti prima.**
* **Contro PCEF il vantaggio storico è circa la metà**: lo studio dice che le due gambe contano allo stesso modo; il lato comprato contro un
  paniere di fondi chiusi valeva circa 7-7,5% l'anno lordo. Dopo il 2011 nessuno studio serio: il 2016-2024 è tutto fuori dal campione.
* Lo studio ordina sul **livello** dello sconto; qui si ordina sullo **z** (lo sconto rispetto alla storia del fondo, diviso per la sua
  oscillazione: l'aggiustamento per la volatilità chiesto dal proprietario), più vicino ai loro modelli per singolo fondo. Lo sconto
  medio di un fondo può cambiare a salti (per esempio dopo un taglio della cedola): uno z basso può restare basso.
* **Solo i fondi vivi oggi**: i valori netti dei fondi fusi o liquidati non esistono più gratis. Un fondo liquidato o fuso di solito chiude
  lo sconto (guadagno per chi lo comprava a sconto): l'errore pesa probabilmente **contro** la strategia, ma non è certo.
* È una posizione che soffre quando tutti vendono (marzo 2020: gli sconti si allargano insieme): la vendita di PCEF ne toglie una parte.
* L'esame da sola è quasi irraggiungibile (Sharpe corretto con circa 160 prove nel conto): la strada vera è la miscela. La stima del
  revisore: da sola 3-5%, miscela 15-20%.

## I dati

* **L'elenco dei fondi**: dall'elenco dei titoli quotati del Nasdaq di oggi (`api.nasdaq.com/api/screener/stocks`, tutte le borse
  americane), i simboli di **tre lettere** con nel nome una delle parole «Fund», «Trust», «Income», «Opportunit», «Portfolio», «Securities»
  (senza maiuscole), e per i quali il Nasdaq ha il **valore netto** con il simbolo «X» + simbolo + «X» (`api.nasdaq.com/api/quote/
  X…X/historical?assetclass=mutualfunds`) con lo storico dal 2015. I simboli di due o quattro lettere non hanno il valore netto in quella
  forma: restano fuori (limite scritto). **Fuori i fondi comunali** (PCEF tiene solo fondi tassabili): il nome contiene «Municip», «Muni»
  come parola, «Tax-Free», «Tax Free», «Tax-Exempt» o «Tax Exempt». Controllo: il primo giorno in comune, il valore netto deve stare fra
  la metà e il doppio del prezzo (se no non è il valore netto di quel fondo: fuori, e si conta).
* **Il valore netto**: dal Nasdaq, la colonna «close» (non rettificata), **mai da Yahoo** (il revisore ha trovato su Yahoo 135 giorni
  in ritardo di un giorno e uno in anticipo per un solo fondo).
* **Prezzi**: Yahoo, la chiusura come scambiata (per lo sconto e le azioni delle commissioni), la chiusura rettificata per le
  distribuzioni e i frazionamenti (per i rendimenti) e il volume, dal 1° gennaio 2015 al 31 dicembre 2024; PCEF da Yahoo allo stesso
  modo. **DTB3** di FRED. Il calendario sono i giorni dello SPY di Yahoo. Nessun prezzo nel repository.
* **Lo scarto** di ogni fondo e di PCEF: le quotazioni di Alpaca (feed `sip`) alle 15:59 di 60 giorni a caso del 2016-2024 (seme 67),
  la mediana di metà scarto in rapporto al punto medio, come la prova 65 (`stock/dati/scarto.py`); sotto 20 misure, **10 punti base** di
  metà scarto (prudente). Il calcolo gira sul lavoro di GitHub della ricerca (`azioni_ricerca.yml`).

## La regola

* **Lo sconto di ogni giorno**: p = ln(prezzo / valore netto), con il prezzo e il valore netto **dello stesso giorno**. Lo **z** di un fondo
  al giorno t: (p di t − la media di p nelle 252 sedute fino a t) / la deviazione standard di p nelle stesse 252 sedute; servono almeno 200
  sedute con p nelle 252.
* **La decisione**, all'asta di chiusura dell'ultimo giorno di borsa di ogni mese (T): con lo z del **giorno di borsa prima** (T−1: il
  valore netto di T esce dopo la chiusura).
* **I fondi ammessi a T** (tutto con i dati fino a T−1): chiusura come scambiata da 5 dollari in su; mediana di prezzo × volume delle 63
  sedute fino a T−1 da 1 milione di dollari in su; il valore netto che cambia in almeno l'80% delle 252 sedute fino a T−1 (fuori i fondi
  con il valore netto «fermo»); lo z calcolabile.
* **I 20 fondi**: si tengono i fondi già in mano che sono ancora ammessi e nel **40% più basso** dello z fra gli ammessi; se sono più di
  20, i 20 con lo z più basso; poi si aggiungono gli ammessi non in mano con lo z più basso, fino a 20 (a parità di z, in ordine
  alfabetico). Meno di 20 ammessi: tutti quelli nel 40% più basso.
* **I pesi**: a T il **50% del conto** comprato nei fondi a pesi uguali (2,5% ciascuno con 20 fondi), e il **50% del conto venduto allo
  scoperto in PCEF**; ogni mese si torna ai pesi esatti. Fra due decisioni le posizioni seguono i prezzi rettificati (le distribuzioni dei
  fondi comprati entrano, quelle di PCEF venduto si pagano). I contanti, compresi quelli della vendita, rendono il tasso dei buoni del
  Tesoro (DTB3 del giorno prima /360 per i giorni di calendario).
* **Un fondo che sparisce dai dati** mentre è in mano (non dovrebbe succedere: sono i vivi di oggi) si vende all'ultima chiusura che
  c'è, e si conta.
* **Periodo**: decisioni dal 29 gennaio 2016 (la prima fine mese con lo z dal 2015) al 31 dicembre 2024 (l'ultima posizione si chiude a
  quella chiusura); il rendimento dal 1° febbraio 2016. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: 252 sedute (lo z a un anno pubblicato dai siti dei fondi chiusi), 20 fondi e 40% (le prove sorelle e
  l'idea), 5 dollari e 1 milione di dollari (i filtri di liquidità delle prove 28-32), la metà del conto (prova 63).

## I costi (fissati prima)

A ogni compravendita, all'asta di chiusura: **metà scarto misurato** del fondo (o 10 punti base) e **slittamento di 2 punti base** per
lato, commissioni di Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1%) sulle azioni dalla chiusura
come scambiata, arrotondate per eccesso, sul conto delle prove (100'000 dollari all'inizio); il **prestito di PCEF all'1% l'anno**. Versione
con tutti i costi raddoppiati (il prestito al 2%).

## L'esame (uguale alle prove 28 e 30-66; lo Sharpe oltre i contanti dalla prova 59)

**Da sola, sul 2016-2024:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con
tutte le serie del conto; (3) Sharpe sopra zero con i costi doppi; (4) almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i
trimestri e l'asticella oltre i contanti.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; quanti fondi ammessi ogni anno e quanti fuori per
ciascun filtro; il ricambio e i costi pagati; lo scarto misurato (mediana e quantili); il lato comprato da solo contro PCEF e contro lo
SPY; **la scala**: ogni mese i fondi ammessi divisi in cinque gruppi per z, il rendimento del mese dopo di ciascun gruppo meno PCEF, prima
dei costi (deve scendere dal gruppo più a sconto al più a premio); **la regola semplice dello studio** (i 20 con lo sconto p più basso, non
lo z, stessa tenuta e pesi); l'anno per anno, il 2020 e il 2022 a parte; il prestito di PCEF al 3%.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la
famiglia «prezzo contro valore netto dei fondi chiusi» non l'ha mai usato.

## Ambiguità chiuse il 6 dicembre 2026, prima del calcolo (dalla revisione del programma)

* **Il valore netto «fermo»** si legge alla lettera: cambia in una seduta se è diverso da quello della seduta prima (il Nasdaq lo dà al
  centesimo). Un fondo che si muove poco (prestiti, obbligazioni brevi) può risultare fermo ed essere escluso: si resta alla regola
  scritta (lo sconto di un fondo il cui valore netto si muove meno di mezzo centesimo al giorno è soprattutto arrotondamento), e i
  risultati elencano i fondi fuori **solo** per questo filtro, con quanti mesi.
* **Il riempimento fino a 20** prende gli ammessi **non ancora scelti** (anche quelli già in mano ma fuori dal 40% più basso), in ordine
  di z: un fondo in mano non si vende per comprarne uno con lo z più alto. Con meno di 20 ammessi, solo il 40% più basso (si dice quante
  decisioni hanno meno di 20 fondi).
* **I comunali**: «Muni» conta anche attaccato a una maiuscola (MuniHoldings, MuniYield: 9 fondi BlackRock, elencati nei risultati) e
  «Municip» esclude anche i «Taxable Municipal»: la regola scritta, senza eccezioni.
* **Da leggere** (non cambia niente): i fondi con uno sconto oltre il 40% o un salto dello sconto oltre 0,15 in un giorno (un simbolo
  del valore netto che non è di quel fondo li farebbe vedere).
* Le altre scelte del programma sono scritte in `p067.py` (AMBIGUITA) e nei risultati.
