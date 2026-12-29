# Prova 311: ordine in attesa agganciato al prezzo a pronti (29 dicembre 2026)

## Riepilogo
**Non promettente.** Le tre varianti perdono in tutti e quattro gli anni (2021-2024). Il controllo «ordine qualunque lontano» fa meglio per entrata sia di A sia di B: **l'aggancio all'indice non è dimostrato**. Il periodo chiuso non va aperto. Da leggere insieme a una riserva sull'obiettivo eseguito a mercato (sezione «Anomalie»): pesa su 39% delle uscite di A e il suo effetto non è misurato.

| variante | verdetto | netto annuo (media settimane) | t robusto | probabilità che non sia fortuna | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| A (acquisto 2%) | NON PROMETTENTE | -29,1% | -3,76 | 0,000 | -37,3% | -13,3% | -46,3% | -19,6% |
| B (acquisto 4%) | NON PROMETTENTE | -10,2% | -1,57 | 0,021 | -11,9% | -1,6% | -27,0% | -0,3% |
| C (vendita 2%) | NON PROMETTENTE | -34,4% | -6,87 | 0,000 | -65,9% | -23,7% | -24,2% | -23,9% |

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `TRECENTOUNDICESIMA.md`, commit 7155711 (con «Chiuso prima del calcolo»). Scala: 1 minuto (mediana dello scarto su chiusure di 1 ora).

> **Dati e universo**
> * Archivio pubblico di Binance, perpetui USDT: `klines` e `indexPriceKlines` a 1 ora e a 1 minuto, funding vero. Niente dopo il 31 dicembre 2024.
> * Universo di ogni giorno: le 100 monete con il volume medio in USDT più alto nei 30 giorni fino al giorno prima (servono tutti i 30), rimosse comprese; fuori stablecoin, `non_monete`, `BTCDOMUSDT`, `DEFIUSDT`.
> * I minuti si scaricano solo dove un riempimento è possibile (condizione necessaria, non perde casi): in acquisto, minimo orario del contratto sotto `max(massimo orario dell'indice, chiusura dell'indice dell'ora prima) × (1 − d)`; in vendita il contrario.

> **L'ordine**
> * `I` = chiusura dell'indice del minuto prima. `m` = mediana di `contratto/indice − 1` sulle 24 chiusure orarie prima dell'ora in corso.
> * Acquisto: `P = I × (1 + min(0, m)) × (1 − d)`. Vendita: `P = I × (1 + max(0, m)) × (1 + d)`. `m` serve a non comprare uno sconto che dura da un giorno (funding molto negativo): quello non è un venditore di fretta.
> * Spostato all'inizio di ogni minuto. Se il minuto apre già a `P` o oltre, in quel minuto non c'è ordine (è solo un ordine che resta in libro, mai eseguito a mercato).
> * Nessun ordine se manca l'indice, se la sua chiusura è identica da 15 minuti (indice fermo) o se mancano più di 4 delle 24 ore per `m`.
> * Riempito se nel minuto il contratto va **oltre** `P` (minimo < `P`; in vendita massimo > `P`), al prezzo `P`.

> **Uscita**
> * Obiettivo con ordine limite al livello normale `I × (1 + min(0, m))` (vendita: `max`), spostato ogni minuto dal minuto **dopo** l'entrata, con `m` fissata all'entrata. Riempito se il prezzo va oltre.
> * Stop a mercato al 10% contro il prezzo d'entrata, attivo anche nel minuto d'entrata: eseguito al livello di stop, o all'apertura del minuto se già peggio.
> * Tempo massimo: a mercato all'apertura del 61° minuto dopo quello d'entrata. Se nello stesso minuto valgono stop e obiettivo, vale lo stop.
> * Moneta senza più dati: ultimo prezzo disponibile. Il 31 dicembre 2024 si chiude tutto alla chiusura dell'ultimo minuto.

