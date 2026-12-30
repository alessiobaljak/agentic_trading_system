# Prova 254: comprare prima che il fondo «momentum» cambi le sue azioni (regole scritte prima, 30 dicembre 2026)

## Perché
Il fondo MTUM copia l'indice MSCI USA Momentum, che cambia due volte l'anno (chiusura dell'ultima seduta di maggio e di novembre) con una regola pubblica fatta solo di prezzi. Deve comprare le entranti a quell'ora, a
qualunque prezzo: chi le compra prima gliele rivende. Fonti: Wang, Yao e Yelekenova, «ETF rebalancing, hedge fund trades, and capital market» (riassunto: quantpedia.com/etf-re-balancing-and-hedge-fund-front-running-trades/);
Harvey e altri, «The unintended consequences of rebalancing», NBER 33554; Li, «Should passive investors actively manage their trades?»; metodo MSCI (msci.com, «Momentum Indexes Methodology»). Nessuno studio trovato
misura proprio MTUM.

Doppioni (solo nomi): parenti 227 (ribilanci trimestrali dell'S&P 500), 65 (fondi di fattore quotati), 92 (momento fra azioni). «MTUM», «predator», «iShares»: nessuna prova. Domanda diversa: non «il momento rende», ma il
prezzo nei giorni prima di un acquisto obbligato; la gamba è coperta.

## Dati (gratuiti)
Solo prezzi Alpaca dal 2016 (con `correggi()`, senza volume zero, universo da `simboli_noti()`), capitalizzazione dai bilanci (`ricerca/dati/conti/`, con `legame.attacca()`), BIL o il tasso dei buoni del Tesoro per il
rendimento in eccesso, SPY come in `stock/README.md`. L'universo «MSCI USA» si approssima con le 600 società americane più grandi per capitalizzazione.

## Segnale (noto alla chiusura, 11 sedute prima del ribilanciamento)
Punteggio come nel metodo MSCI: rendimento a 6 e a 12 mesi, saltando l'ultimo mese, meno il tasso, diviso la volatilità settimanale di 3 anni (con i dati che ci sono, almeno 52 settimane); i due punteggi
standardizzati e mediati a metà. **Lista prevista** = prime 125. **Entranti** = nella lista di oggi e non in quella calcolata, con la stessa regola, al ribilanciamento precedente; **uscenti** = il contrario.
Primo evento: il primo ribilanciamento in cui le due liste si possono calcolare (atteso novembre 2017; circa 15 eventi). Si dice quante entranti previste compaiono poi nell'elenco vero del fondo (moduli N-PORT della SEC,
dal 2019), solo come controllo.

## Entrata, uscita, quote
* Entrata all'asta di apertura della decima seduta prima del giorno di ribilanciamento; uscita all'asta di chiusura di quel giorno.
* Conto 10.000 $, SPY per intero. V1 (**fissata**): sopra, 40% nelle entranti a pesi uguali e 40% di SPY venduto allo scoperto (cioè 40% dello SPY passa sulle entranti). V2: 40% lungo entranti e 40% corto uscenti, sopra lo
  SPY. Con quote intere allo scoperto si dice quante posizioni corte non si aprono con 10.000 $.
* V3: come V1 con in più i cambi dell'indice S&P 500 Momentum (terzo venerdì di marzo e settembre; punteggio del metodo S&P, universo S&P 500 approssimato dalle prime 500), stesse finestre.
* Spese di `stock/README.md`: scarto 0,02% sulle 100 più scambiate e SPY, 0,05% sulle altre, 0 nelle aste più 0,0043 $ per azione per lato; prestito 3% sui corti (accanto: zero), dividendi, margine, 6,75% sul debito.

## Versioni
Tre: V1 (fissata), V2, V3. `n_versioni=3`.

## Lettura scritta prima (tutte, sul 2016-2024, per V1)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: al posto delle entranti, a ogni evento lo stesso numero di azioni a caso fra le prime 250 del punteggio che erano già in lista (stesso «momento», senza acquisto obbligato); il criterio 1
   passa al massimo in 5 giri.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

Nota onesta scritta prima: la gamba è piccola (circa 20 giorni l'anno) e con lo SPY sempre tenuto gli anni in cui lo SPY perde rendono molto improbabile passare l'esame intero. Si calcola lo stesso.

## 2025-2026 (solo se 1-4 passano e il revisore scrive PASS)
Stesso codice: V1 batte lo SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Guadagno che resta con le azioni a caso del punto 3 (allora è solo momento); effetto di un solo evento (novembre 2020); meno di 40 entranti su 100 giuste rispetto all'elenco vero del fondo.

## Si consegna
`eventi.csv` (date, entranti, uscenti), `varianti.csv`, `AMBIGUITA.md`, `RISULTATI.md` (differenza evento per evento).
