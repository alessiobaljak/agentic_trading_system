# Compagne di F5 inventate o da dati mai usati — 30 dicembre 2026

Richiesta del proprietario: strategie che guadagnano quando F5 perde. Unico dato di altre strategie usato: la descrizione delle settimane brutte di F5 (2021-2024) data nell'incarico. Doppioni solo con `registro --doppioni` (parole su meccanismo e dato). Nessun rendimento guardato: solo conteggi di casi. Le ricerche su studi, libri, forum e video sono del secondo scout: qui non fatte.

Le stime sono giudizi, non misure: «rende» = punti l'anno sul conto proprio se l'idea è vera; «passa» = probabilità di passare come compagna su tutte e tre le basi e reggere il 2025-2026.

| n. | idea | rende | passa | dati | prova |
|---|---|---|---|---|---|
| 369 | Rete sopra le vendute: acquisto a scatto sulle monete che F5 vende (e vendita a scatto sulle comprate) | 5-20 | 0,15 | ci sono | 328 |
| 370 | Accensione della marea: a metà settimana, se salgono quasi tutte e battono il Bitcoin, compra le piccole contro il Bitcoin | 3-15 | 0,10 | ci sono | 329 |
| 371 | Le sorelle di chi esplode: compra le 5 monete che si muovono con l'esplosa e non sono ancora partite | 3-20 | 0,08 | ci sono | 330 |
| 372 | La quota di scambi contro Bitcoin: quando il volume a pronti delle piccole passa dalle coppie in Bitcoin, parte la rotazione | 3-10 | 0,06 | da scaricare | - |
| 373 | La marea coreana: quota delle monete piccole nel volume di Upbit come spia della settimana | 3-10 | 0,06 | da scaricare | - |
| 374 | Il lunedì pericoloso: Bitcoin su da 4 settimane e monete molto distanti fra loro, compra le più affollate e in salita | 2-10 | 0,05 | ci sono | - |
| 375 | Il soffitto sottile: fra le vendute di F5, compra quelle con pochi ordini di vendita nel libro sopra il prezzo | 3-12 | 0,05 | da scaricare (pesante) | - |
| 376 | La febbre sugli scambi decentralizzati: quando il volume di una catena esplode, compra i suoi gettoni con perpetuo | 2-8 | 0,04 | da scaricare (poco) | - |

## Dettagli delle idee senza prova
* **372.** Chi ruota dal Bitcoin alle piccole usa le coppie in Bitcoin. Dato: candele giornaliere a pronti delle coppie `…BTC`, `data.binance.vision/data/spot/monthly/klines/<SIMBOLO>BTC/1d/`, circa 200 coppie per 60 mesi = circa 10.000 file piccoli (2020-2024). Parenti: prova 22, prova 127. Nessun doppione con «coppia Bitcoin».
* **373.** La corsa al dettaglio in Corea precede o accompagna le esplosioni. Dato: `api.upbit.com/v1/candles/days` (volume in won), circa 200 mercati per circa 9 richieste = circa 1.800 richieste; controllare prima se il volume è già stato scaricato con il prezzo. Parenti: prove 114 e 301, idea 353 (domanda diversa: spia del momento, non scelta della moneta).
* **374.** Il riconoscimento già il lunedì. Segnale: Bitcoin sopra il livello di 28 giorni prima e distanza fra decimo più alto e decimo più basso dei rendimenti a 7 giorni sopra la sua mediana delle 26 settimane prima: casi 19, 9, 26, 22. È la più esposta all'errore di disegnare sul passato (le condizioni vengono dalle settimane brutte misurate): per questo è in fondo.
* **375.** Con pochi venditori sopra, la stessa spinta di ricoperture muove di più. Dato: `data.binance.vision/data/futures/um/daily/bookDepth/<SIMBOLO>/`, dal 2023 (da verificare), circa 150 simboli per 730 giorni = circa 110.000 file. Parente: prova 153.
* **376.** La febbre delle monete di una catena nasce sugli scambi decentralizzati. Dato: `api.llama.fi/overview/dexs/<catena>`, una richiesta per catena (circa 8). Parenti: prova 95, prova 100, idea 64.

## Scartate perché già fatte
Ampiezza alla Zweig (idea 305), ricoperture dalle posizioni aperte (prova 299, schede I-003 e I-005), premio coreano e di Coinbase, attenzione su Google e Wikipedia, intervallo del funding (idea 313), prestito e Bitfinex, visite a Hyperliquid e Bybit.

## Note
* Tutte le idee di questa lista sono disegnate conoscendo le settimane brutte di F5 nel 2021-2024: su quegli anni il conto come compagna è generoso per costruzione.
* La lettura di `research/src/vault.py` a mano è stata fermata dal blocco; i casi sono contati importando il caricatore di sviluppo (solo fino al 2024). Non letti `trecentocinquesima.py` e `trecentodiciottesima.py` (il primo comando che li includeva è stato fermato): le regole li citano come nell'incarico.
