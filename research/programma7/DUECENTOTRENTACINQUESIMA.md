# Prova 235 (BT): i corti di Bitfinex su Bitcoin ed Ether come motore del rialzo

Regole di strategy-scout del 16 dicembre 2026 (giro del pomeriggio), **scritte prima di ogni calcolo**, committate dalla sessione principale (bozza: `bozze/regole_scoperto_bitfinex_bitcoin_ether_2026-12-16.md`). Nessun dato di Bitfinex letto oltre una riga di controllo.
La esegue strategy-researcher; giudizio di backtest-auditor se promettente. **Stessi dati e stesso scarico della prova BS** (`regole_interesse_scoperto_bitfinex_2026-12-16.md`, sezione Dati: una raccolta, tre prove).

## Il perché
* Serve una strategia che guadagni **quando il mercato sale** per un motivo proprio (richiesta del proprietario, 12 dicembre) e che non sia un lato di F5. I corti a margine di Bitfinex sono monete prese in prestito: quando salgono in fretta su Bitcoin ed Ether
  c'è più carburante per una **chiusura forzata** (chi è corto deve ricomprare se il prezzo sale), che spinge il prezzo oltre; è la lettura diffusa fra trader (video «Reading Bitcoin Sentiment», youtube.com/watch?v=G8YxS2jjNFw, regola «60/40» su lunghi e corti di Bitfinex;
  autore e data non letti, nessun guadagno dichiarato conta). La lettura **opposta** viene dagli studi sulle azioni (Boehmer-Jones-Zhang JF 2008: i corti sono informati; Rapach-Ringgenberg-Zhou JFE 2016: l'interesse allo scoperto del mercato prevede rendimenti più bassi): scritta come variante B.
* Dato mai usato (`--cerca Bitfinex`). **Chi perde**: chi è corto in ritardo su Bitcoin ed Ether quando i corti sono già affollati (verso A); chi compra mentre i corti informati salgono (verso B).
* Dubbio scritto: a fine 2024 i corti di Bitfinex su BTC sono pochissimi (0,65% dei conti a margine) e pochi conti possono dominare la serie; il segnale potrebbe misurare una balena e non il mercato. Per questo **ogni variante si giudica anche a mercato fermo** (sotto).
* **Stima onesta su 1.000 USDT**: se riesce, +10% l'anno più del Bitcoin tenuto con meno discesa: +100 USDT; probabilità **0,05**; **atteso circa 5 USDT l'anno**.

## Dati
* Corti e lunghi a margine di `tBTCUSD` e `tETHUSD`, ogni ora, come in BS (stesso scarico, stessi controlli a-c, nessuna riga dal 1° gennaio 2025). Binance: perpetui `BTCUSDT` e `ETHUSDT`, prezzi giornalieri dal pannello, funding vero (`seconda.pannello`).

## Il segnale (fisso, solo il passato)
Ogni lunedì *d* (00:00 UTC): per *c* in {BTC, ETH}, *q(c,t)* = corti/(lunghi+corti) all'ora *t* < *d*; `m(c,g)` = media di q nelle 24 ore del giorno *g*. `q7(c)` = media dei 7 giorni prima di *d*; `mu(c)` e `sd(c)` = media e deviazione standard
(campione, n−1) dei **90 valori giornalieri `m(c,g)` da *d* − 97 giorni a *d* − 8 giorni**. **z(c) = (q7(c) − mu(c)) / sd(c)**. **Z = media di z(BTC) e z(ETH)** (se una manca per più di 12 ore in 7 giorni, vale l'altra; se mancano tutte e due, la settimana è fuori e si scrive).
Primo lunedì: il primo con 97 giorni di dati (stimato 7 giugno 2021).

## Le 3 varianti (fisse)
* **A, chiusura forzata**: se `Z > +1`, comprare 50% BTC + 50% ETH (perpetui, leva 1, nessuna leva in più) per la settimana; altrimenti contanti.
* **B, corti informati**: se `Z < −1`, comprare 50% BTC + 50% ETH per la settimana; altrimenti contanti (verso contrario ad A: i corti che calano come conferma).
* **C, versione continua di A**: se `Z > 0`, comprare 50% BTC + 50% ETH; altrimenti contanti.
Una famiglia nuova, 3 varianti (+3). Esecuzione: lunedì all'apertura 00:00 UTC con ordine a limite (0,02%, scarto 0,01% su BTC ed ETH), si resta in posizione se il lunedì dopo la regola dice ancora «comprare» (nessun costo), si esce a limite se dice «contanti»; funding vero.
**Periodo di sviluppo**: dal primo lunedì (stimato 7 giugno 2021) all'ultima settimana che finisce entro il **31 dicembre 2024** (circa 187 settimane; anni: 2021 mezzo anno, 2022, 2023, 2024). Dal 1° gennaio 2025 chiuso (`research/VAULT.md`).

## Cancello 0 contro F5 e G1
Correlazione dei rendimenti settimanali di ogni variante (con gli zeri) con F5 (300%) sulle stesse settimane: **si ferma** sopra 0,30. Si scrive anche la correlazione con il Bitcoin tenuto e con G1 (aggregata per settimana); se la correlazione con 50% BTC + 50% ETH tenuti supera 0,85,
la variante è «il Bitcoin con un po' di contanti» e vale solo la condizione 2 qui sotto. Quota di settimane in posizione: si scrive.

## Condizione «promettente» (tutte, per almeno una variante, sullo sviluppo)
1. Netto positivo, **ogni anno positivo** (2021 mezzo anno, 2022, 2023, 2024; ogni anno con almeno 8 settimane in posizione, altrimenti «non misurabile» e non vale come positivo), t robusto 3, **Sharpe corretto 0,80** (`asticella.esame`, famiglia nuova).
2. **A mercato fermo**: rendimento settimanale della variante meno (quota di settimane in posizione × media settimanale di 50% BTC + 50% ETH nello stesso periodo): **positivo con t robusto almeno 2**.
3. **Settimane in posizione fra 12% e 80%** e almeno 25 settimane in posizione.
4. **Discesa massima minore** di quella di 50% BTC + 50% ETH tenuti (si scrive la differenza).
5. **Controllo mescolato**: gli stessi valori di Z mescolati a caso fra le settimane (1.000 volte, semi 401+i): il rendimento reale sopra il 95° percentile.
6. **Regola delle compagne**: F5 + quota fissa 20% della variante deve battere in Sharpe F5 da sola **e** F5 + 20% Bitcoin, stesso periodo, e non peggiorare la discesa di più di 5 punti.
Non basta una condizione sola. Nessuna variante nuova dopo i risultati. Un'idea che passa è «promettente»: la giudica backtest-auditor.

## Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, la serie Z per settimana, le serie di A, B, C (colonna `netto`, solo sviluppo, `vault.controlla_serie`), le varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.
Atteso (stima mia): +100 / 0,05 / circa 5.

## Nota della sessione principale (16 dicembre 2026)
F5 di confronto: dal suo motore sugli stessi giorni, o dal file `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (senza la correzione del funding del 23 ottobre, voce P44 del backlog). I dati di
Bitfinex si scaricano solo fino al 31 dicembre 2024 per il calcolo (periodo chiuso, `research/VAULT.md`).

## Chiuso prima del calcolo (16 dicembre 2026, sessione principale, prima di ogni rendimento)
Il controllo di dati dell'Ether (quota dei corti fra 1% e 20%) vale **fra 1% e 50%**, come nella prova 234 (Ether 32,6% nel febbraio
2021 su Bitfinex: dato coerente, soglia scritta a memoria). Il pavimento 0,0001 si legge come nella 234 (esclusione).
