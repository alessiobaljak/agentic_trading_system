# Prova 314 — ordine in attesa sulla moneta che si stacca dalle sue simili (idea 345)

Regole scritte il 30 dicembre 2026 da strategy-scout **prima di ogni calcolo di rendimento** (visti solo conteggi 2021-2024). La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la scrive e chi la calcola non guardano i risultati di altre.

## Fonte e perché
* Coval e Stafford, «Asset fire sales (and purchases) in equity markets», Journal of Financial Economics 86, 2007: chi deve vendere per forza spinge il singolo titolo sotto il suo valore, che poi torna.
* Nagel, «Evaporating Liquidity», Review of Financial Studies 25, 2012: offrire liquidità quando manca è pagato.
* Chi paga: chi deve vendere di fretta **una sola moneta** (una liquidazione, un fondo che esce). L'ordine segue il mercato, quindi una caduta di tutti non lo riempie (salvo entro il minuto). Contro: chi vende solo quella moneta può sapere qualcosa (furto, rimozione).

## Parenti (solo nomi) e domanda diversa
Prove 5, 40, 247, 305, 311, 312; idee 78, 326; schede I-010, I-013, I-015, J-006.
Domanda: un ordine **in attesa** il cui livello si muove ogni minuto con il mercato, riempito solo dalla caduta propria della moneta, guadagna?

## Dati, periodo, universo
* Candele a **1 minuto** dei perpetui in USDT dall'archivio pubblico di Binance (`data.binance.vision`, file mensili; non si salvano: un mese alla volta in memoria, con il giorno prima come rincorsa; al massimo 2 processi). Si salvano solo entrate, uscite e conti. Funding vero in casa.
* Periodo **1° gennaio 2021 - 31 dicembre 2024**; nessun file dal 2025 si scarica (`research/src/vault.py`).
* Universo di ogni giorno: le **100** monete con la mediana del volume in USDT più alta nei 30 giorni fino al giorno prima, con almeno **30** giorni di vita, rimosse comprese. Fuori `non_monete`, stablecoin (USDC, BUSD, TUSD, FDUSD, USDP, DAI, EUR, GBP), `BTCDOMUSDT`, `DEFIUSDT`. Bitcoin non si compra. File mancanti: elencati e contati.

## Il riferimento e l'ordine (tutto con dati di minuti già chiusi)
* Indice `I`: **varianti A e B** (le simili) `I(m) = I(m−1) × (1 + mediana dei rendimenti di un minuto delle monete dell'universo)`, con almeno 50 monete con il dato (altrimenti `I` resta fermo e il minuto non è valido); **variante C** `I` = prezzo del Bitcoin.
* `R(m)` = media di `chiusura/I` della moneta nei minuti da `m−60` a `m−1` (almeno 50 validi, altrimenti niente ordine).
* Livello del minuto `m`: `P = R(m) × I(m−1) × (1 − k)`. **A**: mediana, `k = 7%`. **B**: mediana, `k = 10%`. **C**: Bitcoin, `k = 10%`.
* L'ordine si aggiorna all'inizio di ogni minuto. Se la chiusura di `m−1` è già a `P` o sotto, nel minuto `m` non c'è ordine. Se manca la candela di `m−1`, niente ordine.
* **Riempito** se il minimo del minuto va **sotto** `P` (toccarlo non basta), sempre al prezzo `P`. Una caduta del mercato dentro lo stesso minuto può riempirlo: è voluto, succederebbe davvero.
* Dopo un'entrata, nessun ordine sulla stessa moneta per **24 ore**. Chi esce dall'universo del giorno perde l'ordine; la posizione segue le sue uscite.

## Uscita
* **Obiettivo**: vendita limite a `G = P × (1 + k/2)`, fisso, non segue il mercato. Riempita se il massimo va **sopra** `G`.
* **Stop** a mercato a `P × (1 − k)`.
* **Tempo**: a mercato all'apertura del 240° minuto dopo quello d'entrata (4 ore).
* Nel minuto d'entrata: l'obiettivo non vale; lo stop vale se il minimo è al livello o sotto.
* Nei minuti dopo, in quest'ordine: (1) apertura a stop o peggio: uscita all'apertura; (2) apertura a `G` o sopra: uscita all'apertura con spese a mercato e scarto; (3) minimo allo stop o sotto: uscita allo stop (anche se nello stesso minuto passa `G`); (4) massimo sopra `G`: uscita a `G`.
* Minuti mancanti: niente uscite; al primo disponibile valgono le regole sopra, e il tempo scaduto chiude all'apertura. Moneta senza più dati: ultima chiusura. Il 31 dicembre 2024 si chiude tutto, a mercato.