> **Varianti (tre, fisse, tutte riportate)**
> * **A** (principale): acquisto, d = 2%. **B**: acquisto, d = 4%. **C**: il lato opposto, vendita, d = 2%.

> **Costi**
> Limite 0,02%; a mercato 0,05% più scarto 0,01% (BTC, ETH, SOL) o 0,02% (altre); funding vero se la posizione è aperta alla scadenza.

> **Controlli (scritti prima, non sono varianti)**
> 1. **Ordine qualunque lontano** (per A e B): stessa distanza, ma `P = chiusura del contratto del minuto prima × (1 − d)`; obiettivo il prezzo di quella chiusura, fermo; stop, tempo, quote uguali. Si confrontano il netto medio per entrata e la serie. Se A non fa meglio del controllo per entrata, si scrive che **l'aggancio all'indice non è dimostrato**, qualunque sia l'esame.
> 2. **Coda del libro** (tutte le varianti): riempito, in entrata e all'obiettivo, solo se il prezzo passa il livello di almeno 0,10%. Se la variante che passa l'esame qui ha netto non positivo, si dice subito e non va avanti senza il parere del revisore.
> 3. Descrittivo: netto delle entrate con più di 20 monete nella stessa ora contro le altre; di quanto si è mosso l'indice tra entrata e uscita.

> **Esame**
> 2021-2024, serie giornaliera netta composta (guadagni e perdite al giorno in cui maturano), settimane dal 4 gennaio 2021 al 29 dicembre 2024, `controlla_serie`. Verdetto
> `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie.

> **Chiuso prima del calcolo (29 dicembre 2026, dopo `verifica_trecentoundicesima.md`; solo conteggi visti, nessun rendimento)**
> 1. **Dati**: i minuti si leggono dall'archivio pubblico in memoria, un file alla volta, su tutto l'universo (niente condizione necessaria), con l'impronta di controllo verificata per ogni file; dove il mensile salta un giorno si usa il giornaliero. Codice di scarico della prova. Si salvano in `research/data/p311/` solo i minuti da 60 prima a 62 dopo ogni entrata (varianti e controlli), così il revisore può rifare i conti.
> 2. **Quota**: 2% del valore del conto alle 00:00 UTC del giorno d'entrata, con le posizioni aperte all'ultima chiusura; uguale per tutte le entrate del giorno.
> 3. **Lordo massimo**: l'entrata che porterebbe oltre 100 posizioni insieme non si fa (e si conta); nello stesso minuto passa prima chi sta più in alto nella classifica del volume del giorno.
> 4. **Posizione del giorno prima ancora aperta**: nessun ordine su quella moneta finché è aperta, poi dal minuto dopo l'uscita. Il giorno di un'entrata è quello del minuto in cui si riempie.
> 5. **Obiettivo già superato all'apertura del minuto** (l'ordine spostato finirebbe a mercato): eseguito al livello dell'obiettivo, mai all'apertura migliore, con le spese **a mercato** (0,05% più scarto). Se ne riporta il numero.
> 6. **Uscita a tempo**: apertura del minuto t+61, con t il minuto d'entrata; stop da t a t+60, obiettivo da t+1 a t+60. Minuti mancanti: la prima apertura disponibile da t+61; se non ce ne sono, l'ultima chiusura con scambi. Sempre spese a mercato.
> 7. **Indice mancante o fermo con la posizione aperta**: l'obiettivo resta all'ultimo livello valido.
> 8. **Indice fermo**: le 15 chiusure fino al minuto prima tutte uguali.
> 9. **Funding mancante** (866 moneta-giorni): dai file del funding dell'archivio pubblico di Binance (l'interfaccia diretta non risponde da qui); se mancano anche lì, zero, e si riporta quante posizioni ne sono toccate e il loro netto. Paga o riceve chi è entrato prima del regolamento ed esce nel minuto del regolamento o dopo.
> 10. **Controllo lontano**: stesse condizioni di ammissione della variante (indice presente e non fermo, mediana disponibile); cambiano solo il livello dell'ordine e l'obiettivo.
> 11. **Conto ai prezzi peggiori**: minimo del minuto per gli acquisti, massimo per le vendite; chi esce in quel minuto, al suo prezzo d'uscita. Serie giornaliera alla chiusura delle 23:59. Un conto per ogni variante e per ogni controllo.
> 12. **Universo**: media del volume sui 30 giorni tutti presenti nella colonna del pannello (una moneta rinata riparte da zero); `USTCUSDT` resta. Le monete con lo scarto mediano oltre il 20% (79 moneta-giorni) non si tolgono, ma il loro contributo al netto si riporta a parte.
> 13. **Concentrazione**: in A quasi metà delle entrate cade in ore con più di 20 monete. Non cambia le regole; il netto con e senza queste ore è già nel controllo 3 e va riportato anno per anno.

## Implementazione (file, commit)
* `research/programma7/trecentoundicesima.py` (`scarico`, `monete`, `conto`). **Non ancora committato**: la colonna del commit nel registro delle varianti è il commit delle regole in testa al momento del calcolo, non quello del codice.
* Dati: archivio pubblico di Binance. 12397 file di minuti e 1047 giornalieri di riserva compresi, 0 senza file di controllo; impronte in `risultati_trecentoundicesima/impronte.json.gz`. Ore e funding con impronta verificata in `research/data/p311/`; minuti attorno alle entrate in `research/data/p311/minuti_entrate/` (contratto, chiusura dell'indice, mediana); operazioni in `research/data/p311/operazioni_<conto>.csv.gz` (tutto fuori da git).
* Minuti dell'universo: 206745120; senza contratto 26725, senza indice nel minuto prima 781, indice fermo 85935, senza mediana 29040.
* Ricontrollo con un secondo programma in Python semplice (non committato) sui minuti salvati: 4.843 operazioni estratte a caso (ingresso, livello, uscita, tipo, prezzo), 0 diverse. Non ricontrolla i riempimenti mancati né il conto. `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 48 superati.
* Entrate uguali o quasi ai conteggi della verifica (A 26.750 e B 7.513 identiche).

