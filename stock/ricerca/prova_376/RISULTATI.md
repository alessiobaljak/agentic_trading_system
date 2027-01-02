# Prova 376: le prove sui fondi grandi rifatte con le spese vere

## Riepilogo
**Nessuna delle versioni fissate passa la condizione 2, e nessuna versione in tutto passa la 3.** Con la regola scritta prima la prova è fallita: le spese non erano il problema.

Tre cose da sapere subito:
1. **La 89 dipende da un fatto che non ho potuto controllare.** La sua V2 (area di rumore su QQQ) è l'unica delle 957 versioni che passa la condizione 2. Dal codice la versione principale è la V1 (SPY), che non passa. Ma il `REGOLE.md` della 89 mi è stato bloccato: se lì non è fissata nessuna versione, vale la migliore del 2016-2020, che è proprio la V2. In quel caso la V2 è un mattone; non va al revisore, perché non passa né la 1 né la 3.
2. **La V2 passa al limite.** Il suo t è 3,43, ma con i giorni efficaci mai sopra i giorni veri è **2,91, sotto 3**. Con lo 0,01% per lato non passa più. E passava già con le spese di allora: a farla passare è la regola degli anni contati dal 2021, non lo sconto sulle spese.
3. **La parità con i numeri salvati non è fatta.** Il blocco vieta a chi calcola i `varianti.csv` delle altre prove. I miei numeri con le spese di allora sono in `parita.csv`, pronti per il confronto.

## La prova come è scritta
Stesso codice e stesse versioni delle prove d'origine, cambia solo il costo. Scarto per lato: SPY e QQQ 0,005%, IEF 0,0054%, IWM, TQQQ e TLT misurati qui. Doppio nei primi cinque minuti, 0,01% in più per chi esce con uno stop, aste a 0,0043 $ per azione, tasse di vendita, debito 6,75%. Anni del giudizio: dal 2021; il 2016-2024 si riporta tutto.

Scarto misurato (`per_fondo.csv`, 114 giorni 2016-2024, 684 celle, 3 vuote):

| fondo | 9:35 | 15:50 | usato |
|---|---|---|---|
| IWM | 0,0052% | 0,0050% | 0,0052% |
| TLT | 0,0054% | 0,0054% | 0,0054% |
| TQQQ | 0,0228% | 0,0219% | 0,0228% |

## Implementazione
`comune.py` (costi, esame, tre condizioni, registro), `misura_fondi.py`, un programma per prova (`p089.py`, `p126.py`, `p019.py`, `p068.py`, `p008.py`, `p164.py`) e `notte.py` per le altre. Dati, segnali e calendari vengono dal codice d'origine importato; nessun file delle altre prove è stato scritto. Serie ed esami completi in `stock/ricerca/dati/p376/` (84 MB). Codice non ancora salvato in git; l'impronta non l'ho letta perché la storia di git è bloccata. Nessun caso casuale; la 279 usa i semi 1-5 del suo codice.

Controlli fatti:
* 164: la mia copia del motore ridà la serie del codice d'origine in tutte le 480 versioni.
* 19: stesso guadagno lordo del codice d'origine in tutte le 414 versioni, differenza zero.
* 126: stessi segnali e stesso numero di operazioni del codice d'origine.

## Versioni provate
957 versioni diverse in 16 prove (480 della 164, 414 della 19, 63 delle altre). Una riga per versione in `varianti.csv`, con le spese vere, 0,01%, 0,02%, zero e quelle di allora. Con tante versioni, una che passa può essere fortuna.

**Non rifatte**: 14 (solo azioni singole), 343 (USO, UCO, SCO) e 314 (VIXY). Nessuna delle tre opera sui fondi di questa prova.

## Le versioni fissate, con le spese vere, 2016-2024
Fra parentesi lo SPY degli stessi giorni. Il t è quello dell'esame e, dopo la barra, con i giorni efficaci mai sopra quelli veri.

