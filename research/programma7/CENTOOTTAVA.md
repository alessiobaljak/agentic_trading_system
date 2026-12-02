# Prova 170 (DX) — il prezzo vero sulla catena contro il perpetuo di Binance: chi costa troppo sul perpetuo si vende (idea nuova, 2 dicembre 2026)

Regole scritte il 2 dicembre 2026 dallo strategy-scout, **prima di ogni calcolo** (nessun prezzo della catena e nessun segnale guardato; solo prove di
esistenza dei dati). La esegue strategy-researcher (prima in modalità verifica), il giudizio lo dà backtest-auditor. Numero assegnato dalla sessione
principale: prova 170, idea 168 del registro. Non spegne e non sostituisce niente.

## Il perché forte
* **Dato mai usato**: il prezzo a ore della stessa moneta sul mercato decentralizzato della catena (pool su BNB Chain, Base, Solana), preso dal servizio
  gratuito GeckoTerminal. `--cerca dex`, `catena`, `pool`, `geckoterminal`: nessuna prova. Le prove 163 (AF) e 137 (HLI) confrontano Binance con
  Hyperliquid (un altro perpetuo con lo stesso tipo di leva): qui il confronto è con il **prezzo a pronti vero, dove non si può vendere allo scoperto**.
* **Ragione economica** (chi paga per una posizione affollata): una moneta piccola si può comprare sulla catena ma quasi nessuno può venderla allo
  scoperto lì; chi vuole la leva va sul perpetuo. Se il perpetuo costa più del prezzo a pronti della catena più del solito, la domanda con la leva è
  affollata e l'arbitraggio è lento (serve inventario di moneta, ponti, tempo). Il funding corregge in parte, ma solo col tempo.
* **Fatto visto in avanti** (2 dicembre): l'exchangeInfo di Binance dà 135 perpetui in USDT con l'etichetta «Alpha» (20%), l'elenco Alpha ne dà 121 con
  perpetuo (`listingCex`), e le monete che G1 vende oggi sono quasi tutte di questo gruppo: sono le monete dove il prezzo del perpetuo e quello della
  catena possono divergere di più.
* **Studi**: sulle azioni, il premio del contratto derivato contro il prezzo a pronti prevede i rendimenti (Cremers e Weinbaum, «Deviations from
  Put-Call Parity and Stock Return Predictability», *Journal of Financial and Quantitative Analysis* 2010); sulle crypto, i limiti dell'arbitraggio fra
  piazze: Makarov e Schoar, «Trading and Arbitrage in Cryptocurrency Markets», *Journal of Financial Economics* 2020. **Avviso onesto**: nessuno dei due
  è sui perpetui di monete piccole contro i pool della catena; probabilità: **bassa** (10% circa). I prezzi dei pool piccoli sono rumorosi.

## Dati e universo
* Elenco: `https://www.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/cex/alpha/all/token/list` (con User-Agent), campi `symbol`,
  `chainId`, `contractAddress`, `listingCex`, `cexCoinName`, `offline`, `fullyDelisted`, `liquidity`. Verificato il 2 dicembre: 688 gettoni, 121 con perpetuo.
  Monete della prova: quelle con `listingCex` vero e il perpetuo nel pannello della ricerca (`seconda.costruisci_pannello`); si tengono anche quelle
  segnate `offline` o `fullyDelisted` (per non guardare solo chi è sopravvissuto).
* Pool: `https://api.geckoterminal.com/api/v2/networks/<rete>/tokens/<contratto>/pools`; per ogni moneta **un solo pool, quello con più riserva in dollari
  nella risposta di oggi** (limite onesto: scelta fatta con il dato di oggi; si scrive nel risultato). Si escludono le monete il cui pool oggi ha
  meno di 100.000 dollari di riserva (non si può misurare il prezzo con sicurezza).
* Prezzi: `.../pools/<indirizzo>/ohlcv/hour?aggregate=1&limit=1000&before_timestamp=<t>` all'indietro fino alla nascita del pool (verificato il 2 dicembre:
  ARIA ed EVAA danno 1.000 ore per chiamata fino a oggi; **la paginazione all'indietro non è ancora verificata**: se non regge, la prova si ferma
  alla storia disponibile e si dice; limite del servizio 30 chiamate al minuto, 2,5 secondi fra una chiamata e l'altra). I dati grezzi non si tengono
  nel repository (cartella ignorata); si salva una tabella giornaliera.
* Perpetuo: candele orarie di Binance dallo stesso archivio della ricerca; funding vero (`funding_api.py`).

## Il segnale (fisso, nessuna ricerca dei parametri)
Ogni giorno t, con le ore chiuse fino alle 23:00 UTC:
1. `scarto = ln(chiusura oraria del perpetuo / chiusura oraria del pool)` per la barra che finisce alle 23:00. Il giorno non conta se nelle ultime 24
   ore il pool ha avuto scambi in meno di 20 ore.
2. `segnale = scarto − mediana degli scarti delle stesse ore (23:00) nei 30 giorni prima` (toglie la differenza fissa: ponti, tasse del pool, decimali). Servono
   almeno 20 giorni validi su 30.
3. Si ordinano le monete valide del giorno (almeno 6). Venduto il quinto con il segnale più alto, comprato il quinto con il più basso, pesi uguali.

