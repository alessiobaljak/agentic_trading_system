# Verifica della prova 170 (DX) — 2 dicembre 2026

Modalità verifica di strategy-researcher. Nessun rendimento, nessun segnale, nessuno Sharpe calcolato. Regole: `research/programma7/CENTOOTTAVA.md`
(ultimo commit del file: 669b4c6, il file non ha modifiche non committate; 66d6c4a citato nel brief è un merge successivo). Lavoro e dati grezzi nella cartella di lavoro
fuori dal repository. Nessun file di regole toccato, nessun commit.

## Esito: ESEGUIBILE solo in forma ridotta. Il limite dei 180 giorni rende la prova «campione piccolo» per forza

Il servizio gratuito dà **al massimo circa 180 giorni di storia** (errore 401: «You can only access data from the past 180 days with Public API»).
Le regole dicono «pool più vecchi del marzo 2025» e «fino alla nascita del pool»: non si può. Con 180-222 giorni di storia e 30 di partenza i giorni validi
sono al massimo circa 150-190, sotto i 250: la regola «se i giorni validi sono meno di 250 la prova si ferma» scatta in ogni caso. Le ambiguità sotto servono comunque.

## 1. Elenco Alpha e abbinamento al pannello (misurato)
* Elenco di oggi: 688 gettoni, 121 con `listingCex` vero (come nelle regole). `symbol` e `cexCoinName` sono unici fra i 121 (nessun doppione).
* Reti (`chainId`) dei 121: BSC 83, Ethereum 12, Solana 12, Base 7, Sui 3, Arbitrum 2, Linea 1, TRON 1. **Le regole citano solo BNB Chain, Base, Solana**: le altre sono 21 monete.
* Abbinamento: simbolo maiuscolo + «USDT» nel pannello (`seconda.pannello()`, 685 colonne, dal 2020-01-01 al 2026-11-30): **106 trovate** (104 per `symbol`, 2 solo per `cexCoinName`:
  Broccoli = BROCCOLI714USDT, Cheems = 1000CHEEMSUSDT), **15 non trovate**: 牛来, 币安人生, XMN, MSTRon, COINon, TSLAon, CRCLon (azioni tokenizzate, nome perpetuo MSTRONBSC ecc.), NFT, VELO (il pannello ha solo VELODROMEUSDT, un'altra moneta), RWA, XTER, FAIR3, AITECH, KOGE, MONKY.
* Delle 106: 87 sono `fullyDelisted` e 89 `offline` (cioè tolte dall'Alpha, non dal perpetuo: i perpetui nel pannello arrivano al 30 novembre). Solo 19 sono ancora Alpha vive.
* PUMP: il pannello ha una parte «prima del rilancio» (`PUMPUSDT_prima_del_2025-07-10`, rilancio del 10 luglio 2025): fuori dal periodo, nessun effetto.

## 2. GeckoTerminal (misurato)
* Rete: BSC=bsc, Ethereum=eth, Solana=solana, Base=base, Sui=sui-network, Arbitrum=arbitrum, Linea=linea, TRON=tron. Il pool con più riserva funziona per tutte le reti provate.
* Scelta del pool (riserva più grande oggi) per le 106: 1 moneta senza nessun pool (KAT), **76 con riserva da 100.000 dollari in su**, 29 sotto soglia. Delle 76: 16 ancora vive nell'Alpha.
  Reti delle 76: bsc 45, solana 12, eth 10, base 5, arbitrum 2, sui 2. Nascita del pool scelto: 2023: 4, 2024: 10, 2025: 43, 2026: 19 (6 nate dopo il 5 giugno 2026: MarsCoin, RE, ESP, 0G, AVNT, MORPHO).
  Contrario a quanto scritto nelle regole, esistono pool del 2023 e del 2024 (per esempio SPX 2023, MEW 2024).
* **4 pool hanno la moneta come lato «quote»** (MarsCoin, WAL, Broccoli, VIRTUAL): con la chiamata come scritta (`token=base` di default) si prenderebbe il prezzo dell'altro gettone.
* **Paginazione all'indietro: funziona** (`before_timestamp` = prima ora della pagina precedente; 1.000 barre per pagina, nessuna barra doppia, nessun buco di paginazione), ma **si ferma al 6° passo con errore 401**
  (limite dei 180 giorni dalla data di oggi). Provato su Fartcoin (Solana) e SKYAI (BSC): 5 pagine = 4.996 barre, dal 2026-05-08 a oggi 2026-12-02 08:00 (circa 208 giorni). Il passo 6 e tre chiamate a mano con `before_timestamp` più vecchio di 180 giorni sono tutti 401.
  Storia massima: da circa 180 a circa 222 giorni (se l'ultima pagina parte da un `before_timestamp` appena dentro i 180 giorni).
* Limite di chiamate: con 2,5 secondi fra le chiamate sono arrivati **errori 429 sul 25% circa** delle chiamate sul gruppo da 106 (l'indirizzo di uscita è probabilmente condiviso). Con 3 secondi e attesa di 25 secondi dopo un 429 ha retto.
* **Tempo di scarico** per le 76 monete: 1 chiamata di pool (già fatta, 106 chiamate, circa 8 minuti con i 429) + 5-6 pagine di barre per moneta: circa 420 chiamate, circa 25-35 minuti. Poi si dovrebbe riscaricare ogni giro per non perdere i giorni che scendono sotto i 180: la storia utile
  cresce solo se si raccoglie in avanti e si salva (la regola già dice di salvare una tabella giornaliera: va salvata anche l'ora 23:00 e il conteggio delle ore con scambi).
* Giorni di storia in tutto (stima): fino a 222 giorni per moneta (dal 22 aprile 2026 circa), meno per le 6 nate dopo il 5 giugno; giorni validi al massimo circa 150-190. Per arrivare a 250 giorni validi servirebbero circa 280 giorni di storia: raccogliendo da oggi senza buchi, fine gennaio 2027 (con 222 giorni) o metà marzo 2027 (con 180).

## 3. Valuta e confronto col perpetuo (misurato su 2 monete)
* Le candele del pool sono in **dollari** (parametro di default `currency=usd`). Rapporto chiusura perpetuo / chiusura pool alla stessa ora: Fartcoin mediana 1,0012 (5° e 95° percentile 0,9957 e 1,0062), SKYAI 1,0024 (0,9981 e 1,0066). Uno scarto fisso di 0,1-0,2% e variazione di mezzo punto: la scala del segnale è piccola, vicina ai costi (0,05% per lato più scarto).
* Gli orari: le barre del pool sono segnate con l'**apertura** dell'ora (come l'indice di `esecuzione.ore_di`, in ore dall'epoca). Nessun disallineamento.
* USDT contro dollari: nessuna correzione prevista nelle regole (lo USDT vale circa 1 dollaro, ma nei giorni di stress si scosta).
* L'ultima barra del pool (ora in corso) è parziale: si scarta, si usa solo fino al 30 novembre.

## 4. Ambiguità e proposta di chiusura
1. **Limite di 180 giorni** (Bloccante per il numero dei giorni): le regole dicono fino alla nascita del pool. Proposta: scrivere che la storia è quella dei 180-222 giorni e che la prova si ferma per la regola dei 250 giorni, con la raccolta in avanti ogni 4 ore da subito (il risultato è «campione piccolo», come 167). Dire se si esegue comunque con la storia che c'è (descrittivo, due varianti, senza esame completo) o se la prova è solo una raccolta.
2. **Ore con barra e «scambi in meno di 20 ore»**: GeckoTerminal non dà le ore senza scambi (Fartcoin: 4 buchi da 2 ore su 4.996 barre; nessuna barra con volume 0). Proposta: contare le barre presenti nelle 24 ore di apertura da 23:00 del giorno prima a 22:00; il giorno non conta se sono meno di 20.
3. **«Barra che finisce alle 23:00»** = barra aperta alle 22:00 UTC (sia nel pool sia nel perpetuo). Se manca la barra delle 22:00 nel pool, il giorno non conta (nessun riempimento).
4. **Monete su più reti**: nessuna fra le 121 ha due righe con perpetuo (MIRA e BROCCOLI hanno altre righe senza perpetuo). Proposta: una riga per moneta, quella con `listingCex` vero.
5. **Reti fuori elenco** (Ethereum, Sui, Arbitrum, Linea, TRON, 21 monete): proposta: tenerle tutte, tabella delle reti sopra (sono 14 delle 76 usabili: eth 10, arbitrum 2, sui 2).
6. **Pool con la moneta come lato quote** (4): proposta: chiamare sempre con `token=<contratto>` e `currency=usd`; verificare l'esito su queste 4 prima.
7. **Nome del perpetuo diverso** (15 non trovate, 2 trovate con `cexCoinName`): proposta: abbinare per `cexCoinName` + USDT, poi per `symbol` + USDT; le non trovate (azioni tokenizzate, nomi cinesi, VELO ≠ VELODROME) si escludono e si elencano. Nessun abbinamento a mano.
8. **Ore del perpetuo**: `esecuzione.ore_di` ha le candele orarie fino al 30 novembre per sole **23 delle 76** monete; per le altre 53 si fermano al **10 novembre 2026** (l'archivio mensile). Proposta: periodo fino al 10 novembre per le ore (o attesa del file di novembre, che la sessione principale deve scaricare: io non scarico dati); dire quale.
9. **Giorni validi «almeno 6 monete»**: ambiguo se è «6 monete con segnale valido (20 giorni su 30 e almeno 20 ore con scambi) quel giorno». Proposta: così. Un giorno è valido se ha almeno 6 monete con segnale.
10. **Variante B (copertura con Bitcoin)**: «stessa regola di G1 per il lato corto» non dice la dimensione né il costo di Bitcoin. Proposta: Bitcoin comprato per un valore uguale al lato venduto, con costi e funding di BTC, aperto e chiuso alle stesse ore delle altre gambe.
11. **Soglia dei 100.000 dollari con il dato di oggi**: 29 monete cadute sotto soglia e quelle ormai sparite dal pool (KAT) sono escluse per sopravvivenza; le regole già lo ammettono. Proposta: scriverlo nel risultato con il numero (76 su 106 e 121).
12. **Serie spostata di 7 giorni «a caso»**: manca il seme. Proposta: seme fisso 2026 e 7 giorni indietro (non «a caso»); con 150 giorni la prova di controllo ha pochissima forza, va detto.
13. **Chi decide sul funding**: `funding_api.py` è citato ma l'esecuzione usa il funding del pannello (`seconda.pannello`): proposta: quello del pannello.
14. **Soglia «da 6 monete» contro 76**: 76 monete ma molte hanno poche ore con scambi nei pool piccoli: il numero di monete valide al giorno è ignoto finché non si scarica.
15. **Discrepanza minore**: le regole dicono pool più vecchi «del marzo 2025» e 135 perpetui Alpha nell'exchangeInfo: il primo è sbagliato (pool del 2023 e 2024), il secondo non verificato (non necessario).

## Domande aperte
* Si esegue una prova descrittiva con 150-190 giorni validi (sapendo che fallirà la regola dei 250) oppure si fa solo la raccolta in avanti?
* Il file di novembre delle candele orarie del perpetuo si scarica prima della prova?
* Ci si accontenta di 5-6 pagine (180-222 giorni) o si raccoglie in avanti per due-quattro mesi prima di eseguire?
