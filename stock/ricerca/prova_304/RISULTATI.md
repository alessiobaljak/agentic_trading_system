# Prova 304: i contratti dello Stato che arrivano prima dei ricavi. Risultati (31 dicembre 2026)

## Riepilogo
**Esame intero: no.** La V1 (fissata) rende **-6,3% l'anno** contro +15,1% dello SPY negli stessi giorni (1° marzo 2016 - 31 dicembre 2024), con discesa peggiore -48,7% contro -33,7%. Il 2025-2026 non si apre.

| Condizione scritta prima (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -6,3% contro 15,1%; -48,7% contro -33,7% | no |
| 2a. Probabilità di avere Sharpe sopra lo SPY, almeno 0,80 | 0,000 | no |
| 2b. Probabilità della serie strategia meno SPY, con lo sconto per 3 versioni, almeno 0,80 | 0,002 | no |
| 3. Segnale rimescolato: il criterio 1 passa al massimo 5 volte su 100 | 0 su 100 | sì |
| 4a. Nessun anno in perdita oltre gli interessi | 7 anni in perdita: 2016, 2018, 2019, 2020, 2021, 2023, 2024 (gli stessi col guadagno composto) | no |
| 4b. t robusto almeno 3 | -1,98 (con i giorni efficaci mai sopra i veri: -1,98) | no |
| 4c. Probabilità con lo sconto almeno 0,80 | 0,018 | no |

## La prova come è scritta
`REGOLE.md` con la «Nota della sessione»; ambiguità chiuse in `AMBIGUITA.md` prima di ogni rendimento.

## Implementazione (file; niente è salvato in git, lo fa la sessione)
* `scarica.py`: 43 trimestri (2013T3-2024T1), 2.000 destinatari l'uno, in `dati/p304/destinatari.parquet`.
* `legame.py`, `legami_elenco.py` -> `legami_a_mano.csv`, `legami_tolti.csv`, `legami.csv` (chiuso alle 17:14, sha256 f3342f12...), `conto_legate.csv`, `controllo_40.csv`.
* `dati.py`: universo e segnale (`dati/p304/universo.parquet`, `universo_per_giro.csv`), aste (`dati/p304/aste.parquet`).
* `conto.py`: conto, esame, rimescolato (`risultati.json`, `giorni.csv`, `posizioni.csv`, `rimescolato.csv`, `varianti.csv`).
* Rifare: `python3 -m stock.ricerca.prova_304.dati universo`, `... dati aste`, `python3 -m stock.ricerca.prova_304.conto`.

## Il legame e i dati
* Società legate con impegni positivi per trimestre: da 104 a 129 (mediana 115), sopra la soglia di 100. Legami: 449, società: 279. Coprono in media il 49% degli importi dei primi 2.000 destinatari.
* Controllo a caso di 40 legami: **2 sbagliati** (ENSCO INC; Integrated Security Technologies), il massimo ammesso. Tolti tutti e due prima dei prezzi.
* Elenco a mano: 225 righe; per 109 il nome è nell'allegato 21 del bilancio della capogruppo, per le altre la fonte è conoscenza generale **non verificata su documento**. Scritto in due tempi, entrambi prima dei prezzi: con la sola prima stesura sei trimestri erano sotto 100 (93-99).
* Universo (segnale possibile e impegni almeno 5% dei ricavi): da 27 a 45 società per giro (mediana 36), 89 società diverse in tutto; in larga parte difesa, servizi allo Stato, sanità.
* Aste: tutte presenti; 3 casi lontani oltre il 5% dalla barra (usata la barra).

## Versioni provate
Tre (V1, V2, V3), tutte in `varianti.csv`. Nello stesso registro c'è una riga di **diagnostica non dichiarata**: la sola gamba lunga di V1 (7,9% l'anno, discesa -44,9%, contro IWM 10,3%), calcolata per controllare che il conto non avesse un errore; non è una versione e non entra nell'esame.

