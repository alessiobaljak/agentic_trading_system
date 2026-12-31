# Prova 312: vendere in giornata le piccole società che aprono in forte rialzo e hanno azioni nuove pronte da vendere

Regole scritte dallo scout delle azioni il 31 dicembre, prima di ogni rendimento.

## Perché dovrebbe funzionare
Una piccola società con poca cassa registra in anticipo presso la SEC le azioni che potrà vendere (modulo di registrazione "a scaffale", S-3 o F-3, e prospetto 424B5,
spesso per vendere direttamente sul mercato). Quando il prezzo apre in forte rialzo, la società stessa, o chi ha avuto le azioni da lei, ha l'occasione per vendere.
Chi paga: chi compra all'apertura attirato dal salto. Il venditore conosce la società meglio di lui e ha quantità nuove. Il dato (l'elenco dei moduli di scaffale) non
è mai stato usato qui.

Fonti:
* Securities and Exchange Commission, istruzioni del modulo S-3 (vendite sul mercato e tetto per le piccole società, istruzione I.B.6).
* "ATM Offerings and Micro-Cap Stock Dilution", The European Financial Review: https://www.europeanfinancialreview.com/cheap-capital-costly-shares-at-the-market-offerings-and-the-micro-cap-dilution-gap/
* Tesi dell'università Aalto, "Intraday price reversals after extreme run-ups in U.S. microcap stocks": https://aaltodoc.aalto.fi/items/5b3e64f3-8b86-4808-b9ea-1e47fd21aa24
* Video (le regole sono vaghe e i guadagni dichiarati non contano): "I Studied 1,041 Stocks That Gapped 150%+: The Holy Grail of Shorting Small Caps", https://www.youtube.com/watch?v=YuWWvq6SuiY ;
  "Understanding Small Cap Offerings & Dilution", https://www.youtube.com/watch?v=LkAgTlbU8dw . Autore e data dei video non sono stati verificati.

Quanto può rendere: se il calo medio dal mattino alla chiusura vale qualche punto per caso, con circa 150 casi l'anno e un decimo del conto per caso si arriva a
decine di punti l'anno. Probabilità stimata di passare tutto: 15 su 100. I rischi veri sono i titoli che continuano a salire, lo scarto sui titoli sottili e il prestito che non si trova.

## Parenti (solo nomi) e domanda diversa
19, 90, 151, 152, 173, 257, 285, 308. Domanda diversa: conta che la società abbia azioni registrate e pronte da vendere quando il prezzo apre in forte rialzo?

## Dati e disponibilità (gratuiti)
* Prezzi giornalieri: `stock/ricerca/dati/barre_tutte.parquet` (apertura e chiusura corrette, chiusura grezza, dollari scambiati), con `rettifiche.correggi()`.
* Società della serie: `stock/ricerca/dati/legame_tutte.parquet`.
* Moduli di scaffale: indice completo della SEC, `full-index/AAAA/QTRn/form.gz`, moduli S-3, S-3/A, 424B5, F-3, F-3/A dal 2013. Provato: risponde; l'elenco per il
  2013-2024 (99.218 righe) è in `dati/p312/moduli_scaffale.csv`, fatto da `prova_312/conta.py`.
* Prezzo di entrata: barre al minuto di Alpaca (tutte le borse), con `asof` alla data del caso. Provata una richiesta piccola: risponde.

## Universo (noto la sera prima)
* Serie di `barre_tutte` con una società nel legame di quel giorno; i fondi si escludono con un elenco proprio.
* Mediana dei dollari scambiati nelle 20 sedute precedenti fra 0,5 e 50 milioni.
* Prezzo grezzo all'apertura di almeno 5 $.
* Almeno un modulo di scaffale della società depositato prima del giorno (giorno di deposito strettamente precedente) e non più vecchio di 1.095 giorni.
* Chi non ha mai avuto due mesi sopra 0,5 milioni al giorno non c'è nel file: si dice nel rapporto.

## Segnale e ora in cui è noto
Salto = apertura ufficiale del giorno diviso chiusura del giorno prima, meno 1, su prezzi corretti. È noto alle 9:30. Si escludono i giorni con un frazionamento o un raggruppamento.

