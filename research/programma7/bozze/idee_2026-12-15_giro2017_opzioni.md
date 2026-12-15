# Vendere opzioni: i dati veri e dove si vende (giro delle 20:17 del 15 dicembre 2026)

Scritto dal cercatore di idee il 15 dicembre 2026. Solo ricerca: nessuna spesa, nessuna iscrizione, nessun calcolo sui nostri dati. Le prove
fatte oggi con il terminale sono segnate «provato oggi»; quello che viene da pagine lette da un programma di sintesi o da siti di terzi è
segnato «letto» o «terzi». Dove una pagina ufficiale ha rifiutato la lettura (403 o controllo anti-robot) è scritto.

## 0. Prima di tutto: la 110 con i prezzi veri è già stata fatta, e dava zero

La richiesta parte da «110: Sharpe 1,2». Quel numero viene dai prezzi **stimati** (volatilità a 30 giorni di Deribit con la formula di Black e
Scholes). La revisione separata del 26 ottobre (`research/programma7/REVISIONE_110.md`, script e tabelle in `research/programma7/revisione_110/`)
ha scaricato i prezzi veri di **tutti i 580 venerdì** (BTC ed ETH): il premio vero è il 12,7% più basso di quello stimato; con i prezzi veri la
vendita settimanale al prezzo di oggi fa **+0,009% a settimana (p 0,48, Sharpe 0,01), discesa −63%, dal 2023 in perdita**; con lo scarto vero (1,2%) +0,10% a
settimana (p 0,37). Il registro lo dice (riga 110: «no»).
**Conseguenza che la sessione principale deve sapere**: la serie «110 SS» dentro `compagne_f5/RASSEGNA.md` (F5 + vendita di opzioni: Sharpe da 2,09 a
2,38) è la serie **stimata**, quella che con i prezzi veri sparisce. Quel 2,38 non vale come prova che «le opzioni accanto a F5 aiutano». Quello che
non è stato provato con i prezzi veri sono le **varianti fuori dal prezzo di oggi** (venditore di put lontane, strangolo, condor, vendita solo quando
il premio è alto): per queste serve il dato. Le regole sono nel file `regole_vendita_opzioni_prezzi_veri_2026-12-15.md`.

## 1. I dati veri (con i costi e cosa serve)

