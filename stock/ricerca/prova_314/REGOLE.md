# Prova 314: il ribilancio di fine giornata dei fondi a leva sulla volatilità (VIXY)

Regole scritte il 31 dicembre 2026 (giorno di questa sessione), prima di ogni rendimento. Idea dello scout delle azioni.

## Perché dovrebbe funzionare
I fondi a leva e quelli inversi sulla volatilità (indice VIX a breve scadenza, come UVXY a leva e SVXY inverso) devono riportare ogni giorno la leva al
valore dichiarato. Chi è a leva 2 e chi è a meno 1 devono fare la stessa cosa: **comprare** contratti sul VIX se la giornata è salita, **venderli** se è
scesa, qualunque sia il prezzo, e lo fanno vicino al regolamento del giorno. La quantità si calcola in anticipo: leva per (leva meno uno) per patrimonio per
movimento del giorno. Sul VIX i movimenti giornalieri sono grandi e il mercato dei contratti è piccolo rispetto a quello dell'S&P 500, quindi l'ordine obbligato
pesa di più. Paga chi detiene questi fondi.

## Fonti
* Karamfil Todorov, «Passive Funds Actively Affect Prices: Evidence from the Largest ETF Markets», BIS, 2019 e versioni successive
  (ktodorov.com/files/research/Todorov_JMP_Main_text.pdf): il ribilancio della leva amplifica i movimenti dei contratti sul VIX e sulle materie prime.
* Søren Brøgger, «The market impact of predictable flows: Evidence from leveraged VIX products», Journal of Banking and Finance, 2021
  (sciencedirect.com/science/article/abs/pii/S0378426621002363): l'effetto si vede a fine giornata e rientra nella notte.
* Lo scout ha letto solo i riassunti trovati con la ricerca, non i testi interi.

## Parenti (solo nomi) e domanda diversa
* 68 (fondi a leva: SPY e QQQ dalle 15:30): stesso meccanismo, ma su un mercato enorme. Qui la domanda è se conta dove i fondi obbligati sono grandi rispetto
  a ciò che comprano: la volatilità. Studi diversi (Todorov, Brøgger).
* 58 e 235 (volatilità negoziata tenuta a giorni, secondo la curva): qui si tiene solo l'ultima mezz'ora, e solo dopo un movimento forte.

## Dati e disponibilità
* Barre di Alpaca (piano gratuito, storico di tutte le borse) di **VIXY** dal 2016: barre al minuto per i prezzi di segnale, entrata e uscita; apertura del
  giorno dopo per la versione C. Controllato il 31 dicembre 2026 con le barre a mezz'ora 2016-2024 (`stock/ricerca/dati/p314/VIXY_30min.parquet`,
  letto con `stock/ricerca/dati_comuni.py`, `barre_alpaca`). I dati di VIXY per la prova si fermano al 31 dicembre 2024.
* Due letture: prezzi rettificati per i rapporti (VIXY ha molti raggruppamenti di azioni: il movimento si calcola sempre sulla serie rettificata) e prezzi grezzi
  per le quote intere.
* Spesa di dati e di soldi: zero.

