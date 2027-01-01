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

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
Cancello superato. Riempimenti a 5 minuti, con il riposo e senza il limite di 10 (2021 / 2022 / 2023 / 2024): A 1.025 / 328 / 569 / 675; B 2.511 / 1.222 / 1.515 / 1.577; C 456 / 113 / 231 / 342. Buchi: nessuna candela di Bitcoin, 21 di moneta su 20,2 milioni.
1. Copertura: quantità di Bitcoin arrotondata in giù al passo di 0,001 (mediana 66-86 USDT invece di 100), saltata sotto 50 USDT; la moneta resta al 10%. È quello che succederebbe davvero con 1.000 USDT. Si riporta la parte scoperta.
2. Universo: servono tutti i 30 giorni (241 monete). Le 58 monete senza filtri di Binance: nessun passo, minimo 5 USDT.
3. Quota: 10% del conto dell'ultima 00:00, da 1.000 USDT, composto.
4. Posto libero dalla candela dopo l'uscita; riposo di 288 candele; a parità di chiusura / L, ordine per nome.
5. Scadenza: chiusura della 288ª candela dopo l'entrata; dati finiti o 31 dicembre 2024: ultimo prezzo. Senza candela di Bitcoin niente vendita limite.
6. Ordine solo se ci sono le candele precedenti della moneta e di Bitcoin.
7. Funding: i regolamenti dopo la candela d'entrata fino a quella d'uscita, al prezzo di chiusura della candela; 18 mesi-moneta su 2.400 senza dati contano zero e si dichiarano.
8. Scarico: anche il mese dopo se il segnale cade nelle ultime 24 ore. Scarto sulla moneta 0,01% per ETH e SOL.
9. Colonna severa: minimo sotto L × 0,995 e scarto dello 0,10% sulla gamba di Bitcoin, in entrata e in uscita.
10. Il conto 2018-2020 a pronti si fa solo se una versione passa l'esame, prima della revisione: informa e non decide (prime 50 coppie in Bitcoin per volume, ordine sotto la chiusura dell'ora prima, conto in Bitcoin).
11. Il file delle operazioni mette il giorno d'uscita nella prima colonna (`tests/test_vault.py` controlla le date).

