# Prova 116: DIX e GEX come luci per lo SPY. Risultati 2016-2024 (20 dicembre 2026; non giudica la credibilità)
**Cosa può sbagliare**: (1) i valori DIX/GEX sono quelli scaricati il 20 dicembre 2026, non quelli del giorno (rivisti dopo? non misurabile); (2) l'ora di uscita è ignota: con ordine a t+2 la V1 fa Sharpe 0,70, con t+1 (accanto) 0,97, quindi l'esito dipende dal margine di un giorno; (3) effetto già noto al mercato.
Scala: giorni di borsa, ordine all'apertura di t+2, 252 giorni l'anno. Commit regole 64dc700; codice non committato. Seme 116. Dati DIX scaricati il 20/12/2026 (`dati/scarico.txt`), tagliati al 31/12/2024 subito.
SPY tenuto (barre Alpaca, 2016-2024): Sharpe oltre i contanti 0,75 (le regole dicono 0,73), discesa -34%.

| Var. | Sharpe oltre contanti | t robusto | prob. N=6 / 12 / 116 | prob. batte SPY | discesa conto | anno composto oltre | costo/anno | anni negativi | cambi | esito |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 DIX | 0,70 | 2,47 | 0,97/0,97/0,96 | 0,44 | -22% | 8,9% | 1,18% | 2022 | 503 | non passa |
| V2 GEX | 0,71 | 2,27 | 0,97/0,97/0,96 | 0,45 | -32% | 8,4% | 0,49% | 2022 | 211 | non passa |
| V3 due luci | 0,78 | 2,57 | 0,98/0,98/0,98 | 0,54 | -26% | 11,6% | 0,30% | 2022 | 127 | non passa |
| V4 lungo-corto | 0,74 | 2,57 | 0,98/0,98/0,97 | 0,48 | -25% | 11,3% | 0,44% | 2022 | 153 | non passa |
| V5 quota dosata | 0,79 | 2,53 | 0,99/0,98/0,98 | 0,55 | -32% | 11,8% | 0,56% | 2018, 2022 | 594 | non passa |
| V6 voto | 0,74 | 2,50 | 0,98/0,98/0,97 | 0,50 | -23% | 7,9% | 1,03% | 2022 | 1016 | non passa |
| V7 caso (200) | mediana 0,72, p5 0,59, p95 0,83 | | | | | | | | | controllo |
| V8 spostato | 0,74 | 2,35 | 0,98/0,98/0,97 | 0,48 | -34% | 11,4% | 0,30% | 2022 | 129 | controllo |

* Esame scritto prima: **nessuna variante promettente**. Tutte hanno il 2022 negativo (V5 anche il 2018) e il t robusto sotto 3 (2,27-2,57); nessuna batte lo SPY con probabilità 0,80. V3 (0,78) sta sotto il 95° percentile del caso (0,83), rango 0,835; V8 (0,74) vale quasi quanto V3, non «molto meno». Discesa V1-V3 meglio dello SPY (-34%).
* Variante migliore per Sharpe: V5 (0,79), poi V3 (0,78); vicine: V3 e V8 quasi uguali, V4 -0,04 da V3. V3 in giorni fuori: 6% (beta 0,79).
* Controlli: rendimento giornaliero minimo/massimo: V1 e V3 -10,8%/+6,8%, V2 -7,5%/+5,5%, V4 -10,8%/+7,8%, V5 -7,3%/+6,5%, V6 -7,2%/+4,5%, V8 -10,8%/+8,7%. Leva massima 1,00 (V5 1,25). V4: nessuna chiusura forzata, conto mai sotto zero; corto il 2% dei giorni. Nessuna chiusura forzata in nessuna variante.
* Dati: price del file contro ^GSPC (Yahoo): 99,94% dei giorni sotto 0,05% (massima differenza 0,12%); nessun giorno di borsa 2016-2024 senza riga DIX.
* Accanto, senza giudicare (`risultati/risultati.json`): 2016-2019 Sharpe V3 1,34 contro SPY 1,03; 2020-2024 V3 0,54 contro SPY 0,64. 2022: V3 -22% contro SPY -20%, le luci restano verdi. Metà costi: V3 0,79, V1 0,75. DIX da solo e GEX da solo: stesso 2022 negativo (-21%, -31%). Luce della 96-V4 e della 113-V1 (V3): correlazione 0,13 e 0,07, giorni uguali 76% e 72%.
* File: `prova.py`, `varianti.csv` (8 righe), `test_prova116_regole.py` (6 test), `risultati/` (rendimenti giornalieri, posizioni, controllo a caso, json).

## Letture scelte
Prezzi Alpaca (cache `barre_alpaca`, SPY 2016-2024, nessun ricorso a Yahoo per SPY); ^GSPC da Yahoo solo per il controllo dei dati. Percentile: confronto stretto, numpy lineare sui 504 valori precedenti; righe del file = giorni di borsa. Riequilibrio al bersaglio a ogni apertura, costo sullo scambio (0,02% per lato, tassa SEC sulle vendite, anche corti). Interessi dei contanti sulla parte non lunga (anche sul corto); prestito 3% su corto e parte oltre 100%. Margine 25%/30% controllato alla chiusura. N=12 e N=116 con la V dei soli Sharpe delle sei candidate; «tutte» = 116 (numero della prova, non letto dal registro). V7: blocchi con lunghezza geometrica, stessa frazione esatta. Luci 96/113: «in posizione» = quota SPY sopra zero. Esito «non passa» = anni negativi o t sotto 3 o N=6 sotto 0,80 (esame scritto prima).
