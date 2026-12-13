# Prova 220 (LH) — la calamita delle liquidazioni: dove le posizioni di Hyperliquid vanno in liquidazione vicino al prezzo

Regole di strategy-scout del 13 dicembre 2026 (giro delle 20:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_calamita_liquidazioni_hyperliquid_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo e prima che esistano 3 mesi di dati**. Completa le linee fissate dalla sessione principale in
`research/trader_copiati/LIQUIDAZIONI.md` (punti 4-7, idea 151), che dicevano «le regole intere si scrivono prima della prima analisi». La esegue strategy-researcher (prima in modalità verifica),
**non prima del 1° marzo 2027** (90 giorni dal 30 novembre 2026). Giudizio di backtest-auditor se promettente. Il periodo chiuso non c'entra: i dati nascono dopo il 31 dicembre 2024; è tutta misura in avanti.

## Il perché
* **Chi è costretto, a che prezzo, e chi ci guadagna**: su Hyperliquid prezzo di liquidazione, valore e leva di ogni posizione sono pubblici (`clearinghouseState`); su nessuna borsa tradizionale è così.
  Chi ha posizioni grandi vicino alla liquidazione dell'altro lato (o i fondi di market making) ha interesse a spingere il prezzo lì, e una volta toccata la prima liquidazione le altre arrivano
  da sole (vendita forzata che abbassa il prezzo che fa scattare la successiva). Chi perde: i conti a leva alta con il prezzo di liquidazione vicino.
* **Fonte**: nessun studio testa questa mappa sui perpetui (è dato nuovo). Vicini: Brunnermeier e Pedersen, «Market liquidity and funding liquidity», RFS 2009 (spirali delle liquidazioni);
  He, Manela, Ross e von Wachter, «Fundamentals of Perpetual Futures», arXiv 2212.06888 (verificato che esiste: il flusso dei perpetui ha impatto più grande quando lo scarto è grande); studio sui conti di
  Hyperliquid (AFT 2026, trovato nella ricerca web del 13 dicembre, autori non letti). Prova 112 (cascate **dopo**, no) e 133 (liquidazioni vere di Binance, in attesa: manca il dato) sono le vicine.
* **Dato che c'è**: `research/trader_copiati/hyperliquid/liquidazioni_AAAA-MM.jsonl.gz` (una riga per giro, circa 6 al giorno; colonne `conto, moneta, quantita, valore, entrata, liquidazione, leva, tipo`;
  prezzi medi in `prezzi`), 600 conti con più posizioni aperte; `mercato_AAAA-MM.jsonl.gz` (interesse aperto, volume del giorno, funding, premio, prezzo dell'oracolo di ogni perpetuo di Hyperliquid).
  Letti il 13 dicembre solo i nomi delle colonne e il numero di righe (61 di novembre, 74 di dicembre fino al 13), nessun valore del segnale.
* **Il rischio detto prima**: la mappa vede il 19-30% dell'interesse aperto di Hyperliquid, e Hyperliquid è una piccola parte di Binance; un giro ogni 4 ore è grosso; BTC ed ETH hanno posizioni enormi di
  pochi conti. Il dubbio vero è che l'effetto sul prezzo di Binance sia sotto i costi.
* **Stima onesta su 1.000 USDT**: se riesce come neutra a un giorno +80 USDT l'anno; probabilità 0,03; **atteso circa 2 USDT l'anno**. Il valore è conoscere la forza di una leva che nessuno ha misurato.

## Il segnale (fisso)
Per ogni moneta con perpetuo su Binance **e** su Hyperliquid, per ogni giro t alle 00:xx UTC (uno al giorno, il giro dopo la mezzanotte; i giri di altre ore servono solo alla misura descrittiva):
* corte_vicine(X) = somma dei `valore` delle posizioni corte (`quantita` < 0) con `liquidazione` entro **+X%** dal prezzo medio di quel giro (liquidarle = acquisti forzati sopra);
* lunghe_vicine(X) = somma dei `valore` delle lunghe con `liquidazione` entro **−X%** (vendite forzate sotto);
* S(X) = (corte_vicine − lunghe_vicine) / volume del giorno della moneta su Hyperliquid (`dayNtlVlm` dal file del mercato, ultimo giro prima di t).
Le posizioni senza prezzo di liquidazione (margine di portafoglio) non contano e si contano a parte.
Si usa il **rango** di S fra le monete del giorno; una moneta con meno di 3 posizioni vicine, o con valore vicino totale sotto 100.000 dollari, ha S = 0 (non entra nei lati).

## Le 3 varianti (fisse)
* **A**: X = 5%. Neutra: **long il 20% con S più alto** (più acquisti forzati sopra: ipotesi calamita verso l'alto), **short il 20% con S più basso**, pesi inverso di σ30, esposizione 100% per lato,
  si tiene 24 ore (dal giro delle 00 all'apertura successiva), ordini a mercato.
* **B**: X = 10%, per il resto come A.
* **C (per i rialzi)**: come A con X = 5%, solo il lato long, esposizione 100%.
Riferimento non giudicato: il verso opposto di A («calamita al contrario»: il prezzo si allontana dal gruppo di liquidazioni), e la misura lorda a 4 ore (senza spese) per capire dove sta il segnale.
Il segno dell'ipotesi è deciso qui: calamita.

## Cancello 0 (descrittivo, prima dei rendimenti)
Quota di monete **sullo stesso lato** di F5 (a caso circa 25%; si ferma e si scrive se sopra 35%); correlazione per rango di S con il segnale di F5 (−S7), soglie −0,3 e +0,5 (fuori: «F5 con un altro nome»
o «il contrario di F5»); correlazione per rango con il rendimento delle ultime 24 ore e con il funding di Hyperliquid (sopra 0,6: «è il momento del prezzo» o «è il funding», si ferma); numero di monete
con S diverso da 0 per giro (se la mediana è sotto 15, la prova si ferma: troppo poche).

## Esame
Giorni misurati dal 30 novembre 2026 (i giri del 22-29 novembre, con i conti scelti in altro modo, **non** entrano: prima di ogni analisi la regola è questa). Spese 0,05% mercato, scarto 0,01% su BTC, ETH, SOL
e 0,02% sulle altre, funding vero di Binance. Esame in vigore (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`: t robusto, giorni efficaci, V simmetrica). Con 90 giorni t da 3
chiede uno Sharpe lordo sopra 6: **fino a 180 giorni di dati il verdetto più probabile è «inconcludente», e si scrive così senza fastidio**; si rifà ogni mese senza cambiare regole, il giudice è la misura in avanti.
**Promettente** (tutte): (1) Sharpe netto ≥ 0,80 e t robusto ≥ 3 per A o B; (2) la correlazione giornaliera con F5 ≤ 0,3; (3) Sharpe sopra il 95° percentile di 200 giri con S mescolato fra le monete dello stesso
giorno (semi 220+i); (4) cancello 0 passato; (5) per C: a mercato fermo (C meno il Bitcoin a pari esposizione) media positiva con t robusto ≥ 2.

## Conto delle prove
Famiglia nuova (la mappa delle liquidazioni): +3 varianti. Probabilità 0,03.

## Cosa si consegna
`research/programma7/duecentoventesima.py` (nome provvisorio), `RISULTATI_...md`, serie giornaliere di A, B, C e F5 (colonna `netto`), il conto dei giorni usabili e delle monete per giro. A schermo al massimo 20 righe.
