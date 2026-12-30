# Prova 313: ordini d'acquisto molto sotto il prezzo sulle monete appena quotate (risultati, 30 dicembre 2026)

Solo 2021-2024. Il 2025-2026 non è stato aperto né guardato.

### Riepilogo
* **A** (10% sotto la chiusura dell'ora prima): **non promettente**. 2024 negativo, t robusto 1,25 (serve 3); probabilità 0,88.
* **B** (20% sotto la chiusura del giorno prima): **senza verdetto** (non giudicabile: 29 entrate nel 2022). I numeri dell'esame, solo riportati: 2022 negativo, t robusto 1,73, probabilità 0,95.
* Netto composto sui quattro anni: A +13,8%, B +25,9%. Discesa più grande ai minimi dell'ora: A -10,8%, B -13,2%.
* Controllo 1: A fa poco meglio delle monete vecchie sui quattro anni (ma peggio in 2022 e 2023); B fa **peggio**: per B la quotazione recente non è dimostrata.
* Punto da far vedere al revisore: tutte le uscite «obiettivo all'apertura» avvengono nell'ora subito dopo l'entrata, a un prezzo pari o sopra l'obiettivo (vedi Anomalie).

### La prova come è scritta (citata) e scala di tempo
Candele a 1 ora. File di regole `TRECENTOTREDICESIMA.md` (regole nel commit 0a7198f, chiusure nel commit e5849f1).

> **Dati, periodo, universo**
> * Candele a 1 ora dei perpetui in USDT e funding vero; volume in USDT dal pannello giornaliero. Periodo **1° gennaio 2021 - 31 dicembre 2024** (`research/src/vault.py`).
> * **Monete senza candele orarie in casa** (62 fra le nate nel 2021-2024, contate il 30 dicembre): si scaricano dall'archivio pubblico di Binance (file mensili da 1 ora) **prima** di ogni rendimento, rimosse comprese; chi manca anche lì si elenca. Il caricatore ufficiale non si modifica.
> * Fuori: `non_monete`, stablecoin (USDC, BUSD, TUSD, FDUSD, USDP, DAI, EUR, GBP), `BTCDOMUSDT`, `DEFIUSDT`, i simboli dei rilanci (tutte e due le colonne: non sono quotazioni nuove), contati.
> * **Età** = ore dalla prima candela oraria del contratto. Moneta eleggibile in un'ora se l'età all'inizio dell'ora è di almeno **72** e meno di **720** ore, e il volume del giorno UTC precedente è almeno **10 milioni di USDT**.

> **L'ordine**
> * Acquisto limite al livello `P = R × (1 − k)`. **Variante A**: `R` = chiusura dell'ora precedente, ricalcolato ogni ora, `k = 10%`. **Variante B**: `R` = chiusura dell'ora 23 del giorno prima (fisso per 24 ore), `k = 20%`.
> * Messo all'inizio dell'ora con i soli dati già chiusi, vale per quell'ora (in B si rimette a ogni ora allo stesso livello). Se la chiusura precedente è già a `P` o sotto, per quell'ora non si mette. Se manca la candela precedente (per B: la chiusura di ieri), niente ordine.
> * **Riempito** se il minimo dell'ora va **sotto** `P` (toccarlo non basta), sempre al prezzo `P`, anche se l'ora apre più in basso.
> * Si toglie quando la moneta esce dall'età o dal volume. Dopo un'entrata, nessun ordine nuovo sulla stessa moneta per **24 ore** dall'ora d'entrata, né finché la posizione è aperta.

> **Uscita**
> * **Obiettivo**: vendita limite a `G = P + (R − P)/2` (metà strada verso `R` di quando l'ordine è stato riempito, poi fisso). Riempita se il massimo va **sopra** `G`.
> * **Stop** a mercato a `P × (1 − k)`: un'altra distanza uguale.
> * **Tempo**: a mercato all'apertura della 24ª ora dopo quella d'entrata.
> * Nell'ora d'entrata: l'obiettivo **non** vale (non si sa se il massimo è venuto prima o dopo); lo stop vale se il minimo è al livello o sotto.
> * Nelle ore dopo, in quest'ordine: (1) apertura già a stop o peggio: uscita all'apertura; (2) apertura già a `G` o sopra: uscita all'apertura con spese a mercato e scarto; (3) minimo allo stop o sotto: uscita allo stop (vale anche se nella stessa ora passa `G`); (4) massimo sopra `G`: uscita a `G`.
> * Ore mancanti: niente riempimenti né uscite; alla prima ora disponibile valgono le regole sopra, e il tempo scaduto chiude all'apertura. Moneta senza più dati: ultima chiusura. Il 31 dicembre 2024 si chiude tutto all'ultima chiusura, a mercato.

> **Quota, posti, perdita peggiore**
> * **5% del valore del conto** per ordine (valore alle 00:00 UTC del giorno, posizioni all'ultima chiusura); al massimo **20** posizioni. All'inizio di ogni ora si mettono ordini su al massimo `20 − posizioni aperte` monete, scelte per volume del giorno prima (più alto per primo). Così l'esposizione non supera mai il 100% anche se si riempiono tutti insieme; nessuna leva.
> * Con 20 posizioni allo stop si perde circa il 10% (A) o il 20% (B) del conto più spese; un salto oltre lo stop può superarlo, il limite teorico è il 100%.
> * Si misura il valore del conto a ogni ora con **tutte le posizioni al loro minimo** (chi esce in quell'ora, al suo prezzo d'uscita): minimo del conto, peggiore ora, peggiore giorno, discesa massima, massimo di posizioni insieme.

> **Costi**
> Entrata e obiettivo limite 0,02%; stop, tempo, apertura oltre l'obiettivo e chiusure forzate 0,05% più scarto 0,02% (0,01% BTC, ETH, SOL); funding vero a ogni regolamento dalla fine dell'ora d'entrata all'uscita compresa; dove manca, zero e contato.

> **Controlli (scritti prima, non sono varianti)**
> 1. **Ordine lontano qualunque**: stesse regole su monete con **più di 180 giorni** di vita (stessa soglia di volume), senza tetto di posti, confronto del netto medio per entrata (in percentuale della posizione), quattro anni insieme e per anno; la variante si riporta anche senza tetto. Se la variante non fa meglio, si scrive che **la quotazione recente non è dimostrata**.
> 2. **Coda del libro**: riempito solo se il minimo passa `P` di almeno 0,10% (e l'obiettivo solo se il massimo passa `G` di almeno 0,10%). Se la variante che passa l'esame qui ha netto non positivo, non va avanti senza il parere del revisore.
> 3. **Descrittivo**: netto delle entrate con il Bitcoin in quell'ora sotto −3% (apertura-minimo) e delle altre; netto senza i 5 giorni migliori.

> **Cancello prima dei rendimenti (solo conteggi)**
> Entrate per anno, con il tetto. Sotto 30 in un anno la variante è «non giudicabile»: si calcola e si riporta senza verdetto.
> Conteggio di partenza (moneta-giorno, senza tetto né scarichi nuovi): A 158 / 37 / 140 / 135; B 83 / 33 / 53 / 70 (2021-2024). Il 2022 è al limite.

> **Esame**
> Serie giornaliera netta composta (guadagni e perdite al giorno in cui maturano, giorni senza entrate a zero), settimane dal 4 gennaio 2021 al 29 dicembre 2024 (1-3 gennaio 2021 e 30-31 dicembre 2024 riportati a parte), `controlla_serie`. Verdetto
> `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie. Si salva e si stampa solo quella parte.

> **Chiuso prima del calcolo (30 dicembre 2026, dopo `verifica_trecentotredicesima.md`; solo conteggi visti, nessun rendimento)**
> Cancello: A 153 / 33 / 148 / 160 entrate (2021-2024), giudicabile; **B 80 / 29 / 58 / 81: non giudicabile** per il 2022 (29 contro 30), si calcola e si riporta senza verdetto. Nessuna soglia si ritocca.
> 1. **Rilanci**: fuori solo quelli avvenuti fino al 31 dicembre 2024 (uno successivo sarebbe un fatto futuro).
> 2. **`TUSDT`** (Threshold, non è una stablecoin) manca dal pannello ufficiale: fuori, dichiarata.
> 3. **`non_monete`**: fuori dal giorno in cui il simbolo è diventato un'azione, prima resta.
> 4. **Contratto rimesso** (ICP 2022): l'età non riparte. **Gettoni rinominati** (POL, RENDER, LUNA2): contratti nuovi, età da zero; il loro netto si riporta a parte.
> 5. **Dati**: prima il caricatore ufficiale, poi lo scarico della prova riempie i vuoti; ora o giorno a volume zero = senza dati.
> 6. **Età**: ore intere dalla prima candela, eleggibile da 72 a 719; riferimenti dal dicembre 2020; controllo 1 oltre 4.320 ore.
> 7. **Ordine dentro l'ora**: uscite all'apertura, poi ordini, poi riempimenti e uscite dentro l'ora; un posto liberato vale dall'ora dopo. I posti si danno per volume del giorno prima, a parità per nome, senza guardare la candela in corso.
> 8. **Ora d'entrata che apre già sotto lo stop**: uscita al peggiore fra stop e apertura.
> 9. **Conto**: valore al mercato alla chiusura dell'ora 23, spese e funding quando si pagano, quantità fissa dal riempimento.
> 10. **Funding**: dal primo regolamento dopo l'ora d'entrata fino all'uscita (uscita all'apertura: compreso quello di quell'istante; uscita dentro l'ora: fino a quello d'inizio ora); dove manca, zero e contato.
> 11. **Controlli**: netto diviso il valore d'entrata, quattro anni insieme e per anno; «fa meglio» = strettamente più alto sui quattro anni; senza i 5 giorni migliori = quei giorni a zero; Bitcoin = minimo dell'ora diviso apertura meno 1, sotto −3%.
> 12. **Discesa ai minimi**: valore ai minimi dell'ora contro il massimo precedente delle chiusure orarie. Tutto si chiude alla chiusura dell'ora 23 del 31 dicembre 2024; 1-3 gennaio 2021 e 30-31 dicembre 2024 fuori dalle settimane, a parte.

### Implementazione
* Codice: `research/programma7/trecentotredicesima.py` (`scarico`, poi il calcolo). **Non ancora committato** (il registro delle varianti porta il commit delle regole). Nessuna estrazione a caso.
* Monete usate: 387. File di candele scaricati: 1346, con impronta verificata, in `research/data/p313/` (fuori da git); impronta dell'elenco `0c1f166833cb3378`.
* Uscite salvate in `risultati_trecentotredicesima/`: `settimane_A/B.csv.gz` (colonna `netto`), `giorni_A/B.csv.gz`, `entrate_A/B.csv.gz`, `misure.json`.
* `controlla_serie` superato; `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 50 superati.
* Dell'esame si sono salvati e letti solo i numeri in vigore.

### Varianti provate
Due, quelle dichiarate (A e B), registrate in `research/trials/trecentotredicesima.csv`. I controlli non sono varianti. Nessun calcolo interrotto o rifatto.

### Risultati
#### Variante A
| | 2021 | 2022 | 2023 | 2024 | quattro anni |
|---|---|---|---|---|---|
| netto composto sul conto | +10,57% | +0,48% | +4,63% | -2,13% | +13,77% |
| lordo (somma dei giorni) | +10,98% | +0,57% | +5,09% | -1,26% | +15,38% |
| spese | -0,54% | -0,10% | -0,48% | -0,56% | -1,68% |
| funding | -0,07% | +0,04% | +0,04% | -0,07% | -0,05% |
| media settimanale per 52 (esame) | +10,30% | +0,55% | +4,62% | -1,89% | +3,39% |
| entrate | 156 | 33 | 148 | 163 | 500 |
| netto medio per entrata | +1,33% | +0,31% | +0,63% | -0,23% | +0,55% |
| lordo medio per entrata | +1,41% | +0,34% | +0,69% | -0,15% | +0,62% |
| costo medio (spese) per entrata | 0,069% | 0,061% | 0,064% | 0,069% | 0,067% |
| funding medio per entrata | -0,009% | +0,026% | +0,006% | -0,008% | -0,002% |
| durata media (ore) | 2,0 | 3,5 | 4,8 | 3,9 | 3,6 |
| quota vinte | 68% | 64% | 65% | 58% | 64% |
| vincita media | +6,59% | +5,88% | +5,71% | +6,09% | +6,13% |
| perdita media | -9,82% | -9,44% | -8,75% | -9,07% | -9,21% |
| uscite: obiettivo | 64 | 18 | 73 | 64 | 219 |
| uscite: obiettivo all'apertura | 41 | 3 | 19 | 30 | 93 |
| uscite: stop | 20 | 7 | 16 | 37 | 80 |
| uscite: stop nell'ora d'entrata | 28 | 4 | 26 | 21 | 79 |
| uscite: stop all'apertura | 0 | 0 | 0 | 0 | 0 |
| uscite: tempo | 3 | 1 | 14 | 11 | 29 |
| uscite: senza più dati | 0 | 0 | 0 | 0 | 0 |
| uscite: fine periodo | 0 | 0 | 0 | 0 | 0 |

* Serie settimanale (208 settimane): netto annuo +3,39%, volatilità 5,80%, Sharpe 0,59, discesa -6,56%, asimmetria -1,65, curtosi 14,2.
* **Esame in vigore**: t robusto 1,25 (serve 3), probabilità 0,878 (serve 0,80), settimane efficaci 239, ogni anno positivo: no. Stringa del programma: «NON PROMETTENTE: anni non positivi 2024; t robusto 1.25 sotto 3».
* Giorni fuori dalle settimane (1-3 gennaio 2021, 30-31 dicembre 2024): tutti a zero.
* **Conto ai minimi**: minimo del conto 0,9936 (2021-01-07 18:00); peggiore ora -7,46% (2024-12-09 21:00); peggiore giorno alla chiusura -5,04% (2021-04-18), ai minimi -7,19%; discesa ai minimi -10,84% (2023-11-09 16:00), alle chiusure dei giorni -6,62%; al massimo 16 posizioni, esposizione 80%.
* Cinque entrate peggiori: MTLUSDT 2021-04-05 -10,5% (-0,53% del conto); BANUSDT 2024-12-04 -10,4% (-0,52% del conto); MORPHOUSDT 2024-12-06 -10,3% (-0,52% del conto); MYROUSDT 2024-03-15 -10,3% (-0,52% del conto); ORDIUSDT 2023-11-11 -10,2% (-0,51% del conto).
* **Quanto pesano le entrate più grandi** (somma semplice dei contributi sul conto, +13,64%; i soli guadagni +97,46%): la migliore +1,07%, le 5 migliori +4,14% (senza: +9,50%), le 10 migliori +7,01% (senza: +6,63%); le 10 peggiori -5,12%.
* Cinque migliori: DODOUSDT 2021-02-22 +21,4% (obiettivo all'apertura); DENTUSDT 2021-04-03 +19,3% (obiettivo all'apertura); GASUSDT 2023-11-10 +15,0% (obiettivo all'apertura); LUNAUSDT 2021-02-22 +14,5% (obiettivo all'apertura); 1000SHIBUSDT 2021-05-21 +12,7% (obiettivo all'apertura).
* **Gettoni rinominati** (a parte): 3 entrate, netto medio +5,51%, sul conto +0,83% (LUNA2USDT 2022-09-13 +5,5%; LUNA2USDT 2022-09-15 +5,5%; RENDERUSDT 2024-08-05 +5,5%). Senza di loro il netto medio per entrata è +0,52%.
* Conteggi 2021/2022/2023/2024: ordini (ore-moneta) 30023 / 13571 / 46932 / 66954; tolti dal tetto 0 / 0 / 0 / 621; non messi perché già sotto 0 / 0 / 0 / 0; non messi senza candela precedente 23 / 69 / 0 / 7; ore mancanti con ordine 3 / 3 / 0 / 7; ore mancanti in posizione 0 / 0 / 0 / 0; uscite per moneta senza più dati 0 / 0 / 0 / 0; apertura già sotto lo stop nell'ora d'entrata 0 / 0 / 0 / 0; entrate senza funding 5 / 0 / 0 / 0.
* Variante senza tetto: 500 entrate, netto medio +0,55%: identica (il tetto ha tolto solo ordini che non si sarebbero riempiti).

#### Variante B (senza verdetto)
| | 2021 | 2022 | 2023 | 2024 | quattro anni |
|---|---|---|---|---|---|
| netto composto sul conto | +4,79% | -0,58% | +12,63% | +7,34% | +25,95% |
| lordo (somma dei giorni) | +5,36% | -0,43% | +11,99% | +7,83% | +24,74% |
| spese | -0,26% | -0,10% | -0,20% | -0,29% | -0,85% |
| funding | +0,14% | +0,05% | +0,36% | -0,09% | +0,47% |
| media settimanale per 52 (esame) | +5,35% | -0,52% | +12,37% | +7,65% | +6,21% |
| entrate | 82 | 29 | 58 | 83 | 252 |
| netto medio per entrata | +1,28% | -0,34% | +4,31% | +1,77% | +1,95% |
| lordo medio per entrata | +1,30% | -0,31% | +4,26% | +1,86% | +1,98% |
| costo medio (spese) per entrata | 0,063% | 0,070% | 0,070% | 0,070% | 0,068% |
| funding medio per entrata | +0,035% | +0,037% | +0,124% | -0,021% | +0,037% |
| durata media (ore) | 8,6 | 11,7 | 12,3 | 13,4 | 11,4 |
| quota vinte | 63% | 62% | 67% | 59% | 63% |
| vincita media | +11,56% | +9,99% | +12,08% | +10,61% | +11,22% |
| perdita media | -16,55% | -17,25% | -11,64% | -10,99% | -13,63% |
| uscite: obiettivo | 40 | 10 | 24 | 32 | 106 |
| uscite: obiettivo all'apertura | 3 | 1 | 9 | 5 | 18 |
| uscite: stop | 14 | 7 | 7 | 10 | 38 |
| uscite: stop nell'ora d'entrata | 9 | 2 | 2 | 3 | 16 |
| uscite: stop all'apertura | 0 | 0 | 0 | 0 | 0 |
| uscite: tempo | 16 | 9 | 16 | 33 | 74 |
| uscite: senza più dati | 0 | 0 | 0 | 0 | 0 |
| uscite: fine periodo | 0 | 0 | 0 | 0 | 0 |

* Serie settimanale (208 settimane): netto annuo +6,21%, volatilità 9,27%, Sharpe 0,67, discesa -11,49%, asimmetria -0,99, curtosi 19,1.
* **Esame in vigore**: t robusto 1,73 (serve 3), probabilità 0,948 (serve 0,80), settimane efficaci 347, ogni anno positivo: no. Stringa del programma: «NON PROMETTENTE: anni non positivi 2022; t robusto 1.73 sotto 3» (non vale come verdetto).
* Giorni fuori dalle settimane, a parte: 2021-01-01 +0,29%, 2021-01-02 -0,33% (gli altri zero).
* **Conto ai minimi**: minimo del conto 0,9791 (2021-09-07 15:00); peggiore ora -12,62% (2024-12-09 21:00); peggiore giorno alla chiusura -7,11% (2021-04-18), ai minimi -12,78%; discesa ai minimi -13,18% (2021-09-07 15:00), alle chiusure dei giorni -11,49%; al massimo 16 posizioni, esposizione 80%.
* Cinque entrate peggiori: MYROUSDT 2024-03-18 -20,1% (-1,01% del conto); CHILLGUYUSDT 2024-12-18 -20,1% (-1,01% del conto); OPUSDT 2022-06-07 -20,1% (-1,01% del conto); DUSKUSDT 2022-01-21 -20,1% (-1,00% del conto); 1000PEPEUSDT 2023-05-11 -20,1% (-1,00% del conto).
* **Quanto pesano le entrate più grandi** (somma semplice dei contributi sul conto, +24,57%; i soli guadagni +88,62%): la migliore +1,34%, le 5 migliori +5,56% (senza: +19,01%), le 10 migliori +10,04% (senza: +14,53%); le 10 peggiori -10,05%.
* Cinque migliori: CELRUSDT 2021-04-20 +26,8% (obiettivo all'apertura); DARUSDT 2022-05-12 +22,3% (obiettivo all'apertura); LOOMUSDT 2023-11-09 +21,9% (obiettivo all'apertura); RONINUSDT 2024-02-28 +20,8% (obiettivo all'apertura); PYTHUSDT 2023-12-04 +19,4% (obiettivo all'apertura).
* **Gettoni rinominati** (a parte): 2 entrate, netto medio -3,81%, sul conto -0,38% (LUNA2USDT 2022-09-14 -20,1%; RENDERUSDT 2024-08-05 +12,5%). Senza di loro il netto medio per entrata è +2,00%.
* Conteggi 2021/2022/2023/2024: ordini (ore-moneta) 31700 / 13652 / 48894 / 68717; tolti dal tetto 0 / 0 / 0 / 694; non messi perché già sotto 12 / 11 / 30 / 0; non messi senza candela precedente 23 / 69 / 0 / 7; ore mancanti con ordine 3 / 3 / 0 / 6; ore mancanti in posizione 0 / 0 / 0 / 0; uscite per moneta senza più dati 0 / 0 / 0 / 0; apertura già sotto lo stop nell'ora d'entrata 0 / 0 / 0 / 0; entrate senza funding 3 / 0 / 0 / 0.
* Variante senza tetto: 252 entrate, netto medio +1,95%: identica (il tetto ha tolto solo ordini che non si sarebbero riempiti).

#### Controllo 1: ordine lontano su monete con più di 180 giorni (netto medio per entrata)
| | 2021 | 2022 | 2023 | 2024 | quattro anni |
|---|---|---|---|---|---|
| A, 313 senza tetto | +1,33% (156) | +0,31% (33) | +0,63% (148) | -0,23% (163) | +0,55% (500) |
| A, monete vecchie | +0,64% (1335) | +1,10% (601) | +2,10% (1094) | -0,74% (1956) | +0,48% (4986) |
| B, 313 senza tetto | +1,28% (82) | -0,34% (29) | +4,31% (58) | +1,77% (83) | +1,95% (252) |
| B, monete vecchie | -0,46% (857) | +1,60% (540) | +6,38% (227) | +5,29% (1009) | +2,75% (2633) |

A: meglio sui quattro anni di poco (+0,55% contro +0,48%), meglio solo nel 2021 e 2024. B: peggio (+1,95% contro +2,75%): **la quotazione recente non è dimostrata**. Fra parentesi le entrate.

#### Controllo 2: riempito solo passando il livello di 0,10%
| | entrate | netto 2021 | 2022 | 2023 | 2024 | composto | netto medio per entrata | discesa ai minimi |
|---|---|---|---|---|---|---|---|---|
| A | 491 | +9,17% | -1,34% | +3,78% | -3,16% | +8,24% | +0,35% | -11,26% |
| B | 248 | +2,98% | -0,58% | +11,44% | +7,31% | +22,44% | +1,75% | -14,27% |

Il netto resta positivo sui quattro anni per tutte e due; in A il 2022 diventa negativo.

#### Controllo 3 (descrittivo)
* A: Bitcoin sotto −3% nell'ora d'entrata: 202 entrate, netto medio -0,57%; le altre 298, +1,30%. Senza i 5 giorni migliori: composto +4,15% (anni +6,33%, +0,48%, +1,49%, -3,95%).
* B: Bitcoin sotto −3% nell'ora d'entrata: 103 entrate, netto medio +1,93%; le altre 149, +1,97%. Senza i 5 giorni migliori: composto +9,14% (anni +2,24%, -0,58%, +5,32%, +1,95%).

### Variante migliore e sensibilità alle vicine
Nessuna variante passa. B ha netto, t e probabilità più alti di A, ma non è giudicabile, ha il 2022 negativo e nel controllo 1 fa peggio delle monete vecchie. Le sole vicine dichiarate sono A e B fra loro (distanza e riferimento diversi insieme): non misurano la sensibilità a un singolo numero. Sul riempimento la sensibilità è il controllo 2.

### Anomalie e possibili errori di motore o dati
* **Uscite all'apertura sopra l'obiettivo.** Tutte le 93 (A) e 18 (B) uscite «obiettivo all'apertura» sono nell'ora subito dopo l'entrata. Valgono in somma sul conto +36,4% (A, contro un totale di +13,6%) e +15,7% (B, totale +24,6%). La regola è stata seguita alla lettera (nell'ora d'entrata l'obiettivo non vale; dopo, un'apertura già sopra si vende all'apertura), ma un ordine di vendita vero messo subito dopo l'acquisto potrebbe essere eseguito al livello dell'obiettivo, cioè a un prezzo più basso: in quei casi il conto può essere **ottimista**. Non ho ricalcolato con l'uscita limitata all'obiettivo (sarebbe una variante non prevista).
* **TUSDT** (Threshold) è nell'archivio di Binance dal 2023 ma manca dal pannello ufficiale: lasciata fuori (punto 2). Da controllare da chi tiene il caricatore.
* I conteggi scritti nel cancello (A 153/33/148/160, B 80/29/58/81) erano quelli della lettura letterale dei rilanci. Con il punto 1 scelto le entrate sono A 156/33/148/163 e B 82/29/58/83 (come avevo indicato nella verifica: +3 e +2 nel 2021 e nel 2024). Il cancello non cambia.
* Curtosi alta e asimmetria negativa: pochi giorni pesano molto.

### Varianti non previste che proporrei (non eseguite)
* Nessuna variante di strategia. Solo un controllo per il revisore, se lo ritiene: le stesse due varianti con l'uscita «obiettivo all'apertura» pagata al livello dell'obiettivo.

### Domande aperte
* «Con A non promettente e B non giudicabile, la prova si chiude senza revisore e senza aprire il 2025-2026?» (proposta: sì, per le regole).
* «TUSDT va aggiunta al pannello ufficiale?» (decide chi tiene il caricatore).

### Letture delle regole che ho dovuto scegliere
* «Un posto liberato vale dall'ora dopo»: le uscite all'apertura liberano il posto prima degli ordini della stessa ora (come proposto in verifica). Senza effetto sulle entrate, perché il tetto non ne ha tolta nessuna.
* Netto per anno sul conto: prodotto dei giorni dell'anno (compresi i giorni fuori dalle settimane); l'esame usa la media settimanale per 52.
* Lordo, spese, funding per anno: somma dei contributi giornalieri, con le posizioni aperte al mercato.
* Funding «dove manca»: nessun regolamento della moneta fra 12 ore prima e 36 dopo l'entrata; si conta e vale zero. Notionale: quantità per apertura dell'ora del regolamento.
* Ore a volume zero: per le ore in casa il volume si legge dagli stessi file del caricatore ufficiale (che restituisce solo i prezzi), senza modificarlo.
* Età: dalla prima ora con scambi.
* Controllo 1: ogni entrata vale 1 (solo netto per entrata, nessun conto); A confrontata con il controllo di A, B con quello di B.
* Senza i 5 giorni migliori: i 5 giorni con il netto più alto della serie giornaliera messi a zero.
* Discesa ai minimi: contro il massimo precedente del conto alle chiusure orarie.
