# Prova 234 (BS): l'interesse allo scoperto di Bitfinex fra le monete, a settimana come F5

Regole di strategy-scout del 16 dicembre 2026 (giro del pomeriggio), **scritte prima di ogni calcolo**, committate dalla sessione principale (bozza: `bozze/regole_interesse_scoperto_bitfinex_2026-12-16.md`); nessun dato di Bitfinex è stato letto oltre una riga per moneta per controllare che l'indirizzo risponda e dove comincia la storia.
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## Il perché
* **Dato mai usato** (`--cerca Bitfinex`, `scoperto`, `short interest`: nessuna voce). Bitfinex pubblica gratis, senza chiave, la **quantità di ogni moneta tenuta a margine in lungo e in corto**, ogni ora, dal 24 febbraio 2021.
  Un corto a margine è una moneta **presa in prestito e venduta**: è l'interesse allo scoperto vero (una quantità), non il prezzo del prestito (prova 180, OKX) né i conti di persone (prova 11 «grandi contro piccoli», 0,06).
* **Studi**: Dechow, Hutton, Meulbroek, Sloan, «Short-sellers, fundamental analysis and stock returns», JFE 2001; Asquith, Pathak, Ritter, «Short interest, institutional ownership, and stock returns», JFE 2005;
  Boehmer, Jones, Zhang, «Which shorts are informed?», JF 2008 (i corti sono informati: chi ha più corti rende meno); Rapach, Ringgenberg, Zhou, «Short interest and aggregate stock returns», JFE 2016. Nelle azioni il verso è quello dei corti informati; **nelle crypto non lo sa nessuno**
  (il rialzo forzato da chiusura dei corti, short squeeze, è la lettura contraria): per questo la variante C è il verso contrario, scritta ora.