## Varianti provate (numero totale, elenco, percorso del registro)
**3**: A, B, C (`research/trials/trecentoundicesima.csv`, tre righe). I conti con la coda del libro (3) e gli ordini lontani (2) sono i controlli scritti prima, non varianti. Nessuna variante in più.

## Risultati
Cancello: tutti gli anni hanno più di 50 entrate, tutte le varianti sono giudicabili. Nessuna entrata rifiutata per il lordo massimo (massimo di posizioni insieme sotto 100). «Netto per entrata», lordo, spese e funding sono in percentuale della somma impegnata; il netto del conto è composto.

### Varianti e anni
| conto | anno | entrate | netto del conto (composto) | netto per entrata | lordo | spese | funding | vinte | durata media (min) | obiettivo / a mercato / stop / tempo / ultimo | peggiore entrata |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A (acquisto 2%) | 2021-2024 | 26750 | -70,5% | -0,218% | -0,158% | -0,060% | +0,000% | 58% | 1,7 | 15825 / 10451 / 374 / 100 / 0 | -10,1% |
| A (acquisto 2%) | 2021 | 8038 | -31,6% | -0,231% | -0,169% | -0,063% | +0,000% | 54% | 1,4 | 4358 / 3598 / 71 / 11 / 0 | -10,1% |
| A (acquisto 2%) | 2022 | 5730 | -13,0% | -0,118% | -0,061% | -0,058% | +0,000% | 58% | 2,0 | 3686 / 1986 / 25 / 33 / 0 | -10,1% |
| A (acquisto 2%) | 2023 | 7087 | -39,1% | -0,326% | -0,268% | -0,059% | +0,000% | 60% | 2,0 | 4373 / 2456 / 215 / 43 / 0 | -10,1% |
| A (acquisto 2%) | 2024 | 5895 | -18,5% | -0,168% | -0,107% | -0,061% | +0,000% | 59% | 1,4 | 3408 / 2411 / 63 / 13 / 0 | -10,1% |
| B (acquisto 4%) | 2021-2024 | 7513 | -35,8% | -0,269% | -0,215% | -0,056% | +0,003% | 61% | 2,8 | 5042 / 1985 / 388 / 98 / 0 | -10,1% |
| B (acquisto 4%) | 2021 | 2084 | -11,4% | -0,282% | -0,230% | -0,054% | +0,002% | 58% | 2,2 | 1499 / 481 / 88 / 16 / 0 | -10,1% |
| B (acquisto 4%) | 2022 | 1194 | -1,7% | -0,067% | -0,014% | -0,054% | +0,001% | 59% | 4,2 | 851 / 291 / 27 / 25 / 0 | -10,1% |
| B (acquisto 4%) | 2023 | 2131 | -25,5% | -0,629% | -0,578% | -0,056% | +0,006% | 60% | 3,4 | 1410 / 507 / 172 / 42 / 0 | -10,1% |
| B (acquisto 4%) | 2024 | 2104 | -1,1% | -0,005% | +0,053% | -0,059% | +0,001% | 65% | 2,0 | 1282 / 706 / 101 / 15 / 0 | -10,1% |
| C (vendita 2%) | 2021-2024 | 23709 | -75,3% | -0,294% | -0,228% | -0,066% | +0,000% | 48% | 1,2 | 11437 / 12092 / 175 / 5 / 0 | -14,9% |
| C (vendita 2%) | 2021 | 9059 | -48,8% | -0,368% | -0,303% | -0,066% | +0,000% | 43% | 1,3 | 4433 / 4564 / 59 / 3 / 0 | -10,1% |
| C (vendita 2%) | 2022 | 5187 | -21,4% | -0,231% | -0,158% | -0,073% | +0,000% | 50% | 1,2 | 1770 / 3377 / 39 / 1 / 0 | -14,9% |
| C (vendita 2%) | 2023 | 4221 | -21,7% | -0,287% | -0,223% | -0,065% | +0,000% | 52% | 1,2 | 2124 / 2049 / 47 / 1 / 0 | -10,1% |
| C (vendita 2%) | 2024 | 5242 | -21,7% | -0,232% | -0,171% | -0,060% | +0,000% | 49% | 1,2 | 3110 / 2102 / 30 / 0 / 0 | -10,1% |

