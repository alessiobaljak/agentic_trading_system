# Prova 313 — ordini d'acquisto molto sotto il prezzo sulle monete appena quotate (idea 346)

Regole scritte il 30 dicembre 2026 da strategy-scout **prima di ogni calcolo di rendimento** (visti solo conteggi 2021-2024). La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la scrive e chi la calcola non guardano i risultati di altre.

## Fonte e perché
* Nagel, «Evaporating Liquidity», Review of Financial Studies 25, 2012: chi offre liquidità nel momento in cui manca viene pagato per farlo.
* Messias, Yaish, Livshits, «Airdrops: Giving Money Away Is Harder Than It Seems», arXiv 2312.02752: molti destinatari di gettoni gratis li vendono subito, in gran parte tramite borse (lo studio non misura l'effetto sul prezzo).
* Chi paga: chi ha ricevuto gettoni gratis e vende a qualunque prezzo, e chi è a leva su un mercato sottile. Contro: su una moneta appena nata la caduta può essere il nuovo prezzo.

## Parenti (solo nomi) e domanda diversa
Prove 18, 30, 32, 59, 305, 306, 308, 311, 312; idee 326, 335; schede I-016, I-020, J-009, J-010.
Domanda: un acquisto in attesa **solo nei primi 30 giorni di vita** del contratto, con la distanza misurata in ore o in un giorno, guadagna?

## Dati, periodo, universo
* Candele a 1 ora dei perpetui in USDT e funding vero; volume in USDT dal pannello giornaliero. Periodo **1° gennaio 2021 - 31 dicembre 2024** (`research/src/vault.py`).
* **Monete senza candele orarie in casa** (62 fra le nate nel 2021-2024, contate il 30 dicembre): si scaricano dall'archivio pubblico di Binance (file mensili da 1 ora) **prima** di ogni rendimento, rimosse comprese; chi manca anche lì si elenca. Il caricatore ufficiale non si modifica.
* Fuori: `non_monete`, stablecoin (USDC, BUSD, TUSD, FDUSD, USDP, DAI, EUR, GBP), `BTCDOMUSDT`, `DEFIUSDT`, i simboli dei rilanci (tutte e due le colonne: non sono quotazioni nuove), contati.
* **Età** = ore dalla prima candela oraria del contratto. Moneta eleggibile in un'ora se l'età all'inizio dell'ora è di almeno **72** e meno di **720** ore, e il volume del giorno UTC precedente è almeno **10 milioni di USDT**.

## L'ordine
* Acquisto limite al livello `P = R × (1 − k)`. **Variante A**: `R` = chiusura dell'ora precedente, ricalcolato ogni ora, `k = 10%`. **Variante B**: `R` = chiusura dell'ora 23 del giorno prima (fisso per 24 ore), `k = 20%`.
* Messo all'inizio dell'ora con i soli dati già chiusi, vale per quell'ora (in B si rimette a ogni ora allo stesso livello). Se la chiusura precedente è già a `P` o sotto, per quell'ora non si mette. Se manca la candela precedente (per B: la chiusura di ieri), niente ordine.
* **Riempito** se il minimo dell'ora va **sotto** `P` (toccarlo non basta), sempre al prezzo `P`, anche se l'ora apre più in basso.
* Si toglie quando la moneta esce dall'età o dal volume. Dopo un'entrata, nessun ordine nuovo sulla stessa moneta per **24 ore** dall'ora d'entrata, né finché la posizione è aperta.

## Uscita
* **Obiettivo**: vendita limite a `G = P + (R − P)/2` (metà strada verso `R` di quando l'ordine è stato riempito, poi fisso). Riempita se il massimo va **sopra** `G`.
* **Stop** a mercato a `P × (1 − k)`: un'altra distanza uguale.
* **Tempo**: a mercato all'apertura della 24ª ora dopo quella d'entrata.
* Nell'ora d'entrata: l'obiettivo **non** vale (non si sa se il massimo è venuto prima o dopo); lo stop vale se il minimo è al livello o sotto.
* Nelle ore dopo, in quest'ordine: (1) apertura già a stop o peggio: uscita all'apertura; (2) apertura già a `G` o sopra: uscita all'apertura con spese a mercato e scarto; (3) minimo allo stop o sotto: uscita allo stop (vale anche se nella stessa ora passa `G`); (4) massimo sopra `G`: uscita a `G`.
* Ore mancanti: niente riempimenti né uscite; alla prima ora disponibile valgono le regole sopra, e il tempo scaduto chiude all'apertura. Moneta senza più dati: ultima chiusura. Il 31 dicembre 2024 si chiude tutto all'ultima chiusura, a mercato.

## Quota, posti, perdita peggiore
* **5% del valore del conto** per ordine (valore alle 00:00 UTC del giorno, posizioni all'ultima chiusura); al massimo **20** posizioni. All'inizio di ogni ora si mettono ordini su al massimo `20 − posizioni aperte` monete, scelte per volume del giorno prima (più alto per primo). Così l'esposizione non supera mai il 100% anche se si riempiono tutti insieme; nessuna leva.
* Con 20 posizioni allo stop si perde circa il 10% (A) o il 20% (B) del conto più spese; un salto oltre lo stop può superarlo, il limite teorico è il 100%.
* Si misura il valore del conto a ogni ora con **tutte le posizioni al loro minimo** (chi esce in quell'ora, al suo prezzo d'uscita): minimo del conto, peggiore ora, peggiore giorno, discesa massima, massimo di posizioni insieme.

## Costi
Entrata e obiettivo limite 0,02%; stop, tempo, apertura oltre l'obiettivo e chiusure forzate 0,05% più scarto 0,02% (0,01% BTC, ETH, SOL); funding vero a ogni regolamento dalla fine dell'ora d'entrata all'uscita compresa; dove manca, zero e contato.

## Numeri scelti e perché (non se ne provano altri)
* **3-30 giorni**: è l'idea; i primi 3 giorni hanno prezzi senza riferimento. **10 milioni**: un ordine vero deve trovare un mercato.
* **10% in un'ora**: molto oltre il rumore orario di una moneta nuova. **20% sul giorno**: la stessa richiesta su un intervallo lungo, per chi vende a ondate. **Niente 15-20% sull'ora**: nel 2022 i casi sono meno di 30.
* **Metà strada**: non serve che il prezzo torni dov'era. **24 ore**: il tempo perché arrivi un compratore. **Stop = k**: un'altra caduta uguale smentisce. **20 posti da 5%**: le monete eleggibili sono in media 5, al 95° centile 14, al massimo 27.

## Controlli (scritti prima, non sono varianti)
1. **Ordine lontano qualunque**: stesse regole su monete con **più di 180 giorni** di vita (stessa soglia di volume), senza tetto di posti, confronto del netto medio per entrata (in percentuale della posizione), quattro anni insieme e per anno; la variante si riporta anche senza tetto. Se la variante non fa meglio, si scrive che **la quotazione recente non è dimostrata**.
2. **Coda del libro**: riempito solo se il minimo passa `P` di almeno 0,10% (e l'obiettivo solo se il massimo passa `G` di almeno 0,10%). Se la variante che passa l'esame qui ha netto non positivo, non va avanti senza il parere del revisore.
3. **Descrittivo**: netto delle entrate con il Bitcoin in quell'ora sotto −3% (apertura-minimo) e delle altre; netto senza i 5 giorni migliori.

## Cancello prima dei rendimenti (solo conteggi)
Entrate per anno, con il tetto. Sotto 30 in un anno la variante è «non giudicabile»: si calcola e si riporta senza verdetto.
Conteggio di partenza (moneta-giorno, senza tetto né scarichi nuovi): A 158 / 37 / 140 / 135; B 83 / 33 / 53 / 70 (2021-2024). Il 2022 è al limite.

## Esame
Serie giornaliera netta composta (guadagni e perdite al giorno in cui maturano, giorni senza entrate a zero), settimane dal 4 gennaio 2021 al 29 dicembre 2024 (1-3 gennaio 2021 e 30-31 dicembre 2024 riportati a parte), `controlla_serie`. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie. Si salva e si stampa solo quella parte.

## Il periodo chiuso (scritto ora)
2025-2026, una volta sola, stesso codice, **solo dopo esame e PASS del revisore**. Se passano due varianti, apre quella con il t robusto più alto nello sviluppo, scritta prima di aprire.
Passa con netto positivo, Sharpe almeno la metà dello sviluppo, discesa non oltre 1,5 volte, conto mai sotto zero anche ai minimi dell'ora. Solo allora il paper.

## Cosa si consegna
`trecentotredicesima.py`, `RISULTATI_TRECENTOTREDICESIMA.md` (per variante e anno: netto, lordo, spese, funding, t, probabilità, entrate, uscite per tipo, perdite peggiori, controlli), due varianti in `research/trials/`. Al massimo 2 processi.

## Chiuso prima del calcolo (30 dicembre 2026, dopo `verifica_trecentotredicesima.md`; solo conteggi visti, nessun rendimento)
Cancello: A 153 / 33 / 148 / 160 entrate (2021-2024), giudicabile; **B 80 / 29 / 58 / 81: non giudicabile** per il 2022 (29 contro 30), si calcola e si riporta senza verdetto. Nessuna soglia si ritocca.
1. **Rilanci**: fuori solo quelli avvenuti fino al 31 dicembre 2024 (uno successivo sarebbe un fatto futuro).
2. **`TUSDT`** (Threshold, non è una stablecoin) manca dal pannello ufficiale: fuori, dichiarata.
3. **`non_monete`**: fuori dal giorno in cui il simbolo è diventato un'azione, prima resta.
4. **Contratto rimesso** (ICP 2022): l'età non riparte. **Gettoni rinominati** (POL, RENDER, LUNA2): contratti nuovi, età da zero; il loro netto si riporta a parte.
5. **Dati**: prima il caricatore ufficiale, poi lo scarico della prova riempie i vuoti; ora o giorno a volume zero = senza dati.
6. **Età**: ore intere dalla prima candela, eleggibile da 72 a 719; riferimenti dal dicembre 2020; controllo 1 oltre 4.320 ore.
7. **Ordine dentro l'ora**: uscite all'apertura, poi ordini, poi riempimenti e uscite dentro l'ora; un posto liberato vale dall'ora dopo. I posti si danno per volume del giorno prima, a parità per nome, senza guardare la candela in corso.
8. **Ora d'entrata che apre già sotto lo stop**: uscita al peggiore fra stop e apertura.
9. **Conto**: valore al mercato alla chiusura dell'ora 23, spese e funding quando si pagano, quantità fissa dal riempimento.
10. **Funding**: dal primo regolamento dopo l'ora d'entrata fino all'uscita (uscita all'apertura: compreso quello di quell'istante; uscita dentro l'ora: fino a quello d'inizio ora); dove manca, zero e contato.
11. **Controlli**: netto diviso il valore d'entrata, quattro anni insieme e per anno; «fa meglio» = strettamente più alto sui quattro anni; senza i 5 giorni migliori = quei giorni a zero; Bitcoin = minimo dell'ora diviso apertura meno 1, sotto −3%.
12. **Discesa ai minimi**: valore ai minimi dell'ora contro il massimo precedente delle chiusure orarie. Tutto si chiude alla chiusura dell'ora 23 del 31 dicembre 2024; 1-3 gennaio 2021 e 30-31 dicembre 2024 fuori dalle settimane, a parte.
