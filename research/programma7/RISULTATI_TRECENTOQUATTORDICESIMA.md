# Prova 314: ordine in attesa sulla moneta che si stacca dalle sue simili (30 dicembre 2026)

## Riepilogo
Periodo di sviluppo 2021-2024, esame in vigore (netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80 sulla sola serie).

| Variante | Entrate | Netto quattro anni | 2021 / 2022 / 2023 / 2024 (conto) | Sharpe | t robusto | Probabilità | Discesa ai minimi | Esito |
|---|---|---|---|---|---|---|---|---|
| A (simili, 7%) | 2954 | +33,2% | +9,6% / +3,9% / +4,6% / +11,9% | 1,26 | 2,59 | 0,985 | 10,7% | non promettente |
| B (simili, 10%) | 1263 | +53,1% | +13,7% / +3,7% / +10,8% / +17,2% | 2,06 | 3,96 | 1,000 | 6,7% | **promettente** |
| C (Bitcoin, 10%) | 2549 | +76,0% | +9,7% / +5,6% / +11,8% / +36,0% | 1,17 | 2,36 | 0,992 | 15,7% | non promettente |

* **Solo la B passa l'esame.** A e C hanno netto e ogni anno positivi, ma t robusto sotto 3.
* La credibilità la valuta backtest-auditor; il 2025-2026 non è stato aperto.

## La prova come è scritta (citata) e scala di tempo
Regole: `research/programma7/TRECENTOQUATTORDICESIMA.md`, commit `722200a` (prima stesura `0a7198f`). Scala di tempo: 1 minuto.