### Conto ai prezzi peggiori del minuto
| conto | finale (da 1) | minimo del conto ai prezzi peggiori | peggiore ora | peggiore giorno (ai minimi / in chiusura) | discesa massima (ai minimi / in chiusura) | posizioni insieme | Sharpe (52 settimane) |
|---|---|---|---|---|---|---|---|
| A (acquisto 2%) | 0,295 | 0,281 | -14,1% | -14,1% / -13,7% | -72,0% / -70,9% | 95 | -1,79 |
| B (acquisto 4%) | 0,642 | 0,550 | -14,8% | -14,8% / -13,8% | -45,9% / -43,8% | 95 | -0,77 |
| C (vendita 2%) | 0,247 | 0,246 | -3,7% | -4,0% / -3,8% | -75,4% / -75,3% | 84 | -4,73 |
| A con coda 0,10% | 0,132 | 0,129 | -15,4% | -15,4% / -13,9% | -87,1% / -86,9% | 96 | -2,68 |
| B con coda 0,10% | 0,534 | 0,468 | -15,0% | -15,0% / -14,0% | -53,7% / -51,9% | 95 | -1,08 |
| C con coda 0,10% | 0,144 | 0,144 | -4,9% | -5,2% / -5,0% | -85,6% / -85,6% | 83 | -5,53 |
| ordine lontano di A | 0,929 | 0,820 | -18,7% | -18,4% / -18,0% | -41,5% / -36,9% | 99 | +0,07 |
| ordine lontano di B | 1,787 | 0,999 | -19,1% | -19,1% / -18,8% | -22,8% / -19,2% | 95 | +0,83 |

