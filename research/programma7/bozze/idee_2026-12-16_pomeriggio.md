# Idee del giro del pomeriggio del 16 dicembre 2026 (strategy-scout, richiesta: dati mai usati, gratis, senza chiavi)

Esito: **3 idee con regole intere** (tutte su un dato nuovo, le posizioni a margine di Bitfinex), 3 idee piccole senza regole. Nessun rendimento guardato, nessun file `vault_` letto.
Stime in USDT l'anno su 1.000 / probabilità / atteso, stime mie. Il pozzo dei dati di prezzo e funding di Binance è finito: l'unico dato davvero nuovo con storia lunga trovato oggi è Bitfinex.

## Prova di raggiungibilità (una richiesta per fonte, fatta dalla macchina di questo giro il 16 dicembre 2026)
| Fonte | Si raggiunge | Storia | Giudizio |
|---|---|---|---|
| **Bitfinex, posizioni a margine** `api-pub.bitfinex.com/v2/stats1/pos.size:1h:<coppia>:<long|short>/hist` | sì | **oraria dal 24 febbraio 2021** (BTC, ETH, LTC, XRP, ADA, LINK, DOT, UNI, TRX, XLM, FIL, XMR, ETC, ZEC, BCH, IOTA, ALGO, DASH; DOGE dal maggio 2021, SOL da giugno 2021, AVAX da agosto 2021, SHIB da novembre 2021, APT da gennaio 2023); 10.000 righe a richiesta, senza buchi nel campione | **mai usato** (`--cerca Bitfinex`: nessuna voce). Idee 1, 2 |
| **Bitfinex, prestito del dollaro** `v2/funding/stats/fUSD/hist` (tasso, quantità offerta e usata) | sì | oraria dal 2019 | mai usato. Idea 3 |
| Bitfinex, candele USDT/USD `v2/candles/trade:1D:tUSTUSD/hist` | sì | dal 28 novembre 2018 | vicino a 72 e 87 (premio di Coinbase). Idea 4 |
| Bitfinex, liquidazioni `v2/liquidations/hist`, stato dei derivati `v2/status/deriv/...` | sì | dal 2019-2020 | solo i perpetui di Bitfinex (pochi); non proposta |
| data.binance.vision `metrics` (rapporti lungo/corto, acquisti a mercato) | sì | dal dicembre 2021, 5 minuti | **già usato** (prove 11, 72, 185, 218) |
| data.binance.vision `bookDepth` | sì | dal 2023 | già provata (153) |
| data.binance.vision liquidazioni, indice di volatilità delle opzioni | **no (404)** | — | non esiste più |
| Deribit, funding dei perpetui BTC e ETH, DVOL | sì | funding dal 2022 (provato 1 gennaio 2022); DVOL dal marzo 2021 | DVOL già usato (47, 155); funding solo 2 monete |
| OKX, funding e rapporto lungo/corto | sì | **solo gli ultimi circa 3 mesi** (funding da settembre 2026; le richieste del 2022 danno «intervallo illegale») | storia insufficiente: solo in avanti |
| Bitget, funding | sì | ultime pagine; la pagina 40 è vuota | storia insufficiente: solo in avanti |
| Kraken futures, funding orario | sì | **un anno** (da dicembre 2025) | solo in avanti |
| Bybit | **no** (403, blocco per paese) | — | scartata |
| BitMEX | **no** (403) | — | scartata |
| DefiLlama: stablecoin, commissioni, prestiti (`yields.llama.fi/chart/<pool>`, dal 2022) | sì | vedi sotto | già usati (44, 95, 100, 64); ponti e `raises`: **non disponibili** (402 a pagamento, sito dei ponti bloccato); derivati: 402 |
| DefiLlama, offerta di USDe (Ethena, id 146) e FDUSD (id 119) | sì | USDe dall'11 dicembre 2023, FDUSD dal 27 maggio 2023 | storia corta (11 mesi nello sviluppo). Idea 5 |
| mempool.space (potenza di calcolo), blockchain.com | sì (la serie recente; la prova di una richiesta con date vecchie ha dato lista vuota) | potenza: già usata (208) | nulla di nuovo da operare |

## Idee, in ordine di atteso
1. **BS, l'interesse allo scoperto di Bitfinex fra le monete, a settimana come F5** (`regole_interesse_scoperto_bitfinex_2026-12-16.md`). Perché: su Bitfinex le posizioni corte a margine sono **monete prese in prestito e vendute**, una misura vera
   dell'interesse allo scoperto (quantità, non prezzo come nella 180). Nelle azioni l'interesse allo scoperto prevede rendimenti bassi (Dechow-Hutton-Meulbroek-Sloan JFE 2001; Asquith-Pathak-Ritter JFE 2005; Boehmer-Jones-Zhang JF 2008: i corti sono informati;
   Rapach-Ringgenberg-Zhou JFE 2016: il più forte previsore dei rendimenti del mercato). Nelle crypto nessuna prova nostra l'ha usato (il funding è il prezzo della leva sul perpetuo, il rapporto lungo/corto di Binance sono conti di persone: prova 11 «grandi contro piccoli» 0,06).
   Storia utile da aprile 2021 (23 monete): circa 195 settimane di sviluppo. Rischio scritto: pochi nomi (12-23), Bitfinex oggi ha pochissimi corti (BTC: 0,65% a fine 2024), pochi grandi conti possono dominare. **Atteso: +150 / 0,05 / circa 7.**