> **Il riferimento e l'ordine (tutto con dati di minuti già chiusi)**
> * Indice `I`: **varianti A e B** (le simili) `I(m) = I(m−1) × (1 + mediana dei rendimenti di un minuto delle monete dell'universo)`, con almeno 50 monete con il dato (altrimenti `I` resta fermo e il minuto non è valido); **variante C** `I` = prezzo del Bitcoin.
> * `R(m)` = media di `chiusura/I` della moneta nei minuti da `m−60` a `m−1` (almeno 50 validi, altrimenti niente ordine).
> * Livello del minuto `m`: `P = R(m) × I(m−1) × (1 − k)`. **A**: mediana, `k = 7%`. **B**: mediana, `k = 10%`. **C**: Bitcoin, `k = 10%`.
> * L'ordine si aggiorna all'inizio di ogni minuto. Se la chiusura di `m−1` è già a `P` o sotto, nel minuto `m` non c'è ordine. Se manca la candela di `m−1`, niente ordine.
> * **Riempito** se il minimo del minuto va **sotto** `P` (toccarlo non basta), sempre al prezzo `P`. Una caduta del mercato dentro lo stesso minuto può riempirlo: è voluto, succederebbe davvero.
> * Dopo un'entrata, nessun ordine sulla stessa moneta per **24 ore**. Chi esce dall'universo del giorno perde l'ordine; la posizione segue le sue uscite.
> **Uscita**
> * **Obiettivo**: vendita limite a `G = P × (1 + k/2)`, fisso, non segue il mercato. Riempita se il massimo va **sopra** `G`.
> * **Stop** a mercato a `P × (1 − k)`.
> * **Tempo**: a mercato all'apertura del 240° minuto dopo quello d'entrata (4 ore).
> * Nel minuto d'entrata: l'obiettivo non vale; lo stop vale se il minimo è al livello o sotto.
> * Nei minuti dopo, in quest'ordine: (1) apertura a stop o peggio: uscita all'apertura; (2) apertura a `G` o sopra: uscita all'apertura con spese a mercato e scarto; (3) minimo allo stop o sotto: uscita allo stop (anche se nello stesso minuto passa `G`); (4) massimo sopra `G`: uscita a `G`.
> * Minuti mancanti: niente uscite; al primo disponibile valgono le regole sopra, e il tempo scaduto chiude all'apertura. Moneta senza più dati: ultima chiusura. Il 31 dicembre 2024 si chiude tutto, a mercato.
> **Quota, posti, perdita peggiore**
> * **2% del valore del conto** per ordine (valore alle 00:00 UTC del giorno), ordini su tutte le 100 monete. Con **25** posizioni aperte si tolgono tutti gli ordini dal minuto dopo e si rimettono quando tornano meno di 25. I riempimenti dello stesso minuto contano **tutti** (non si fa in tempo ad annullare): nessuna scelta a posteriori.
> * Esposizione normale fino al 50%; nel caso estremo (100 riempimenti nello stesso minuto) 200%, con perdita allo stop di circa 14% (A) e 20% (B, C) più spese; un salto può superarla e il limite teorico è il 200% (leva 2).
> * Si misura il valore del conto a ogni minuto con **tutte le posizioni al loro minimo** (chi esce, al prezzo d'uscita): minimo del conto, peggiore minuto, peggiore giorno, discesa massima, massimo di posizioni insieme, minuti con più di 25.
> **Costi**
> Entrata e obiettivo limite 0,02%; stop, tempo, apertura oltre l'obiettivo e chiusure forzate 0,05% più scarto 0,01% (ETH, SOL) o 0,02% (altre); funding vero a ogni regolamento dalla fine del minuto d'entrata all'uscita compresa; dove manca, zero e contato.
> **Controlli (scritti prima, non sono varianti)**
> 1. **Ordine non agganciato** (`I` sempre uguale a 1: `P` = media dei prezzi dei 60 minuti × (1 − k)), tutto il resto uguale. Se la variante non fa meglio nel netto medio per entrata (quattro anni e per anno), si scrive che **l'aggancio non aggiunge niente**.
> 2. **Coda del libro**: riempito solo se il minimo passa `P` di almeno 0,10% (e l'obiettivo solo se il massimo passa `G` di almeno 0,10%). Se la variante che passa l'esame qui ha netto non positivo, non va avanti senza il parere del revisore.
> 3. **Ritardo di un minuto**: `P` calcolato con i dati fino a `m−2` (un bot lento). Si riporta il netto; se diventa non positivo si scrive che il guadagno dipende dalla velocità e decide il revisore.

Le 14 chiusure scritte prima del calcolo sono in fondo allo stesso file (sezione «Chiuso prima del calcolo») e sono applicate tutte.

## Implementazione
* `research/programma7/trecentoquattordicesima.py` (non ancora committato): `scarico`, poi `conti`, poi `lettura`. Nessun numero a caso, quindi nessun seme.
* Risultati in `research/programma7/risultati_trecentoquattordicesima/`: `conti.json`, `esame.json`, `lettura.json`, `settimane_A/B/C.csv.gz`, `giorni_A/B/C.csv.gz`, `operazioni_*.csv.gz` (varianti e controlli), `impronte.json.gz`.
* Il registro delle varianti riporta il commit `722200a` (le regole); il codice va committato insieme ai risultati. Dopo la registrazione ho aggiunto `lettura` (numeri descrittivi) e la colonna `giorno` in testa ai file delle operazioni (serve al controllo del periodo chiuso): i conti non sono cambiati.
* Controlli: entrate identiche ai conteggi della verifica; la somma delle operazioni torna con il conto finale; 170 operazioni per variante (150 a caso, le 10 migliori e le 10 peggiori) ricalcolate con un ciclo scritto a parte su uscita, prezzo, funding e condizioni d'entrata: 510 su 510 uguali (usa la stessa copia dei minuti); distanza minima fra due entrate sulla stessa moneta 1440 minuti; `tests/test_vault.py`, `test_prove_indipendenti.py`, `test_paper_dopo_il_periodo_chiuso.py`: 53 superati.

## Varianti provate
Tre, tutte riportate: A, B, C. Registro `research/trials/trecentoquattordicesima.csv`. I controlli non sono varianti. Nessuna variante in più.

## Risultati
Le percentuali «sul conto» sono in parti del valore del conto a inizio periodo. La probabilità e il t anno per anno sono solo descrittivi: il verdetto usa la colonna dei quattro anni.

### A (mediana delle simili, 7%)
| | 2021 | 2022 | 2023 | 2024 | Quattro anni |
|---|---|---|---|---|---|
| Entrate | 982 | 353 | 684 | 935 | 2954 |
| Netto sul conto (composto) | +9,58% | +3,88% | +4,61% | +11,86% | +33,19% |
| Netto dell'esame (media settimanale x 52) | +9,28% | +3,84% | +4,80% | +11,48% | +7,35% l'anno |
| Lordo | +10,79% | +4,27% | +5,26% | +13,05% | +36,99% |
| Spese e scarto | -1,19% | -0,42% | -0,83% | -1,18% | -4,01% |
| Funding (pagato -, incassato +) | -0,02% | +0,03% | +0,18% | -0,00% | +0,21% |
| t robusto | 2,44 | 1,49 | 0,64 | 1,58 | **2,59** |
| Probabilità che non sia fortuna | 0,980 | 0,906 | 0,716 | 0,916 | **0,985** |
| Netto medio per entrata | +0,473% | +0,543% | +0,351% | +0,617% | +0,499% |
| Lordo / spese per entrata | +0,53% / 0,057% | +0,60% / 0,059% | +0,40% / 0,058% | +0,68% / 0,060% | +0,55% / 0,058% |
| Durata media (minuti) | 14,5 | 37,8 | 24,9 | 18,1 | 20,8 |
| Quota vinte | 70,1% | 69,4% | 68,4% | 70,5% | 69,7% |
| Vincita / perdita media | +3,60% / -6,85% | +3,47% / -6,10% | +3,50% / -6,47% | +3,65% / -6,62% | +3,58% / -6,60% |
| Uscite: obiettivo | 625 | 214 | 428 | 552 | 1819 |
| Uscite: obiettivo a mercato | 58 | 19 | 30 | 99 | 206 |
| Uscite: stop | 277 | 87 | 190 | 252 | 806 |
| Uscite: tempo | 22 | 33 | 36 | 32 | 123 |
| Peggiore entrata (sul suo valore) | -7,20% | -7,09% | -7,11% | -7,14% | -7,20% |
| Peggiore giorno del conto | -2,48% | -1,42% | -4,22% | -4,02% | -4,22% |
| Discesa più grande ai prezzi peggiori | 5,13% | 3,63% | 10,74% | 7,88% | 10,74% |

Verdetto: **NON PROMETTENTE: t robusto 2.59 sotto 3**. Conto finale 1,332 (da 1); Sharpe su 52 settimane 1,26, netto medio annuo +7,35%, discesa alle chiusure di settimana 6,61%. Giorni fuori dalle settimane: 2021-01-01 -0,24%, 2021-01-02 -0,00%, 2021-01-03 +0,21% (gli altri zero).

### B (mediana delle simili, 10%)
| | 2021 | 2022 | 2023 | 2024 | Quattro anni |
|---|---|---|---|---|---|
| Entrate | 456 | 144 | 256 | 407 | 1263 |
| Netto sul conto (composto) | +13,73% | +3,69% | +10,78% | +17,21% | +53,13% |
| Netto dell'esame (media settimanale x 52) | +12,78% | +3,64% | +10,33% | +16,24% | +10,75% l'anno |
| Lordo | +14,27% | +3,84% | +10,94% | +17,70% | +54,67% |
| Spese e scarto | -0,57% | -0,16% | -0,29% | -0,49% | -1,74% |
| Funding (pagato -, incassato +) | +0,03% | +0,01% | +0,13% | +0,00% | +0,21% |
| t robusto | 2,64 | 2,54 | 2,24 | 1,97 | **3,96** |
| Probabilità che non sia fortuna | 0,999 | 1,000 | 0,999 | 0,998 | **1,000** |
| Netto medio per entrata | +1,420% | +1,265% | +2,016% | +1,981% | +1,704% |
| Lordo / spese per entrata | +1,47% / 0,058% | +1,32% / 0,056% | +2,05% / 0,055% | +2,04% / 0,057% | +1,75% / 0,057% |
| Durata media (minuti) | 8,4 | 30,7 | 26,2 | 17,7 | 17,5 |
| Quota vinte | 73,7% | 75,0% | 78,5% | 77,9% | 76,2% |
| Vincita / perdita media | +5,43% / -9,82% | +4,78% / -9,30% | +4,99% / -8,85% | +5,18% / -9,28% | +5,18% / -9,42% |
| Uscite: obiettivo | 286 | 97 | 176 | 269 | 828 |
| Uscite: obiettivo a mercato | 50 | 5 | 17 | 42 | 114 |
| Uscite: stop | 115 | 32 | 45 | 78 | 270 |
| Uscite: tempo | 5 | 10 | 18 | 18 | 51 |
| Peggiore entrata (sul suo valore) | -10,21% | -10,09% | -10,08% | -10,09% | -10,21% |
| Peggiore giorno del conto | -1,70% | -0,40% | -1,78% | -2,49% | -2,49% |
| Discesa più grande ai prezzi peggiori | 5,03% | 3,65% | 5,72% | 6,73% | 6,73% |

Verdetto: **PROMETTENTE**. Conto finale 1,531 (da 1); Sharpe su 52 settimane 2,06, netto medio annuo +10,75%, discesa alle chiusure di settimana 2,41%. Giorni fuori dalle settimane: 2021-01-02 +0,10%, 2021-01-03 +0,10% (gli altri zero).

### C (Bitcoin, 10%)
| | 2021 | 2022 | 2023 | 2024 | Quattro anni |
|---|---|---|---|---|---|
| Entrate | 988 | 255 | 470 | 836 | 2549 |
| Netto sul conto (composto) | +9,68% | +5,56% | +11,78% | +36,01% | +76,03% |
| Netto dell'esame (media settimanale x 52) | +10,24% | +5,50% | +11,42% | +32,58% | +14,94% l'anno |
| Lordo | +11,02% | +5,84% | +12,21% | +37,09% | +79,56% |
| Spese e scarto | -1,23% | -0,29% | -0,57% | -1,08% | -3,61% |
| Funding (pagato -, incassato +) | -0,10% | +0,02% | +0,14% | +0,01% | +0,09% |
| t robusto | 0,69 | 1,40 | 1,37 | 1,85 | **2,36** |
| Probabilità che non sia fortuna | 0,736 | 0,924 | 0,847 | 0,985 | **0,992** |
| Netto medio per entrata | +0,530% | +1,072% | +1,225% | +1,919% | +1,168% |
| Lordo / spese per entrata | +0,59% / 0,057% | +1,13% / 0,056% | +1,27% / 0,057% | +1,97% / 0,056% | +1,22% / 0,056% |
| Durata media (minuti) | 27,5 | 38,8 | 35,9 | 28,5 | 30,5 |
| Quota vinte | 68,7% | 72,2% | 74,3% | 78,9% | 73,4% |
| Vincita / perdita media | +4,88% / -9,04% | +4,84% / -8,68% | +4,78% / -9,02% | +4,97% / -9,51% | +4,89% / -9,12% |
| Uscite: obiettivo | 634 | 168 | 303 | 571 | 1676 |
| Uscite: obiettivo a mercato | 19 | 4 | 17 | 57 | 97 |
| Uscite: stop | 268 | 59 | 103 | 159 | 589 |
| Uscite: tempo | 67 | 24 | 47 | 49 | 187 |
| Peggiore entrata (sul suo valore) | -10,21% | -10,09% | -10,09% | -10,09% | -10,21% |
| Peggiore giorno del conto | -8,31% | -1,78% | -6,09% | -6,81% | -8,31% |
| Discesa più grande ai prezzi peggiori | 15,66% | 7,28% | 13,87% | 15,70% | 15,70% |

Verdetto: **NON PROMETTENTE: t robusto 2.36 sotto 3**. Conto finale 1,760 (da 1); Sharpe su 52 settimane 1,17, netto medio annuo +14,94%, discesa alle chiusure di settimana 11,52%. Giorni fuori dalle settimane: 2021-01-02 +0,10% (gli altri zero).

### Conto ai prezzi peggiori
| | A | B | C |
|---|---|---|---|
| Valore più basso del conto (da 1) | 0,995 (2021-01-02 21:00) | 0,999 (2021-01-02 19:47) | 0,993 (2021-10-27 08:10) |
| Peggiore minuto | -7,24% (2023-11-09 16:12) | -5,33% (2024-04-12 18:35) | -10,10% (2024-12-09 21:04) |
| Peggiore giorno (chiusure) | -4,22% (2023-11-09) | -2,49% (2024-01-03) | -8,31% (2021-09-07) |
| Peggiore momento dentro il giorno, dalle 00:00 | -8,53% (2023-11-09 16:13) | -5,59% (2023-11-09 16:13) | -15,70% (2024-12-09 21:05) |
| Discesa massima | 10,74% (2023-11-09 16:13) | 6,73% (2024-02-28 17:32) | 15,70% (2024-12-09 21:05) |
| Massimo di posizioni insieme (durante / fine minuto) | 75 / 57 | 59 / 56 | 86 / 84 |
| Minuti con più di 25 (durante / fine minuto) | 48 / 22 | 13 / 6 | 463 / 415 |
| Massimo di riempimenti nello stesso minuto | 71 | 57 | 74 |
| Riempimenti persi per il tetto | 43 | 4 | 636 |

Cinque entrate peggiori (netto sul valore d'entrata):
* A: REEFUSDT 2024-10-28 09:33 -7,09% (conto -0,20%); NEIROETHUSDT 2024-10-29 06:33 -7,09% (conto -0,20%); 1000BONKUSDT 2024-11-13 19:03 -7,09% (conto -0,20%); 1000PEPEUSDT 2024-11-13 19:03 -7,09% (conto -0,20%); RENDERUSDT 2024-12-05 04:18 -7,09% (conto -0,20%)
* B: MEMEUSDT 2024-12-09 21:03 -10,08% (conto -0,31%); BRETTUSDT 2024-12-09 21:03 -10,08% (conto -0,31%); ARKMUSDT 2024-12-09 21:03 -10,08% (conto -0,31%); TRBUSDT 2024-12-09 21:03 -10,08% (conto -0,31%); DOGSUSDT 2024-12-09 21:03 -10,08% (conto -0,31%)
* C: CATIUSDT 2024-12-09 21:02 -10,08% (conto -0,38%); GOATUSDT 2024-12-09 21:02 -10,08% (conto -0,38%); ALGOUSDT 2024-12-09 21:03 -10,08% (conto -0,38%); 1000BONKUSDT 2024-12-09 21:03 -10,08% (conto -0,38%); PEOPLEUSDT 2024-12-09 21:03 -10,08% (conto -0,38%)

### I tre controlli
| Conto | Entrate | 2021 | 2022 | 2023 | 2024 | Quattro anni | Conto finale | Netto dei quattro anni |
|---|---|---|---|---|---|---|---|---|
| A | 2954 | +0,473% | +0,543% | +0,351% | +0,617% | +0,499% | 1,332 | +33,19% |
| A non agganciata | 7100 | +0,386% | +0,812% | +0,234% | -0,354% | +0,237% | 1,317 | +31,66% |
| A coda | 2866 | +0,282% | +0,405% | +0,273% | +0,494% | +0,361% | 1,220 | +22,03% |
| A ritardo | 3920 | +0,275% | +0,685% | +0,026% | +0,275% | +0,267% | 1,203 | +20,31% |
| B | 1263 | +1,420% | +1,265% | +2,016% | +1,981% | +1,704% | 1,531 | +53,13% |
| B e C non agganciate | 3500 | +0,528% | +1,220% | +1,540% | -0,205% | +0,604% | 1,434 | +43,38% |
| B coda | 1232 | +1,318% | +1,331% | +1,896% | +2,014% | +1,657% | 1,498 | +49,82% |
| B ritardo | 1756 | +1,082% | +0,678% | +1,142% | +1,570% | +1,212% | 1,515 | +51,47% |
| C | 2549 | +0,530% | +1,072% | +1,225% | +1,919% | +1,168% | 1,760 | +76,03% |
| C coda | 2515 | +0,567% | +1,051% | +1,113% | +1,867% | +1,142% | 1,723 | +72,32% |
| C ritardo | 2815 | +0,582% | +1,281% | +1,021% | +1,770% | +1,126% | 1,822 | +82,23% |

Le colonne degli anni sono il **netto medio per entrata**. Netto sul conto anno per anno:

| Conto | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| A non agganciata | +21,30% | +19,02% | +5,60% | -13,64% |
| B non agganciata | +12,09% | +9,86% | +23,70% | -5,88% |
| A coda | +5,35% | +2,76% | +3,38% | +9,03% |
| B coda | +12,57% | +3,78% | +9,89% | +16,70% |
| C coda | +10,30% | +5,31% | +10,49% | +34,25% |
| A ritardo | +6,71% | +6,92% | -0,58% | +6,06% |
| B ritardo | +14,41% | +2,51% | +8,29% | +19,26% |
| C ritardo | +11,64% | +7,37% | +10,81% | +37,21% |

* **Ordine non agganciato.** Sui quattro anni A, B e C fanno meglio del controllo nel netto per entrata: non si scrive che l'aggancio non aggiunge niente. Anno per anno però A fa peggio nel 2022, e C nel 2022 e nel 2023 (nel 2021 è quasi uguale). B fa meglio in tutti e quattro gli anni (nel 2022 di poco). I controlli non agganciati perdono sul conto nel 2024.
* **Coda del libro.** B, l'unica che passa, resta con netto positivo (+49,8%): la condizione che chiede il parere del revisore non scatta.
* **Ritardo di un minuto.** Netto positivo per tutte e tre sui quattro anni (B +51,5%): non si scrive che il guadagno dipende dalla velocità. Il netto per entrata però scende (B da +1,70% a +1,21%), la discesa cresce, e A nel 2023 va leggermente sotto zero.

### Quanto pesano le entrate e i giorni più grandi (descrittivo)
| | A | B | C |
|---|---|---|---|
| Netto totale (somma, in parti del conto iniziale) | +33,19% | +53,13% | +76,03% |
| Le 5 entrate migliori (quota del netto) | +1,37% (4,1%) | +1,53% (2,9%) | +1,38% (1,8%) |
| Le 10 entrate migliori (quota del netto) | +2,37% (7,1%) | +2,89% (5,4%) | +2,60% (3,4%) |
| Netto composto senza i 5 giorni migliori | +17,50% (con: +33,19%) | +33,49% (con: +53,13%) | +33,54% (con: +76,03%) |
|   2021 senza quei 5 giorni (con) | +7,40% (+9,58%) | +13,73% (+13,73%) | +9,68% (+9,68%) |
|   2022 senza quei 5 giorni (con) | +3,88% (+3,88%) | +3,69% (+3,69%) | +5,56% (+5,56%) |
|   2023 senza quei 5 giorni (con) | +4,61% (+4,61%) | +7,62% (+10,78%) | +11,78% (+11,78%) |
|   2024 senza quei 5 giorni (con) | +0,68% (+11,86%) | +5,17% (+17,21%) | +3,18% (+36,01%) |
| Ore con più di 20 entrate: entrate, netto, netto per entrata | 1515, -10,15%, -0,297% | 710, +15,23%, +0,807% | 1853, +29,97%, +0,573% |
| Altre ore: entrate, netto, netto per entrata | 1439, +43,34%, +1,337% | 553, +37,91%, +2,856% | 696, +46,06%, +2,753% |
| I 5 giorni migliori | 2024-08-05 +3,5%, 2024-03-03 +2,7%, 2024-06-07 +2,2%, 2024-04-13 +2,2%, 2021-11-10 +2,0% | 2024-04-12 +4,1%, 2023-11-09 +2,9%, 2024-06-07 +2,4%, 2024-03-05 +2,3%, 2024-04-13 +2,2% | 2024-08-05 +6,7%, 2024-04-13 +6,4%, 2024-04-12 +5,6%, 2024-03-03 +4,9%, 2024-06-07 +4,8% |
| Entrate senza funding: numero, netto, netto per entrata | 19, -0,028%, -0,004% | 11, +0,206%, +0,857% | 15, -0,069%, -0,055% |
| Uscite sopra l'obiettivo all'apertura: casi (tutti al minuto dopo l'entrata) | 206 | 114 | 97 |
| Parte del netto che viene dal prezzo sopra l'obiettivo | +7,69% (23%) | +6,66% (13%) | +4,14% (5%) |
| Giorni con entrate / monete diverse | 554 / 270 | 258 / 240 | 288 / 268 |

## Variante migliore e sensibilità
B: unica con t da 3. Le vicine: A (stesso riferimento, 7%) ha t 2,59; C (stesso 10%, riferimento Bitcoin) ha t 2,36, netto più alto ma discesa più che doppia. Il segno è positivo ovunque, la solidità cambia molto passando dal 10% al 7% e dalle simili al Bitcoin. Se si apre il periodo chiuso, secondo la regola scritta apre la B.

## Anomalie e possibili errori di motore o dati
1. **Uscite all'apertura sopra l'obiettivo** (regola 2 delle uscite, applicata come è scritta): avvengono tutte nel minuto subito dopo l'entrata, cioè il prezzo è rimbalzato sopra l'obiettivo dentro il minuto d'entrata, dove l'obiettivo non vale. In B portano +6,66% di guadagno **oltre il prezzo dell'obiettivo**, 13% del netto (A 23%, C 5%). Un ordine limite di vendita messo subito dopo il riempimento sarebbe eseguito a `G`, non meglio: rispetto a un bot che mette subito l’ordine di vendita la regola è quindi favorevole. Da far guardare al revisore.
2. **Funding mancante** nell'archivio in casa (ICPUSDT, TLMUSDT, BNXUSDT soprattutto): contato a zero; l'effetto sulle entrate toccate è nella tabella sopra.
3. **Concentrazione nel 2024**: senza i 5 giorni migliori dei quattro anni il 2024 di B scende da +17,2% a +5,2%, quello di C da +36,0% a +3,2%.
4. **Riempimenti in massa**: fino a 57 ordini di B nello stesso minuto (59 posizioni insieme). Il modello riempie tutti al prezzo dell'ordine appena il minimo passa sotto; a candele di un minuto non si vede quanta quantità ci fosse.
5. Le ore affollate rendono meno per entrata delle altre; in A il loro netto è negativo.
6. Dati: 5706 file mese-moneta con impronta verificata (senza impronta 0), 1 file mensile mancante (RNDRUSDT 2024-08), 189 giorni presi dai file giornalieri, indice sempre valido, nessun minuto del Bitcoin mancante. Nessun errore trovato nel caricatore.

## Varianti non previste che proporrei (non eseguite)
Nessuna variante nuova. Propongo al revisore un solo controllo, da scrivere prima: uscita a `G` invece che all'apertura quando l'apertura è sopra `G` (il netto si ricava dai file delle operazioni, ma cambierebbe anche il tetto di poco).

## Domande aperte
1. «L'uscita all'apertura sopra l'obiettivo è la regola scritta, ma nella realtà un ordine limite già messo sarebbe eseguito all'obiettivo: il revisore la accetta, o vuole il netto con uscita a `G` accanto?» Proposta: chiedere il netto con uscita a `G` come controllo, senza cambiare il verdetto.
2. «Si passa la B a backtest-auditor?» Proposta: sì (è promettente secondo l'esame scritto prima).

## Letture delle regole che ho dovuto scegliere
Oltre alle 14 chiusure e alle letture della verifica:
* «Netto dell'esame» per anno è la media delle settimane per 52; il netto sul conto è composto sui giorni.
* Lordo, spese, funding per anno: attribuiti all'anno dell'entrata, divisi per il valore del conto a inizio anno (per questo lordo - spese - funding può differire di poco dal composto).
* Spese = commissioni più scarto. Uscite «stop» comprendono quelle all'apertura oltre lo stop.
* All'apertura del 240° minuto, se il prezzo è già oltre stop o obiettivo, l'uscita è contata come stop o obiettivo a mercato (stesso prezzo e stesse spese).
* «Senza funding» = entrata in un giorno in cui la moneta non ha nessun regolamento nell'archivio.
* Peso delle entrate migliori: in denaro del conto (netto per valore d'entrata), non in percentuale della singola entrata.