### Controllo 1: ordine qualunque lontano
| conto | anno | entrate | netto del conto (composto) | netto per entrata | lordo | spese | funding | vinte | durata media (min) | obiettivo / a mercato / stop / tempo / ultimo | peggiore entrata |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ordine lontano di A | 2021-2024 | 25701 | -7,1% | +0,022% | +0,086% | -0,064% | -0,000% | 68% | 32,9 | 13062 / 460 / 1532 / 10647 / 0 | -10,3% |
| ordine lontano di A | 2021 | 8236 | +12,9% | +0,104% | +0,167% | -0,061% | -0,003% | 70% | 29,8 | 4758 / 97 / 539 / 2842 / 0 | -10,3% |
| ordine lontano di A | 2022 | 5028 | -0,5% | +0,015% | +0,080% | -0,067% | +0,002% | 63% | 37,8 | 2254 / 99 / 141 / 2534 / 0 | -10,1% |
| ordine lontano di A | 2023 | 6662 | +8,1% | +0,101% | +0,168% | -0,067% | +0,001% | 69% | 35,5 | 2954 / 192 / 383 / 3133 / 0 | -10,1% |
| ordine lontano di A | 2024 | 5775 | -23,5% | -0,180% | -0,117% | -0,063% | -0,001% | 66% | 30,2 | 3096 / 72 / 469 / 2138 / 0 | -10,1% |
| ordine lontano di B | 2021-2024 | 6754 | +78,7% | +0,497% | +0,564% | -0,067% | +0,000% | 72% | 30,2 | 3037 / 56 / 1077 / 2584 / 0 | -10,1% |
| ordine lontano di B | 2021 | 1925 | +22,3% | +0,588% | +0,650% | -0,059% | -0,002% | 74% | 21,1 | 1147 / 19 / 374 / 385 / 0 | -10,1% |
| ordine lontano di B | 2022 | 948 | +12,6% | +0,632% | +0,701% | -0,072% | +0,003% | 70% | 38,9 | 331 / 8 / 90 / 519 / 0 | -10,1% |
| ordine lontano di B | 2023 | 1862 | +22,6% | +0,613% | +0,684% | -0,073% | +0,003% | 75% | 37,7 | 606 / 17 / 250 / 989 / 0 | -10,1% |
| ordine lontano di B | 2024 | 2019 | +5,9% | +0,240% | +0,307% | -0,066% | -0,001% | 70% | 27,9 | 953 / 12 / 363 / 691 / 0 | -10,1% |

Netto per entrata: A -0,218% contro +0,022% del suo controllo; B -0,269% contro +0,497%. Secondo la regola scritta prima: l'aggancio all'indice non è dimostrato. L'ordine lontano di B chiude con conto finale 1,79: è un **controllo**, non una variante, non ha esame e non è una candidata.