2. **BT, i corti di Bitfinex su Bitcoin ed Ether come motore del rialzo** (`regole_scoperto_bitfinex_bitcoin_ether_2026-12-16.md`). Strategia per i rialzi con un motivo proprio: quando i corti a margine salgono in fretta sono carburante di una chiusura forzata (short squeeze);
   l'ipotesi contraria (i corti sono informati, Boehmer 2008) è una variante scritta. Stessa storia (giugno 2021 con 97 giorni di partenza). Fonte video solo come origine dell'idea: «Reading Bitcoin Sentiment» (youtube.com/watch?v=G8YxS2jjNFw, regola
   «60/40» sui lunghi/corti di Bitfinex: autore e data non letti; nessun risultato conta). Condizione «a mercato fermo» e correlazione con F5. **Atteso: +100 / 0,05 / circa 5.**
3. **BL, il prezzo e l'uso del prestito in dollari di Bitfinex come misura della leva** (`regole_prestito_dollaro_bitfinex_2026-12-16.md`). Ogni lungo a margine su Bitfinex è finanziato da chi presta dollari: la quota dei dollari offerti che è usata
   (utilizzo) misura la leva reale dei compratori, **prima** che il funding dei perpetui la mostri. Storia dal 2019 (sviluppo intero 2021-2024). Verso non noto: tre varianti fisse (comprare dopo che la leva si svuota, comprare quando sale, vendere quando sale).
   **Atteso: +80 / 0,05 / circa 4.**
4. **UT, il dollaro digitale su Bitfinex (USDT/USD) come domanda di dollari** (non scritta): il prezzo dell'USDT sul dollaro vero indica fuga verso la sicurezza o domanda di leva; **molto vicino al premio di Coinbase (prove 72 e 87, già no)**;
   non proposta con regole: prima servirebbe la correlazione con il premio di Coinbase. Atteso circa 2.
5. **UE, l'offerta di USDe (Ethena) come misura della folla che incassa il funding** (non scritta): USDe è il carry coperto in forma di gettone; se l'offerta sale vende perpetui (preme il funding in giù), se crolla ricompra (spinta in su). Storia solo da dicembre
   2023: **11 mesi di sviluppo, troppo pochi** per un esame con t da 3; si registra l'offerta ogni giorno da adesso e si misura in avanti. Atteso circa 2.
6. **XV, funding di OKX, Bitget, Kraken contro Binance** (non scritta): famiglia della GX (231), chiusa oggi; la storia di queste piattaforme non copre il 2022-2024. Si può solo raccogliere da adesso (una riga al giorno per piattaforma, gratis) e provare in avanti
   se la GX promette. Atteso circa 1.

## Cercato e non proposto (con il motivo)
* **Aave e simili (tassi di prestito del dollaro sulla catena, `yields.llama.fi`)**: raggiungibili dal 2022, ma è la stessa informazione di BL (il prezzo della leva); si può aggiungere come controllo di BL, non come idea a sé.
* **Misure di «esplosività» (test di Phillips-Shi-Yu), rapporto di varianza, esponente di Hurst, meta-etichettatura di López de Prado**: indicatori sul solo prezzo o su F5 stessa; stessa famiglia di 3, 10, 184 (no) e di 213, 215, 216 (apprendimento). Non proposte.
* **Dati di sviluppatori e attenzione** (GitHub 111, Google 90, Wikipedia 77): già bocciati. **Sblocchi, ricavi per gettone, ponti**: a pagamento o troppo piccoli (VF del mattino).
* **Opzioni di Binance su BNB, SOL, XRP, DOGE**: l'archivio dell'indice di volatilità non c'è più; pochi nomi.
* **Funding dei perpetui in moneta contro USDT** (132) e **in USDC** (162): già no.

## Video (due ricerche, dominio youtube.com)
«Reading Bitcoin Sentiment» (youtube.com/watch?v=G8YxS2jjNFw), «Binance Long/Short Ratio! (Best Indicator of all time?)» (youtube.com/watch?v=qrBeuJm0fD4: rapporto già nel dato 218/prova 11), «Long/Short Squeeze Strategy» (youtube.com/watch?v=osehOehMATQ),
«Funding Rates Signal + BTC USDT Dominance + BNB ATH» (youtube.com/watch?v=IP9jeZXCJ7U): solo titoli e riassunti; autori e date non letti; nessuna regola verificabile e nessun guadagno dichiarato conta.

## Cosa serve dalla sessione principale
Una raccolta sola per tre prove: `research/programma7/scarico_bitfinex.py` (scritto dal ricercatore: spiegato nelle regole di BS), a ritmo di una richiesta ogni 6 secondi, circa 23 monete × 2 lati × 4 pagine più 4 pagine di prestito: circa 200 richieste, 20 minuti, gratis, senza chiave;
file fuori da git in `research/data/bitfinex/`. Un indirizzo che non risponde si scrive e la moneta salta.