| prova | versione | fondo | l'anno | discesa | Sharpe | spese l'anno | t | prob. con sconto | contro lo SPY | anni in perdita dal 2021 | mesi buoni su 100 | condizioni 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 QQQ | QQQ | 10,1% (14,4%) | -27,6% (-33,7%) | 0,63 (0,73) | 1,57% | 2,04 / 1,90 | 0,96 | 0,38 / 0,11 | 2022 | 66 (71) | no / no / no |
| 8 | 3, uscita 15:59 | SPY | -1,6% (19,4%) | -22,7% (-24,5%) | -0,81 (0,98) | 1,50% | -2,52 / -2,26 | 0,01 | 0,00 / 0,00 | 2021-2024 tutti | 44 (73) | no / no / no |
| 17 | v3 peso 1 | QQQ | 4,8% (14,6%) | -3,6% (-33,7%) | 0,95 (0,74) | 0,10% | 2,97 / 2,86 | 1,00 | 0,79 / 0,02 | 2021 | 81 (71) | no / no / no |
| 19 stretta | prezzo medio, ogni 30 minuti | SPY QQQ IWM | 0,6% (19,6%) | -25,1% (-24,5%) | -0,06 (1,03) | 9,48% | -0,19 / -0,17 | 0,42 | 0,00 / 0,00 | 2022 2023 | 50 (73) | no / no / no |
| 19 larga | impulso 30 minuti, contro, volume | SPY QQQ IWM | 2,6% (19,6%) | -1,5% (-24,5%) | 0,51 (1,03) | 0,03% | 1,51 / 1,51 | 0,01 | 0,03 / 0,00 | 2021 2024 | 91 (73) | no / no / no |
| 57 | V4 | QQQ | 8,1% (14,4%) | -22,6% (-33,7%) | 0,82 (0,73) | 0,34% | 2,39 / 2,39 | 0,97 | 0,60 / 0,07 | 2022 | 58 (71) | no / no / no |
| 68 | V1 | SPY | 3,1% (14,8%) | -7,5% (-33,7%) | 0,33 (0,75) | 0,18% | 1,01 / 0,97 | 0,72 | 0,09 / 0,02 | 2021 2023 | 85 (72) | no / no / no |
| 84 | V6 | SPY | 2,6% (15,4%) | -13,2% (-33,7%) | 0,14 (0,82) | 0,92% | 0,45 / 0,43 | 0,28 | 0,02 / 0,00 | 2022 2023 | 64 (72) | no / no / no |
| 89 | V1 | SPY | 4,4% (19,9%) | -7,9% (-24,5%) | 0,45 (1,04) | 2,96% | 1,63 / 1,34 | 0,56 | 0,01 / 0,00 | nessuno | 56 (74) | no / no / no |
| 126 | V4 | QQQ | 7,5% (14,4%) | -36,9% (-33,7%) | 0,41 (0,73) | 2,95% | 1,37 / 1,23 | 0,26 | 0,14 / 0,03 | 2021 2022 2023 | 50 (71) | no / no / no |
| 135 | V5 | SPY | 17,0% (14,4%) | -34,8% (-33,7%) | 0,81 (0,73) | 0,12% | 2,65 / 2,42 | 0,96 | 0,59 / 0,62 | 2022 | 69 (71) | no / no / no |
| 164 | SPY, verso dei primi 30 minuti, presa 0,5, stop 1 | SPY | 2,6% (14,4%) | -22,3% (-33,7%) | 0,11 (0,73) | 3,28% | 0,33 / 0,33 | 0,00 | 0,04 / 0,00 | 2022 2023 2024 | 53 (71) | no / no / no |
| 222 | A | SPY QQQ | 4,2% (14,6%) | -7,8% (-33,7%) | 0,38 (0,74) | 0,31% | 1,15 / 1,15 | 0,57 | 0,13 / 0,00 | 2023 2024 | 67 (70) | no / no / no |
| 239 | V1 | SPY | 6,6% (14,4%) | -11,7% (-33,7%) | 0,52 (0,73) | 0,05% | 1,96 / 1,54 | 0,90 | 0,21 / 0,00 | 2022 | 75 (71) | no / no / no |
| 279 | B | SPY | 8,4% (14,7%) | -27,9% (-32,1%) | 0,45 (0,78) | 0,29% | 1,58 / 1,36 | 0,80 | 0,13 / 0,03 | 2022 | 60 (70) | no / no / no |
| 317 | A | SPY | 0,4% (14,6%) | -18,6% (-33,7%) | -0,22 (0,74) | 0,06% | -0,77 / -0,65 | 0,02 | 0,00 / 0,00 | 2021-2024 tutti | 61 (70) | no / no / no |
| 361 | V0 | SPY | 16,7% (15,4%) | -22,0% (-33,7%) | 1,04 (0,78) | 0,03% | 3,43 / 3,09 | 1,00 | 0,80 / 0,34 | 2022 | 70 (73) | **sì** / no / no |