### Controllo 2: coda del libro (passaggio di almeno 0,10%)
| conto | anno | entrate | netto del conto (composto) | netto per entrata | lordo | spese | funding | vinte | durata media (min) | obiettivo / a mercato / stop / tempo / ultimo | peggiore entrata |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A con coda 0,10% | 2021-2024 | 24465 | -86,8% | -0,400% | -0,339% | -0,061% | +0,000% | 51% | 1,9 | 13983 / 9921 / 437 / 124 / 0 | -10,1% |
| A con coda 0,10% | 2021 | 7256 | -45,8% | -0,414% | -0,351% | -0,063% | +0,000% | 46% | 1,5 | 3862 / 3294 / 85 / 15 / 0 | -10,1% |
| A con coda 0,10% | 2022 | 5185 | -25,1% | -0,274% | -0,215% | -0,059% | +0,000% | 51% | 2,4 | 3206 / 1911 / 28 / 40 / 0 | -10,1% |
| A con coda 0,10% | 2023 | 6537 | -52,0% | -0,530% | -0,470% | -0,060% | +0,000% | 54% | 2,3 | 3905 / 2337 / 243 / 52 / 0 | -10,1% |
| A con coda 0,10% | 2024 | 5487 | -32,2% | -0,345% | -0,283% | -0,062% | +0,000% | 52% | 1,5 | 3010 / 2379 / 81 / 17 / 0 | -10,1% |
| B con coda 0,10% | 2021-2024 | 7194 | -46,6% | -0,407% | -0,354% | -0,057% | +0,003% | 58% | 2,9 | 4757 / 1927 / 404 / 106 / 0 | -10,1% |
| B con coda 0,10% | 2021 | 1993 | -16,6% | -0,444% | -0,392% | -0,054% | +0,002% | 55% | 2,3 | 1425 / 456 / 97 / 15 / 0 | -10,1% |
| B con coda 0,10% | 2022 | 1119 | -4,5% | -0,204% | -0,151% | -0,055% | +0,002% | 55% | 4,5 | 780 / 284 / 28 / 27 / 0 | -10,1% |
| B con coda 0,10% | 2023 | 2040 | -29,8% | -0,801% | -0,750% | -0,057% | +0,006% | 56% | 3,6 | 1327 / 490 / 177 / 46 / 0 | -10,1% |
| B con coda 0,10% | 2024 | 2042 | -4,4% | -0,089% | -0,030% | -0,060% | +0,001% | 64% | 2,1 | 1225 / 697 / 102 / 18 / 0 | -10,1% |
| C con coda 0,10% | 2021-2024 | 21353 | -85,6% | -0,452% | -0,385% | -0,067% | +0,000% | 40% | 1,3 | 9714 / 11449 / 183 / 7 / 0 | -14,9% |
| C con coda 0,10% | 2021 | 8118 | -58,7% | -0,542% | -0,475% | -0,067% | +0,000% | 35% | 1,4 | 3720 / 4332 / 61 / 5 / 0 | -10,1% |
| C con coda 0,10% | 2022 | 4666 | -29,6% | -0,374% | -0,301% | -0,074% | -0,000% | 44% | 1,2 | 1519 / 3103 / 43 / 1 / 0 | -14,9% |
| C con coda 0,10% | 2023 | 3840 | -28,5% | -0,435% | -0,368% | -0,067% | -0,000% | 46% | 1,3 | 1792 / 1999 / 48 / 1 / 0 | -10,1% |
| C con coda 0,10% | 2024 | 4729 | -30,8% | -0,387% | -0,325% | -0,062% | +0,000% | 41% | 1,3 | 2683 / 2015 / 31 / 0 / 0 | -10,1% |

Netto non positivo in tutti e tre; nessuna variante aveva passato l'esame.

### Controllo 3 e punto 13: ore con più di 20 monete
| variante | anno | entrate in ore con più di 20 monete | netto per entrata lì | altrove | somma sul conto lì | altrove |
|---|---|---|---|---|---|---|
| A | 2021-2024 | 12755 | -0,594% | +0,124% | -151,5% | +34,7% |
| A | 2021 | 3097 | -0,679% | +0,049% | -42,0% | +4,9% |
| A | 2022 | 2514 | -0,416% | +0,115% | -20,9% | +7,4% |
| A | 2023 | 4098 | -0,787% | +0,305% | -64,5% | +18,3% |
| A | 2024 | 3046 | -0,394% | +0,074% | -24,0% | +4,2% |
| B | 2021-2024 | 4473 | -0,787% | +0,493% | -70,4% | +30,0% |
| B | 2021 | 1193 | -0,705% | +0,285% | -16,8% | +5,1% |
| B | 2022 | 431 | -0,658% | +0,267% | -5,7% | +4,1% |
| B | 2023 | 1343 | -1,489% | +0,837% | -40,0% | +13,2% |
| B | 2024 | 1506 | -0,262% | +0,640% | -7,9% | +7,7% |
| C | 2021-2024 | 5079 | -0,532% | -0,229% | -54,0% | -85,2% |
| C | 2021 | 1483 | -0,522% | -0,338% | -15,5% | -51,2% |
| C | 2022 | 1303 | -0,344% | -0,193% | -9,0% | -15,0% |
| C | 2023 | 935 | -0,787% | -0,145% | -14,7% | -9,6% |
| C | 2024 | 1358 | -0,547% | -0,122% | -14,9% | -9,4% |

