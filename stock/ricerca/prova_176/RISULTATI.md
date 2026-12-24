# Prova 176: il modello T5 su 1.000 titoli mai guardati. Controllo PASSATO (24/12/2026)
Il modello T5 della 175, allenato solo sui 500 titoli più scambiati e non ritoccato, applicato ai titoli dal 501 al 1.500: 25 comprati e 25 venduti allo scoperto all'asta di chiusura, chiusi all'asta d'apertura. Rendimenti oltre gli interessi, leva 1. Revisione in corso (`stock/revisioni/2026-12-24-prova-176.md`).

| | 2018-2024 | 2025 (dal 10/1) - 11/12/2026, mai guardato |
|---|---|---|
| Rendimento annuo | **18,6%** (12,0 / 3,7 / 45,2 / 30,6 / 11,5 / 10,9 / 15,9) | **20,4%** (26,3 e 12,8) |
| Sharpe, t | 2,31, 6,1 | 1,80, **2,49** |
| Giorni, mesi buoni | 56,3%, 73,8% | 51,4%, 79,2% |
| Discesa peggiore, notte peggiore | −7,1%, −2,9% | −7,5%, −3,7% |
| +0,01 / +0,02 / +0,05% per lato | 13,5 / 8,5 / −6,6% | 15,3 / 10,3 / −4,8% |
| La 13 da sola sugli stessi titoli | 13,5% | 5,2% |
| Mercato (beta con la notte dello SPY) e resto | 0,14, resto 17,1% | 0,23, resto 18,1% (t 2,27) |

**Lettura scritta prima**: sviluppo t almeno 3 e 6 anni su 7 (fatto: 6,1 e 7 su 7); 2025-2026 due anni in guadagno e t almeno 1 (fatto: 2,49). **Il T5 è confermato su dati che non aveva mai visto**, né il modello né noi.
**Controllo a caso**: previsioni rimescolate fra titoli della stessa oscillazione, 12 volte: media 2,2% l'anno, massimo 3,9%, contro 18,6%. Senza 2020-2021: 10,8% l'anno, t 3,6.
**Unione metà titoli grandi (175) e metà medi (176)**: 2018-2024 21,9% l'anno, Sharpe 2,85, discesa −5,8%, 58% di giorni e 83% di mesi buoni; 2025-2026 19,8%, Sharpe 1,65, −7,2%, 52% di giorni e 75% di mesi. A leva 2: 43,8% e 39,6% l'anno, discesa −11,4% e −14,2% (SPY tenuto: 13,6% e 11,3%, −33,8% e −18,8%).
**Limiti**: prezzo d'asta ufficiale preso come prezzo pagato (mai provato con ordini veri); corti difficili da prestare non tolti; prime sedute di gennaio 2025 perse; mancano società uscite dalla borsa non presenti nell'elenco di Alpaca.
