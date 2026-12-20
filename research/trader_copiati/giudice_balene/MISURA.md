# Il giudice delle balene: la misura in avanti (regole 10-11)

Regole: `GIUDICE_BALENE.md` (regole 10-13 e nota del 27 novembre 2026). **Nessuno giudica questi numeri prima di 8 settimane di giudizi** (regola 12: il 25 gennaio 2027). Ogni conto copiato prende i conti del giudizio in vigore al giro (scritto prima del giro, al più 8 giorni dal suo lunedì): pesi dalle posizioni al giro (conti scelti e mappa delle liquidazioni), ogni conto a esposizione uguale, il totale a esposizione 2 per tutti e tre; prezzi orari, spese (0,05% più lo scarto 0,01% su Bitcoin, Ether e Solana, 0,02% sulle altre) e funding di Binance. «Solo netta» = comprato meno venduto × paniere (Bitcoin, Ether e Solana in parti uguali, senza spese); «netta zero» = netto meno solo netta (la parte propria). G1: ultimo ricalcolo del confronto settimanale (`gate2/exports/ricalcolo_g1_ricerca_*.json`), stesse spese.

| settimana dal | conti (a) / (b) / (c) | (a) | (b) | (c) | (a) − (b) | (a) netta zero | (b) netta zero | (c) netta zero | (a) solo netta | paniere | G1 | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-30 | 0 / 24 / 24 | +0.00% | +27.25% | +27.25% | -27.25% | +0.00% | -3.55% | -3.55% | +0.00% | -17.74% | — | (a) in cassa: meno di 5 «costanti» |
| 2026-12-07 | 4 / 130 / 126 | +0.00% | -4.07% | -4.28% | +4.07% | +0.00% | -1.84% | -2.12% | +0.00% | +0.32% | — | (a) in cassa: meno di 5 «costanti» |
| 2026-12-14 | 4 / 130 / 126 | +0.00% | +5.98% | +6.01% | -5.98% | +0.00% | +0.84% | +0.68% | +0.00% | +2.51% | — | (a) in cassa: meno di 5 «costanti», nessun giudizio valido; in corso |

Le settimane complete, una riga per conto copiato (media, deviazione standard e t delle settimane; correlazione settimanale con il paniere):
* **(a) i «costanti»**: 2 settimane complete, media +0.00% (dev. std +0.00%, t —); a netta zero +0.00%; correlazione con il paniere —.
* **(b) tutti i giudicabili**: 2 settimane complete, media +11.59% (dev. std +22.15%, t 0.74); a netta zero -2.70%; correlazione con il paniere —.
* **(c) «mercato» e «caso» (controllo)**: 2 settimane complete, media +11.48% (dev. std +22.29%, t 0.73); a netta zero -2.83%; correlazione con il paniere —.
