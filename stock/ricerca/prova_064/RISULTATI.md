# Prova 64: fondi tematici nuovi venduti allo scoperto, coperti con l'indice. Risultati (15 dicembre 2026)

## Riepilogo
**Non promettente: nessuna delle 6 varianti passa l'esame** (periodo di sviluppo, 11 aprile 2016 - 31 dicembre 2024). Tutte e 6 battono il paniere dei fondi comprati (la V4 solo con probabilità 0,63, sotto 0,80),
ma ognuna ha almeno un anno solare negativo (sempre il 2020, il rialzo del tema); solo V1 (3,00) e V3 (3,74) hanno il t robusto da 3.
Migliore: **variante 3** (tenuta 126 giorni, copertura QQQ): Sharpe 1,13, t robusto 3,74, probabilità con sconto 0,99, batte il paniere con probabilità 1,00; fallisce solo per il 2020 (-5,1%).
Campione: 137 fondi tenuti (15 usciti dall'elenco), 120 usati nella variante 1.
Il guadagno viene dal calo del tema (2018 +6/+11%, 2022 +3/+23%) e costa un anno di rialzo (2020). Resta sotto QQQ tenuto (Sharpe 0,94, 20% l'anno): la variante 3 rende 7,7%.

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_064/REGOLE.md` (committate al 386da2f secondo il brief; il log di git è bloccato per l'area, non l'ho controllato; `git status` le dà pulite). Cito: «ordine di vendita allo scoperto all'apertura del giorno `S` dopo il primo giorno di prezzo
(`S` = 22 giorni di borsa nelle varianti 1-5; 63 nella 6), copertura **lunga** per lo stesso valore con QQQ (varianti 1, 3-6) o SPY (variante 2), chiusura **all'apertura del giorno `S + H`** ... Ogni posizione vale il **5% del capitale** per gamba (cioè fino a 20 posizioni insieme) ... Il resto del capitale in contanti a `DTB3`.»
Scala di tempo: eventi (una entrata e una uscita per fondo, tenute di 126, 252 o 504 giorni di borsa); conto sui giorni di borsa (252 l'anno). Esame: `prova_001/esame.py`, sconto `prova_018/conto.py`, N = 9 (6 + le famiglie vicine 7, 43, 58; accanto N = 6 e N = 66).
Confronto principale: gli stessi fondi comprati e tenuti (decisione del 15 dicembre), probabilità almeno 0,80.

## Implementazione
`stock/ricerca/prova_064/`: `scarica.py` (elenco con ARCA e BATS, prezzi), `campione.py` (regola sul nome), `prova.py`, `test_prova064_regole.py` (7 test, passano), `VERIFICA.md` (17 letture, scritte prima dei rendimenti; la 17 dopo una corsa di prova con un errore di dati).
Risultati: `risultati/varianti.csv` (6 righe, tutte), `varianti.json`, `rendimenti_giornalieri.csv`, `controllo_dati.md`, `campione_elenco.csv` (elenco intero con lancio, uscita e motivo dello scarto). Non committato (come chiesto). Seme: nessuno (nessun caso).
Dati: Alpaca (elenco attivi e usciti, prezzi aggiustati «all»), QQQ e SPY da `dati/` (Yahoo), DTB3 da `p61_fred_DTB3.csv`. Tutto fino al 31/12/2024. Yahoo con agente «Mozilla/5.0» non è servito (QQQ e SPY erano già in `dati/`).

## Varianti provate
6 (tutte e sole quelle delle regole): V1 H252 QQQ; V2 H252 SPY; V3 H126 QQQ; V4 H504 QQQ; V5 H252 QQQ per beta; V6 H252 QQQ con entrata al giorno 63.
Una corsa di prova con `--prova` (non registrata) ha mostrato un errore di dati (VERIFICA.md 17) ed è stata rifatta dopo l'esclusione; la prima corsa registrata è quella buona. Registro: `stock/ricerca/prova_064/risultati/varianti.csv`.

## Risultati (netto, scarto 0,10%, prestito 3%; 2.197 giorni da aprile 2016, 2.156 per la V6)
| Variante | Fondi | Rend. annuo (composto) | Discesa max | Sharpe | t robusto | Prob. con sconto N=9 | Prob. di battere il paniere | Sharpe paniere | 2018 | 2020 | 2021 | 2022 | Anni negativi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 H252 QQQ | 120 (6 usciti) | 8,7% | -31% | 0,89 | 3,00 | 0,96 | 0,99 | 0,16 | +9,5% | -9,7% | +25,8% | +7,0% | 2017, 2020 |
| V2 H252 SPY | 120 (6) | 4,3% | -46% | 0,46 | 1,27 | 0,61 | 0,80 | 0,16 | +8,4% | -31,1% | +29,4% | +23,4% | 2017, 2020 |
| V3 H126 QQQ | 137 (6) | 7,7% | -20% | 1,13 | 3,74 | 0,99 | 1,00 | -0,07 | +6,2% | -5,1% | +15,6% | +12,8% | 2020 |
| V4 H504 QQQ | 75 (5) | 7,5% | -46% | 0,63 | 1,90 | 0,79 | 0,63 | 0,52 | +11,2% | -25,1% | +36,8% | +5,6% | 2017, 2020 |
| V5 H252 beta | 120 (6) | 5,7% | -41% | 0,63 | 1,88 | 0,79 | 0,92 | 0,16 | +9,3% | -18,5% | +20,2% | +10,1% | 2017, 2020 |
| V6 H252 S63 | 121 (7) | 7,4% | -27% | 0,77 | 2,63 | 0,92 | 0,95 | 0,29 | +7,1% | -2,8% | +18,1% | +2,9% | 2020 |

Settimane efficaci: 387-588 (V3: 553). Anni con almeno 3 posizioni: tutti e 9 in tutte le varianti. Costo di scambio: circa 0,02% del capitale per posizione, 0,15-0,25% l'anno; prestito 1,1-2,3% l'anno del capitale (dentro il netto).
Accanto (non giudicano): scarto 0,20%: Sharpe V1 0,88, V3 1,11; prestito 6%: Sharpe V1 0,70, V3 0,96, V2 0,27, V4 0,45.
Rendimento medio dei fondi nei 252 giorni dall'entrata: +4,1% (mediana +7,4%, 120 fondi; V4: +11,9%, 75 fondi): in media i fondi nuovi non crollano, il guadagno è contro l'indice.
Il paniere tenuto va male nel 2018 (-13%) e nel 2022 (-42%) e bene nel 2020 (+44%): la gamba corta fa il contrario. Fondi per anno di lancio: 2016: 9, 2017: 8, 2018: 13, 2019: 23, 2020: 18, 2021: 27, 2022: 25, 2023: 14.
Usciti prima di S+H: 6 su 120 (5%) in V1; 6 su 137 in V3.
Posti pieni (massimo 20): V1, V2, V5 saltano 17 fondi, V6 16, V4 62 su 137 (variante molto più piccola), V3 nessuno.
Fondi senza prezzo: 92 attivi senza barre fino al 2024 (lanciati dopo o senza dati), 2 usciti su 18 senza prezzi; esclusi 8 simboli riusati e 1 con errore dei dati; 46 nati prima dei dati. Dettaglio in `controllo_dati.md`.

## Variante migliore e sensibilità
V3 (tenuta 126 giorni): sola con t robusto sopra 3 e un solo anno negativo (2020). Vicine: la tenuta 252 (V1) ha lo stesso segno ma Sharpe 0,89 e perde 2017 e 2020; la 504 (V4) peggiora (Sharpe 0,63, discesa -46%, 62 fondi saltati); entrare più tardi (V6) sta nel mezzo.
Lo SPY come copertura (V2) è molto peggio del QQQ (Sharpe 0,46: i fondi tematici salgono con la tecnologia); la copertura per beta (V5) peggiora (0,63). Il risultato non è una cima isolata (V1, V3, V6 hanno lo stesso segno) ma non supera l'esame per il 2020.
Probabilità della V3 con N=66: 0,96.

## Anomalie e possibili errori di motore o dati
* Alpaca parte dal 4 gennaio 2016 e non dal 2015 (le regole dicono 2015): 46 fondi con primo prezzo il 4/1/2016 scartati come nati prima (VERIFICA 1).
* Simboli riusati: Alpaca non tiene la storia; 8 doppi esclusi; BBB escluso per un salto di prezzo di 2.500 volte (barre senza scambi). Altri simboli riusati senza salti non si vedono: la data di lancio di qualche fondo può essere sbagliata.
* Prezzi aggiustati «all»: dividendi dei fondi venduti nel prezzo (pagati dal corto). Fondi usciti senza prezzi: guadagno del corto sottostimato (prudente, come scritto).
* Campione per nome alla lettera = società e SPAC (641 titoli); ho tenuto solo nomi con ETF, Fund, ETN, Exchange-Traded o Portfolio (domanda 1). Il nome «etn» fra gli esclusi tocca anche «Vietnam».
* 2016-2018 hanno pochi fondi (9 lanciati nel 2016); il primo entra ad aprile 2016.
* Nessun errore del motore dell'esame visto.

## Varianti non previste che proporrei (non eseguite)
* Posti pieni: entra appena c'è posto (altra lettura di «finché non c'è posto»), o tetto a 30 posizioni (la V4 salta 62 fondi su 137).
* Uscita del corto se il fondo guadagna oltre una soglia (per esempio +50% dall'entrata): il 2020 è l'unico anno che ferma la V3.
* Tenute di 63 e 189 giorni (126 batte 252 e 504: il guadagno sembra nei primi mesi); da scrivere come prova nuova con N alto.

## Domande aperte
1. Campione: ho aggiunto una regola per riconoscere i fondi (nome con ETF, Fund, ETN, Exchange-Traded, Portfolio). La regola alla lettera, senza filtro, prende 641 titoli, molte società e SPAC. Va bene la mia lettura, o si vuole la lettera (prova nuova)?
2. Data di lancio: i prezzi partono il 4 gennaio 2016 (non 2015): ho spostato il limite all'11 gennaio 2016. Confermato?
3. Posti pieni: «saltati finché non c'è posto» letto come «saltati per sempre»; l'altra lettura (entrare appena c'è posto) cambierebbe V1, V2, V4, V5, V6.
4. N dello sconto: scelto 9 (6 + 7, 43, 58); con 66 la V3 resta a 0,96. Corretto contare così?
5. Il log di git non è leggibile dall'area: il commit 386da2f delle regole non è controllato da me.