## Quota, posti, perdita peggiore
* **2% del valore del conto** per ordine (valore alle 00:00 UTC del giorno), ordini su tutte le 100 monete. Con **25** posizioni aperte si tolgono tutti gli ordini dal minuto dopo e si rimettono quando tornano meno di 25. I riempimenti dello stesso minuto contano **tutti** (non si fa in tempo ad annullare): nessuna scelta a posteriori.
* Esposizione normale fino al 50%; nel caso estremo (100 riempimenti nello stesso minuto) 200%, con perdita allo stop di circa 14% (A) e 20% (B, C) più spese; un salto può superarla e il limite teorico è il 200% (leva 2).
* Si misura il valore del conto a ogni minuto con **tutte le posizioni al loro minimo** (chi esce, al prezzo d'uscita): minimo del conto, peggiore minuto, peggiore giorno, discesa massima, massimo di posizioni insieme, minuti con più di 25.

## Costi
Entrata e obiettivo limite 0,02%; stop, tempo, apertura oltre l'obiettivo e chiusure forzate 0,05% più scarto 0,01% (ETH, SOL) o 0,02% (altre); funding vero a ogni regolamento dalla fine del minuto d'entrata all'uscita compresa; dove manca, zero e contato.

## Numeri scelti e perché (non se ne provano altri)
* **60 minuti di riferimento**: abbastanza corto da dire «si è staccata adesso», abbastanza lungo da non inseguire la caduta stessa.
* **7% e 10%**: oltre il rumore di un'ora di una moneta rispetto alle altre; sotto il 7% sarebbero scosse ordinarie. **C solo al 10%**: le monete si muovono più del Bitcoin e al 7% l'ordine si riempirebbe con tutto il mercato.
* **Metà strada, stop = k, 4 ore**: una vendita forzata si assorbe in ore; dopo è una scommessa sul mercato. **2% e 25 posti**: nei giorni estremi le monete che cadono insieme sono decine. **100 monete**: dove un ordine vero trova scambi.

## Controlli (scritti prima, non sono varianti)
1. **Ordine non agganciato** (`I` sempre uguale a 1: `P` = media dei prezzi dei 60 minuti × (1 − k)), tutto il resto uguale. Se la variante non fa meglio nel netto medio per entrata (quattro anni e per anno), si scrive che **l'aggancio non aggiunge niente**.
2. **Coda del libro**: riempito solo se il minimo passa `P` di almeno 0,10% (e l'obiettivo solo se il massimo passa `G` di almeno 0,10%). Se la variante che passa l'esame qui ha netto non positivo, non va avanti senza il parere del revisore.
3. **Ritardo di un minuto**: `P` calcolato con i dati fino a `m−2` (un bot lento). Si riporta il netto; se diventa non positivo si scrive che il guadagno dipende dalla velocità e decide il revisore.

## Cancello prima dei rendimenti (solo conteggi)
Entrate per anno e per variante, con il tetto, più i minuti e i file mancanti. Sotto 30 in un anno la variante è «non giudicabile».
Stima di partenza **approssimata** (candele orarie: minimo della moneta contro mediana dei minimi, non la regola vera), moneta-giorno 2021-2024: A 495 / 246 / 298 / 314; B 184 / 114 / 109 / 105; C 877 / 262 / 438 / 807.

## Esame
Serie giornaliera netta composta (al giorno UTC in cui guadagni e perdite maturano, giorni senza entrate a zero), settimane dal 4 gennaio 2021 al 29 dicembre 2024 (1-3 gennaio 2021 e 30-31 dicembre 2024 a parte), `controlla_serie`. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie. Si salva e si stampa solo quella parte.

## Il periodo chiuso (scritto ora)
2025-2026, una volta sola, stesso codice, **solo dopo esame e PASS del revisore**. Se passano più varianti, apre quella con il t robusto più alto nello sviluppo, scritta prima di aprire.
Passa con netto positivo, Sharpe almeno la metà dello sviluppo, discesa non oltre 1,5 volte, conto mai sotto zero anche ai minimi del minuto. Solo allora il paper.

## Cosa si consegna
`trecentoquattordicesima.py`, `RISULTATI_TRECENTOQUATTORDICESIMA.md` (per variante e anno: netto, lordo, spese, funding, t, probabilità, entrate, uscite per tipo, perdite peggiori, controlli), tre varianti in `research/trials/`.

## Chiuso prima del calcolo (30 dicembre 2026, dopo `verifica_trecentoquattordicesima.md`; solo conteggi visti, nessun rendimento)
Cancello passato (minimo 144 entrate in un anno, B 2022).
1. **Universo**: servono tutti i 30 giorni di calendario precedenti con la candela. Bitcoin occupa uno dei 100 posti e sta nella mediana, senza ordine. Una moneta rilanciata è una moneta nuova; il contratto vecchio chiude all'ultima chiusura.
2. **Indice delle simili**: mediana sull'universo del giorno del minuto; il rendimento vale solo con le candele di `m−1` e `m`; le candele piatte contano; numero pari = media delle due centrali. Parte da 1 il 31 dicembre 2020 (giorno di rincorsa) ed è continuo per quattro anni. Minuto non valido: indice fermo, fuori da `R`, nessun ordine nel minuto dopo.
3. **`R` di una moneta appena entrata**: usa le sue chiusure anche se il giorno prima era fuori dall'universo.
4. **Apertura già sotto `P`** con la chiusura prima sopra: riempito a `P` con spesa da ordine limite (peggio del vero). Lo stop nel minuto d'entrata esce al peggiore fra stop e apertura.
5. **24 ore**: ordine nuovo dal minuto t+1440.
6. **Tetto dei 25**: si contano le posizioni aperte alla fine di `m−1`; vale anche per i controlli. Si riportano i minuti con più di 25 posizioni e i riempimenti persi.
7. **Coda del libro**: riempito se minimo ≤ `P` × 0,999, obiettivo se massimo ≥ `G` × 1,001; stop e uscite all'apertura invariati. **Ritardo**: livello e controllo «già sotto» con i dati fino a `m−2`.
8. **Funding**: regolamenti fra la fine del minuto d'entrata e l'inizio del minuto d'uscita, compresi; valore = quantità per apertura di quel minuto. Dove manca (ICPUSDT, TLMUSDT, BNXUSDT soprattutto: 19, 11 e 15 entrate) zero, contato e con il netto di quelle entrate a parte.
9. **Conto**: valore delle 00:00 = cassa più posizioni alla chiusura delle 23:59, al netto di spese e funding pagati; la quota resta fissa per il giorno. Serie giornaliera = variazione di quel valore; settimane composte dal lunedì. Le entrate del 31 dicembre 2024 valgono e chiudono alle 23:59 a mercato con scarto.
10. **Prezzi peggiori**: a ogni minuto cassa più posizioni al minimo (chi esce, al prezzo d'uscita; minuto mancante, ultima chiusura). Discesa = minimo del minuto contro il picco precedente delle chiusure.
11. **Netto medio per entrata** = guadagno netto diviso il valore d'entrata, media semplice; «non fa meglio» = minore o uguale sui quattro anni; si riporta ogni anno. B e C hanno lo stesso controllo non agganciato.
12. **Descrittivo in più** (non cambia il verdetto): netto delle entrate in ore UTC con più di 20 entrate e delle altre; quanto pesano le 5 e le 10 entrate migliori; netto senza i 5 giorni migliori.
13. **Copia dei minuti**: ammessa la copia compatta già in casa (`research/data/p314/`, fuori da git), al posto di «non si salvano».
14. **Periodo chiuso**: Sharpe settimanale per radice di 52; discesa ai minimi del minuto in tutti e due i periodi.

## Prima di aprire il periodo chiuso (30 dicembre 2026, dopo il PASS di `audits/reports/2026-12-30-PROVA_314.md`; scritto senza aver visto niente del 2025-2026)
* **Variante**: B sola (l'unica che ha passato l'esame). A e C non si calcolano.
* **Periodo**: dal 1° gennaio 2025 al **27 dicembre 2026** compreso (domenica, ultima settimana intera). Il conto riparte da 1, senza posizioni né ordini; dicembre 2024 serve solo da rincorsa (universo dei 30 giorni, media dei 60 minuti). Settimane dal 6 gennaio 2025; 1-5 gennaio nella serie giornaliera e nel conto, fuori dalle settimane. Il 27 dicembre alle 23:59 si chiude tutto a mercato.
* **Stesso codice** di `trecentoquattordicesima.py` a `8b2cf7f`: il programma `trecentoquattordicesima_chiuso.py` cambia solo le date e la lettura (`vault.pannello_aperto(314)`), e prima di aprire deve ridare **identico** lo sviluppo. Azioni e materie prime quotate dal 2025 fuori con `non_monete`, dal giorno in cui lo sono. Giorni mancanti nell'archivio: elencati, non riempiti.
* **Passa** se, con l'uscita scritta nelle regole (all'apertura sopra l'obiettivo): netto positivo; Sharpe settimanale almeno **1,03** (metà di 2,06); discesa ai minimi del minuto non oltre **10,1%** (1,5 volte 6,7%); conto mai sotto zero ai minimi. **In più**, deciso ora: il netto con l'uscita **al livello** dell'obiettivo e spesa da ordine limite deve essere positivo anche lui. Se manca un solo punto, non passa.
* **Accanto, senza decidere**: 2025 e 2026 separati, controllo non agganciato, coda del libro, ritardo di un minuto, le 5 e le 10 entrate migliori, i giorni con più di 25 posizioni, le entrate con il Bitcoin sotto −10% in 30 giorni.
* **Limiti già noti** (revisore): vale solo con il livello rifatto ogni minuto; con un minuto di ritardo lo sviluppo ha t 2,65 e non passerebbe; serve un conto da almeno 1.000 USDT; il paper di oggi non sa misurarla (la borsa finta guarda solo i minuti interi).
* **Programma** (30 dicembre, 04:36 UTC): `trecentoquattordicesima_chiuso.py`, impronta `629bf096…58824`, con le tre correzioni chieste dal revisore (si ferma se manca un giorno nel pannello, se il funding non è finito, se una corsa interrotta riparte con dati diversi); parità sullo sviluppo identica. Monete assenti dai dati della ricerca, dichiarate: T, B, GAIB e 5 con il nome cinese.
