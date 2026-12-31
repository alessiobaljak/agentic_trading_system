# Prova 273: anticipi dei clienti. Risultati (31 dicembre 2026, solo 2016-2024)

## Riepilogo
**Esito secondo la lettura scritta prima: non passa** (tre condizioni su quattro mancate: la 1, la 2 e la 4; corretto dalla sessione principale il 31/12, prima c'era scritto due). Con i giorni efficaci tagliati ai giorni veri l'esito non cambia.
**esame intero: no** (t robusto 2,43 sotto 3; anni in perdita oltre gli interessi: solo il 2022, anche contando col guadagno composto).
Il periodo dal 2025 non è stato aperto né letto.

| Condizione (V1) | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non superiore | 20,8% l'anno contro 14,7%; discesa -42,5% contro -33,7% | **no** (discesa) |
| 2a. Probabilità di Sharpe sopra lo SPY, almeno 0,80 | 0,54 (tagliata 0,53); Sharpe oltre gli interessi 0,77 contro 0,74 | **no** |
| 2b. Serie differenza con lo sconto per 2 versioni, almeno 0,80 | 0,92 (t robusto della differenza 1,51, tagliato 1,41) | sì |
| 3. Segnale rimescolato: il criterio 1 passa al massimo in 5 giri su 100 | 0 giri | sì, ma dice poco (vedi sotto) |
| 4a. Al massimo un anno in perdita oltre gli interessi | uno, il 2022 (-31%) | sì |
| 4b. t robusto almeno 3 | 2,43 (tagliato 2,28; con 65 ritardi 2,71) | **no** |
| 4c. Probabilità almeno 0,80 | 0,99 (senza sconto 0,99, tagliata 0,99) | sì |
| Almeno 30 società ammesse (fallisce se meno in un mese su quattro) | minimo 148, nessun mese sotto 30 | sì |

## La prova come è scritta e scala di tempo
Regole in `REGOLE.md`. Segnale: «l'ultima seduta del mese, dopo la chiusura, con i soli bilanci depositati prima di quel giorno [...] le 50 più alte con G maggiore di zero»; entrata «asta d'apertura della seduta dopo»; pesi uguali. Barre giornaliere, ribilancio mensile.

## Implementazione
`dati.py` (prezzi, classifica, bilanci, segnale), `controllo_g.py` (i G più alti), `conto.py` (aste, conto, rimescolato, esame), `conteggi.py`, `senza_prezzi.py`. Dati di passaggio in `dati/p273/` (`segnale.parquet`, `aste.parquet`; il pannello `lungo.parquet` è cancellato e si rifà con `dati.py`).
Per rifare: `python3 -m stock.ricerca.prova_273.dati`, poi `... .conto aste`, `... .conto prova`, `... .conteggi`. Seme 273. Nessun salvataggio in git (commit: nessuno).

## Versioni provate
Due (V1 e V2), registrate in `varianti.csv`. Nessun'altra variante.

## Risultati (2 maggio 2016 - 31 dicembre 2024, 2.182 giorni, netti)
| | Annuo composto | Discesa peggiore | Sharpe | Sharpe oltre gli interessi | 10.000 $ diventano | t robusto | Spese l'anno | Scambiato l'anno (acquisti + vendite) |
|---|---|---|---|---|---|---|---|---|
| V1 | 20,8% | -42,5% | 0,85 | 0,77 | 51.497 | 2,43 | 0,1% | 4,0 volte |
| V2 | 18,0% | -36,2% | 0,88 | 0,79 | 41.805 | 2,52 | 0,1% | 2,2 volte |
| SPY | 14,7% | -33,7% | 0,86 | 0,74 | | | | |
| RSP (solo informazione) | 11,5% | -39,0% | 0,68 | | | | | |

V2: probabilità di Sharpe sopra lo SPY 0,56; serie differenza 0,91; esame intero no (t 2,52). Non conta per la lettura.

Anno per anno, V1 (il 2016 parte a maggio):

| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Composto oltre gli interessi | 12,4 | 39,4 | 6,2 | 38,8 | 38,8 | 22,5 | -31,0 | 41,2 | 15,5 |
| Composto meno SPY | 2,9 | 18,7 | 12,7 | 9,6 | 20,8 | -6,2 | -10,8 | 20,2 | -4,3 |

### Segnale rimescolato (100 giri)
Rendimento annuo dei giri: mediana 15,4%, da 11,3% a 19,3%; nessuno arriva al 20,8% di V1. 61 giri su 100 rendono più dello SPY, **nessuno** ha discesa non peggiore dello SPY.
Il criterio 3 quindi è superato per la discesa, che nessun paniere di queste società rispetta; da sola non è una prova che G scelga bene.

## Variante migliore e sensibilità
La versione che conta è V1. V2 (metà SPY) ha Sharpe un po' più alto e discesa più piccola, con meno rendimento; nessuna delle due passa. Non sono state fatte prove di sensibilità (non previste).

## Società
| Anno | Ammesse al mese (media) | minimo | con G>0 | Società ammesse | di cui poi uscite dalla borsa | Società scelte | di cui poi uscite | Voci diverse fra le due date (ammesse / scelte) |
|---|---|---|---|---|---|---|---|---|
| 2016 | 174 | 155 | 130 | 246 | 94 | 92 | 41 | 0% / 0% |
| 2017 | 167 | 148 | 125 | 263 | 95 | 112 | 46 | 0% / 0% |
| 2018 | 156 | 150 | 111 | 264 | 78 | 113 | 38 | 23% / 23% |
| 2019 | 174 | 155 | 114 | 295 | 81 | 125 | 31 | 43% / 44% |
| 2020 | 195 | 181 | 138 | 330 | 71 | 118 | 28 | 6% / 4% |
| 2021 | 214 | 201 | 161 | 352 | 63 | 118 | 23 | 2% / 3% |
| 2022 | 236 | 221 | 174 | 371 | 51 | 108 | 17 | 1% / 0% |
| 2023 | 278 | 265 | 209 | 386 | 38 | 93 | 10 | 1% / 2% |
| 2024 | 272 | 265 | 192 | 376 | 14 | 102 | 2 | 1% / 0% |

«Uscite poi» = la serie dei prezzi finisce prima del dicembre 2024. Mese per mese: `ammesse_per_mese.csv`. Il cambio di regola del 2018 (voci «differiti» contro voci «da contratto») pesa su 2018 e 2019.
Uscite mentre il titolo era in mano: 38, tutte acquisizioni con prezzo fermo sull'offerta, nessuna serie che riprende dopo.

### Senza prezzi
Società con un bilancio annuale che passa i filtri contabili ma senza serie di prezzi legata (`senza_prezzi.csv`):

| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| 238 su 647 | 236 su 664 | 192 su 580 | 203 su 655 | 182 su 607 | 183 su 660 | 187 su 668 | 241 su 902 | 200 su 790 |

Di queste, 8-21 l'anno hanno un attivo sopra 1 miliardo. Dentro ci sono emittenti di solo debito e società non quotate, ma anche società quotate.

## Controllo dei G più alti (primo passo, prima dei rendimenti)
`primi20.txt`: errori di dato 0 su 20 (dettaglio in `AMBIGUITA.md`, punto 14). Guardate le voci depositate in XBRL, non i documenti stampati.

## Esecuzione
Prezzo d'asta per 5.813 scambi di V1 su 5.862 (99%); gli altri all'apertura della barra. I campi `asta` e `barra` in `risultati.json` contano invece tutte le caselle serie-giorno, comprese quelle mai scambiate: non vanno letti come quota degli scambi.
Mosse di un giorno oltre il 40% fra i titoli tenuti: 13 (elenco in `risultati.json`). Dai nomi e dalle date sembrano notizie di società (acquisizioni, esiti di studi, trimestrali, marzo 2020): a memoria, non verificate su un'altra fonte.
Che le 38 uscite siano acquisizioni è dedotto dai nomi e dal prezzo fermo prima dell'uscita, non da un elenco ufficiale.

## Anomalie e possibili errori di motore o dati
* **Alto. Legame fra serie e società incompleto** (`legame.py`). Società americane quotate non hanno legame (per esempio Steelcase SCS e American Axle AXL) o lo hanno solo da quando usano il simbolo nuovo mentre i prezzi stanno sotto quel simbolo dall'inizio
  (Coterra CTRA dall'ottobre 2021 anche se prima era COG; lo stesso per Dayforce DAY), o la serie è sotto il nome vecchio e il legame sotto il nuovo (SQ e XYZ). Restano fuori dalla classifica e quindi dalle ammesse. Effetto sul risultato: non misurato.
* **Medio. L'esame conta più giorni efficaci di quelli veri** (2.472 su 2.182 per V1): qui non cambia l'esito.
* **Medio. Società estere** senza moduli degli amministratori (ricevute di deposito, canadesi) non sono nella classifica delle 1.500 (lettura scelta, punto 2).
* L'elenco `senza_societa.csv` è quello delle serie senza legame fra le più scambiate.

## Cosa non è verificato
I documenti stampati dei bilanci; la correzione del legame; le mosse grandi su una seconda fonte; che le regole fossero committate prima del calcolo (l'incarico vietava di leggere la storia di git); nessuna revisione indipendente.

## Varianti non previste che proporrei
Nessuna: la prova è fallita e non propongo ritocchi.

## Domande aperte
* Il difetto del legame (Alto) va corretto da chi possiede `legame.py`? Tocca tutte le prove con bilanci o moduli.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (punti 1-17), con l'ora.
