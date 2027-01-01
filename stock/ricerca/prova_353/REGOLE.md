# Prova 353: poche proposte cancellate per ogni scambio (regole scritte prima di ogni rendimento, 1° gennaio 2027)

**Posto in fila: in fondo.** Se lo studio ha ragione, il conto a mente non arriva al rendimento dello SPY (sotto). Si fa perché il dato è nuovo.

## Perché dovrebbe funzionare, e la fonte
* Ioanid Rosu, Elvira Sojli, Wing Wah Tham, «Quoting Activity and the Cost of Capital», Journal of Financial and Quantitative Analysis 56(8), 2021, pagine 2764-2799
  (letto solo il riassunto: cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/quoting-activity-and-the-cost-of-capital/311965FDA5C315F42A78BE11FFB34554).
  I titoli con molte quotazioni per ogni scambio rendono meno degli altri, e a fare la differenza sono le quotazioni, non gli scambi.
* Il motivo proposto: dove chi offre i prezzi li rivede spesso, i prezzi sbagliati durano meno e chi tiene il titolo ha bisogno di un premio più piccolo. Dall'altra parte c'è chi compra i titoli molto seguiti dalle macchine accettando di rendere meno.
* **Dato mai usato**: le statistiche MIDAS della SEC (per titolo, giorno e borsa: proposte cancellate, scambi, volumi proposti e scambiati). Lo studio usa le quotazioni a pagamento; il rapporto fra cancellazioni e scambi è la misura gratuita più vicina. **Non è la stessa misura** dello studio.
* Non verificato: la grandezza dell'effetto e il periodo dello studio (il testo intero non è stato letto).

