# Prova 226: comprare dopo che un grande socio ha venduto il suo blocco (offerte secondarie senza azioni nuove)
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e fonti
Un fondo di investimento privato o un fondatore vende un blocco grande perché deve restituire denaro, non per notizie del giorno; le banche lo collocano a sconto e il mercato deve assorbire in un giorno molte
azioni. La società non ne emette di nuove. Chi compra dopo il collocamento viene pagato per tenere l'eccesso mentre si smaltisce. Fonti: Scholes 1972 («The market for securities: substitution versus price pressure»);
Mikkelson e Partch 1985. **Contro**: Clarke, Dunbar e Kahle trovano rendimenti lunghi negativi dopo le offerte secondarie pure: per questo la tenuta è corta e l'esito non è scontato.

## Dato e disponibilità
* Prospetti 424B4, 424B5 e 424B7 della SEC, gratis. Si tengono quelli con prezzo di collocamento fissato, sottoscrittori nominati e la frase «will not receive any (of the) proceeds»; fuori quelli con azioni anche della
  società, obbligazioni, convertibili, privilegiate, prime quotazioni, rivendite «di tanto in tanto» senza prezzo. Controllato il 30 dicembre: 424B7 con la frase 106-161 l'anno (2018-2024); la ricerca su 424B4/5/7
  dà 222-377 documenti l'anno. Sotto 300 eventi buoni in tutto: «non misurabile».
* Controllo a mano di 40 prospetti a caso: sotto 36 giusti ci si ferma.
* Società con `legame.py`, prezzi Alpaca (`rettifiche.py`, `simboli.py`), SPY da Yahoo.

## Universo
Titoli con prezzo almeno 5 $, scambi medi almeno 10 milioni di dollari al giorno; blocco almeno il 3% delle azioni in circolazione (numero dell'ultimo bilancio depositato prima).

## Segnale e ora
Noto all'ora di accettazione del prospetto (può arrivare fino a due giorni dopo il prezzo: si usa quell'ora, non prima).

## Entrata, uscita, quote, spese
* Entrata: all'apertura della prima seduta che inizia dopo l'accettazione. Uscita: alla chiusura della 20a seduta.
* Conto 10.000 $. 10% per evento, al massimo 10; contro ogni posizione, SPY venduto per lo stesso valore; il resto in contanti a interesse.
* Spese di `stock/README.md`: 0,05% per lato (0,02% su SPY), tasse, prestito 3%, margine dei corti, ricavato dei corti non contro il debito, azioni intere sul corto.

## Versioni (tre; fissata V1)
* **V1 (fissata)**: 20 sedute, coperta. V2: 5 sedute, coperta. V3: V1 ma al posto di una parte dello SPY, senza corti.

## Lettura scritta prima (sulla V1, 2016-2024)
1. Rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 100 giri con le stesse società e date a caso lontane almeno 60 sedute dagli eventi: il criterio passa al massimo in 5.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80.

## Nel 2025-2026
Solo se passa e il revisore dice PASS; stesso codice: più dello SPY, discesa non superiore, netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Lo sconto si chiude già nella notte del collocamento; il socio vende ancora (seconda offerta); deriva negativa lunga; documenti classificati male.