## Prima dell'apertura del 2025-2026 (sessione principale, 1° gennaio 2027, dopo il PASS del revisore `audits/reports/2027-01-01-PROVA_348.md`; niente del periodo chiuso è stato letto)
Esame passato, revisione PASS: il periodo chiuso si apre una volta, con la **versione C** (X = 12%, t 4,31, la più alta). Il criterio resta quello scritto sopra: conto composto positivo nel 2025, positivo nel 2026, Sharpe annuo dei due insieme almeno 0,5. Solo quello decide.
1. **Parente che mancava**: prova 314 (ordini d'acquisto lontani sotto il prezzo). La sua variante C è lo stesso ordine con un'altra uscita; della 314 il 2025-2026 è già stato aperto per la variante B. Le regole di questa prova sono state scritte senza conoscerne l'esito e non cambiano.
2. **Copertura troppo piccola**: vale la regola scritta al punto 1 della chiusura. Se la quantità di Bitcoin arrotondata vale meno di 50 USDT si salta **solo la copertura** e la moneta si compra lo stesso al 10%. Il programma saltava tutta l'operazione (nel 2021-2024: zero casi, i numeri pubblicati sono giusti) e si allinea.
3. **Conto**: riparte da 1.000 USDT il 1° gennaio 2025, composto.
4. **Periodo**: dal 1° gennaio 2025 al 31 dicembre 2026. Dove manca il file del mese si usano quelli dei giorni; se l'ultimo giorno non è ancora pubblicato, la fine è l'ultimo giorno intero presente, scritto prima del calcolo.
5. **Universo**: stessa regola, con i buchi dell'archivio riempiti (come nel controllo del revisore: marzo e maggio 2022 perdevano 19 e 20 monete); fuori i contratti che non sono monete, con la classificazione di oggi. Si scrive quante monete mancano ancora ogni mese.
6. **Programma nuovo** `trecentoquarantottesima_vault.py`, salvato e rivisto prima dell'apertura. Deve rifare il 2021-2024 identico (581 operazioni per la C, stesso netto). Non legge niente del periodo chiuso finché l'apertura non è scritta in `research/vault/aperture.json`.
7. **Accanto al risultato, senza decidere**: gli altri ordini tolti dopo 5 e dopo 60 secondi dalla decima posizione (dagli scambi singoli nelle candele con più di 10 riempimenti); il momento peggiore minuto per minuto nei dieci giorni peggiori, anche sul prezzo di riferimento della borsa; posizione fissa da 100 USDT; copertura esatta senza passo; quota di entrate senza copertura; colonna severa; mese per mese; dieci giorni e dieci monete che pesano di più.
8. **La discesa vera del 2021-2024**: alle mezzanotti −9,9%, ma minuto per minuto il 19 maggio 2021 arriva a **−35%** (−28% sul prezzo di riferimento della borsa). È questa che si dice al proprietario.
9. **Per il paper, se passa**: gli ordini restanti si tolgono entro pochi secondi dall'avviso di esecuzione della borsa, non da un giro a minuti (dopo un minuto il conto sarebbe stato azzerato il 19 maggio 2021); la borsa finta deve vedere anche i riempimenti del primo minuto.

## Nel paper (sessione principale, 1° gennaio 2027, scritto prima di accenderlo; nessun ritocco dopo)
Il 2025-2026 passa (+30,9%, +58,1%, Sharpe 1,43) e la revisione del risultato è PASS (`audits/reports/2027-01-01-PROVA_348.md`, ultima aggiunta). Nel paper entra **la versione che ha passato**, la C, com'è: 50 monete, distanza 12%, 10% del conto per posizione, al massimo 10 posizioni, uscita al rapporto d'entrata o dopo 24 ore, nessuno stop, conto da 1.000 USDT.
1. **Gli altri ordini si tolgono 5 secondi dopo la decima esecuzione**, con l'ora vera degli scambi singoli quando nella stessa candela se ne riempiono più del posto che c'è. Chi si riempie in quei 5 secondi entra, anche oltre la decima.
2. **Copertura alla chiusura della stessa candela di 5 minuti**, come nelle regole: un bot vero può farlo così.
3. Per ogni entrata si scrive quanto è stato venduto sotto il livello e in quanti secondi, contro il nostro ordine: è la misura dei riempimenti in avanti.
4. **Si guarda**: a 60 casi (circa un mese e mezzo) la quota di ordini pieni, contro il 99% del passato: sotto il 90% ci si ferma e si cerca la causa. Il guadagno si dice ogni lunedì; per accorgersi che il vantaggio è sparito possono servire anche due anni (revisore: 46% in 12 mesi, 70% in 24). Il guadagno per operazione è già calato: 4,9% della posizione nel 2021-2024, 1,8% nel 2025, 1,1% nel 2026.
5. **Prima del demo o dei soldi veri** (decide il proprietario): la quota per posizione. Al 10% il 10 ottobre 2025 costa il 54-57% dentro la giornata e lo stop del demo (−35% dal massimo) chiuderebbe quasi sul fondo, e con quello stop la prova non passerebbe; al 5% quel giorno costa circa il 29%. E quanti secondi impiega davvero il bot a togliere 40 ordini con la borsa sotto sforzo: oltre 53 secondi dalla decima posizione, quel giorno, il conto era liquidato.
6. **Le monete che l'archivio della ricerca non ha** (nomi in caratteri cinesi, la moneta T) restano nel conto se sono fra le 50 più scambiate: sono monete vere. Restano fuori oro, stabili e contratti che non sono monete, come nella prova. Scritto il 1° gennaio 2027, prima di accendere (revisione `reviews/reports/2027-01-01-paper-crolli.md`).
