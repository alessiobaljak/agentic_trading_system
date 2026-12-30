# Prova 236: il rimbalzo del Nasdaq (la 35) con la leva (regole scritte il 30 dicembre 2026, prima del calcolo ufficiale)

Miglioramento di una strategia già nel paper, non un'idea nuova. Nasce dalla domanda del proprietario del 30 dicembre: «C'è una strategia senza anni in perdita?». La 35 sta nel QQQ solo il 17% delle sedute e
nel 2016-2024 non ha anni in perdita, ma rende meno dello SPY: a leva 2, quella già usata sul secondo demo, i soldi fermi lavorerebbero di più.

**Dichiarato prima**: la sessione principale ha già visto una stima rapida a leva 1, 1,5 e 2 sulla serie salvata (a leva 2 circa 20% l'anno e −26% nel 2016-2024, 2016 leggermente in perdita) e la 35 ha già visto il 2025-2026. Questa
prova serve a rifare il conto bene, con tutte le spese, e a sapere se regge; non è una scoperta e la conferma vera è solo in avanti.

## Regola (la stessa della 35, non si tocca)
QQQ: posizione della chiusura nella barra del giorno (prezzi grezzi) sotto 0,10 → comprato all'apertura del giorno dopo, venduto alla chiusura della seconda seduta dopo il segnale; nessuna nuova entrata mentre si è dentro. Codice:
`stock/ricerca/prova_035/prova.py` e `stock/paper/aggiorna.py`. Conto di 10.000 $. Fuori dal mercato i soldi non rendono niente (come sul demo); accanto, con gli interessi.

## Versioni (due; fissata la A)
* **A (fissata)**: quota 200% del conto.
* B: quota 150%.
La 35 a quota 100% si rifà come controllo di parità con la serie salvata (scarto al massimo 0,00001 al giorno).

## Spese (`stock/README.md`)
Scarto 0,02% per lato, tasse SEC e FINRA sulle vendite, debito 6,75% l'anno su 360 giorni sulla parte oltre il 100% per ogni notte di calendario, margine minimo del 30% controllato ogni giorno, dividendi. Frazioni ammesse: solo ordini al
rialzo, non alle aste. Accanto: scarto doppio, 0,05% per lato, ed entrata 5 minuti dopo l'apertura (barre al minuto, se ci sono).

## Lettura (sul 2016-2024, tutte per la A)
1. Rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=2`; serie differenza con lo sconto).
3. Segnale rimescolato: 100 giri con lo stesso numero di operazioni, della stessa durata, in giorni a caso: il criterio 1 passa al massimo in 5.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80; accanto gli anni col guadagno composto.
Si riporta anche: cosa succede togliendo i 5 episodi migliori; il 2000-2015 (la serie esiste) come informazione; quante notti a leva 2 cadono nei crolli (febbraio 2018, marzo 2020) e la perdita peggiore in una sola operazione.

## Il 2025-2026
Per la 35 è già aperto (17 dicembre). Per questa versione si calcola solo se passa la lettura e il revisore dà PASS: rende più dello SPY con discesa non superiore. Poi, se passa, una riga nuova nel paper accanto alla 35, che resta com'è.

## Cosa la farebbe fallire
Una discesa forte presa a leva 2 in una sola operazione; il debito e lo scarto che mangiano operazioni piccole; il guadagno concentrato in pochi rimbalzi del 2020-2022.
