# Prova 348 — un ordine d'acquisto lontano che segue il Bitcoin: si riempie solo se la moneta crolla da sola (idea 403)

Regole scritte il 1° gennaio 2027 da strategy-scout (giro delle 08:17), **prima di ogni calcolo**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà
backtest-auditor. Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Fonte e perché
* Brunnermeier e Pedersen, «Market Liquidity and Funding Liquidity», Review of Financial Studies 2009: chi è costretto a vendere accetta qualunque prezzo quando chi offre
  liquidità si ritira. Nagel, «Evaporating Liquidity», RFS 2012: il rimbalzo dopo un crollo è la paga di chi ha offerto liquidità.
* Idea nostra sul livello: se l'ordine segue il prezzo del Bitcoin, non si riempie quando scende tutto il mercato ma solo quando **quella moneta** cade molto più del resto
  (un grosso venditore forzato, un libro sottile). La vendita di Bitcoin per lo stesso valore toglie il resto del rischio di mercato. Dall'altra parte: chi deve vendere subito.
* Richiesta del proprietario del 29 dicembre 2026: cercare altre idee con ordini in attesa.

## Parenti (solo nomi) e domanda diversa
Prove 305, 312, 313 (ordini d'acquisto molto sotto il prezzo), prova 311 (ordine agganciato al prezzo a pronti), prove 341, 342, 345, 346 (ordini lontani su contratti o
coppie gemelle). Qui la domanda è: conviene comprare il crollo **specifico** della moneta rispetto al Bitcoin, con il livello che si muove con il Bitcoin e la copertura?

## Dati e disponibilità
* Candele a 1 ora dei perpetui: `vault.ore_sviluppo` (già in casa). Pannello: `vault.pannello_sviluppo()`.
* Candele a 5 minuti da `data.binance.vision/data/futures/um/monthly/klines/` (controllato il 1° gennaio 2027: risponde), solo i mesi 2021-2024 che servono. Si scarica
  BTCUSDT intero e, per ogni moneta, solo i mesi in cui almeno un'ora ha `minimo < R × max(massimo BTC dell'ora, chiusura BTC dell'ora prima) × (1 − 0,05)`.

## Universo
Il primo giorno di ogni mese: i 50 perpetui con il volume medio in USDT più alto nei 30 giorni prima, tolti BTC, `non_monete`, stablecoin, `BTCDOMUSDT`, `DEFIUSDT`.
Sono 241 monete diverse nel 2021-2024.

## Segnale, ordine, uscita
* `R` = chiusura moneta / chiusura BTC dell'ultima ora intera. Ogni 5 minuti l'ordine limite d'acquisto è `L = R × B × (1 − X)`, con `B` = chiusura di BTC nella candela di
  5 minuti precedente. Se la candela apre già sotto `L`, quell'ordine non si mette (solo ordine limite), si riprova 5 minuti dopo.
* Riempito se `minimo < L` (il prezzo passa oltre), al prezzo `L`, 0,02%, niente scarto.
* Copertura: vendita di BTC per lo stesso valore alla **chiusura** della stessa candela di 5 minuti, a mercato (0,05% + 0,01%).
* Uscita, dalla candela dopo: ordine limite di vendita a `R0 × B` (`R0` = il rapporto usato per l'entrata, `B` come sopra); riempito se `massimo >` livello, 0,02%; se la
  candela apre già sopra, si vende all'apertura a mercato. La copertura si chiude a mercato alla chiusura di quella candela. Dopo 24 ore si chiude tutto a mercato
  (0,05% + 0,02% sulla moneta, 0,05% + 0,01% su BTC). Nessuno stop.
* Quote: 10% del capitale per posizione (più 10% di BTC venduto), al massimo 10 posizioni (esposizione massima 200%); raggiunte le 10 si tolgono gli altri ordini. Se in una
  candela se ne riempiono più dei posti liberi, si prendono quelle **andate peggio** (chiusura / L più bassa): scelta severa.
* Una sola posizione per moneta; dopo l'uscita la moneta riposa 24 ore. Funding vero sulle due gambe. Moneta che sparisce: ultimo prezzo.
* Minimi di Binance dal file dei filtri veri; con conto da 1.000 USDT 10% = 100 USDT, sopra i minimi.

## Versioni (tre, fisse)
* **A (la fissata)**: X = 8%. **B**: X = 5%. **C**: X = 12%.

## Casi contati (solo conteggi, dalle candele di 1 ora; al massimo un caso ogni 24 ore per moneta; 2021 / 2022 / 2023 / 2024)
Non sapendo dentro l'ora quando si muove il Bitcoin, il numero vero dovrebbe stare fra la stima stretta (livello con il minimo di BTC) e quella larga (con l'apertura):
* X = 5%: da 1.764 / 781 / 1.071 / 1.330 a 4.108 / 2.188 / 2.125 / 2.450;
* X = 8%: da 672 / 223 / 377 / 568 a 1.565 / 547 / 754 / 863;
* X = 12%: da 285 / 94 / 128 / 270 a 714 / 173 / 290 / 437.
Cancello: in A almeno 100 riempimenti ogni anno prima del limite di 10 posizioni; niente dati oltre il 2024; buchi delle candele a 5 minuti dichiarati (con un buco di BTC o
della moneta in corso non si mettono ordini).

## Esame
Sviluppo 1° gennaio 2021 - 31 dicembre 2024, conto segnato ogni giorno alle 00:00, serie netta composta a settimana (4 gennaio 2021 - 29 dicembre 2024), `controlla_serie`.
Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, **ogni anno positivo**, t robusto da 3,
probabilità che non sia fortuna da 0,80 sulla sola serie della strategia. Si riportano tutte e tre.

## Da riportare a parte (informano, non bloccano)
* Colonna severa: riempimento solo se `minimo < L × (1 − 0,005)` e copertura di BTC con scarto 0,10%.
* Quante entrate arrivano insieme ad altre 5 o più nella stessa ora; i 10 casi peggiori con la moneta e la data (attacchi, annunci di chiusura).
* Lo stesso conto nel 2018-2020 sulle coppie a pronti in Bitcoin (candele a 5 minuti da `data/spot/`): lì il rapporto è il prezzo stesso, ordine a `chiusura dell'ora prima
  × (1 − X)`, senza copertura, stesse uscite e spese. Conto composto.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame passato e PASS del revisore, con lo stesso codice. Se più versioni passano si apre quella con il t più alto nello sviluppo, scritta prima di aprire
(A in caso di parità). Passa se: netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5 (conto composto). Solo allora il paper.

## Cosa la farebbe fallire
Chi cade da solo cade per una notizia (attacco, chiusura, sblocco) e continua; i riempimenti buoni a 5 minuti nella realtà vanno ad altri prima (coda); pochi casi enormi
decidono tutto un anno; la copertura arriva tardi di qualche minuto.

## Stima
Probabilità di passare 12%. Se passa: 5-20 punti l'anno, con il capitale fermo quasi sempre (può stare accanto a F5).

## Cosa si consegna
`trecentoquarantottesima.py` (con lo scarico a 5 minuti), `RISULTATI_TRECENTOQUARANTOTTESIMA.md` (per versione e per anno: netto, lordo, spese, funding, t, probabilità,
riempimenti, durata media, quota vinte, vincita e perdita medie, uscite per tipo, peggiore discesa, le colonne a parte), le tre versioni in `research/trials/`.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
1. Regole come scritte. Lo scarico resta sotto 4 GB (sul disco ce ne sono 15 in tutto) e ogni file compresso si cancella appena ridotto.
2. Il giudizio è sul 2021-2024; un anno in perdita basta per il no.