È una descrizione a posteriori: quali ore avranno molte monete non si sa al momento dell'entrata, e non è una regola provata.

### Punti 9, 12 e indice tra entrata e uscita
| conto | scarto oltre 20%: entrate, somma sul conto | senza funding: entrate, netto per entrata, somma sul conto | indice tra entrata e uscita (media / mediana, nel verso della posizione) | errore del netto per entrata (blocchi di una settimana) |
|---|---|---|---|---|
| A (acquisto 2%) | 0, +0,00% | 208, +0,004%, +0,02% | -2,07% / -1,80% | 0,058% |
| B (acquisto 4%) | 0, +0,00% | 52, -0,300%, -0,31% | -3,84% / -3,49% | 0,164% |
| C (vendita 2%) | 1, -0,20% | 171, -0,290%, -0,99% | -2,22% / -1,97% | 0,023% |
| A con coda 0,10% | 0, +0,00% | 187, -0,230%, -0,86% | -2,22% / -1,92% | 0,067% |
| B con coda 0,10% | 0, +0,00% | 49, -0,263%, -0,26% | -3,94% / -3,58% | 0,172% |
| C con coda 0,10% | 1, -0,20% | 158, -0,417%, -1,32% | -2,38% / -2,10% | 0,026% |
| ordine lontano di A | 1, -0,20% | 193, +0,485%, +1,87% | -2,04% / -1,17% | 0,110% |
| ordine lontano di B | 1, -0,20% | 47, +1,100%, +1,03% | -3,27% / -2,20% | 0,302% |

## Variante migliore e sua sensibilità alle varianti vicine
La meno peggio è **B**: conto finale 0,642, t -1,57. Non è promettente. Da A (2%) a B (4%) il netto per entrata non migliora (-0,218% contro -0,269%, errori 0,058% e 0,164%: pari), contrariamente a quanto le regole si aspettavano dal meccanismo. La coda di 0,10% peggiora tutte.

## Anomalie e possibili errori di motore o dati
1. **Obiettivo già superato all'apertura (punto 5): molto più frequente del previsto.** A 39% delle uscite, B 26%, C 51%. L'indice si muove verso il contratto (per A in media -2,07% fra entrata e uscita) e il livello dell'obiettivo finisce sotto il mercato. Si è eseguito al livello, come scritto: nella realtà un ordine spostato lì si riempirebbe vicino all'apertura, a noi più favorevole. **Quanto cambia non l'ho misurato** (sarebbe un calcolo non dichiarato). Non so quindi se il segno di A, B, C dipende da questa lettura; il controllo lontano, con obiettivo fermo, ne è molto meno toccato, quindi anche il confronto del controllo 1 ne risente.
2. Nessuna uscita in ritardo per minuti mancanti, nessuna su «ultimo prezzo»: moneta sparita, rinata e fine periodo non pesano.
3. Perdita peggiore di una singola entrata: -14,9% in vendita (salto oltre lo stop).
4. Lo scarto oltre il 20% tocca al più un'entrata per conto.
5. Nessun errore trovato in motore o caricatori (la prova non li usa per i minuti). Restano le voci già note del backlog sulle candele orarie locali, che qui non entrano.

