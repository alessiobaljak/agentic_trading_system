# Prova 246: il fornitore segue in ritardo il suo grande cliente

Scritte il 30 dicembre 2026, prima di ogni calcolo. Parenti (solo i nomi): 94 «i grandi del settore guidano i piccoli», 187 «gemelli di testo», 214 «stessa zona e settore diverso». Domanda diversa: il legame è la **vendita dichiarata** fra due società.

## Perché dovrebbe funzionare
Chi segue il fornitore non aggiorna subito il prezzo per le notizie del cliente. Cohen e Frazzini, «Economic links and predictable returns», Journal of Finance, 2008 (1980-2004, circa 1,5% al mese fra estremi).
Contro: la replica «Customer momentum», arXiv 2301.11394 (2023), trova dopo il 2004 un effetto più piccolo e non distinguibile da zero pesando per grandezza. Dato mai usato: i clienti dichiarati nelle note dei bilanci in formato XBRL.
Stima: 1-3% l'anno sopra lo SPY, probabilità di passare circa 6% (stima).

## Dati
SEC «Financial Statement and Notes Data Sets» (gratuiti, dal 2009): dimensione «MajorCustomers» con la quota di ricavi; data di accettazione del bilancio. **Raggiungibilità e numero di legami con nome non controllati** (SEC fermata dal blocco): primo passo del ricercatore; se il cliente è quasi sempre anonimo («Cliente A»), si scrive quante coppie restano.
Il nome del cliente si collega a una società quotata per nome esatto dopo pulizia, con la regola scritta prima dei rendimenti (`legame.py` per le serie). Prezzi Alpaca dal 2016.

## Universo e segnale
Fornitori NYSE, Nasdaq, NYSE American con prezzo almeno 5 $ e controvalore mediano almeno 1 milione di $. Legame valido dalla data di accettazione del bilancio, per 15 mesi. Alla chiusura dell'ultima seduta del mese: rendimento del mese dei clienti quotati, pesato per la quota di ricavi.

## Esecuzione e quote
Entrata e ricambio all'asta d'apertura della prima seduta del mese dopo. Primi e ultimi quinti dei fornitori, pesi uguali, azioni intere (si contano le posizioni non apribili con 10.000 $).
Spese di `stock/README.md`: 0 di scarto in asta più 0,0043 $ per azione per lato, tasse sulle vendite, prestito 3%, dividendi, debito 6,75% sui lunghi oltre il 100%, margini dei corti.

## Versioni (3)
* **V1 (fissata)**: 100% SPY, più 50% comprato sul primo quinto e 50% venduto sull'ultimo.
* V2: solo lunghi: il conto intero nel primo quinto al posto dello SPY.
* V3: come V1 con segnale e ricambio a settimana.

## Lettura scritta prima (tutte le condizioni, su V1, 2016-2024)
1. Rende più dello SPY (rendimento totale, Yahoo) degli stessi giorni con discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutti e due i numeri almeno 0,80 (`stock/README.md`), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato, 100 giri: clienti scambiati a caso fra i fornitori dello stesso mese; il criterio del punto 1 passa in al massimo 5 giri.
4. Esame intero (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Conto di partenza 10.000 $.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Pochi clienti con nome; effetto ormai sfruttato; pochi fornitori per quinto e quindi rumore grande.