«esame intero: no» per tutte, con gli anni in perdita della tabella. Nella condizione 2 alla 361 manca solo il 2022 (-13,2%); nella 3 ha 0,796 e 0,34, tutte e due sotto 0,80. Alla 17 mancano il 2021 e un soffio di t.

### Anno per anno, guadagno del conto
| prova | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -3,0% | 18,0% | 13,3% | 13,5% | 24,2% | 14,9% | -21,8% | 10,2% | 30,8% |
| 8 | - | -0,6% | -0,9% | 0,7% | -3,6% | -8,3% | -5,1% | 5,0% | 1,0% |
| 17 | -0,6% | 1,6% | 5,7% | 2,8% | 5,9% | -1,1% | 13,7% | 7,3% | 8,7% |
| 19 stretta | -15,9% | -8,7% | 28,6% | -4,4% | -7,2% | 11,6% | -6,9% | 4,4% | 10,8% |
| 19 larga | 0,2% | 1,3% | 4,3% | 2,8% | 1,0% | -0,1% | 4,2% | 5,4% | 4,4% |
| 57 | 5,0% | 0,5% | 27,6% | 6,4% | 19,9% | 2,9% | -11,9% | 7,9% | 19,7% |
| 68 | 0,1% | 0,9% | 7,4% | 2,0% | 6,9% | -1,8% | 2,6% | 4,7% | 5,1% |
| 84 | 3,4% | 4,0% | 6,5% | -3,3% | 10,8% | 3,1% | -9,9% | 3,2% | 6,7% |
| 89 V1 | -1,9% | -2,4% | 7,4% | 1,8% | 2,7% | 6,8% | 12,2% | 7,4% | 6,2% |
| 126 | 16,4% | 6,4% | 39,1% | -1,0% | 26,7% | -3,2% | -10,8% | -2,3% | 5,0% |
| 135 | 14,8% | 27,5% | -6,0% | 40,0% | 20,7% | 33,1% | -19,9% | 32,0% | 24,8% |
| 164 | -11,2% | 1,7% | 15,8% | 8,3% | 9,4% | 11,7% | -12,4% | 0,4% | 3,3% |
| 222 | -6,3% | 1,6% | 5,7% | 8,9% | 19,2% | 2,8% | 2,6% | 4,5% | 0,2% |
| 239 | 14,0% | 9,6% | -3,3% | 5,9% | 0,2% | 23,5% | -6,7% | 5,3% | 13,8% |
| 279 | 1,3% | 5,5% | -0,2% | 10,4% | 18,1% | 26,6% | -15,7% | 9,8% | 26,8% |
| 317 | 1,0% | -0,7% | 5,3% | 1,1% | 0,4% | -4,0% | -1,1% | -1,3% | 2,9% |
| 361 | 15,2% | 21,6% | 1,9% | 27,4% | 31,7% | 27,3% | -13,2% | 26,8% | 18,1% |
| SPY, tutte le sedute | 12,0% | 21,7% | -4,6% | 31,2% | 18,3% | 28,7% | -18,2% | 26,2% | 24,9% |

Gli anni qui sono del conto intero; l'esame li conta oltre gli interessi, perciò un anno appena sopra zero può essere in perdita.

## Quanto pesano le spese: guadagno l'anno della versione fissata
| prova | operazioni | senza spese | vere | 0,01% | 0,02% | di allora |
|---|---|---|---|---|---|---|
| 1 | 2264 | 11,8% | 10,1% | 4,7% | -0,5% | 5,8% |
| 8 | 977 | -0,1% | -1,6% | -2,8% | -5,2% | -4,0% |
| 17 | 71 | 4,9% | 4,8% | 4,7% | 4,6% | 4,6% |
| 19 stretta | 20494 | 10,6% | 0,6% | -6,8% | -20,2% | -20,2% |
| 19 larga | 69 | 2,7% | 2,6% | 2,6% | 2,6% | 2,6% |
| 57 | 491 | 8,5% | 8,1% | 6,9% | 5,8% | 7,2% |
| 68 | 129 | 3,3% | 3,1% | 3,0% | 2,7% | 2,9% |
| 84 | 474 | 3,6% | 2,6% | 1,8% | 0,2% | 2,3% |
| 89 V1 | 1344 | 7,6% | 4,4% | 2,9% | -0,2% | 4,0% |
| 126 | 2208 | 10,7% | 7,5% | 4,9% | 0,0% | -13,0% |
| 135 | 227 | 17,1% | 17,0% | 16,4% | 15,8% | 15,9% |
| 164 | 2249 | 6,0% | 2,6% | 0,0% | -4,8% | 3,4% |
| 222 | 864 ordini | 4,5% | 4,2% | 3,4% | 2,6% | 4,0% |
| 239 | 171 | 6,6% | 6,6% | 6,4% | 6,2% | 6,2% |
| 279 | 433 | 8,7% | 8,4% | 7,5% | 6,4% | 8,4% |
| 317 | 157 | 0,4% | 0,4% | 0,0% | -0,3% | 0,4% |
| 361 | 99 | 16,7% | 16,7% | 16,6% | 16,5% | 16,7% |

