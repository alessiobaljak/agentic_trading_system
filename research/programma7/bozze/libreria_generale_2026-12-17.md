# Libreria del proprietario, parte generale (310 righe: tendenza, carry, futures, indicatori, microstruttura, opzioni, rischio): cosa si trasporta ai perpetui di Binance

Scout del 17 dicembre 2026 (strategy-scout, sola lettura; nessun rendimento calcolato; nessun file `vault_` letto). Fonte: `libreria_generale.csv` (310 righe, ID LIB-0046 ... LIB-1294). Registro controllato
con `python3 -m research.src.registro --cerca` e `--riepilogo` (244 prove, ultima 245) per autore, titolo e nome della regola. Le sintesi del file sono di una riga: dove serve si dice «sintesi non letta».

## Conto
* **144 righe utili** (strategia, segnale o regola di gestione usabile sui perpetui o per F5/G1); le altre **166** sono obbligazioni, valute con dati che non abbiamo, regole legali (MiFID, SEC), teoria
  senza regola, titoli indiani, opzioni quantistiche, intelligenza artificiale generica e studi che non portano una regola.
* **Già provate (sì o in parte): 124**. **Non provate: 20**, di cui **8 senza dato** (opzioni su singoli titoli: 5; market making: 3) e **12 con dato** (formule di Kakushadze 3, indicatori+flusso 2, correlazione
  fra mercati 1, previsione di volatilità 6). Il pozzo è quasi vuoto, come dice il LOG: i fattori classici, il trend, il carry, la volatilità a bersaglio, lo stop e l'esecuzione sono già nel registro.