## Dati e disponibilità
* `https://www.sec.gov/data-research/sec-markets-data/market-structure-data-security-exchange`: un file compresso per trimestre dal 2012, cartella `/files/opa/data/market-structure/metrics-individual-security-and-exchange/` (`individual_security_exchange_AAAA_qN.zip`; alcuni hanno il suffisso `-v2`: l'indirizzo si prende dalla pagina). Provato il 1° gennaio 2027: 2018 primo trimestre, 101 MB. Gratuito, senza registrazione; il `robots.txt` non vieta quella cartella.
* Colonne usate: `Date, Security, Ticker, Exchange, Cancels, Trades, LitTrades, TradeVol('000)`. Le borse NYSE e Amex non entrano nel rapporto ufficiale della SEC per alcuni anni (vedi `README.txt` nel file).
* Da scaricare: dal terzo trimestre 2015 al terzo 2024 (37 file, 4-7 GB in tutto): uno alla volta, si tengono solo le somme per titolo e trimestre, poi si cancella.
* Prezzi e società: `barre_tutte.parquet`, `legame_tutte.parquet`, `rettifiche.correggi()`. SPY da `SPY.csv`.

## Universo (a ogni cambio, solo con dati del trimestre usato e precedenti)
* Righe MIDAS con `Security = Stock`; società legata in `legame_tutte`; prezzo grezzo di chiusura almeno 5 $ alla decisione; scambi mediani almeno 5 milioni di dollari al giorno nel trimestre usato; almeno 40 sedute nel trimestre sia nei prezzi sia in MIDAS.
* Fuori: fondi (elenco proprio), titoli di prova della borsa (`stock/README.md`). Società con più classi: solo la classe più scambiata.
* **Legame con MIDAS**: MIDAS ha la sigla di quel giorno, i nostri prezzi quella di oggi. Prima per sigla uguale; per chi non si trova, la sigla MIDAS i cui volumi giornalieri hanno correlazione almeno 0,95 con quelli del titolo nel trimestre (solo volumi, mai prezzi). In tutti i casi il volume MIDAS deve stare fra il 15% e il 100% del volume totale, altrimenti il titolo si salta. Si riporta quanti restano fuori, per anno.
* Le società estere sembrano mancare da MIDAS (visto su Alibaba, Baidu, Accenture, Medtronic nel 2018): restano fuori e lo si scrive.

## Segnale e quando è noto
* Per titolo e trimestre: `QT = somma di Cancels / somma di LitTrades` su tutte le borse disponibili (NYSE e Amex fuori dalla somma fino al trimestre in cui hanno scambi dai flussi diretti, per non mescolare due misure; la stessa regola per tutti i titoli dello stesso trimestre).
* **Noto** dal primo giorno di borsa del secondo mese dopo la fine del trimestre (1° febbraio, maggio, agosto, novembre). La SEC pubblica di solito circa un mese dopo (nel file del primo trimestre 2018 i dati portano la data del 26 aprile). Il ricercatore riporta per ogni trimestre la data scritta dentro il file compresso; i file rifatti dopo (`-v2`) si segnalano.
* Alla chiusura di quel primo giorno si entra (asta di chiusura, quote intere) e si tiene fino al cambio dopo.

## Versioni (3; la fissata è la A)
* **A (fissata)**: il segnale è quello che resta di `log QT` dopo una regressione fra titoli, rifatta a ogni cambio, su `log scambi in dollari`, `log prezzo`, volatilità giornaliera del trimestre e una variabile per la borsa principale NYSE/Amex se ricavabile. Si comprano i 20 col resto più basso e si vendono allo scoperto i 20 col resto più alto.
* **B**: senza regressione: in ognuno di 5 gruppi per scambi in dollari si comprano i 4 con QT più basso e si vendono i 4 con QT più alto.
* **C**: solo per informazione sul lato comprato: SPY al 50% del conto, i 20 comprati di A al 50%, nessuna vendita.
* A e B: 90% del conto comprato e 90% venduto (45 posizioni... cioè 20 per lato da 4,5% ciascuna), riportati a quel peso il primo giorno di ogni mese. Interessi sui contanti come in `esame.py`.
* Proposte di acquisto annunciate (il titolo è fermo al prezzo dell'offerta): restano dentro, non si tolgono a mano.

## Spese (`stock/README.md`)
Scarto 0,02% per lato sulle 100 più scambiate e 0,05% sulle altre; in asta 0 e 0,0043 $ per azione; tasse sulle vendite; prestito 3% all'anno sul venduto (accanto, informativo, zero e cinque volte tanto); dividendi pagati sui corti; margini e regola SEC 201. Conto di partenza 10.000 $.

## Casi contati (primo trimestre 2018, un solo cambio; nessun rendimento)
* Sigle `Stock` in MIDAS 3.678; serie con prezzi 4.679; con prezzo e scambi richiesti 2.368; con società legata 2.259; trovate in MIDAS con la stessa sigla 1.628 (le altre 631: soprattutto società estere e sigle cambiate, come META).
* QT mediano per gruppo di scambi, dal meno al più scambiato: 16,3 / 15,3 / 13,6 / 12,3 / 12,5. Con la versione B: 20 comprati e 20 venduti; un solo venduto oltre 500 $ (non si aprirebbe).
* Letti 10 casi: comprati LFIN (cancellazioni/scambi 5,0), ALDR (6,4), CZR (5,1), EXAS (6,0), ROKU (5,7); venduti WSBC (35,5), ZG (33,8), GXP (31,1, società in fusione), ANF (39,7), CFG (29,9). I numeri tornano con la definizione. Si vede però che senza controlli si comprano titoli agitati e si vendono titoli tranquilli: per questo la fissata è la A.
* **Non contato un anno intero**: un blocco automatico ha fermato lo scarico degli altri tre trimestri del 2018 (vedi rapporto dello scout). Il ricercatore conta tutti i trimestri prima di ogni rendimento. Minimo: 1.000 titoli idonei e trovati a ogni cambio; sotto, quel cambio si segnala e, se succede in più di 4 cambi, la prova si ferma.

## Conto a mente
Circa 36 cambi, 40 posizioni. Ipotesi mia, non dallo studio: differenza 0,4% al mese nei titoli di questa grandezza. 12 × 0,4% × 0,9 = 4,3% l'anno, meno prestito 2,7% e spese circa 0,4%: circa 1% più gli interessi sui contanti. **Non arriva allo SPY.** Ci arriverebbe solo con una differenza sopra l'1,5% al mese.

**Anno di borsa che scende forte**: A e B non tengono la borsa (comprato e venduto pari), quindi possono chiudere in guadagno se i titoli con poche cancellazioni tengono meglio di quelli con molte.

## Lettura scritta prima
Sulla versione A, 2016-2024: rende più dello SPY degli stessi giorni con una discesa non peggiore (criterio del proprietario); le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`); **esame intero** (`giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80; segnale rimescolato (QT assegnato a caso fra gli idonei dello stesso cambio, almeno 100 giri): il criterio passa al massimo 5 volte su 100.

## Nel 2025-2026, per passare
Stesso codice, una volta: rende più dello SPY degli stessi giorni con una discesa non peggiore (e netto positivo oltre gli interessi).

## Cosa la farebbe fallire
Effetto sparito dopo la pubblicazione; effetto solo nelle società piccolissime, qui escluse; cancellazioni/scambi misura troppo diversa dalle quotazioni/scambi dello studio; dato che dipende dal prezzo e dalla borsa principale più che dall'attenzione di chi fa i prezzi; troppi titoli persi nel legame con MIDAS.