| Fonte | Cosa dà | Costo / accesso | Esito della verifica |
|---|---|---|---|
| **DVOL, indice della volatilità implicita di Deribit** (`https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&start_timestamp=…&end_timestamp=…&resolution=1D`, anche `3600`) | candele (apertura, massimo, minimo, chiusura) di BTC ed ETH, giornaliere e **orarie** | **gratis, senza chiave né iscrizione** | **provato oggi**: BTC dal 24 marzo 2021 (primo valore 84,8), ETH dalla stessa data; orarie del novembre 2023 presenti. La tabella `dvol_08.csv` della revisione 110 ne contiene già i valori alle 08:00 |
| **Prezzi di consegna giornalieri di Deribit** (`public/get_delivery_prices?index_name=btc_usd`, anche `eth_usd`) | il prezzo con cui scadono le opzioni, un valore al giorno, 2.700 registrazioni (circa 7,4 anni) | gratis | **provato oggi**: dal 14 gennaio 2025 a ieri risposte piene; serve per pagare le opzioni alla scadenza (le tabelle `deliv_BTC.csv` e `deliv_ETH.csv` della 110 sono già nel repository) |
| **Scambi veri delle opzioni, archivio pubblico `history.deribit.com`** (`get_last_trades_by_currency_and_time`, con `include_old=true`) | ogni scambio: strumento, prezzo, volatilità implicita, lato, prezzo del sottostante | gratis, senza chiave | **provato oggi, e la prova veloce era giusta**: 1 ora dalle 08:00 UTC di un venerdì dà 1.000 scambi dal **22 novembre 2024** in avanti (provati 22, 25, 29 novembre, 2, 6, 13 dicembre 2024; gennaio 2025; giugno e novembre 2025) e **risposta vuota per tutte le date prima** (provati 18 e 20 novembre 2024, giugno, luglio, agosto, settembre, ottobre 2024; 2023; 2022; 2021). Il 26 ottobre la revisione 110 scaricò invece il 2021-2026 (202 MB in `research/data/deribit_opzioni/`, fuori da git): o l'archivio ha tagliato la storia dopo, o il servizio è cambiato. Il copione di scarico è `revisione_110/scarica_tutti.py` e la funzione `trades_window` di `revisione_110/deribit.py` |
| **Le copie locali della revisione 110** | in git: per **tutti i 580 venerdì** il premio vero della coppia alla moneta, il prezzo alla scadenza e la volatilità implicita (`revisione_110/ricalcolo.csv`, `confronto.csv`, `intra.csv`, `verifica_iv.csv`); i 202 MB di scambi grezzi non sono in git | già nostre | **la tabella copre solo la coppia al prezzo di oggi (e le opzioni vicine ad esso)**: per put lontane, strangoli e condor servono gli scambi grezzi. Se `research/data/deribit_opzioni/` esiste ancora sulla macchina della sessione principale (questo agente non può leggere `research/data`), basta; altrimenti serve una delle strade sotto |
| **Binance, dati pubblici `data.binance.vision`**, cartella `option/daily/EOHSummary` (BTC, ETH, BNB, XRP, DOGE) | offerta, domanda, prezzo di riferimento e volatilità implicita **di fine ora** | gratis | **provato oggi**: BTC dal 18 maggio al 23 ottobre 2023 soltanto (poi la cartella si ferma); il file `revisione_110/binance_eoh.csv` è già la parte usata. Troppo corto per uno sviluppo (5 mesi) |
| **Tardis.dev** | Deribit dal 30 marzo 2019: scambi, libro, `options_chain` (catena con prezzi e volatilità), quotazioni; file CSV giornalieri | piano «Options» (include Deribit): **350 dollari al mese per uso accademico (solo fatturazione trimestrale o annuale), 700 solo, 1.000 professionale, 3.000 azienda**; il piano «Derivatives» 450 / 900 / 1.350 / 3.500; «All exchanges» 650 / 1.200 / 2.200 / 6.000. Letto da `tardis.dev` (pagina dei prezzi) e `docs.tardis.dev/historical-data-details/deribit`. Il primo giorno di ogni mese si scarica **senza chiave** (scritto nella loro documentazione) | **non verificato dal vivo**: i file `datasets.tardis.dev/v1/deribit/options_chain/AAAA/MM/01/OPTIONS.csv.gz` (anche l'esempio della loro documentazione, 2020-09-01) hanno risposto 404 da qui, forse per il filtro di rete; la pagina dei prezzi non dice se lo scarico dei CSV a pagamento richiede una chiave a parte, né dà la data di partenza dei piani. Per prendere tutto il 2021-2024 basta **un mese** del piano «Options» (700 dollari solo, oppure 350 se accettano l'uso accademico: non sappiamo se un privato vale) e poi si cancella; serve la carta e la registrazione: **decide il proprietario** |
| Altri (Amberdata, Kaiko, Laevitas, CoinAPI) | catene storiche di Deribit | a chiave/pagamento, prezzi non letti | **non verificati**: Amberdata ha la volatilità implicita di Deribit con chiave; nessuna pagina letta |
| **In avanti, gratis** (`public/get_book_summary_by_currency?currency=BTC&kind=option`) | per **tutte** le opzioni vive: offerta, domanda, prezzo di riferimento, volatilità implicita, prezzo del sottostante, interesse aperto | gratis, senza chiave | **provato oggi**: 1.032 strumenti BTC; il 15 dicembre l'indice BTC era 45.381 e quello ETH 1.408. Con una fotografia ogni venerdì alle 08:00 UTC (e meglio ogni ora) la sessione principale può **costruire da oggi** il suo storico vero: 52 venerdì sono un anno |

**Che cosa raccomando per i dati (in ordine)**: (1) controllare se i 202 MB della 110 sono ancora sulla macchina della sessione principale (costo zero:
coprono tutto lo sviluppo); (2) in ogni caso far partire **oggi** la fotografia oraria del libro delle opzioni (costo zero, serve alla misura in avanti
e a non dipendere più da un archivio che cambia); (3) solo se (1) manca e la prova vale la spesa, un mese del piano «Options» di Tardis (350-700
dollari): chiede la decisione del proprietario, e il valore atteso della prova (sotto) è basso.

## 2. Dove vendere (un privato residente in Svizzera)

Nessuna delle pagine ufficiali che dicono «la Svizzera» in modo esplicito è leggibile da qui (Deribit: la pagina d'aiuto risponde 403 o il controllo
anti-robot; Binance: la lista dei paesi è dietro il login). Quello che c'è:

