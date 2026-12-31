# Prova 309: vendere allo scoperto chi annuncia una svalutazione pesante (comunicato 8-K, voce 2.06)

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
La voce 2.06 del comunicato 8-K («svalutazioni rilevanti») è l'avviso con cui la società dice che un bene vale molto meno di quanto scritto nei conti. Il mercato legge il numero come una perdita «una volta sola e senza uscita di cassa», ma la svalutazione segnala che i guadagni attesi da quel bene non arriveranno. Chi compra dall'altra parte sconta poco la notizia e paga il conto nei trimestri dopo.

Fonte: Bartov, Lindahl e Ricks, «Stock Price Behavior Around Announcements of Write-Offs», Review of Accounting Studies 3(4), 1998, pp. 327-346: il prezzo continua a scendere rispetto al mercato nei due anni dopo l'annuncio. Lo studio usa dati molto vecchi: può non reggere più. La voce 2.06 esiste dal 2004 ed è un dato mai usato in questa ricerca.

## Dati e disponibilità (gratuiti, controllati il 31 dicembre 2026)
* Elenco dei comunicati: file `submissions.zip` della SEC (ha le voci di ogni 8-K). Si riusa la logica di `stock/ricerca/scarica_depositi.py` in un file della prova che tiene gli 8-K con voce 2.06 (anche «/A») fino al 31 dicembre 2024; uscita in `stock/ricerca/dati/p309/`, lo zip (circa 1,6 GB) si cancella.
* Conteggio di controllo con la ricerca a testo pieno della SEC: fra 50 e 100 comunicati l'anno contengono la frase «Item 2.06 Material Impairments»; è un conteggio per difetto, chi ha la voce senza quella frase non compare. Se dopo i filtri restano meno di 200 eventi in tutto, la prova si ferma come non misurabile.
* Prezzi e società: `barre_tutte.parquet` e `legame_tutte.parquet` con `serie_complete.attacca_serie()`, `rettifiche.correggi()`, barre a volume zero scartate. SPY totale da `dati/SPY.csv`.

## Universo
Società con azioni ordinarie quotate, esclusi i fondi e le società veicolo (codice di settore 6770). Il giorno prima dell'ingresso: chiusura grezza almeno 5 $, scambi mediani degli ultimi 20 giorni almeno 1 milione di dollari.

## Segnale e ora in cui è noto
Il comunicato con voce 2.06, all'ora di accettazione della SEC (New York). Accettato prima delle 9:00 di un giorno di borsa: si entra all'apertura di quel giorno. Accettato dopo: all'apertura del giorno di borsa seguente. Una società già in posizione non si riapre; un nuovo avviso non prolunga la tenuta.

## Entrata, uscita, quote
Coerenza con l'esame: la V1 non ha la borsa sotto; in un anno di calo guadagna se i titoli venduti, appena svalutati, scendono più dell'IWM comprato a copertura.

* Ogni posizione (V1): venduta allo scoperto per il 4,5% del conto, a quote intere (se una quota costa di più, si salta); insieme si compra IWM per lo stesso valore venduto davvero.
* Al massimo 20 posizioni (90% venduto, 90% IWM). Si apre solo se comprati più venduti restano entro il 200% del conto. Se non c'è posto, il segnale si salta. Nello stesso giorno entrano prima i titoli con più scambi.
* Il resto del conto è in contanti con gli interessi (nessun interesse sul ricavato delle vendite).
* Uscita alla chiusura dopo 126 sedute. Titolo uscito dalla borsa: si ricompra all'ultima chiusura con scambi.
* Il conto parte da 10.000 $: 450 $ per posizione. Il ricercatore dice quante posizioni non si aprono per la quota intera e quanto è venduta davvero la gamba.

## Spese (`stock/README.md`, tutte)
Commissione 0; tasse SEC e FINRA sulle vendite; scarto 0,02% sulle 100 più scambiate, SPY e IWM, 0,05% sulle altre; prestito dei titoli 3% l'anno (accanto, solo informazione, prestito zero); dividendi pagati sui venduti e incassati sui comprati; interesse del 6,75% l'anno sui comprati oltre il 100% del conto, senza compenso del ricavato dei corti; margine dei corti con chiusura forzata.

## Versioni (tre, registrate in `varianti.csv`)
* **V1, fissata**: tutti gli avvisi 2.06, senza borsa sotto (venduti e IWM a copertura), 126 sedute.
* V2: stessi avvisi e tenuta, con lo SPY al 100% del conto sotto; posizioni al 2% (40% venduto, 40% IWM, esposizione 180%), 200 $ per posizione.
* V3: come V1, ma solo gli avvisi senza la voce 2.02 nello stesso comunicato (svalutazione annunciata da sola).

## Lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY (Sharpe sopra lo SPY, e serie differenza con lo sconto per le versioni) almeno 0,80, contando **solo le 3 versioni di questa prova** (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: stesse date di ingresso, società prese a caso fra quelle dell'universo senza avviso, stesso settore a una cifra. Il criterio 1 passa al massimo in 5 giri su 100.

## Esame intero (obbligatorio, `stock/ricerca/giudizio.py`)
Nessun anno del 2016-2024 in perdita, contando il guadagno oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80. Si riportano anche t e probabilità con i giorni efficaci mai sopra i giorni veri, e gli anni in perdita col guadagno composto.

## Secondo periodo
Si apre solo dopo lettura, esame e PASS del revisore, con lo stesso codice: dal 2025 in poi la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la farebbe fallire
Notizia già tutta nel prezzo il giorno dell'annuncio; rimbalzo dei titoli depressi (2020-2021); costi di debito e prestito più alti della discesa raccolta; pochi titoli abbastanza grandi.

## Parenti (domanda diversa)
«Allarmi e richieste nei documenti (8-K 4.02, 4.01, 3.01, ritardi, attivisti)» (27): altre voci del comunicato. Qui la voce è la 2.06, svalutazione dei beni.

## Stima onesta
Senza borsa sotto deve rendere da sola più dello SPY: serve una discesa dei venduti rispetto all'IWM grande quanto quella dello studio. Se riesce, circa 0-4 punti l'anno sopra lo SPY; probabilità di passare tutto circa 0,03.
