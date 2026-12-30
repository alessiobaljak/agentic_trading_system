# Prova 245: il fondo quotato rimasto indietro rispetto ai fondi uguali a lui

Scritte il 30 dicembre 2026, prima di ogni calcolo. Parenti (solo i nomi): 156 «fondi obbligazionari quotati comprati quando costano meno di quello che contengono», 93 «arbitraggio statistico sui residui», 33 «coppie di azioni», 59.
Domanda diversa: tutte le classi di fondi, e il confronto è col prezzo dei fondi quasi identici alla stessa ora, non con il valore dichiarato né con azioni.

## Perché dovrebbe funzionare
Un ordine grosso su un fondo poco scambiato ne sposta il prezzo rispetto ai gemelli; chi porta liquidità contraria incassa il ritorno. Petajisto, «Inefficiencies in the pricing of exchange-traded funds», Financial Analysts Journal, 2017:
scarti economicamente grandi soprattutto nei fondi esteri e su titoli poco liquidi, circa 7% l'anno **prima** delle spese, su dati di anni fa. Stima: 0-3% l'anno sopra lo SPY, probabilità di passare circa 7% (stima).

## Dati
Barre giornaliere e aste di Alpaca dal 2016 (piano gratuito, `stock/README.md`), dividendi veri, barre a volume zero buttate. Elenco dei fondi da `simboli_noti()` di `simboli.py`, anche chiusi.

## Universo e gruppi
Ogni 31 dicembre, solo con i 252 giorni precedenti: fondi senza leva e non inversi, controvalore mediano almeno 1 milione di $; un gruppo è l'insieme di almeno 3 fondi in cui **ogni coppia** ha correlazione dei rendimenti totali giornalieri almeno 0,98
(a partire dalla coppia più correlata, un fondo in un solo gruppo). Il gruppo vale per l'anno dopo. Primo anno di lettura: 2017.

## Segnale, esecuzione, quote
* Alla chiusura del giorno t (noto alle 16:00): scarto = logaritmo del prezzo corretto del fondo meno la media di quello degli altri del gruppo, meno la mediana dello stesso scarto nelle 20 sedute prima.
* Segnale se lo scarto è sotto -0,5% e sotto -3 volte la sua variabilità delle 60 sedute prima.
* Entrata all'asta d'apertura di t+1 (mai alla chiusura che ha dato il segnale): comprato il fondo indietro, venduto allo scoperto il più scambiato del gruppo, 25% del conto per gamba, al massimo 2 coppie, sopra il 100% SPY.
* Uscita all'asta d'apertura dopo la prima chiusura con scarto a zero o sopra, al più tardi dopo 5 sedute. Più segnali lo stesso giorno: prima il più lontano.
* Spese: tasse SEC e FINRA, aste 0 di scarto più 0,0043 $ per azione per lato, e accanto (nel criterio) **0,05% per lato** se il fondo scambia meno di 10 milioni al giorno; prestito 3%, dividendi, debito 6,75% sui lunghi oltre il 100%, margini di `stock/README.md`.

## Versioni (3)
* **V1 (fissata)**: come sopra. V2: soglia -1%. V3: come V1, solo gruppi in cui i fondi detengono titoli esteri (dalla descrizione del fondo, scritta prima dei rendimenti).

## Lettura scritta prima (tutte le condizioni, su V1, 2017-2024)
1. Rende più dello SPY (rendimento totale, Yahoo) degli stessi giorni con discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutti e due i numeri almeno 0,80 (`stock/README.md`), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato, 100 giri: stesse date e stessi gruppi, fondo del gruppo scelto a caso; il criterio del punto 1 passa in al massimo 5 giri.
4. Esame intero (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Conto di partenza 10.000 $. Il 2016 serve solo a formare i gruppi.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Lo scarto si chiude già all'apertura di t+1; gli scarti sono solo prezzi d'asta di fondi quasi fermi; spese sopra il guadagno.