| Piattaforma | Svizzera | Cosa si può vendere | Garanzia, minimi, commissioni |
|---|---|---|---|
| **Deribit** (oggi «Deribit by Coinbase»; BTC, ETH, SOL, altre; opzioni europee, scadenze giornaliere, settimanali, mensili) | **Ammessa**: la pagina «Restricted Jurisdictions» di Deribit (aggiornata, secondo il sito di terzi che la riassume, il **4 novembre 2026**) non elenca la Svizzera; elenca come vietati Stati Uniti, Canada, Giappone, Russia e Bielorussia (con deroga per svizzeri ed europei), Regno Unito per i privati e altri; serve la verifica dell'identità. Fonte: ricerca web (le prime righe del risultato citano la pagina ufficiale `support.deribit.com/hc/en-us/articles/25944487427741`, **403 alla lettura**) e `datawallet.com/crypto/deribit-restricted-countries` (terzi, letto il 15 dicembre 2026) | vendita allo scoperto di call e put: sì | **Contratti, provato oggi con l'interfaccia pubblica**: opzioni su BTC (regolate in BTC) **minimo 0,1 BTC = circa 4.540 dollari di valore nominale** (indice 45.381); su ETH **minimo 1 ETH = circa 1.408 dollari**; opzioni **lineari in USDC**: BTC minimo **0,01 BTC (circa 454 dollari)**, ETH minimo **0,1 ETH (circa 141 dollari)**; sul lineare le scadenze dell'elenco di oggi sono giornaliere (132 BTC, 122 ETH), settimanali (80, 70) e mensili (420, 306). **Commissioni, provato oggi**: 0,03% (3 punti base) del sottostante sia a chi compra sia a chi vende sulle opzioni BTC ed ETH regolate in moneta e sul lineare BTC come «taker» (chi accetta), **0 per chi mette l'ordine nel libro sul lineare USDC**; il tetto del 12,5% del premio e la commissione di consegna **non sono verificati sulla pagina ufficiale** (la 110 usava 0,03%, 12,5% e 0,015%). Margine di una vendita scoperta: due modelli (standard, per portafoglio); la formula esatta **non verificata** (un sito di terzi dà per la call lineare «7,5% dell'indice + prezzo dell'opzione») |
| **Binance Options** | **non verificato**. Binance ha tolto i derivati in alcuni paesi europei (Germania, Italia, Paesi Bassi, secondo The Block); nessuna fonte che nomini la Svizzera. Dal terminale la sua interfaccia delle opzioni risponde «servizio non disponibile da una posizione ristretta» (il terminale non è in Svizzera, quindi non dice niente su di noi) | pagina d'aiuto `binance.com/au/support/faq/1ceb77f837344e3085ecf98d9a6a8097` (pubblicata il 16 luglio 2025, aggiornata il **28 luglio 2026**): **vendita allo scoperto solo di BTC ed ETH** (non BNB, XRP, SOL, DOGE), si passa alla modalità «opzioni acquisto/vendita» dalle impostazioni | margine iniziale e di mantenimento in USDT nel portafoglio delle opzioni; avviso quando il margine di mantenimento arriva all'80% del capitale; formula, dimensione minima e commissioni **non letti** (la scheda delle specifiche ha rifiutato la lettura) |
| **OKX, Bybit** | **non verificato**: solo siti di terzi (di affiliazione, in disaccordo fra loro) dicono che la Svizzera non è nelle liste dei paesi vietati; per le opzioni i limiti possono essere diversi da quelli per i pronti; nessuna pagina ufficiale letta | non letto | non letto |
| Altre (Coinbase Global Derivatives, Kraken) | Kraken dice sulla sua pagina che le opzioni sono vietate a Stati Uniti, Unione europea e altri paesi scelti (la Svizzera non è né nominata né esclusa nel riassunto letto); le opzioni di Coinbase su Deribit passano da Deribit | non letto | non letto |

**Quanto capitale serve per vendere coperto con circa 1.000 USDT** (ragionamento sui contratti sopra, indice del 15 dicembre 2026):
* **Chiamata coperta** (si tiene la moneta e si vende la call): sulle opzioni normali di Deribit servono **0,1 BTC (circa 4.540 dollari) o 1 ETH (circa 1.408 dollari)**:
  con 1.000 USDT **non si può**. Sul lineare in USDC il contratto minimo è 0,01 BTC o 0,1 ETH, ma il lineare è regolato in USDC e la «copertura» con la
  moneta in deposito non è documentata: **non verificato**.
* **Put coperta in contanti** (si vende la put e si tiene in cassa l'intero prezzo d'esercizio): sul lineare in USDC un contratto da 0,01 BTC con prezzo
  d'esercizio 8% sotto il mercato (circa 41.800) richiede circa **418 USDC**: con 1.000 USDT **2 contratti BTC** (circa 840) oppure circa **6-7 contratti ETH** da 0,1 (circa 130 ciascuno). Sulle
  opzioni normali di Deribit un solo contratto (0,1 BTC, circa 4.180 dollari; 1 ETH, circa 1.300) **supera i 1.000**: non si può senza margine.