## L'esecuzione e i costi
* Ordine all'apertura dell'ora 00:00 UTC del giorno dopo (un'ora dopo l'ultimo prezzo usato), tenuto 24 ore; si ripete ogni giorno. Un conto neutro (comprato = venduto).
* Costi confermati dal proprietario il 7 novembre: 0,05% a mercato per lato, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre; funding vero per le ore in
  posizione; nessun vault per data.

## Le varianti (2, contano tutte)
* **A**: comprato e venduto, come sopra.
* **B**: solo il lato venduto (quinto con il segnale più alto), coperto con un acquisto di Bitcoin dello stesso valore (stessa regola di G1 per il lato corto).
Prova di controllo (non conta come variante): lo stesso segnale con la serie della catena spostata indietro di 7 giorni a caso: deve dare zero; se dà
un risultato simile, il segnale misura la moneta e non lo scarto.

## Il periodo e il conto delle prove
* Dal primo giorno con almeno 6 monete valide (e 30 giorni di storia) al **30 novembre 2026**, anno per anno (2025 e 2026 al massimo: i pool più vecchi
  sono del marzo 2025). Una famiglia nuova di prove: alza N (`research/programma6/asticella.py`), con 2 varianti.
* Con soli due anni e un numero basso di monete il t da 3 è difficile: se i giorni validi sono meno di 250, la prova si ferma e il risultato è «campione
  piccolo, si segue in avanti» (come 167), con la raccolta dello scarto a ogni giro delle 4 ore.

## L'esame
Sharpe corretto da 0,80 (conto per famiglie), ogni anno positivo, t da 3; dal 27 novembre anche t robusto, settimane efficaci e V simmetrica senza le
bocciate (`research/programma6/ASTICELLA.md`, sezione 7; verdetto con `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`). Chi passa va
a backtest-auditor; nessuna variante si aggiusta dopo aver visto i risultati.

## Cosa si consegna
`RISULTATI_DX.md` (monete usate, giorni validi, scarto mediano, le due varianti con rendimento l'anno, Sharpe, t, t robusto, settimane efficaci, Sharpe
corretto, il controllo con la serie spostata), il codice, ogni variante in `research/trials/`.

## Chiusura delle ambiguità (sessione principale, 2 dicembre 2026, dopo la verifica e prima di ogni calcolo)
Fonte: `VERIFICA_CENTOOTTAVA.md` (strategy-researcher in modalità verifica: nessun segnale e nessun rendimento calcolati).
1. **Storia**: il servizio gratuito dà solo gli ultimi 180 giorni circa (errore 401 oltre). Con 30 giorni di partenza i giorni validi sarebbero al
   massimo 150-190, sotto i 250 di questa regola. Quindi la prova **non si esegue adesso sul passato**, nemmeno come descrizione: guardare oggi un
   risultato sugli stessi giorni che entreranno nella prova vera sarebbe guardarla due volte. Non entra nel conto delle prove finché non si esegue.
2. **Raccolta in avanti**: dal 2 dicembre si salvano i prezzi dei pool (tabella giornaliera nel repository, non i dati grezzi) con uno script della
   prova; lo si lancia ogni lunedì (gli ultimi 1.000 dati orari coprono 41 giorni: nessun buco). La prova si esegue, con queste regole e senza
   cambiarle, il primo lunedì in cui i giorni validi (punto 8) sono almeno 250 (stima della verifica: fra fine gennaio e metà marzo 2027).
3. **Universo**: le 121 monete dell'elenco Alpha con il perpetuo; abbinamento al perpetuo prima per `cexCoinName`+USDT, poi per `symbol`+USDT; le non
   trovate (15 il 2 dicembre: azioni in gettoni e altri casi) si escludono e si elencano. Tutte le reti che GeckoTerminal ha (non solo tre). Un pool
   per moneta, quello con più riserva il 2 dicembre, almeno 100.000 dollari (76 monete il 2 dicembre); la scelta resta fissa per tutta la prova.
   I pool nascono fra il 2023 e il 2026 (non dal marzo 2025 come scritto sopra).
4. **Prezzo del pool**: candele in dollari, richieste con `token=<contratto della moneta>` (in 4 pool la moneta è il secondo gettone).
5. **Barra delle 23:00**: è la barra oraria aperta alle 22:00 UTC; se nel pool manca, il giorno non conta per quella moneta.
6. **Scambi in 20 ore**: GeckoTerminal non scrive le ore senza scambi; si contano le barre presenti nelle 24 ore aperte dalle 23:00 del giorno
   prima alle 22:00; sotto 20, giorno non valido per quella moneta.
7. **Perpetuo**: candele orarie di Binance dall'archivio della ricerca, scaricate fino all'ultimo giorno della prova prima del calcolo (il 2 dicembre
   per 53 monete l'archivio orario si ferma al 10 novembre); funding vero del pannello.
8. **Giorno valido** (per la regola dei 250): un giorno con almeno 6 monete con il segnale valido.
9. **Variante B**: acquisto di Bitcoin di valore uguale al lato venduto, con le stesse spese, lo scarto di prezzo di BTC (0,01%) e il funding vero.
10. **Controllo con la serie spostata**: spostamento fisso di 7 giorni all'indietro di tutta la serie della catena (nessun caso da estrarre).
11. **Da scrivere nel risultato**: la scelta dei pool fatta con il dato del 2 dicembre (chi è sopravvissuto) e la scala dello scarto, vicina ai costi
    (rapporto perpetuo/pool fra 0,996 e 1,007 nel 90% delle ore viste nella verifica).