## Universo
Il solo fondo VIXY (ProShares, a leva 1, segue l'indice a breve scadenza dei contratti sul VIX). Non si negoziano UVXY o SVXY.

## Segnale (ora di New York)
* x = prezzo di VIXY alle 15:30 (chiusura del minuto 15:29) diviso il prezzo di chiusura regolare di ieri (chiusura del minuto 15:59), meno 1.
* Noto alle 15:30. Scatta se |x| raggiunge la soglia. Le mezze giornate di borsa sono escluse (calendario di Alpaca, anche se ci sono barre dopo la chiusura).

## Entrata, uscita, quote
* Se x è sopra la soglia: si compra VIXY. Se è sotto il meno della soglia: si vende allo scoperto VIXY.
* Entrata: ordine a mercato, prezzo di apertura del minuto 15:31. Uscita: ordine a mercato, prezzo di apertura del minuto 15:59.
* Quota: il 100% del conto (conto di partenza 10.000 $), quote intere al prezzo grezzo. Una operazione al giorno al massimo. Il resto in contanti con interessi.
* Con 10.000 $ si apre ogni posizione; il ricercatore conta quelle non apribili. Sono operazioni aperte e chiuse in giornata: dal giugno di quest'anno la regola
  dei 25.000 dollari per chi opera in giornata non c'è più (FINRA, Regulatory Notice 26-10); va controllato sul conto demo come la applica Alpaca.

## Spese (`stock/README.md`)
* Scarto e slittamento 0,05% per lato (VIXY non è fra i titoli più scambiati dell'elenco). Commissioni zero; tasse SEC e FINRA sulle vendite.
* In giornata non si paga prestito. La versione C paga il 3% l'anno sulle notti vendute allo scoperto e controlla il margine ogni giorno.
* Accanto, solo come informazione: scarto doppio; solo il lato comprato (se il prestito non fosse disponibile).

## Versioni (tre; fissata la A)
* **A, fissata**: soglia 4%, entrata 15:31, uscita 15:59.
* **B**: soglia 2%, per il resto come A.
* **C**: la A, poi il rientro: alle 15:59 si rovescia la posizione (venduto dopo un giorno salito, comprato dopo un giorno sceso) e si chiude all'apertura
  regolare del giorno dopo; scarto 0,05% anche sull'apertura, perché l'asta di VIXY è piccola. La notte dopo un giorno in salita la posizione è venduta sulla
  volatilità: il rischio di un salto è grande e il conto lo deve mostrare.

## Conteggio dei casi (nessun rendimento guardato)
Barre a mezz'ora 2016-2024, x alle 15:30. Soglia 4%: 532 giorni (255 in salita, 277 in discesa), per anno fra 25 e 86. Soglia 2%: 1.142 giorni, ogni anno almeno 90.
Scambiato mediano di VIXY nell'ultima mezz'ora: fra 4 e 20 milioni di dollari a seconda dell'anno, quindi un ordine da 10.000 $ ci sta.

## Come può chiudere in guadagno un anno in cui la borsa scende forte
La versione fissata sta in contanti quasi sempre e non tiene la borsa: nei giorni di paura la volatilità sale molto, i fondi obbligati devono comprare di più e
la strategia compra con loro.

## Lettura scritta prima (decide la versione A sul 2016-2024)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni (rendimento totale, `stock/ricerca/dati/SPY.csv`) con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80, con `stock/ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=` delle tre versioni, `n_versioni=3`).
3. Segnale rimescolato: 1.000 giri; in ogni anno si estraggono a caso, fra le sedute intere, tanti giorni quanti quelli veri, con lo stesso numero di acquisti e
   di vendite; il criterio del punto 1 deve passare al massimo in 5 giri su 100.
4. Esame intero con `stock/ricerca/giudizio.py`: **nessun anno del 2016-2024 in perdita** oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

Si riportano anche, senza cambiare l'esito: i due lati separati, prima e dopo il 27 febbraio 2018 (UVXY e SVXY ridussero la leva), prima e dopo il 26 ottobre 2020
(il regolamento dei contratti passò, da controllare, dalle 16:15 alle 16:00: prima di quella data l'ordine obbligato cadeva anche dopo l'uscita), il guadagno medio
lordo per operazione, il peggior giorno.

## Il periodo chiuso
Si apre solo se passano la lettura, l'esame e la revisione, una volta, con lo stesso codice e la stessa soglia. Per passare: rende più dello SPY degli stessi
giorni con una discesa non peggiore, ed è in guadagno oltre gli interessi sui contanti.

## Cosa la farebbe fallire
* I fondi a leva sulla volatilità si sono ristretti dopo il febbraio 2018: l'ordine obbligato è più piccolo.
* Altri anticipano il ribilancio e alle 15:30 il prezzo lo contiene già, o lo rovescia prima delle 15:59.
* Il guadagno medio lordo non copre lo 0,10% di spese per operazione.
* Il guadagno sta solo in pochi giorni o in pochi anni.