## Risultati per versione (conto da 10.000 $)
| | rendimento l'anno | discesa | Sharpe | finale | operazioni | tasse e spese d'asta | prestito | interessi a debito |
|---|---|---|---|---|---|---|---|---|
| V1 | -6,3% | -48,7% | -0,52 | 5.606 $ | 1.872 | 81 $ | 2.136 $ | 149 $ |
| V2 | -4,3% | -38,6% | -0,52 | 6.772 $ | 1.402 | 61 $ | 790 $ | 0 $ |
| V3 | -10,1% | -62,7% | -0,57 | 3.888 $ | 1.872 | 105 $ | 2.617 $ | 2.024 $ |
| SPY | 15,1% | -33,7% | 0,88 | | | | | |

Probabilità (Sharpe sopra SPY / differenza con lo sconto / con lo sconto): V1 0,000 / 0,002 / 0,018; V2 0,000 / 0,001 / 0,008; V3 0,000 / 0,002 / 0,020. t robusto: -1,98; -2,34 (con i giorni veri -2,30); -1,95.

### Per anno (conto; SPY)
| anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 (da marzo) | -4,8 | 6,3 | -10,0 | 15,3 |
| 2017 | 1,8 | -2,4 | -0,8 | 21,7 |
| 2018 | 0,8 | 2,5 | -0,9 | -4,6 |
| 2019 | -1,3 | -1,2 | -5,5 | 31,2 |
| 2020 | -28,1 | -12,5 | -34,4 | 18,3 |
| 2021 | -21,9 | -20,0 | -25,9 | 28,7 |
| 2022 | 14,9 | -7,2 | 19,4 | -18,2 |
| 2023 | -8,4 | 1,9 | -15,6 | 26,2 |
| 2024 | -1,7 | -2,6 | -5,1 | 24,9 |

Oltre gli interessi (composto) sono in perdita: V1 7 anni; V2 2017, 2019-2024 (7); V3 tutti tranne il 2022 (8).

## Sensibilità (informazione, fuori dall'esame)
| | prestito zero | corti a frazioni | debito compensato dal ricavato |
|---|---|---|---|
| V1 | -3,5% | -6,5% | -6,2% |
| V2 | -3,4% | -5,4% | -4,3% |
| V3 | -6,7% | -10,0% | -7,1% |

Segnale rimescolato (V1): mediana -3,6% l'anno (dal 5° al 95° percentile: -5,9% / -1,9%); 99 giri su 100 rendono più della V1; nessuno batte lo SPY.

## Anomalie e possibili errori
* **Alto**: la V3 (150% per lato, 300% in tutto) non è apribile col margine iniziale americano del 50% per la notte; la scheda dei costi parla solo del margine di mantenimento. V3 ha anche 7 chiusure forzate.
* **Alto**: universo di 27-45 società. La V1 ne compra 25, quindi sceglie poco. Nella V2 le 25 alte e le 25 basse si sovrappongono e si annullano: le gambe vere sono in media 41% lunga e 33% corta; 29 corti su 365 non apribili a quote intere.
* **Alto**: legame per nome al limite del controllo (2 errori su 40); è probabile che restino altri legami sbagliati.
* **Medio**: i nomi dei destinatari sono quelli del registro di oggi (per esempio «L3Harris» sui contratti di prima del 2019) e gli importi sono quelli corretti fino a oggi, non quelli noti allora.
* **Medio**: chi non è nei primi 2.000 destinatari conta zero, e il segnale può saltare.
* **Medio, strumento comune**: in `barre_complete.parquet` la serie di L-3 (`LLL~x`) finisce il 3 gennaio 2017, ma la società fu quotata fino a giugno 2019. Non corretto.
* **Basso**: per HOS tre aste del 2016 distano 47-81% dalla chiusura grezza della barra. Non corretto.
* **Basso**: le società estere con bilanci non in dollari o con le voci internazionali restano senza ricavi e fuori dall'universo.

## Versioni non previste che proporrei
Nessuna. Capovolgere il segnale o cambiare soglia dopo aver visto il risultato sarebbe adattamento.

## Domande aperte
Nessuna che blocchi l'esito.

## Non verificato
* L'elenco a mano (fonti di 116 righe e date di acquisizione da conoscenza generale).
* I legami fuori dal campione di 40.
* Se i corti fossero davvero prestabili nel passato.
* Nessun revisore ha controllato il codice.

## Letture scelte
Tutte le 25 in `AMBIGUITA.md`; le più pesanti: 3 (zero fuori dai primi 2.000), 4 (ricavi), 12 e 17 (universo), 18 (annullamento in V2), 22 (margine).