* **Cambiano molto**: 126 (da -13,0% a 7,5%), 19 stretta (da -20,2% a 0,6%), 1 (da 5,8% a 10,1%), 8 (da -4,0% a -1,6%).
* **Cambiano poco**: 17, 19 larga, 57, 68, 84, 89, 135, 222, 239, al massimo circa un punto l'anno.
* **Non cambiano**: 279, 317, 361, perché il loro codice contava già l'asta a 0,0043 $ e nessuno scarto.
* **Peggiora** la 164: contava già 0,005% per lato, ma non le tasse né lo scivolamento degli stop.
* Anche senza nessuna spesa passerebbero la condizione 2 solo tre versioni (126 V1, 126 V6, 19 prezzo medio ogni 15 minuti), nessuna fissata.

## Le versioni non fissate più vicine
**89 V2, area di rumore su QQQ** (passa la 2 secondo l'esame, non la 1 e non la 3). «esame intero: passa [in perdita prima del 2021: 2016]»; 2,91 di t con il tetto ai giorni veri.
* Conto 9,3% l'anno, discesa -5,5%, Sharpe 0,98, spese 2,90% l'anno, mesi in guadagno 58 su 100. Lo SPY degli stessi giorni fa 20,3% con discesa -24,5% e 74 mesi su 100.
* Anni: 2016 -0,9%, 2017 4,9%, 2018 33,3%, 2019 4,6%, 2020 3,0%, 2021 2,2%, 2022 12,0%, 2023 11,2%, 2024 14,7%. Una parte grande del guadagno è il 2018.
* Due pezzi: 2016-2020 8,6% l'anno (t con il tetto 2,28), 2021-2024 10,1% l'anno (t con il tetto 1,83), discesa circa -5,5% in tutti e due.
* Usa il conto 1,3 ore per giorno di borsa su 6,5; 1.317 operazioni, 948 chiuse dallo stop. Somiglianza con lo SPY -0,06, con la regola sul VIX -0,05.
* Con lo 0,01% per lato rende 7,6% e non passa la 2.

**279 A, notizie dei soli Stati Uniti** (passa la 1, non la 2): 15,9% l'anno contro 14,7% dello SPY, discesa -22,0% contro -32,1%, **nessun anno in perdita dal 2016** (il peggiore è il 2022, +6,6%), mesi buoni 69 su 100. Le manca solo il t: 2,92 (2,55 con il tetto). Non è la versione fissata e le sue spese non sono cambiate.

**222 C** (SPY sempre, portato al 200% con SPY e QQQ la notte prima del terzo venerdì): passa la 1 (16,3%, discesa -28,7%), perde nel 2022.

## Sensibilità
Il prezzo dello stop conta: nella 126 uscire all'apertura del minuto dopo invece che al prezzo dello stop costa in media circa 0,008% su QQQ e SPY e 0,025% su TQQQ. Con il prezzo d'origine e le spese vere la 126 V6 arriva a t 2,76 con il 2023 in perdita: nessun esito cambia. Lo stesso per la 164 e la 19 (righe «stop al prezzo esatto» in `varianti.csv`).

## Leva in giornata
Nessuna versione in giornata passa da sola le condizioni 2 e 3 a leva 1: leva 2 e leva 4 non si calcolano, come dicono le regole.

## Mattoni
Con la lettura del codice (fissata la V1) non ce ne sono, quindi non ho scritto `MATTONI.md`. Se la sessione trova nel `REGOLE.md` della 89 che nessuna versione era fissata, il mattone è la V2 e i numeri che servono sono qui sopra.

## Anomalie e possibili errori
1. **Le prove d'origine non contavano tutte 0,02%.** Nel codice: 0,005% la 164; 0,01% la 1, la 57, la 68, la 84 e la 89; 0,03% a giro la 8; 0,02% o più la 17, la 19, la 126, la 135, la 222 e la 239; solo l'asta la 279, la 317 e la 361. Per la 89 e la 164 il vantaggio atteso dalle spese vere era quindi piccolo o nullo.
2. **La 89 salta giornate che si riconoscono solo a fine seduta** (minuti mancanti, per esempio le sospensioni del 9, 12, 16 e 18 marzo 2020). Rimettendo nel conto della V2 i 17 giorni che hanno apertura e chiusura il risultato non peggiora (9,4% l'anno, t 2,97 con il tetto), quindi il guadagno non viene da lì.
3. **Lo SPY «degli stessi giorni» è più alto del vero** nella 89, nella 8 e nella 19 (19-20% l'anno invece di 14,4%), perché fra le giornate saltate ci sono quelle sospensioni di marzo 2020 (tutte e quattro nella 89 e nella 19; nella 8 quelle cadute nelle sue finestre d'orario). Nessun esito cambia: le versioni fissate stanno sotto anche al 14,4%.
4. **Lo SPY della 89 V2**: con i 17 giorni rimessi lo SPY fa 15,2% e la probabilità di superare il suo Sharpe sale da 0,38 a 0,80. Resta a zero l'altra probabilità, quella sulla differenza, e la condizione 3 non passa lo stesso.

## Versioni non previste che proporrei (non eseguite)
* Nessuna variante delle prove rifatte. La 279 A e la 89 V2 si possono giudicare solo in avanti o su anni mai visti: sceglierle adesso vorrebbe dire sceglierle guardando il 2021-2024.

## Domande aperte
1. Il `REGOLE.md` della 89 fissava la V1? Se sì, la prova 376 è fallita e non ci sono mattoni. Se no, la 89 entra con la V2 come mattone, e allora serve decidere se vale il t di 3,43 dell'esame o il 2,91 con il tetto ai giorni veri.
2. Le altre scelte di versione fissata prese dal codice (68 V1, 222 A, 239 V1, 279 B, 317 A, 361 V0) tornano con le loro regole? Nessuna versione di quelle prove passa la 2, quindi l'esito non cambierebbe.
3. I numeri di `parita.csv` tornano con i `varianti.csv` delle prove d'origine?

## Che cosa non è verificato
* La parità con i numeri salvati e le versioni fissate nelle regole d'origine (file bloccati).
* Lo scarto misurato vale alle 9:35 e alle 15:50: a metà giornata è supposto uguale. Lo 0,01% di scivolamento degli stop è quello delle regole, non misurato.
* Il segnale rimescolato non è stato rifatto: nessuna versione fissata arriva a quel punto.
* Il 2025-2026 non è stato aperto. Le prove 8, 14, 68 e 89, e anche 1, 17, 19, 57 e 84, hanno nella cartella un file `CHIUSO_2025_2026.md`: già visto a dicembre 2026, non riaperto né letto.

## Fatti per la scheda
* Scarto misurato per lato (quotazioni di tutte le borse, 114 giorni 2016-2024, 90° percentile, 9:35 e 15:50): IWM 0,0052% e 0,0050%, TLT 0,0054% in tutte e due le ore, TQQQ 0,0228% e 0,0219%.
* Il 9, 12, 16 e 18 marzo 2020 a SPY e QQQ mancano 14 minuti di barre per la sospensione di tutto il mercato (SPY -7,8%, -9,6%, -10,9% e -5,1%): chi scarta le sedute con minuti mancanti toglie quattro delle giornate peggiori e alza lo SPY di confronto.
* Uscire all'apertura del minuto dopo quello in cui uno stop è toccato è peggio del prezzo dello stop, in media, di 0,007-0,008% su SPY e QQQ e di 0,025% su TQQQ (circa 1.800 casi per fondo, 2016-2024).

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` con l'ora. Le più pesanti: versione fissata presa dal codice; fabbrica 19 in due letture, stretta (3 versioni) e larga (414), con lo stesso esito; stop all'apertura del minuto dopo; prezzi d'apertura e chiusura ufficiali trattati come aste; scarto dei fondi misurati uguale al più alto fra le due ore. Una sola incoerenza, senza effetti: nella 8 le tre versioni con l'uscita in asta, ai livelli 0,01% e 0,02%, pagano in uscita solo l'asta, mentre nelle prove di notte quello scarto si aggiunge.