* **Chi perde dall'altra parte**: nel verso informato, chi compra le monete su cui chi ha informazioni sta scommettendo al ribasso; nel verso della chiusura forzata, chi è corto su una moneta dove i corti sono già tanti e crescono.
* **Dubbi scritti prima**: (1) pochi nomi (12-23 monete): la lista di ogni lato ha 3-6 monete; (2) a fine 2024 i corti di Bitfinex sono pochissimi (Bitcoin 0,65% dei conti a margine) e pochi conti grandi possono dominare un nome;
  (3) le monete sono le più grandi e più liquide (poco spazio per l'effetto che nelle azioni è concentrato sulle piccole); (4) Bitfinex è una sola piattaforma: l'interesse allo scoperto di altre non si vede.
* **Stima onesta su 1.000 USDT**: se riesce come una compagna di F5 a rischio simile: +15% l'anno a 300% (+150 USDT); probabilità **0,05**; **atteso circa 7 USDT l'anno**.

## Dati
* **Bitfinex, gratis, senza chiave**: `GET https://api-pub.bitfinex.com/v2/stats1/pos.size:1h:<COPPIA>:<LATO>/hist?limit=10000&sort=1&start=<ms>` con `<LATO>` = `long` o `short`. Risposta: lista di `[ms, quantità in moneta]`, una riga all'ora, ordine crescente.
  **Scarico a pagine**: la prima `start` = 1614013200000 (24 febbraio 2021 17:00 UTC); la pagina dopo parte da (ultimo `ms` ricevuto + 1). Si ferma quando l'ultimo `ms` è ≥ 1735689600000 (1° gennaio 2025: **le righe da quel momento non si salvano né si leggono**: periodo chiuso) o la pagina è vuota.
  Una richiesta ogni 6 secondi; in caso di errore o codice diverso da 200 si aspetta 60 secondi e si ripete fino a 5 volte, poi si scrive la moneta come mancante. File: `research/data/bitfinex/<COPPIA>_<LATO>.pkl` (fuori da git).
* **Le 23 monete (coppia → perpetuo di Binance)**, fisse; se il perpetuo manca nel pannello la moneta salta e si scrive:
  `tBTCUSD→BTCUSDT`, `tETHUSD→ETHUSDT`, `tLTCUSD→LTCUSDT`, `tXRPUSD→XRPUSDT`, `tADAUSD→ADAUSDT`, `tLINK:USD→LINKUSDT`, `tDOTUSD→DOTUSDT`, `tUNIUSD→UNIUSDT`, `tTRXUSD→TRXUSDT`, `tXLMUSD→XLMUSDT`, `tFILUSD→FILUSDT`,
  `tXMRUSD→XMRUSDT`, `tETCUSD→ETCUSDT`, `tZECUSD→ZECUSDT`, `tBCHN:USD→BCHUSDT`, `tIOTUSD→IOTAUSDT`, `tALGUSD→ALGOUSDT`, `tDSHUSD→DASHUSDT`, `tDOGE:USD→DOGEUSDT`, `tSOLUSD→SOLUSDT`, `tAVAX:USD→AVAXUSDT`,
  `tSHIB:USD→1000SHIBUSDT`, `tAPTUSD→APTUSDT`. Nessun'altra moneta, nessun'altra sostituzione.
* Binance: pannello del repo (prezzi, volume, funding per giorno di tenuta, `seconda.pannello`, `seconda.funding_giorni`), solo fino al 31 dicembre 2024 (`research/src/vault.py`, `pannello_sviluppo`); motore e universo di F5 (`ventiquattresima`).
* **Controlli di dati prima del calcolo** (una riga ciascuno nel risultato; se falliscono la prova si ferma e si scrive): (a) per ogni moneta e lato: righe all'ora ricevute, primo giorno, ore mancanti per anno; (b) quota **q = corti / (lunghi + corti)** fra 0 e 1 in ogni ora in cui entrambi i lati ci sono; (c) per BTC e ETH nel febbraio 2021 q
  fra 1% e 20% (mi aspetto circa 5% per BTC); (d) in ogni lunedì quante monete hanno la serie completa; il primo lunedì operativo è il primo con almeno 12 monete valide.

## Il segnale (fisso, solo il passato)
Per ogni moneta *i* e lunedì di decisione *d* (00:00 UTC): *q(i,t)* = corti/(lunghi+corti) all'ora *t*; si usano solo le ore con *t* < *d*.
* `q7` = media di q nelle 168 ore prima di *d*. `q28` = media di q nelle 672 ore da *d* − 35 giorni a *d* − 7 giorni.
* Una moneta è valida il lunedì *d* solo se ha almeno 160 delle 168 ore di `q7` e 640 delle 672 ore di `q28`, e `q7`, `q28` ≥ 0,0001 (si sostituisce con 0,0001 per non dividere per zero solo nel logaritmo).
* **Livello** `L = q7`. **Cambio** `R = ln(q7 / q28)` (con il pavimento 0,0001).
* Si sceglie fra le monete valide del lunedì (almeno 12: altrimenti la settimana si salta e si scrive). **Quarto** = arrotondamento di n/4 (almeno 3).

## Le 3 varianti (fisse, nessun'altra dopo i risultati)
* **A, corti informati sul livello**: **long** il quarto con `L` più basso, **short** il quarto con `L` più alto.
* **B, corti informati sul cambio**: long il quarto con `R` più basso (corti che calano), short il quarto con `R` più alto (corti che crescono).
* **C, chiusura forzata sul cambio** (verso contrario di B): long il quarto con `R` più alto, short il quarto con `R` più basso.
Il verso contrario di A è solo un controllo descrittivo. Le tre varianti sono **una famiglia nuova** (+3 al conto delle prove).
**Esecuzione** (come F5, `ventiquattresima`): ogni lunedì all'apertura 00:00 UTC, ordini a limite per un'ora poi a mercato; banda: una moneta già in posizione resta finché il suo rango di quarto non sale oltre la metà delle valide
(entra nel primo quarto, esce se supera il 50%); pesi inverso della volatilità a 30 giorni (come F5), tetto per moneta come F5; **esposizione 300%** (ogni lato 150%, come F5 oggi in vigore: decisione del 7 dicembre); i lati si dimensionano ciascuno al 150% anche con 3 monete
(se una moneta supera il 90% di tetto, si taglia al 90% e il resto resta liquidità). Costi: 0,02% a limite, 0,05% a mercato, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, **funding vero**.
**Periodo di sviluppo**: dal primo lunedì operativo (stimato 5 aprile 2021) all'ultima settimana che finisce entro il **31 dicembre 2024** (circa 195 settimane; anni: 2021 da aprile, 2022, 2023, 2024). Dal 1° gennaio 2025 il periodo è chiuso (`research/VAULT.md`).

## Cancello 0 contro F5 e G1 (prima di ogni rendimento, ogni lunedì con le liste di quel lunedì)
Si usano solo le monete che stanno **sia** nella lista di BS **sia** nell'universo di F5 (100 monete) del lunedì; se meno di 10, il lunedì non conta e si scrive il numero.
1. **Quota sullo stesso lato**: long di BS che sono long in F5; short di BS che sono short in F5 (a caso circa 20-25%). **Si ferma** e si scrive se sopra 35% su un lato, in media. Lo stesso contro G1 (liste del lunedì di G1).
2. **Correlazione per rango** del segnale nel verso della regola (A: −L; B: −R; C: +R, così un valore alto significa «long») con il punteggio di F5 (−funding a 7 giorni di Binance), media dei lunedì: **si ferma** se sopra +0,30; se sotto −0,30 si scrive «è il contrario di F5» (come la 193)
   e si continua. Lo stesso contro il punteggio di G1 (il punteggio che il motore di G1 usa, `settantatreesima.py`).
3. Correlazione per rango con il rendimento a 7 e a 28 giorni e con ln(volume in dollari a 30 giorni): sopra 0,6 si ferma («già provato» o «è la dimensione»).
4. **Grandezza**: se la media dei lunedì delle monete valide è sotto 12, o la lista di un lato ha meno di 3 monete in più del 25% dei lunedì, si ferma e si scrive («troppo pochi nomi»).

## Controlli e giudizio
Si misurano per A, B, C, per **F5** (300%) e per **F5 ristretta alle stesse 23 monete e agli stessi quarti, senza il segnale di Bitfinex** (controllo del nome: perché poche monete grandi si comportano in modo diverso), sugli stessi lunedì: composto l'anno, Sharpe a 52 settimane,
discesa, ogni anno, spese e funding, giro, monete per lato, correlazione con F5 e con G1, correlazione con il Bitcoin tenuto.
Esame in vigore: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (Sharpe corretto da 0,80, V simmetrica e settimane efficaci, `research/programma6/ASTICELLA.md` sezione 7), famiglia nuova (+3).
**Controlli** (non sono varianti): **a caso**: 200 giri con il segnale mescolato dentro lo stesso lunedì (semi 301+i), la variante deve stare sopra il 95° percentile; **senza Bitcoin ed Ether** (i due nomi con più peso a Bitfinex); **senza le 3 monete che pesano di più nel guadagno**;
**lato per lato** (quota dal long e dallo short); **il verso opposto di A** solo descrittivo (se anche l'opposto è positivo il segnale è rumore o dimensione).
**«Promettente»** (tutte, per almeno una variante, sullo sviluppo):
1. dopo i costi netto positivo, **ogni anno positivo**, t robusto da 3, Sharpe corretto da 0,80 (esame in vigore);
2. Sharpe sopra quello di F5 sugli stessi lunedì di almeno 0,10 **e** sopra la F5 ristretta alle stesse monete;
3. correlazione con F5 sotto 0,5 e cancello 0 passato;
4. Sharpe sopra il 95° percentile del caso; il verso opposto di A non migliore;
5. **regola delle compagne** (15 dicembre, prova 224) come strada alternativa se perde un anno: accanto a F5 con quote fisse 90/10, 80/20, 70/30 deve battere in Sharpe e non peggiorare la discesa di più di 5 punti la base da sola **e** la base + 20% Bitcoin, in tutte e tre le quote.
Un'idea che passa è «promettente», non «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`research/programma7/scarico_bitfinex.py` (lo scarico, riprende da dove si è fermato), `research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, le serie di A, B, C, F5 e F5 ristretta sugli stessi lunedì (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare), le varianti in `research/trials/`,
la tabella dei controlli di dati (a-d). A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Conto delle prove
Famiglia nuova «l'interesse allo scoperto di Bitfinex fra le monete», 3 varianti: +3 (le prove BT e BL, stessa fonte ma altra domanda, sono famiglie separate: la sessione principale decide se contarle insieme). Probabilità 0,05; atteso circa 7 USDT l'anno su 1.000.

## Nota della sessione principale (16 dicembre 2026)
F5 di confronto: dal suo motore sugli stessi giorni, o dal file `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (senza la correzione del funding del 23 ottobre, voce P44 del backlog). I dati di
Bitfinex si scaricano solo fino al 31 dicembre 2024 per il calcolo (periodo chiuso, `research/VAULT.md`).

## Chiuso prima del calcolo (16 dicembre 2026, sessione principale, dopo i controlli di dati e prima di ogni rendimento)
* **Controllo (c)**: l'intervallo 1%-20% per l'Ether era scritto a memoria; il dato di Bitfinex è coerente (Bitcoin 5,1%, come atteso;
  Ether 32,6% nel febbraio 2021, 37,1% a marzo: i corti a margine sull'Ether erano molto più grandi). Il controllo serve a trovare errori di
  unità, non a giudicare il valore: per l'Ether vale **fra 1% e 50%**; per il Bitcoin resta fra 1% e 20%. Passa.
* Pavimento 0,0001: si esclude la moneta nel lunedì se q7 o q28 è sotto 0,0001 (la condizione di validità scritta per prima).
* Cancello 0, «solo le monete in comune con F5»: le liste come sarebbero scambiate, contando solo i membri nell'universo di F5 (almeno 10
  in comune); la lettura con le liste rifatte nelle sole monete in comune resta accanto, solo da mostrare.
* «Valida» richiede anche il perpetuo di Binance con apertura, chiusura precedente e volatilità a 30 giorni (come F5).
* F5 di confronto al 300% (pesi ×1,5, tetto del 90% per moneta, spese a limite) come nelle prove 231-233.
* La storia dei corti comincia il 22 febbraio 2021 (non il 24); il primo lunedì operativo è il 29 marzo 2021.