## Tabella per gruppo (ID della libreria senza «LIB-»)
| Gruppo | ID | Provata | Dove nel registro | Dato | Atteso (USDT l'anno su 1.000) |
|---|---|---|---|---|---|
| Tendenza nel tempo (Hurst-Ooi, Moskowitz, Kim-Tse-Wald, Clenow, Faber) | 0047 0048 0049 0050 0053 0058 0426 0427 0428 0429 0430 0431 0976 0977 | sì | 2A e 184 (TE, Zarattini: A +62% in 4 anni ma Sharpe 0,41), 3, 36, 39, 206 (BTC sopra media 100 giorni), 209 (VG), 219 (MT), 182 | prezzo (ce l'abbiamo) | 0 |
| Deep momentum (DeepUnifiedMom) | 1005 | parziale | 14-17, 213, 215 (modelli che imparano in avanti) | prezzo | 0 |
| Carry (Koijen e altri; carry in valute, QuantConnect carry e dollar carry) | 0046 0051 0054 0055 0985 0991 0999 | sì | F5, G1, 53 (F8), 89, 186 (CV), 197, 185 (FF), 159 (BQ base trimestrale), 13 | funding (ce l'abbiamo) | 0 |
| Momento e inversione su valute e materie prime (Menkhoff, Fernandez-Perez, QuantConnect) | 0052 0964 0981 0995 0965 0997 0996 0998 0968 | sì | 49 (X1), 190, 143, 150 (asimmetria), 66 (MAX), 24, 67, 85, 192, 3 (trend factor tipo Han-Zhou) | prezzo | 0 |
| Momento filtrato dalla correlazione fra i mercati (LIB-0994) | 0994 | NO | nessuna (la 237 usa la correlazione solo per i pesi) | prezzo | 3 (CG, bozza) |
| Volatilità a bersaglio (Moreira-Muir, Harvey, Cederburg) | 0116 0117 0527 | sì | 42 (F6), 92, 155, 173 (VB), 209: tutte tolgono rendimento | prezzo | 0 |
| Costruzione del portafoglio: varianza minima, rischio uguale, restringimento (Ledoit-Wolf), HRP, 1/N | 0118 0119 0121 0122 0127 0130 0135 0138 0944 1072 1074 1075 1061 1062 | sì | 237 (FC: peggiora), 8 (pesi vol), 212, 213; HRP specifico mai ma è lo stesso problema della 237 | prezzo | 1 se HRP (stima 0: la 237 ha mostrato che la matrice non aiuta) |
| Kelly e dimensione della posizione (Thorp, Vince, Carver, MacLean) | 0120 0123 0137 0528 0531 0532 | parziale | 174, 178 (leve fisse 200-400%), 179 (corretta sulle perdite), 183, 187; Kelly sulla fiducia del segnale: 212 | strategia | 1-2 |
| Perdita massima, VaR, CVaR, interruttori (Grossman-Zhou, Chekhlov, Rockafellar) | 0124 0125 0128 0131 0132 0133 0134 0126 | sì | 93, 94 (interruttore), 183 (stop settimanale), 223 (FN); pesi a CVaR: nessuna ma stessa famiglia della 237 | strategia | 0 |
| Indicatori tecnici e test delle regole (Neely, Han-Yang-Zhou, Hsu, Sullivan-White, Bajgrowicz) | 0085 0087 0088 0089 0090 0091 0092 0093 0506 0508 0509 0510 0511 0512 0513 0514 0515 0516 1050 | sì | 1, 3, 10, 34, 35, 38, 39, 46 (TradingView), 108, 111, 171 (supporti), 182 (WF) | prezzo | 0 |
| Previsione unica con indicatori e volume a saldo (Neely 2014, Granville OBV) | 0086 0517 | NO (flusso netto come OBV mai) | nessuna sul tempo di BTC/ETH; 9, 133, 242 lo usano fra monete o a 15 minuti | taker_buy_quote_volume nel pannello (sì) | 3 (NF, bozza) |
| Catalogo di formule (Kakushadze 101 Alpha, Finding Alphas, 151 strategie) | 0505 0507 0946 | NO | nessuna (solo fattori uno alla volta e M1: ~70 ingredienti) | OHLC e volume (sì) | 8 (AL, bozza) |
| Microstruttura: impatto, illiquidità, VPIN, spread, flusso di ordini | 0066 0071 0074 0075 0076 0077 0078 0084 0444 0062 0067 | sì (in parte) | 194 (Amihud, Corwin-Schultz), 133 (QO), 153 (libro), 9, 20; VPIN: nessuna, ma 242/245 hanno già visto che il flusso prevede la volatilità, non il verso | aggTrades solo con download pesante; klines sì | 0-1 |
| Esecuzione ottimale, aggiustamento parziale (Almgren-Chriss, Obizhaeva-Wang, Gârleanu-Pedersen) | 0070 0079 0446 0449 | parziale | 51, 56 (ordine limite), 188 (7 parti), 238 (FD, più lenta), 24 (banda); aggiustamento parziale verso il bersaglio: nessuna | klines orari (sì); impatto vero no | 2 (spese F5 5,1 punti l'anno al 300%; non scelta) |
| Market making (Avellaneda-Stoikov, Guéant) | 0068 0076 1013 | NO (non si prova) | il libro a quarti d'ora non c'è gratis dal 2021; la posizione in coda non è simulabile | no | 0 |
| Flash crash e cascate | 0061 0440 0450 | sì | 4, 112 (LQ), 16/19 | prezzo | 0 |
| Opzioni e premio di volatilità su BTC/ETH (Bollerslev, Carr-Wu, Whaley, QuantConnect VRP, covered call) | 0551 0552 0553 0555 0556 0558 0560 0561 1273 1274 | sì | 47, 110 (zero con prezzi veri, REVISIONE_110), 121-123, 155, 70 (scadenze), bozza 228 (VP) | Deribit dal 22 nov 2024 per i prezzi veri; DVOL dal 2021 | 0-5 |
| Opzioni su titoli: volume, RIVolSpread, betaVIX, dispersione (Cremers-Weinbaum, Goyal-Saretto) | 0282 0301 0354 0696 1272 | NO (dato non esiste per monete singole) | — | no: nessuna opzione sulle monete minori | 0 |
| Volatilità realizzata: HAR-RV, GARCH (Corsi, Andersen, Engle, Bollerslev) | 0554 0559 0565 0566 1286 1288 | NO | nessuna previsione di volatilità: tutte le prove usano la volatilità passata a 30 giorni; la 237 ha mostrato che migliorare il rischio dei pesi non basta | klines orari/giornalieri (sì) | 1 (la 237 e F6 fanno pensare che resti piccolo) |
| Altri segnali trasportabili: petrolio predice azioni, rotazione di classi, oro ML | 0980 0983 0984 0986 0987 | parziale | 219 (MT: Nasdaq, dollaro, liquidità), 127 (RA) | FRED gratis; oro/petrolio gratis (sì) | 1 |
| Apprendimento automatico e simulatori (RL, LLM, benchmark) | 1024 1032 1050 1057 1058 1059 1060 1063 1065 1067 | parziale (area LLM tolta) | 14-17, 213, 215; trader LLM non si propone (11 dicembre) | — | 0 |

## Le tre scelte (regole intere in questa cartella)
1. **AL** formule di Kakushadze come una famiglia, scelte in avanti ogni mese: `regole_alpha101_famiglia_2026-12-17.md` (atteso circa 8, probabilità 0,04). Il solo catalogo mai usato; con controllo a caso.
2. **CG** F5 e G1 con l'esposizione secondo la correlazione media fra le monete: `regole_correlazione_fra_monete_2026-12-17.md` (atteso circa 4, probabilità 0,08). Le prove 42, 92, 155 e 173 hanno
   fallito sul freno della volatilità; la correlazione è un'altra misura e le due direzioni sono scritte prima.
3. **NF** Bitcoin ed Ether con la previsione unica da 14 indicatori con flusso netto (Neely 2014): `regole_indicatori_con_flusso_bitcoin_ether_2026-12-17.md` (atteso circa 3, probabilità 0,06). Per i rialzi.

## Viste e non scelte (con il motivo)
* **Aggiustamento parziale verso il bersaglio** (Gârleanu e Pedersen, JF 2013; gruppo esecuzione): nessuna prova (la 24 ha una banda, la 238 va più lenta); ma il guadagno massimo è il risparmio di spese di F5 (5,1 punti l'anno al 300%,
  prova 174), cioè al più circa 1,5 punti = 15 USDT con probabilità 0,15: **atteso circa 2**. Si può scrivere se la coda resta vuota.
* **Previsione della volatilità HAR/GARCH per i pesi** (Corsi 2009): la 237 ha mostrato che una matrice di un altro lunedì a caso dà lo stesso risultato; atteso circa 1.
* **VPIN** (Easley-López de Prado-O'Hara): la 242 e la 245 hanno già visto che il flusso prevede la volatilità e non il verso; togliere le monete a rischio non aiuta F5.
* **Market making** (Avellaneda-Stoikov): non provabile (niente libro a quarti d'ora né posizione in coda dal 2021 gratis).
* **Opzioni su singoli titoli** (volume, RIVolSpread, betaVIX, dispersione): nessuna opzione sulle monete minori; Deribit solo BTC ed ETH.
* **HRP, CVaR, Kelly**: già coperte nella sostanza da 237, 93-94, 174, 178, 183, 212.
* **Residuo e arbitraggio statistico** (Avellaneda-Lee, LIB-0250): è nella bozza di un altro scout dello stesso giorno (`regole_inversione_residuo_2026-12-17.md`).