## Limiti
Quelli scritti nelle regole (ordine spostato senza ritardo né rifiuti, candele di 1 minuto senza libro, ordine minimo su un conto piccolo).

## Varianti non previste che proporrei (non eseguite)
Nessuna variante di strategia. Solo, se la sessione o il revisore lo ritengono utile per capire l'esito, una **misura di lettura**: le stesse A e B con l'obiettivo già superato eseguito all'apertura del minuto. Va deciso sapendo che i risultati sono già stati visti: non può diventare il verdetto di questa prova.

## Domande aperte
1. Vuoi che si misuri quanto pesa il punto 5 (obiettivo già superato eseguito al livello invece che all'apertura)? Non l'ho fatto.

## Letture delle regole che ho dovuto scegliere (oltre ai 13 punti)
* Coda: minimo <= P x (1 - 0,001) e, in vendita, massimo >= P x (1 + 0,001); all'obiettivo lo stesso.
* «Già superato all'apertura»: apertura uguale o oltre il livello.
* Stop nel minuto d'entrata: sempre al livello di stop.
* «Più di 20 monete nella stessa ora»: monete diverse entrate nella stessa ora di orologio, dello stesso conto.
* Indice tra entrata e uscita: chiusura del minuto prima dell'entrata contro quella del minuto prima dell'uscita.
* Funding sul prezzo d'apertura del contratto al minuto del regolamento; «senza funding» = nel giorno d'entrata i file non hanno regolamenti per la moneta; scarto oltre 20% = mediana del giorno d'entrata sulle chiusure orarie.
* Peggiore ora: valore minimo dell'ora contro l'ultimo minuto dell'ora prima, tutti e due ai prezzi peggiori. Discesa ai minimi: minimo del giorno contro il massimo precedente delle chiusure.
* Candele piatte senza scambi dopo la rimozione di una moneta: trattate come dati (ultimo prezzo). Moneta rinata: i dati di una posizione finiscono al giorno della rinascita.
* Anni del conto: giorni solari composti; l'esame usa le settimane dal 4 gennaio 2021 al 29 dicembre 2024.

## Misura di lettura fatta dalla sessione principale (29 dicembre 2026, 23:45 UTC, dopo il risultato)
Risponde alla domanda aperta. Regola scritta prima di calcolarla in fondo a `TRECENTOUNDICESIMA.md`; codice `trecentoundicesima_lettura.py`; numeri in `risultati_trecentoundicesima/lettura_apertura.json`.
Stesse operazioni e stessi minuti; le uscite «obiettivo già superato» passano dal livello all'apertura del minuto.

| | uscite cambiate | netto per entrata, prima → dopo | 2021 / 2022 / 2023 / 2024, % | t robusto | probabilità |
|---|---|---|---|---|---|
| A | 10.451 | −0,218% → −0,146% | −20,2 / −6,6 / −33,9 / −11,7 | −2,62 | 0,00 |
| B | 1.985 | −0,269% → −0,187% | −8,6 / +0,1 / −23,3 / +3,5 | −1,12 | 0,09 |
| C | 12.092 | −0,294% → −0,169% | −35,7 / −5,4 / −13,8 / −15,1 | −4,47 | 0,00 |

**Il no è confermato e non dipende da quella scelta.** Il punto 5 pesava fra 0,07 e 0,13 punti per entrata, non abbastanza per cambiare segno.
Il controllo lontano di B (4% sotto la chiusura del minuto prima) è positivo in tutti e quattro gli anni (+22,3 / +12,6 / +22,6 / +5,9%), ma con uno Sharpe di 0,83 su quattro anni il t semplice è circa 1,7, lontano da 3, e un'ora sola toglie il 19% al conto. È della stessa famiglia della scheda I-016 e della prova 305: non è una candidata e non si apre una prova nuova per lui.
