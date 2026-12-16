# Prova 236 (BL): l'uso del prestito in dollari di Bitfinex come misura della leva, su Bitcoin ed Ether

Regole di strategy-scout del 16 dicembre 2026 (giro del pomeriggio), **scritte prima di ogni calcolo**, committate dalla sessione principale (bozza: `bozze/regole_prestito_dollaro_bitfinex_2026-12-16.md`). La esegue strategy-researcher; giudizio di backtest-auditor se promettente.

## Il perché
* **Dato mai usato** (`--cerca Bitfinex`, `prestito`: solo la 180, che è il tasso di OKX sulle monete, un'altra cosa). Su Bitfinex ogni lungo a margine in coppie in dollari è finanziato da chi **presta dollari** nel mercato di prestito. La statistica pubblica
  `funding/stats/fUSD` dà ogni ora il tasso del prestito, i dollari offerti e i dollari usati: **l'utilizzo = usati / offerti** misura quanta della leva possibile i compratori stanno davvero usando, un numero vero della leva a margine (non il funding del perpetuo, che dipende dal premio sul prezzo).
* Storia economica (ipotesi, non fatto): quando l'utilizzo sale in fretta, i compratori a leva sono più dei prestatori disposti; la leva alta rende il mercato fragile (le liquidazioni a margine a catena sono i crolli) ma anche trascinato al rialzo finché dura.
  **Il verso non è noto**: le tre varianti sono scritte per questo. Chi perde: chi compra la leva al prezzo massimo (verso A: venduta la fine della leva) o chi vende contro compratori a leva che continuano (verso B).
* Storia: **dal 2019** (provata una richiesta il 16 dicembre 2026), sviluppo intero 2021-2024. Prove vicine no: 47 e 155 (opzioni), 8 e 53 (funding di Binance); nessuna usa l'utilizzo di un mercato di prestito.
* Dubbio scritto: il prestito del dollaro su Bitfinex è un mercato piccolo e dominato da pochi prestatori (a dicembre 2026 l'utilizzo è già al 99,99%: serie con molti valori vicini al massimo); il segnale potrebbe misurare i prestatori e non i compratori.
  **Stima onesta su 1.000 USDT**: se riesce, +8% l'anno sopra il Bitcoin tenuto: +80 USDT; probabilità **0,05**; **atteso circa 4 USDT l'anno**.

## Dati
* **Bitfinex, gratis, senza chiave**: `GET https://api-pub.bitfinex.com/v2/funding/stats/fUSD/hist?limit=10000&sort=1&start=<ms>`; si parte da `start` = 1546300800000 (1° gennaio 2019) e la pagina dopo da (ultimo `ms` + 1); si ferma a 1735689600000 (1° gennaio 2025: le righe dopo non si salvano né si leggono).
  Una richiesta ogni 6 secondi; errori come in BS. Riga: `[ms, null, null, FRR, durata media in giorni, null, null, offerta (dollari), usata (dollari), null, null, sotto soglia]` (posizioni 0-11, a memoria dalla risposta del 16 dicembre; il ricercatore verifica che la posizione 7 sia sempre ≥ la 8, altrimenti si ferma e scrive).
* **Utilizzo orario** `u(t) = usata(t) / offerta(t)` (posizioni 8 e 7); righe con offerta ≤ 0 o vuote saltano. Controllo: `u` fra 0 e 1,0001 nel 99% delle ore, si scrive la quota di ore senza dato per anno (se sopra 5% in un anno, quel anno è «non misurabile»).
* Binance: `BTCUSDT`, `ETHUSDT` dal pannello (`seconda.pannello`), funding vero, fino al 31 dicembre 2024.

## Il segnale (fisso, solo il passato)
Ogni lunedì *d* (00:00 UTC): `m(g)` = media di `u` nelle 24 ore del giorno *g*; `u7` = media dei 7 giorni prima di *d*; `mu` e `sd` = media e deviazione standard (campione) dei **90 valori `m(g)` da *d* − 97 giorni a *d* − 8 giorni**.
**Z = (u7 − mu) / sd** (se `sd` < 0,001, la settimana è fuori e si scrive). Primo lunedì: il primo con 97 giorni di dati dal 4 gennaio 2021 (cioè il **4 gennaio 2021**, con la storia 2019-2020 per i primi 97 giorni; il periodo di sviluppo dichiarato parte da lì).

## Le 3 varianti (fisse)
* **A, la leva si svuota**: se `Z < −1`, comprare 50% BTC + 50% ETH (perpetui, leva 1) per la settimana; altrimenti contanti.
* **B, la leva sale**: se `Z > +1`, comprare 50% BTC + 50% ETH per la settimana; altrimenti contanti.
* **C, la leva sale, vendere**: se `Z > +1`, **vendere** 50% BTC + 50% ETH (perpetui, leva 1, funding vero) per la settimana; altrimenti contanti (verso contrario di B: la leva affollata si paga).
Una famiglia nuova, 3 varianti (+3). Esecuzione: lunedì all'apertura 00:00 UTC con ordine a limite (0,02%, scarto 0,01% su BTC ed ETH); si resta in posizione se il lunedì dopo la regola dice lo stesso; funding vero.
**Periodo di sviluppo**: dal 4 gennaio 2021 all'ultima settimana che finisce entro il **31 dicembre 2024** (circa 208 settimane). Dal 1° gennaio 2025 chiuso (`research/VAULT.md`).

## Cancello 0 contro F5 e G1
Correlazione dei rendimenti settimanali di ogni variante (con gli zeri) con F5 (300%) e con G1 (aggregata per settimana): **si ferma** sopra 0,30 (e per C anche sotto −0,30 si scrive «è il contrario di F5»). Si scrive la correlazione con 50% BTC + 50% ETH tenuti
(sopra 0,85 la variante vale solo per la condizione 2) e con il segnale della prova BT (correlazione fra Z di BL e Z di BT sulle stesse settimane: sopra 0,7 si scrive «è la stessa informazione di BT» e le due prove si contano insieme).

## Condizione «promettente» (tutte, per almeno una variante, sullo sviluppo)
1. Netto positivo, **ogni anno positivo** (2021, 2022, 2023, 2024; ogni anno con almeno 8 settimane in posizione), t robusto 3, **Sharpe corretto 0,80** (`asticella.esame`, famiglia nuova).
2. **A mercato fermo** (per A e B): rendimento della variante meno (quota di settimane in posizione × media settimanale di 50% BTC + 50% ETH): **positivo con t robusto almeno 2**; per C: rendimento positivo senza sottrarre il mercato **e** con la correlazione con 50% BTC + 50% ETH negativa.
3. **Settimane in posizione fra 12% e 80%**, almeno 25 settimane in posizione.
4. Discesa massima minore di quella di 50% BTC + 50% ETH tenuti.
5. **Controllo mescolato**: Z mescolato fra le settimane (1.000 volte, semi 501+i): il rendimento reale sopra il 95° percentile.
6. **Regola delle compagne**: F5 + quota fissa 20% della variante deve battere in Sharpe F5 da sola **e** F5 + 20% Bitcoin, e non peggiorare la discesa di più di 5 punti.
Nessuna variante nuova dopo i risultati. Un'idea che passa è «promettente»: la giudica backtest-auditor.
**Controllo aggiunto (non è una variante)**: la stessa Z calcolata con il tasso `FRR` (posizione 3) al posto dell'utilizzo, descrittivo: se il tasso e l'utilizzo dicono cose opposte si scrive.

## Cosa si consegna
`research/programma7/<nome>.py` (usa lo scarico di BS), `RISULTATI_<nome>.md`, la serie Z per settimana, le serie di A, B, C (colonna `netto`, solo sviluppo, `vault.controlla_serie`), le varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.
Atteso (stima mia): +80 / 0,05 / circa 4.

## Nota della sessione principale (16 dicembre 2026)
F5 di confronto: dal suo motore sugli stessi giorni, o dal file `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (senza la correzione del funding del 23 ottobre, voce P44 del backlog). I dati di
Bitfinex si scaricano solo fino al 31 dicembre 2024 per il calcolo (periodo chiuso, `research/VAULT.md`).
