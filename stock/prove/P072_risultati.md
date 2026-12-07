# Prova 72 — risultati

Calcolato da `python -m stock.prove.p072` il 2026-12-07 05:19 UTC con le regole di `P072_vwap_5_minuti.md` (committate prima) e le funzioni delle prove 71, 68 e 68b. Il calendario, le barre al minuto e al giorno (come scambiate, feed «sip») e le azioni societarie da Alpaca (gli archivi della prova 68); DTB3 di FRED dal 1954-01-04 al 2026-12-03 (i contanti al tasso nelle ore senza posizione, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe dell'esame, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 172 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 4 della prova). Il periodo chiuso (dal 1° gennaio 2025) non si è chiesto né usato.

**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):

* **Valgono le ambiguità chiuse della prova 71** (`p071.AMBIGUITA`, scritte per intero in `P071_risultati.md`): le barre al minuto (gli archivi della prova 68, feed «sip», come scambiate, fino al 31 dicembre 2024), sopra, sotto e uguale con la tolleranza di un miliardesimo del prezzo, il giro con due ordini allo stesso prezzo, l'asta di chiusura, il conto con i costi e i costi doppi, i contanti al tasso, l'esame e il periodo chiuso; con «candela da 5 minuti» al posto di «candela da 1 minuto» e «la candela dopo» al posto di «il minuto dopo». Qui solo quello che cambia o che le regole della prova 72 lasciano aperto.
* **Le candele da 5 minuti** sono quelle della prova 68 (`p068.candele_da_minuti`) a blocchi fissi da 5 minuti dall'apertura della seduta del calendario di Alpaca (9:30-9:35, 9:35-9:40, ...: un minuto sta nel blocco (t − apertura) // 5 minuti; solo i minuti con apertura ≤ t < chiusura): 78 candele nei giorni interi, 42 nelle chiusure alle 13:00 (l'ultima 12:55-13:00). Apertura del primo minuto presente, chiusura dell'ultimo, massimo e minimo i più estremi, volume la somma (un volume mancante conta zero); i minuti doppi tengono l'ultimo, quelli con un prezzo mancante o non positivo non contano; un blocco senza minuti non fa candela e nessun giorno si toglie per i blocchi mancanti. `p068.MINUTI` vale 5 solo durante la chiamata (la prova 68 resta con 3, la 71 con 1).
* **Il VWAP** è `p068b.vwap_hlc3` sulle candele da 5 minuti: (massimo + minimo + chiusura)/3 **della candela da 5 minuti** per il suo volume, sommati dalla prima candela della seduta a quella compresa, diviso la somma dei volumi; non il VWAP dei minuti letto ogni 5 minuti (le regole: «sulle candele da 5 minuti»). Se il volume fino lì è zero il VWAP non c'è e la candela non è né sopra né sotto.
* **L'esecuzione** è all'apertura del primo minuto della seduta dopo la candela, cioè l'apertura della candela dopo (il suo primo minuto presente); se il blocco subito dopo non ha minuti, quella della prima candela dopo che c'è. L'ingresso di norma alle 9:35 dalla chiusura della candela 9:30-9:35 contro il VWAP calcolato su di lei; se quella manca, è senza volume o chiude uguale al VWAP, alla prima candela dopo che chiude sopra o sotto (come la 71; si conta). **Una candela senza un minuto dopo nella seduta** (la 15:55-16:00, la 12:55-13:00 nelle chiusure anticipate, o una prima se mancano gli ultimi blocchi) non fa né ingressi né giri (le regole: «un giro segnato dall'ultima candela prima della chiusura non si fa»; si conta).
* **I dati completi** sono lo stesso controllo della prova 71, **sui minuti** (le candele da 1 minuto: un giorno con candele per meno del 95% dei minuti della seduta è incompleto, servono 371 dei 390, 200 dei 210; più di 2 giorni per tipo fermano la prova senza scrivere niente), non sulle candele da 5 minuti: le regole dicono «come la prova 71», e una candela da 5 minuti c'è anche con un solo minuto dei suoi 5. Gli stessi giorni fermano o passano come nella 71.
* **Gli stessi numeri della prova 71, accanto** (giri al giorno, operazioni, vincenti, punti base a operazione prima dei costi, il t per operazione e sulla media di ogni giorno, comprate e vendute, durata; in tutto e per anno): **ricalcolati qui** dagli stessi minuti con le funzioni della 71 (`p071.candele_da_minuti`, `p071.operazioni`), perché le candele da 1 minuto servono già al controllo dei dati completi e costano solo un passaggio in più sui minuti già in memoria; così sono sugli stessi giorni e sugli stessi dati della 72, anche per anno. Accanto, per controllo, i numeri scritti in `P071_risultati.md` (calcolati il 2026-12-07 alle 03:08 UTC; costanti `P071_SCRITTI`, confrontate con lo stesso formato): se il ricalcolo non li rifà lo si dice (gli archivi sono cambiati). Della 71 si ricalcolano solo queste letture: il suo esame non si rifà e le sue serie non si riscrivono.
* **La misura «sopra contro sotto»** è `p071.sopra_sotto` sulle candele da 5 minuti: la quota delle candele da 5 minuti che chiudono sopra il VWAP; la variazione della **candela dopo** è la chiusura della candela da 5 minuti dopo nella stessa seduta meno la chiusura della candela, in dollari per azione (prezzi come scambiati) e in punti base (il rapporto − 1); l'ultima candela di ogni seduta non ha variazione (niente notte); le variazioni si sommano per lato. Per anno dal 1° febbraio 2016 e in tutto; accanto la riga «in tutto» della stessa misura sulle candele da 1 minuto (ricalcolata). Niente periodo dello studio: lo studio non dà numeri per i 5 minuti.
* **La correlazione con le prove 68 e 71**: sui rendimenti con i costi e i contanti, nei giorni in comune, con le serie salvate `P068_` (le quattro della prova 68, senza le miscele e senza le `P068b_`, come la 71) e `P071_QQQ`, `P071_SPY` (senza le miscele).
* **L'asticella** conta le serie salvate prima del lancio (senza le `P072_` di un lancio di prima, quindi con le `P071_`) più le 4 della prova; la soglia dello Sharpe corretto è 0,80.
* **La previsione scritta prima** si mette accanto ai numeri, da leggere (non cambia l'esito): «circa 4-6 giri al giorno» e «fra 0 e 2 punti base» sono di QQQ e si dicono «dentro» se il numero misurato, arrotondato come è scritto (un decimale; due), sta fra 4,0 e 6,0 e fra +0,00 e +2,00; «con i costi negativa» si legge sul guadagno a operazione prima dei costi meno due lati dei costi medi pagati (i punti base per lato della riga «I costi pagati»), con accanto lo Sharpe oltre i contanti con i costi e il guadagno totale.
* **Le letture della 71 che restano uguali**: l'asta per le posizioni aperte negli ultimi 5 minuti (sulle candele da 5 minuti sono le posizioni aperte alle 15:55 da un giro segnato dalla candela 15:50-15:55; alle 12:55 nelle chiusure alle 13:00), la fascia oraria, le uscite, gli eventi, i costi pagati, il 2020 e il 2022. Il controllo dello studio (QQQ 2018 - settembre 2023 con i suoi costi) non si rifà: lo studio non dà numeri per i 5 minuti (le regole).

## I dati

* **Il calendario di Alpaca**: 2264 giorni di borsa dal 2016-01-04 al 2024-12-31, di cui 18 chiusure anticipate (42 candele da 5 minuti, l'ultima 12:55-13:00; 78 nei giorni interi).
* **Le candele da 5 minuti** (giorni con candele; giorni con meno candele dei blocchi della seduta; candele da 5 minuti; le candele da 1 minuto da cui vengono; la fonte dei minuti): QQQ 2264, 6, 175,927, 879,605, scaricate 9 anni; SPY 2264, 6, 175,930, 879,616, archivio delle prove 1-23 9 anni.
* **I dati completi** (i giorni di borsa dal 2016-02-01; ci si ferma oltre 2 giorni per tipo): QQQ senza la barra al giorno (l'asta) 0, senza candele 0, con candele per meno del 95% dei minuti della seduta 1 (2016-02-22); SPY senza la barra al giorno (l'asta) 0, senza candele 0, con candele per meno del 95% dei minuti della seduta 1 (2019-08-12).
* **I frazionamenti** (il VWAP riparte ogni giorno: non servono): nessuno.
* **Lo scarto** (metà per lato, le prove 1 e 2): QQQ 0.280 punti base, SPY 0.185 punti base; slittamento 0.5 punti base per ordine; commissioni di Interactive Brokers «fisso».
* **Il periodo chiuso**: i dati si chiedono fino al 31 dicembre 2024, si tagliano al 2016-2024 appena arrivano e i giorni si controllano (nessun giorno dal 1° gennaio 2025).
* **I conti arrivati a zero o sotto** (le commissioni minime sulle azioni arrotondate per eccesso pesano su un conto che scende: il conto si chiude, quel giorno −100% e poi 0, come nella prova 68b; con i costi doppi a zero la condizione 3 dell'esame e quella dei costi doppi della miscela non passano): P072_QQQ costi doppi il 2019-10-30; P072_SPY costi il 2023-06-01; P072_SPY costi doppi il 2019-08-29.

## In breve

| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / campionamenti | Miscela |
|---|---|---|---|---|---|---|---|---|
| P072_QQQ | -1.97 | 0.78 | 0.00 | -2.14 | 16% | **bocciata** | -0.00 / -5.87 / 0% | **bocciata** |
| P072_SPY | -2.13 | 0.78 | 0.00 | -2.22 | 6% | **bocciata** | 0.01 / -6.37 / 0% | **bocciata** |

## La previsione scritta prima, accanto ai numeri (da leggere)

Scritta prima nelle regole (`P072_vwap_5_minuti.md`; stima, non misura): «su QQQ circa 4-6 giri al giorno; guadagno a operazione prima dei costi fra 0 e 2 punti base; con i costi negativa. Probabilità di passare l'esame da sola: sotto il 10%».

| | La previsione (per QQQ) | QQQ | SPY |
|---|---|---|---|
| Giri al giorno | circa 4-6 | 6.6 (fuori) | 7.1 |
| Prima dei costi, punti base a operazione (t sulla media di ogni giorno) | fra 0 e 2 | +0.88 (dentro; t 15.35) | +0.22 (t 13.30) |
| Con i costi, punti base a operazione (prima dei costi meno due lati dei costi medi pagati) | negativa | -1.53 (dentro; 1.20 per lato) | -1.88 (1.05 per lato) |
| Con i costi: Sharpe oltre i contanti; guadagno totale | — | -1.97; -95.0% | -2.13; -100.0% |
| Esito da sola | passa con probabilità sotto il 10% | bocciata | bocciata |

## L'esame da sola e quello della miscela (il 2016-2024, decide)

### P072_QQQ — QQQ, il prezzo contro il VWAP sulle candele da 5 minuti

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +345.0% / -95.0% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-1.97** (senza costi 1.00) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.12; gruppi 58, di cui 22 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -5.87) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -2.14 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 5 su 32 (16%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -1.85 / 1.13 / -2.10; -1.95 | 0.90 |
| Volatilità annua | 17.3% | 17.5% |
| Perdita massima dal picco | -94.9% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.03 | — |
| Anno per anno | 2016: -36.5% 2017: -30.4% 2018: -1.4% 2019: -25.3% 2020: -18.7% 2021: -22.5% 2022: -3.7% 2023: -42.2% 2024: -56.1% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -34.49% l'anno, t -6.67; beta 0.03.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -1.97 contro 0.78, differenza -2.75, correlazione 0.03, z -5.88 (p a una coda 1.000).
* **Senza il mese migliore** (2018-02, +13.7%): Sharpe -2.07 contro -1.97, t -6.16 contro -5.87; lo SPY senza lo stesso mese 0.82 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -1.82, con i costi doppi -2.05; correlazione con la miscela **-0.00** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-0.14** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -5.87, senza marzo 2020 -6.20** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P072_SPY — SPY, il prezzo contro il VWAP sulle candele da 5 minuti

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +60.5% / -100.0% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-2.13** (senza costi 0.33) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.12; gruppi 58, di cui 22 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -6.37) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -2.22 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 2 su 32 (6%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -2.10 / 0.49 / -2.18; -2.11 | 0.90 |
| Volatilità annua | 53.9% | 17.5% |
| Perdita massima dal picco | -100.0% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.03 | — |
| Anno per anno | 2016: -29.5% 2017: -34.8% 2018: -17.5% 2019: -37.7% 2020: -52.1% 2021: -47.3% 2022: -70.3% 2023: -100.0% 2024: +0.0% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -116.30% l'anno, t -3.34; beta 0.09.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -2.13 contro 0.78, differenza -2.92, correlazione 0.03, z -6.24 (p a una coda 1.000).
* **Senza il mese migliore** (2018-02, +6.8%): Sharpe -2.16 contro -2.13, t -6.42 contro -6.37; lo SPY senza lo stesso mese 0.82 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -2.16, con i costi doppi -2.18; correlazione con la miscela **0.01** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-1.46** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -6.37, senza marzo 2020 -6.28** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Accanto alla prova 71: le stesse operazioni sulle candele da 1 minuto (da leggere)

#### QQQ

| | 5 minuti (prova 72) | 1 minuto (prova 71, ricalcolata qui) | 1 minuto (scritto in `P071_risultati.md`) |
|---|---|---|---|
| Giri al giorno | 6.6 | 15.6 | 15.6 |
| Operazioni | 17091 | 37195 | 37195 |
| Vincenti (prima dei costi) | 24% | 17% | 17% |
| **Prima dei costi, punti base a operazione** | +0.88 | +0.65 | +0.65 |
| t per operazione | 2.97 | 4.72 | 4.72 |
| t sulla media di ogni giorno | 15.35 | 13.06 | 13.06 |
| Comprate, punti base a operazione | +1.22 | +0.82 | +0.82 |
| Vendute, punti base a operazione | +0.52 | +0.48 | +0.48 |
| Durata media (minuti) | 50 | 23 | 23 |

La prova 71 ricalcolata qui rifà i numeri scritti in `P071_risultati.md`.

#### SPY

| | 5 minuti (prova 72) | 1 minuto (prova 71, ricalcolata qui) | 1 minuto (scritto in `P071_risultati.md`) |
|---|---|---|---|
| Giri al giorno | 7.1 | 16.9 | 16.9 |
| Operazioni | 18208 | 40156 | 40156 |
| Vincenti (prima dei costi) | 23% | 16% | 16% |
| **Prima dei costi, punti base a operazione** | +0.22 | +0.20 | +0.20 |
| t per operazione | 1.05 | 2.03 | 2.03 |
| t sulla media di ogni giorno | 13.30 | 12.67 | 12.67 |
| Comprate, punti base a operazione | +0.46 | +0.30 | +0.30 |
| Vendute, punti base a operazione | -0.01 | +0.09 | +0.09 |
| Durata media (minuti) | 47 | 22 | 22 |

La prova 71 ricalcolata qui rifà i numeri scritti in `P071_risultati.md`.

## Da leggere accanto (non cambiano l'esito)

### La misura dello studio sulle candele da 5 minuti: sopra contro sotto il VWAP, e la candela dopo

#### QQQ

| | Candele | Chiudono sopra il VWAP | Sotto | Uguali o senza VWAP | La candela dopo una chiusura sopra: dollari per azione / punti base | Dopo una chiusura sotto | Dopo una uguale |
|---|---|---|---|---|---|---|---|
| 2016 | 18,129 | 52.8% | 47.2% | 0.01% | +5.7 / +560 | +6.6 / +676 | -0.2 / -16 |
| 2017 | 19,506 | 61.4% | 38.6% | 0.03% | +9.0 / +705 | +0.8 / +105 | -0.3 / -18 |
| 2018 | 19,470 | 55.8% | 44.2% | 0.00% | +14.3 / +915 | -50.8 / -3,019 | +0.0 / +0 |
| 2019 | 19,548 | 58.2% | 41.8% | 0.01% | +22.2 / +1,318 | +3.8 / +249 | -0.1 / -4 |
| 2020 | 19,654 | 59.4% | 40.6% | 0.01% | +37.4 / +1,971 | -7.6 / -307 | +0.2 / +7 |
| 2021 | 19,620 | 57.7% | 42.3% | 0.01% | +61.7 / +1,762 | -23.8 / -617 | -0.2 / -6 |
| 2022 | 19,542 | 49.7% | 50.3% | 0.00% | +53.1 / +1,781 | -96.2 / -2,728 | +0.0 / +0 |
| 2023 | 19,428 | 56.2% | 43.8% | 0.01% | +38.9 / +1,309 | +36.2 / +1,230 | +0.4 / +12 |
| 2024 | 19,548 | 55.3% | 44.7% | 0.01% | +11.4 / +298 | -14.0 / -235 | +0.5 / +11 |
| **2016-02-01 → 2024-12-31** | 174,445 | 56.3% | 43.7% | 0.01% | +253.7 / +10,618 | -145.0 / -4,646 | +0.4 / -13 |
| Le candele da 1 minuto (prova 71, ricalcolata), 2016-02-01 → 2024-12-31: il minuto dopo | 872,195 | 56.2% | 43.8% | 0.00% | +396.3 / +15,179 | -306.8 / -8,996 | -2.1 / -69 |

#### SPY

| | Candele | Chiudono sopra il VWAP | Sotto | Uguali o senza VWAP | La candela dopo una chiusura sopra: dollari per azione / punti base | Dopo una chiusura sotto | Dopo una uguale |
|---|---|---|---|---|---|---|---|
| 2016 | 18,137 | 53.3% | 46.7% | 0.02% | +13.1 / +633 | +16.4 / +863 | +0.2 / +12 |
| 2017 | 19,506 | 59.8% | 40.2% | 0.02% | -1.2 / -30 | +16.6 / +697 | -0.1 / -5 |
| 2018 | 19,470 | 54.5% | 45.5% | 0.01% | -1.1 / +7 | -57.2 / -2,108 | -0.2 / -7 |
| 2019 | 19,543 | 57.9% | 42.1% | 0.02% | +12.1 / +484 | +27.8 / +1,015 | +0.4 / +14 |
| 2020 | 19,654 | 58.7% | 41.3% | 0.01% | -0.8 / +52 | +14.0 / +772 | +0.3 / +9 |
| 2021 | 19,620 | 59.3% | 40.7% | 0.02% | +45.9 / +1,096 | -11.7 / -251 | -0.5 / -12 |
| 2022 | 19,542 | 50.5% | 49.5% | 0.00% | +37.0 / +994 | -63.4 / -1,417 | +0.0 / +0 |
| 2023 | 19,428 | 55.7% | 44.3% | 0.00% | +36.2 / +918 | +11.9 / +318 | +0.0 / +0 |
| 2024 | 19,548 | 54.4% | 45.6% | 0.01% | +21.0 / +435 | -18.1 / -281 | -0.2 / -3 |
| **2016-02-01 → 2024-12-31** | 174,448 | 56.0% | 44.0% | 0.01% | +162.1 / +4,588 | -63.6 / -392 | -0.0 / +8 |
| Le candele da 1 minuto (prova 71, ricalcolata), 2016-02-01 → 2024-12-31: il minuto dopo | 872,206 | 56.0% | 44.0% | 0.00% | +224.3 / +6,240 | -130.8 / -2,041 | +0.6 / +10 |

### P072_QQQ — QQQ, il prezzo contro il VWAP sulle candele da 5 minuti

* **Le operazioni**: 17091 in 2245 giorni di borsa (2245 con un ingresso); **6.6 giri al giorno** (14846 in tutto); durata media 50 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.88 punti base (t per operazione 2.97), vincenti 24% su 17091**; t sulla media di ogni giorno **15.35** su 2245 giorni; mediana -5.88 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +1.22 punti base (t per operazione 3.02), vincenti 25% su 8652; t sulla media di ogni giorno **11.70** su 2218 giorni; vendute +0.52 punti base (t per operazione 1.22), vincenti 23% su 8439; t sulla media di ogni giorno **8.34** su 2177 giorni.
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.99 (6891), metà giornata +0.85 (8587), ultima ora +0.52 (1613).
* **Le uscite**: al giro 14846, alla chiusura del giorno 2245.
* **Gli eventi contati**: ingresso dopo la prima candela (quella delle 9:30 manca, è senza volume o chiude uguale al VWAP) 13, segnale all'ultima candela della seduta: niente (né ingresso né giro) 189, giorno con le candele ma senza ingresso 0, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0; giorni di borsa senza candele (in contanti) 0.
* **I costi pagati** (con i costi): commissioni 48,011 dollari, scarto e slittamento 88,796, su 1,138,406,482 dollari scambiati (**1.20 punti base per lato** in media); il conto finisce 380,095 dollari sotto quello senza costi. Con i costi doppi: commissioni 43,707, scarto e slittamento 61,772.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 77.2%; guadagno totale con i costi -95.0% contro -95.7% con i contanti a zero.
* **La correlazione con le prove 68 e 71** (rendimenti con i costi e i contanti, giorni in comune, senza le miscele): P068_azioni_A 0.09, P068_azioni_B 0.00, P068_indici_A 0.31, P068_indici_B 0.39, P071_QQQ 0.12, P071_SPY 0.07.
* **L'asta per le posizioni aperte negli ultimi 5 minuti** (da leggere: la regola chiude all'asta anche loro, ma per QQQ, al Nasdaq, gli ordini per l'asta di chiusura non si mandano più dopo le 15:55): 174 operazioni delle 2245 chiuse all'asta (0.08 al giorno); prima dei costi all'asta +2.30 punti base a operazione (+401 in tutto), alla chiusura dell'ultimo minuto +2.78 (+483). Su tutte le operazioni chiuse all'asta, l'asta contro la chiusura dell'ultimo minuto nel verso della posizione: -0.23 punti base in media (1.82 in valore assoluto).
* **Il 2020**: la strategia -18.7% (Sharpe oltre i contanti -0.78, perdita massima -29.1%), lo SPY +18.5% (0.68); prima dei costi +1.28 punti base (t per operazione 1.05), vincenti 25% su 1954; comprate +2.16 punti base (t per operazione 1.31), vincenti 26% su 992, vendute +0.37 punti base (t per operazione 0.21), vincenti 23% su 962.
* **Il 2022**: la strategia -3.7% (Sharpe oltre i contanti -0.13, perdita massima -22.2%), lo SPY -18.2% (-0.79); prima dei costi +2.45 punti base (t per operazione 1.70), vincenti 24% su 1798; comprate +1.90 punti base (t per operazione 0.94), vincenti 24% su 895, vendute +3.00 punti base (t per operazione 1.46), vincenti 25% su 903.

Per anno:

| Anno | Giri al giorno | Operazioni | Prima dei costi (punti base a operazione, t per operazione) | Vincenti | Comprate (punti base, operazioni) | Vendute | Guadagno con i costi e i contanti |
|---|---|---|---|---|---|---|---|
| 2016 | 7.0 | 1861 | -0.01 (-0.02) | 23.0% | +0.66 (941) | -0.71 (920) | -36.5% |
| 2017 | 6.6 | 1902 | +0.31 (0.71) | 23.3% | +0.72 (976) | -0.13 (926) | -30.4% |
| 2018 | 6.6 | 1901 | +2.08 (2.05) | 24.4% | +0.99 (960) | +3.20 (941) | -1.4% |
| 2019 | 6.4 | 1873 | +0.49 (0.79) | 22.8% | +1.33 (949) | -0.38 (924) | -25.3% |
| 2020 | 6.7 | 1954 | +1.28 (1.05) | 24.9% | +2.16 (992) | +0.37 (962) | -18.7% |
| 2021 | 6.5 | 1895 | +1.19 (1.59) | 23.6% | +1.81 (956) | +0.56 (939) | -22.5% |
| 2022 | 6.2 | 1798 | +2.45 (1.70) | 24.5% | +1.90 (895) | +3.00 (903) | -3.7% |
| 2023 | 6.7 | 1913 | -0.08 (-0.11) | 24.1% | +1.21 (973) | -1.42 (940) | -42.2% |
| 2024 | 6.9 | 1994 | +0.27 (0.39) | 22.4% | +0.26 (1010) | +0.28 (984) | -56.1% |

Per anno, accanto alla prova 71 (le candele da 1 minuto, ricalcolata sugli stessi dati):

| Anno | Giri al giorno: 5 minuti / 1 minuto | Prima dei costi, punti base a operazione (t per operazione): 5 minuti | 1 minuto | Vincenti: 5 minuti / 1 minuto |
|---|---|---|---|---|
| 2016 | 7.0 / 16.8 | -0.01 (-0.02) | +0.06 (0.21) | 23.0% / 15.8% |
| 2017 | 6.6 / 16.3 | +0.31 (0.71) | +0.00 (0.01) | 23.3% / 16.5% |
| 2018 | 6.6 / 15.3 | +2.08 (2.05) | +1.01 (2.10) | 24.4% / 16.8% |
| 2019 | 6.4 / 15.3 | +0.49 (0.79) | +0.29 (0.99) | 22.8% / 17.0% |
| 2020 | 6.7 / 14.9 | +1.28 (1.05) | +1.57 (2.66) | 24.9% / 18.6% |
| 2021 | 6.5 / 14.7 | +1.19 (1.59) | +0.95 (2.62) | 23.6% / 17.7% |
| 2022 | 6.2 / 14.5 | +2.45 (1.70) | +1.32 (1.94) | 24.5% / 17.6% |
| 2023 | 6.7 / 16.1 | -0.08 (-0.11) | +0.30 (0.85) | 24.1% / 17.3% |
| 2024 | 6.9 / 16.2 | +0.27 (0.39) | +0.49 (1.49) | 22.4% / 16.2% |

### P072_SPY — SPY, il prezzo contro il VWAP sulle candele da 5 minuti

* **Le operazioni**: 18208 in 2245 giorni di borsa (2245 con un ingresso); **7.1 giri al giorno** (15963 in tutto); durata media 47 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.22 punti base (t per operazione 1.05), vincenti 23% su 18208**; t sulla media di ogni giorno **13.30** su 2245 giorni; mediana -4.10 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +0.46 punti base (t per operazione 1.55), vincenti 24% su 9179; t sulla media di ogni giorno **10.26** su 2227 giorni; vendute -0.01 punti base (t per operazione -0.05), vincenti 22% su 9029; t sulla media di ogni giorno **6.75** su 2203 giorni.
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.04 (7051), metà giornata +0.28 (9327), ultima ora +0.61 (1830).
* **Le uscite**: al giro 15963, alla chiusura del giorno 2245.
* **Gli eventi contati**: ingresso dopo la prima candela (quella delle 9:30 manca, è senza volume o chiude uguale al VWAP) 17, segnale all'ultima candela della seduta: niente (né ingresso né giro) 218, giorno con le candele ma senza ingresso 0, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0; giorni di borsa senza candele (in contanti) 0.
* **I costi pagati** (con i costi): commissioni 33,893 dollari, scarto e slittamento 63,029, su 920,135,905 dollari scambiati (**1.05 punti base per lato** in media); il conto finisce 138,631 dollari sotto quello senza costi. Con i costi doppi: commissioni 34,212, scarto e slittamento 61,690.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 81.2%; guadagno totale con i costi -100.0% contro -100.0% con i contanti a zero.
* **La correlazione con le prove 68 e 71** (rendimenti con i costi e i contanti, giorni in comune, senza le miscele): P068_azioni_A 0.03, P068_azioni_B -0.01, P068_indici_A 0.04, P068_indici_B 0.09, P071_QQQ 0.01, P071_SPY 0.01.
* **L'asta per le posizioni aperte negli ultimi 5 minuti** (da leggere: la regola chiude all'asta anche loro, ma per QQQ, al Nasdaq, gli ordini per l'asta di chiusura non si mandano più dopo le 15:55): 213 operazioni delle 2245 chiuse all'asta (0.09 al giorno); prima dei costi all'asta +0.02 punti base a operazione (+4 in tutto), alla chiusura dell'ultimo minuto +1.05 (+224). Su tutte le operazioni chiuse all'asta, l'asta contro la chiusura dell'ultimo minuto nel verso della posizione: -0.41 punti base in media (1.56 in valore assoluto).
* **Il 2020**: la strategia -52.1% (Sharpe oltre i contanti -3.11, perdita massima -52.4%), lo SPY +18.5% (0.68); prima dei costi -0.72 punti base (t per operazione -0.77), vincenti 23% su 2122; comprate -0.28 punti base (t per operazione -0.21), vincenti 25% su 1060, vendute -1.17 punti base (t per operazione -0.87), vincenti 21% su 1062.
* **Il 2022**: la strategia -70.3% (Sharpe oltre i contanti -5.87, perdita massima -70.3%), lo SPY -18.2% (-0.79); prima dei costi +1.24 punti base (t per operazione 1.23), vincenti 24% su 1919; comprate +1.01 punti base (t per operazione 0.71), vincenti 24% su 958, vendute +1.48 punti base (t per operazione 1.03), vincenti 25% su 961.

Per anno:

| Anno | Giri al giorno | Operazioni | Prima dei costi (punti base a operazione, t per operazione) | Vincenti | Comprate (punti base, operazioni) | Vendute | Guadagno con i costi e i contanti |
|---|---|---|---|---|---|---|---|
| 2016 | 6.7 | 1804 | -0.12 (-0.27) | 23.7% | +0.69 (911) | -0.96 (893) | -29.5% |
| 2017 | 7.2 | 2066 | -0.35 (-1.44) | 22.5% | -0.04 (1052) | -0.67 (1014) | -34.8% |
| 2018 | 7.5 | 2142 | +0.93 (1.35) | 22.5% | -0.05 (1074) | +1.92 (1068) | -17.5% |
| 2019 | 7.3 | 2089 | -0.30 (-0.72) | 22.6% | +0.40 (1053) | -1.01 (1036) | -37.7% |
| 2020 | 7.4 | 2122 | -0.72 (-0.77) | 23.0% | -0.28 (1060) | -1.17 (1062) | -52.1% |
| 2021 | 6.9 | 1996 | +0.72 (1.41) | 22.7% | +1.14 (1001) | +0.30 (995) | -47.3% |
| 2022 | 6.6 | 1919 | +1.24 (1.23) | 24.4% | +1.01 (958) | +1.48 (961) | -70.3% |
| 2023 | 7.0 | 2010 | +0.28 (0.51) | 23.5% | +0.88 (1022) | -0.35 (988) | -100.0% |
| 2024 | 7.2 | 2060 | +0.39 (0.79) | 22.1% | +0.50 (1048) | +0.27 (1012) | +0.0% |

Per anno, accanto alla prova 71 (le candele da 1 minuto, ricalcolata sugli stessi dati):

| Anno | Giri al giorno: 5 minuti / 1 minuto | Prima dei costi, punti base a operazione (t per operazione): 5 minuti | 1 minuto | Vincenti: 5 minuti / 1 minuto |
|---|---|---|---|---|
| 2016 | 6.7 / 17.1 | -0.12 (-0.27) | -0.15 (-0.74) | 23.7% / 15.4% |
| 2017 | 7.2 / 17.1 | -0.35 (-1.44) | -0.11 (-1.00) | 22.5% / 16.0% |
| 2018 | 7.5 / 17.9 | +0.93 (1.35) | +0.16 (0.50) | 22.5% / 15.5% |
| 2019 | 7.3 / 17.3 | -0.30 (-0.72) | -0.10 (-0.54) | 22.6% / 16.0% |
| 2020 | 7.4 / 16.6 | -0.72 (-0.77) | +0.54 (1.20) | 23.0% / 18.1% |
| 2021 | 6.9 / 16.1 | +0.72 (1.41) | +0.47 (1.98) | 22.7% / 16.6% |
| 2022 | 6.6 / 16.0 | +1.24 (1.23) | +0.63 (1.36) | 24.4% / 17.5% |
| 2023 | 7.0 / 17.1 | +0.28 (0.51) | +0.13 (0.54) | 23.5% / 16.9% |
| 2024 | 7.2 / 16.7 | +0.39 (0.79) | +0.25 (1.07) | 22.1% / 15.5% |

La correlazione fra QQQ e lo SPY della prova (rendimenti con i costi): 0.15.

## Esito

* **P072_QQQ** (QQQ, il prezzo contro il VWAP sulle candele da 5 minuti): da sola bocciata; miscela non entra.
* **P072_SPY** (SPY, il prezzo contro il VWAP sulle candele da 5 minuti): da sola bocciata; miscela non entra.

Nessuna delle due serie passa un esame.

Nel conto: 4 prove (QQQ e lo SPY, ciascuno da solo e per la miscela); è la seconda scala della famiglia «prezzo contro VWAP» dopo la prova 71 (la terza con la 68).