* **Strangolo o coppia venduta senza copertura**: l'unica forma possibile con 1.000 sul lineare, con il margine che la piattaforma chiede (da leggere nella
  scheda di margine; con la regola dei terzi un contratto da 0,01 BTC chiede circa 7,5% di 454 più il prezzo dell'opzione, cioè 35-40 dollari: **non verificato**).
* Le **commissioni per un contratto da 0,01 BTC**: 0,03% di 454 = circa 0,14 dollari per lato; il premio settimanale di un'opzione lontana è circa 2-7 dollari. Il
  vero costo è lo scarto fra offerta e domanda (la revisione 110 misurò **1,2%** del prezzo di riferimento per chi vende a mercato).
* **La finestra operativa**: con 1.000 USDT si può solo testare il meccanismo; il guadagno atteso è piccolo anche se la prova va bene (sezione 3).

## 3. Giudizio onesto

* Le regole di prova ci sono (`regole_vendita_opzioni_prezzi_veri_2026-12-15.md`) ma **il sì a calcolare** dipende dal dato: o i 202 MB ci sono già, o si misura in avanti.
* Cosa è già «no» con i prezzi veri: la coppia venduta al prezzo di oggi, ogni venerdì (110). Il margine vero fra premio e pagamento è circa lo **0,25% del prezzo a
  settimana**, i costi se lo mangiano.
* Studi (letti nei risultati di ricerca, non riletti per intero): il premio della varianza di Bitcoin su Deribit è alto (0,14 contro circa 0,02 dell'S&P 500, luglio 2017 - dicembre 2022; arXiv 2109.02776, «Bitcoin variance risk premium», titolo da verificare);
  l'indice DVOL ha prezzato più volatilità di quella realizzata nel **73,6% dei giorni** da aprile 2022 con differenza mediana di 10,6 punti, ma «il divario si è ridotto» (CryptoQuant, analisi «Bitcoin options priced more volatility than delivered», risultato di ricerca);
  per i venditori senza copertura le perdite grosse sono «più grandi e più frequenti che sull'indice azionario» (commento sul premio di varianza). Il dato di partenza è a favore di chi vende; la revisione 110 con i prezzi veri dice che nel caso della coppia al prezzo di oggi
  il premio visto in DVOL **non arriva** a chi vende: chi vende incassa il prezzo vero (più basso) e paga lo scarto. Le prove sulle opzioni lontane possono dire un'altra cosa (inclinazione): nessuno lo ha misurato con i nostri dati.
* **Video** (due ricerche limitate a youtube.com il 15 dicembre 2026, titoli soltanto): «Bitcoin Pre-Expiry Calendar Strangle Option Strategy» (`youtube.com/watch?v=fvTfvYyFpdU`), «Algo Trading Strategies for Bitcoin Options Selling» (`youtube.com/watch?v=TEi_YZvK6k8`):
  autore, data e regole non letti; gli altri risultati riguardano opzioni indiane o su indici azionari. «Weekly Strangle MAKE 3% PROFIT EVERY WEEK» (`youtube.com/watch?v=RM66aEqNevc`) e «Weekly Risk Free Short Strangle…» (`youtube.com/watch?v=XTQ5Ruah9hI`) sono promesse di guadagno senza regole verificabili, non fonti.
* **Stima del guadagno (USDT l'anno su 1.000, se riesce / probabilità / atteso)**: il margine vero a settimana (0,25% del nominale) a 100% di nominale darebbe circa 130 l'anno lordi, e dopo i costi quasi zero: **+100 / 0,05 / circa 5**. La scala dei contratti (minimo 0,01 BTC) fa sì che il conto
  da 1.000 sia grande al massimo come 2 contratti: il guadagno vero sarebbe piccolo anche in caso di successo. Resta una famiglia **sullo stesso rischio di F5 solo in apparenza** (F5 incassa un pagamento continuo; qui si incassa un premio e si rischia un crollo): la ragione di tenerla è la correlazione bassa
  con F5, da misurare.

## 4. Cosa non sono riuscito a verificare
1. La pagina ufficiale di Deribit sui paesi (403), sulle commissioni (403) e sul margine delle vendite scoperte (non trovata): commissione 0,03% verificata dal campo `taker_commission` dell'interfaccia pubblica, il resto no.
2. Binance Options: paesi (Svizzera), dimensione minima, margine, commissioni; OKX e Bybit: tutto.
3. Tardis: lo scarico gratuito del primo giorno del mese (404 dal terminale), la data di partenza dei piani, se un privato ha l'accesso «accademico» da 350.
4. Se i 202 MB grezzi della 110 sono ancora sulla macchina della sessione principale (questo agente non può leggere `research/data`).
5. Perché l'archivio di Deribit prima del 22 novembre 2024 oggi è vuoto: nessuna pagina ufficiale lo spiega.