## Entrata, uscita, quote
* Entrata: vendita allo scoperto al prezzo di apertura della barra al minuto delle 9:35 (ora di New York). Se il titolo è sospeso o la barra manca, il caso si salta.
* Uscita: ricompra all'asta di chiusura dello stesso giorno. Se il titolo è sospeso alla chiusura, al primo prezzo successivo.
* Nessuno stop (le barre giornaliere non lo permettono onestamente; la perdita di un caso è limitata dalla quota). Niente resta aperto di notte.
* Quota: un decimo del conto per caso, al massimo 10 casi al giorno (il venduto non supera il 100% del conto). Se sono di più si prendono quelli con più dollari scambiati.
* Azioni intere; il resto in contanti con gli interessi.

## Spese
* Scarto e slittamento: 0,10% sull'entrata e 0,05% sull'uscita (più severo di `stock/README.md`, perché i titoli sono sottili). Accanto, solo come informazione: i valori di `README.md` e il doppio di quelli scelti.
* 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite.
* Prestito: un giorno di 3% annuo su 360 per ogni caso, anche se Alpaca conta solo la notte. Accanto, come informazione: prestito zero e prestito cinque volte più caro.

## Versioni (tre, fissata la prima)
1. **V1, fissata**: salto di almeno 20%.
2. V2: salto di almeno 15%.
3. V3: salto di almeno 30%.

Come informazioni, fuori dal giudizio: la V1 sulle società **senza** modulo di scaffale; la V1 solo sui titoli che oggi su Alpaca sono facili da prestare; la V1 con entrata alle 9:31 e alle 10:00.

## Casi contati (nessun rendimento)
Salto all'apertura ufficiale, da febbraio 2016 al 2024: 706 casi a 30%, 1.384 a 20% (da 71 nel 2016 a 277 nel 2020), 2.227 a 15%. Con 10.000 $ ogni posizione è di circa 1.000 $: nessuna è impossibile per le azioni intere.

## Lettura (scritta prima)
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni (dividendi compresi) con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80, contando solo le 3 versioni di questa prova (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 100 giri; in ognuno, per ogni caso vero si vende un titolo a caso dello stesso universo (con modulo di scaffale, senza salto) in un giorno a caso dello stesso mese, dall'apertura ufficiale alla chiusura, con le stesse spese. Il criterio del punto 1 passa al massimo in 5 giri.
4. Esame intero, obbligatorio (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contando il guadagno oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80.
Si riporta anche quanti casi vengono da titoli oggi non facili da prestare e il conto senza i cinque casi migliori.

## Come può chiudere in guadagno un anno di borsa in forte calo
La V1 non tiene borsa: vende solo in giornata, quindi un anno di calo non la penalizza.

## Il secondo periodo (solo se passa tutto e il revisore dà PASS)
Stesso codice, aperto una volta sola. Passa se la V1 rende più dello SPY degli stessi giorni con una discesa non superiore, e se la stessa V1 sui soli titoli facili da prestare chiude in guadagno oltre gli interessi.

## Cosa la farebbe fallire
Un anno in perdita; titoli che salgono tutto il giorno nei periodi di euforia; il guadagno concentrato nei titoli che non si possono prestare; il rimescolato che passa più di 5 volte; poche barre al minuto disponibili per le società uscite dalla borsa (se mancano oltre il 5% dei casi ci si ferma e si scrive).

## Nota della sessione (31 dicembre 2026, prima di ogni rendimento)
* **Scarto in entrata 0,30%** nel conto che decide (non 0,10%): si vende al mercato nei primi minuti dopo un salto forte, su titoli sottili, dove la distanza fra chi compra e chi vende è larga. In uscita resta 0,05% (asta di chiusura). Accanto, solo come informazione, 0,10% e 1% in entrata.
* **Prestito**: il conto che decide paga quello scritto sopra su tutti i casi. Se la V1 passa, si scrive in cima al rapporto anche il risultato sui soli titoli che oggi sono facili da prestare: se lì non passa il criterio del proprietario, lo si dice, perché gli altri nella realtà non si potrebbero vendere.
* **Regola del giornaliero**: fino al 4 giugno 2026 un conto a margine sotto 25.000 $ non poteva chiudere più di 3 operazioni in giornata in 5 sedute; oggi la regola è stata sostituita. La prova non la applica al passato e lo dice.
* **Titolo che non riapre prima della chiusura**: resta venduto fino al primo prezzo successivo, anche il giorno dopo, e si contano questi casi.
