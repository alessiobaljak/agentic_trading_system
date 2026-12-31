# Prova 281: risultati (31 dicembre 2026, dati fino al 31/12/2024)

## Riepilogo
**Versione A (fissata): non passa. Prova non promettente.** Niente 2025-2026.

**Attenzione ai giorni efficaci**: l'esame conta più giorni di quelli veri. La versione C risulta «esame intero: passa» (t 3,45), ma coi giorni veri (2.263 invece di 3.620) il t è 2,73: **non passa**. C non è la versione fissata e non batte comunque il criterio 1.

| Condizione (versione A, 2016-2024) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | A +218% (13,76% l'anno), discesa -33,3%; SPY +240% (14,60%), -33,7% | no |
| 2. Probabilità di battere lo SPY, tutte e due da 0,80 | 0,37 (coi giorni veri 0,40) e 0,15 | no |
| 3. Segnale rimescolato: il criterio 1 passa al massimo in 5 giri su 100 | 0 giri | sì |
| 4. Esame intero | esame intero: no (t robusto 2,47 sotto 3; 2 anni in perdita: 2018, 2022, al massimo 1) | no |

Coi giorni veri il t di A è 1,96. Probabilità con lo sconto dell'esame 0,94. Anni in perdita col guadagno composto oltre gli interessi: 2018 e 2022 (gli stessi).

## La prova come è scritta, e scala di tempo
Da `REGOLE.md`: «**A (fissata)**: conto al 100% in SPY, più: vendite le 10 azioni con il rapporto più alto (3% del conto ciascuna) e comprato IWM per la stessa somma. B: come A con 20 azioni all'1,5% ciascuna. C: come A, ma contano solo i titoli fra i primi 50 della classifica in tutte e due le ultime metà mese note.» Segnale: «media delle quantità non consegnate nei giorni della metà mese (giorno assente nel file = 0) divisa per le azioni scambiate in media al giorno nelle 60 sedute che finiscono con la metà mese». Si ribilancia due volte al mese all'asta di chiusura; conto giornaliero.

## Implementazione
File in `stock/ricerca/prova_281/`: `universo.py` (primo passo), `conto.py`, `prova.py`, `soglie.py`, `senza_soglie.py`, `AMBIGUITA.md`, `varianti.csv`, `risultati/`. Dati in `stock/ricerca/dati/p281/` (13 MB). Nessun salvataggio in git (non richiesto). Seme del rimescolato 281.
Comandi: `python3 -m stock.ricerca.prova_281.universo`, poi `...prova aste`, `...prova`, `...soglie`, `...senza_soglie`.

## Primo passo (prima di ogni rendimento)
* **Fermata del 5%: passata.** Serie dell'universo senza mai un codice della SEC, per anno 2016-2024: da 0% a 0,20% (massimo 2021). Senza righe della SEC nell'anno: al massimo 0,56%.
* 209 ribilanciamenti dal 21/4/2016 al 23/12/2024, universo sempre 1.500. Barre senza volume: 0. Scartate per nome diverso dalla società: 9.
* Codici della SEC nei file non legati a nessuna serie: 29.060 su 36.608 (fra quelli con almeno 1 milione di dollari e prezzo da 5 $: 8.801 su 14.634; dentro ci sono fondi, ricevute estere e titoli fuori universo).
* **Titoli scelti di società poi uscite dalla borsa**: A 432 posti su 2.090 (21%), B 800 su 4.180 (19%), C 399 su 2.019. Chiusure per serie finita durante la tenuta (acquisizione o fallimento): A 5, B 14, C 5.
* Rapporto del 10° e del 20° per metà mese (tutte in `rapporti_10_20.csv`):

| Anno | 10° minimo / mediana / massimo | 20° mediana |
|---|---|---|
| 2016 | 0,034 / 0,057 / 0,080 | 0,036 |
| 2017 | 0,037 / 0,064 / 0,114 | 0,042 |
| 2018 | 0,042 / 0,062 / 0,108 | 0,042 |
| 2019 | 0,035 / 0,065 / 0,093 | 0,040 |
| 2020 | 0,032 / 0,061 / 0,105 | 0,038 |
| 2021 | 0,050 / 0,099 / 0,239 | 0,056 |
| 2022 | 0,042 / 0,066 / 0,110 | 0,039 |
| 2023 | 0,033 / 0,053 / 0,083 | 0,031 |
| 2024 | 0,035 / 0,057 / 0,168 | 0,034 |

* **I 20 rapporti più alti** (`rapporti_alti.csv`), controllati su volume giorno per giorno, frazionamenti e, per 8 casi, sulle righe originali della SEC: nessun errore dei quattro tipi indicati; nessuna correzione.

| Posto | Titolo e metà mese | Rapporto | Che cosa è |
|---|---|---|---|
| 1 | QXO 2024-08a | 2,86 | frazionamento 1 a 8 di giugno applicato; consegne mancate dopo un aumento di capitale |
| 2, 4, 9 | BRCC 2022-03b, 04a, 03a | 1,33 / 1,21 / 1,07 | dopo la fusione con la società veicolo |
| 3 | COTY 2016-09b | 1,25 | offerta di scambio con P&G |
| 5 | DRNA 2019-12a | 1,13 | 1,2 milioni non consegnate tutti i giorni |
| 6, 18 | FCB 2016-12a, 12b | 1,12 / 0,87 | titolo poco scambiato |
| 7 | PZZA 2019-05b | 1,09 | 3,4 milioni per cinque sedute |
| 8, 19 | EVGO 2021-08a, 10a | 1,08 / 0,86 | dopo la fusione con la società veicolo |
| 10, 11, 17 | HLMN, RLAY, JOBY | 1,02 / 0,99 / 0,88 | quotazioni recenti, storia di almeno 60 sedute |
| 12 | FRHC 2023-08b | 0,98 | titolo poco scambiato |
| 13 | AON 2023-10b | 0,96 | un solo giorno da 8,1 milioni (17/10), causa non nota |
| 14 | ELAN 2019-03a | 0,94 | offerta di scambio di Lilly |
| 15 | PRMB 2024-11a | 0,94 | fusione dell'8/11/2024 (dubbio) |
| 16 | WSC 2020-07a | 0,91 | fusione, 11,5 milioni sotto il simbolo provvisorio «WSCZZZZ» (dubbio) |
| 20 | ALHC 2024-11a | 0,85 | nessuna anomalia vista |

## Varianti provate
Tre versioni (A, B, C), tutte in `varianti.csv`, più 15 righe di sola informazione (prestito 0 e 25%, debito compensato, 0,05% per lato, senza lista delle soglie, ciascuna per A, B, C). 100 giri rimescolati in `risultati/rimescolato.csv`.

## Risultati (2016-2024, 2.263 giorni, conto da 10.000 $)
| | l'anno | totale | discesa | Sharpe | finale | probabilità SPY / differenza | t (giorni veri) | esame intero |
|---|---|---|---|---|---|---|---|---|
| SPY | 14,60% | 240% | -33,7% | 0,85 | | | | |
| A | 13,76% | 218% | -33,3% | 0,75 | 31.818 $ | 0,37 / 0,15 | 2,47 (1,96) | no |
| B | 13,60% | 214% | -34,1% | 0,78 | 31.419 $ | 0,40 / 0,11 | 2,44 (2,02) | no (t; 2018 e 2022) |
| C | 19,60% | 399% | -34,3% | 1,01 | 49.909 $ | 0,73 / 0,74 | 3,45 (**2,73**) | passa dall'esame, **no coi giorni veri**; composto: 2 anni in perdita (2018, 2022) contro 1 |

Sharpe su 252 giorni, serie piene (nell'esame si tolgono gli interessi). Nessuna chiusura forzata per margine.

| Informazione (l'anno) | A | B | C |
|---|---|---|---|
| prestito 0 | 14,78% | 14,41% | 20,64% |
| prestito 25% | 7,05% | 7,11% | 12,84% |
| debito compensato | 15,94% | 15,61% | 21,81% |
| 0,05% per lato | 12,56% | 12,42% | 18,67% |
| senza lista delle soglie | 12,12% (131 posti tolti) | 12,22% (179) | 16,71% (132) |

| Versione A meno SPY, per anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| punti | -0,3 | -6,9 | +1,4 | -9,9 | -5,3 | -3,2 | +11,5 | -3,9 | +3,7 |

| A | strategia l'anno / discesa | SPY l'anno / discesa | sola gamba (corti contro IWM, spese e debito) l'anno |
|---|---|---|---|
| 2016-2020 | 11,57% / -33,3% | 15,45% / -33,7% | -2,96% (Sharpe -0,35) |
| 2021-2024 | 16,55% / -18,1% | 13,55% / -24,5% | +2,87% (Sharpe 0,33) |
| 2016-2024 | 13,76% / -33,3% | 14,60% / -33,7% | -0,37% (Sharpe -0,04) |

Spese di A in nove anni: ordini e tasse 472 $, prestito 1.327 $, debito 3.002 $. Posti non apribili (prezzo sopra il 3% del conto): 14 (B 84, C 22). Ordini senza asta, eseguiti alla chiusura della barra: 39 (contro 3.260 all'asta).
**Peso del peggior titolo (A)**: somma del titolo peggiore BLNK -8,4% del conto; peggior giorno e peggior posizione EXE (Chesapeake, 8/6/2020): -9,0% in un giorno, -11,1% la posizione.

Rimescolato: resa mediana 10,84% l'anno, massima 13,63% (sotto A); gamba mediana -3,3% l'anno. I titoli scelti sono stati quindi peggiori di quelli a caso, ma non abbastanza da pagare prestito e debito più il confronto con lo SPY.

## Variante migliore e sensibilità
C. Fra le tre cambia molto: A e B stanno vicine (13,8% e 13,6%), C fa 19,6%. Il vantaggio di C non è confermato dalle vicine, è una versione su tre, ha discesa peggiore dello SPY (-34,3% contro -33,7%) e due probabilità sotto 0,80. Senza i titoli sulla lista delle soglie scende a 16,7%.

## Anomalie e possibili errori di motore o dati
* **Alto**: l'esame conta giorni efficaci oltre i veri (A 3.575, C 3.620 contro 2.263). Per C cambia l'esito (t 3,45 contro 2,73).
* **Alto (limite della prova)**: non si sa quali titoli fossero prestabili; col prestito al 25% A rende 7,05% e C 12,84%.
* Medio: il frazionamento e il dividendo di WCN 2016 e ATUS 2018 muovono il prezzo grezzo (solo conteggio delle azioni, rendimento corretto). I 14 balzi oltre il 60% o sotto il -55% dentro le tenute sono stati guardati nei prezzi, senza errori evidenti.
* Medio: righe della SEC legate a fusioni (WSC, PRMB, offerte di scambio) entrano in classifica.
* Non verificato: prestabilità; lista delle soglie di Cboe e 9 giorni di Nasdaq non scaricati; il rimescolato usa solo le aste già in casa più quelle scaricate (altrimenti la chiusura della barra); i 20 casi non sono controllati sui moduli delle società; nessuna revisione indipendente.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-14 e aggiunte). Il controllo dei 20 rapporti è stato fatto prima dei rendimenti ma scritto in quel file dopo.
