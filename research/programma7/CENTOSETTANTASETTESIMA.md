# Prova 177 — La folla dei mercati di previsione: dove scommette sul rialzo e dove sul ribasso (idea 174, strategy-scout, 6 dicembre 2026)

Regole scritte il 6 dicembre 2026, **prima di ogni calcolo e prima di ogni prezzo scaricato per questa prova**. Le esegue strategy-researcher,
le giudica backtest-auditor. Nessun risultato guardato; l'unica cosa controllata è che i dati esistono (vedi «Dati»).

## Il perché forte
* **Dato mai usato**: i prezzi di Polymarket (mercato di previsione, gratuito, senza chiave). `registro --cerca polymarket` = 0 risultati (6 dicembre).
  Chi ci scommette è una popolazione diversa dai conti dei perpetui: scommette sulla probabilità che il prezzo **tocchi** un livello nel mese.
* **Fonte seria per il verso**: il giocatore d'azzardo paga troppo le code lontane e i premi alti (Snowberg e Wolfers, «Explaining the
  Favorite-Long Shot Bias», Journal of Political Economy, 2010; Kumar, «Who Gambles in the Stock Market?», Journal of Finance, 2009; Bali,
  Cakici e Whitelaw, «Maximum Returns», Journal of Financial Economics, 2011). Se la folla compra troppo il rialzo di una moneta, quella
  moneta tende a essere sopravvalutata: **il verso è contrario alla folla, fissato prima** (nessun verso scelto dopo).
* Non è un indicatore sul prezzo, non è un fattore già nel registro (cerca: opzioni 47, 121-123, 155 sono i professionisti di Deribit, solo
  Bitcoin ed Ether; paura e avidità 125 è un indice composto). Qui: 4 monete, probabilità vere pagate da scommettitori.
* Controllo di novità fatto: `--cerca polymarket`, `previsione`, `scommess` (nessuna prova).

## Dati (verificati il 6 dicembre: l'accesso funziona, nessun prezzo guardato)
* Elenco: `https://gamma-api.polymarket.com/public-search?q=<testo>&events_status=closed|open` con testo «What price will Bitcoin|Ethereum|Solana|XRP hit in».
  Esistono i mercati mensili di «toccare» un livello (alto e basso) da ottobre 2024 (BTC, ETH, SOL) e da dicembre 2024 (XRP): circa 25 mesi.
* Prezzi: `https://clob.polymarket.com/prices-history?market=<primo numero di clobTokenIds>&startTs=..&endTs=..&fidelity=60`
  (con `interval=max` i mercati chiusi tornano vuoti: usare **startTs e endTs**, a pezzi se serve). Il prezzo del «Sì» è la probabilità di toccare.
* Prezzi dei perpetui di Binance: candele a 1 ora (`programma6.esecuzione.ore_di()`), funding vero (pannello).
* Tenuti solo gli eventi con volume totale ≥ 50.000 USD; mercato di un livello senza prezzi nell'ora del segnale = livello assente.

## Il segnale (parametri fissi, nessuna ricerca)
Ogni **lunedì alle 00:00 UTC** (segnale con l'ultimo prezzo di Polymarket fino alle 00:00; spot di riferimento = chiusura Binance delle 23:00 di domenica):
1. Per ogni moneta si prende l'evento mensile con la **prima fine di mese ≥ 7 giorni dopo il lunedì** (così l'orizzonte è almeno una settimana).
2. Dai livelli «raggiungere $X» si interpola (lineare sul logaritmo del livello) la probabilità **u** di toccare **+10%** sullo spot; dai livelli
   «scendere a $X» la probabilità **d** di toccare **−10%**. Se +10% o −10% cade fuori dai livelli disponibili: la moneta salta quella settimana.
3. **Inclinazione Lr = (u − d) / (u + d)** (da −1 a +1; il dividere toglie la volatilità, resta solo da che parte pende la folla).

## Le 2 varianti (fisse)
* **A, tra monete, neutra**: ogni lunedì, fra le monete con Lr disponibile (servono almeno 3 su 4: BTC, ETH, SOL, XRP): **short** quella con Lr
  più alto, **long** quella con Lr più basso, metà capitale per gamba. Si tiene fino al lunedì dopo (00:00 → 00:00, esecuzione all'apertura
  della candela delle 00:00 del lunedì, dopo il segnale: il segnale usa dati fino alle 00:00 e l'ordine è sulla candela che **apre** alle 00:00).
* **B, solo Bitcoin**: short se l'Lr di BTC è nel terzo più alto di tutte le sue settimane passate (almeno 13 settimane di storia, poi
  cresce), long se nel terzo più basso, fuori mercato nel terzo di mezzo. Capitale intero.
Il verso opposto (con la folla) **non si prova**: lo specchio dei risultati non conta e non si riporta come strategia.

## Costi, esecuzione
0,05% a mercato per lato, scarto 0,01% su BTC, ETH, SOL e 0,02% su XRP, funding vero ore per ore (confermati dal proprietario il 7 novembre).

## Periodo e cancello
* Dalla prima settimana con tre monete utilizzabili (circa gennaio 2025) al 30 novembre 2026: circa 100 settimane.
* **Cancello 0 (prima di ogni rendimento)**: si conta quante settimane hanno l'Lr per almeno 3 monete (A) e per BTC (B). Meno di 60 → la prova si
  ferma, si consegna solo il conteggio e il motivo («pochi dati»), il conto sale di 1 e basta.
* In avanti: dal 7 dicembre 2026 lo scarico si riesegue ogni lunedì (`research/polymarket/`), per avere le settimane nuove senza ritocchi.

## Conto delle prove e esame
* **1 famiglia nuova, 2 varianti** (+2: 340 → 342; se si ferma al cancello 0: +1). Probabilità di riuscita detta onestamente: circa 3%
  (poche settimane: con 100 settimane serve uno Sharpe vicino a 2 per arrivare a t 3).
* Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7): Sharpe corretto da 0,80 con le famiglie, t da 3, t robusto, settimane efficaci
  e V simmetrica senza le bocciate, verdetto con `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di
  `research/programma6/asticella.py`. «Ogni anno positivo» = ogni anno solare con almeno 8 settimane (2025 e 2026). In più: Sharpe dopo F5
  (intercetta) positivo. Il settimanale non è un portafoglio giornaliero: stesso conto di F5 (`programma6/METODO.md`).
* Chi passa va da backtest-auditor, domanda scritta: «il guadagno è la sola direzione del mercato o il segno di momento/ritorno delle monete?».

## Cosa si consegna
`research/polymarket/scarica.py` (elenco, prezzi, cancello 0), `programma7/centosettantasettesima.py`, `RISULTATI_CENTOSETTANTASETTESIMA.md`
(settimane per moneta, tabella A e B: rendimento l'anno, Sharpe, anni positivi, t, Sharpe corretto, correlazione con F5 e con il Bitcoin),
ogni variante in `research/trials/`. A schermo al massimo 20 righe. I dati scaricati restano in `research/data/` (fuori da git).
