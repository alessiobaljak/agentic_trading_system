# Prova 306. Banche che prestano in fretta contro banche prudenti

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Conto di partenza 10.000 $.

## Perché dovrebbe funzionare
Una banca che fa crescere i prestiti molto in fretta presta a clienti peggiori e accantona poco per le perdite. Le perdite arrivano uno-tre anni dopo; chi ha comprato guardando gli utili di oggi resta sorpreso. Perde chi scambia la crescita per bravura.

Fonte: Fahlenbrach, Prilmeier, Stulz, «Why Does Fast Loan Growth Predict Poor Performance for Banks?», Review of Financial Studies, 2018 (https://www.nber.org/papers/w22089): banche americane 1973-2014, il quarto che cresce di più nei prestiti in tre anni rende molto meno del quarto che cresce di meno nei tre anni seguenti; la crescita delle altre attività non prevede niente. Lo studio è su dati vecchi: può non reggere.

## Dato e disponibilità
* Prestiti netti dai bilanci annuali in formato XBRL della SEC (gratuito; provato il 31 dicembre 2026: 651 società con la voce `LoansAndLeasesReceivableNetReportedAmount` a fine 2012). Per società si usa `companyfacts`, con la data di deposito `filed`, sempre il **primo valore depositato**. Voci, in quest'ordine: `LoansAndLeasesReceivableNetReportedAmount`, `LoansAndLeasesReceivableNetOfDeferredIncome`, `FinancingReceivableExcludingAccruedInterestAfterAllowanceForCreditLoss`, `FinancingReceivableAfterAllowanceForCreditLoss`, `NotesReceivableNet`. Il rapporto si fa sempre fra valori della stessa voce presi dallo stesso deposito quando ci sono (il bilancio riporta l'anno prima), altrimenti la banca salta l'anno.
* Se la voce manca per oltre il 30% delle banche in un anno, riserva: archivio trimestrale FDIC (`https://api.fdic.gov/banks/financials`, gratuito, provato), legando la capogruppo per nome; si decide contando le banche coperte, prima di ogni rendimento.
* Dato non usato finora per questa domanda: i prestiti delle banche.

## Universo
Società con codice di settore SEC 6021, 6022, 6035, 6036, legate alle serie di `stock/ricerca/serie_complete.py` (comprese quelle uscite dalla borsa) con `correggi()`. Alla formazione: prezzo grezzo almeno 5 $ e mediana a 20 sedute degli scambi almeno 1 milione di dollari. Il ricercatore conta le banche per anno prima di tutto; con meno di 120 la prova si ferma.

## Segnale
Crescita dei prestiti = prestiti a fine anno fiscale t diviso prestiti a fine anno t−3, meno 1. Si usano solo depositi con data precedente alla formazione. Se manca t−3 con la stessa voce, si concatenano tre variazioni annue, ognuna dal proprio bilancio.
Formazione alla prima seduta di aprile di ogni anno (dal 2015, per avere i primi mesi del 2016); la serie della prova comincia il 4 gennaio 2016.

## Entrata, uscita, quote
Ordini all'asta di chiusura del giorno di formazione; tenute un anno. Pesi uguali, riportati uguali solo alla formazione. Se un titolo esce dalla borsa, si incassa l'ultimo prezzo e il posto resta in contanti.
* **V1 (fissata)**: comprate le 30 banche con la crescita più bassa (100% del conto), vendute allo scoperto le 30 con la crescita più alta (100% del conto).
* **V2**: come V1 con la crescita di un solo anno.
* **V3**: comprate le 30 con la crescita più bassa di V1 (100%), venduto allo scoperto il fondo delle banche regionali KRE (100%).
Comprati più venduti mai oltre il 200% all'apertura. Con 10.000 $ ogni posizione è di circa 330 $: allo scoperto servono quote intere; il ricercatore dice quante posizioni non si aprono (prezzo sopra la quota).

## Spese
Commissioni 0; tasse di vendita; scarto 0 nelle aste; prestito dei corti 3% l'anno (accanto, a zero, solo informazione); le banche difficili da prestare si scartano quando il dato c'è; dividendi pagati e incassati; 0,0043 $ per azione per lato (aste, `stock/README.md`). Margine dei corti e chiusura forzata come in `stock/README.md`.

## Lettura, scritta prima
Passa se la V1:
1. rende più dello SPY degli stessi giorni (dividendi compresi) con discesa peggiore non superiore;
2. ha le due probabilità di battere lo SPY almeno 0,80 (`esame()` con `contanti=`, `sharpe_versioni=` delle tre versioni, `n_versioni=3`);
3. segnale rimescolato, 100 giri (le crescite scambiate a caso fra le banche della stessa formazione): il criterio del punto 1 passa al massimo in 5 giri su 100;
4. **esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

## Secondo periodo
Solo se passa lettura, esame e revisione. Stesso codice; per passare rende più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Lati neutri che rendono meno dello SPY (è il rischio principale: la strategia non ha la spinta della borsa); le fusioni fra banche spiegano tutta la crescita alta e i corti vengono comprati a premio; il guadagno sta tutto nel 2023.

## Parentele
Cercati «Fahlenbrach», «Prilmeier», «Stulz», «prestit», «banche», «crediti»: nessuna prova sui prestiti delle banche. Vicine per tema la 82 (settori che anticipano il mercato) e la 293 (reclami dei clienti), con domande diverse. La crescita delle attività di tutte le società è un'altra cosa (qui solo i prestiti, solo banche).

## Stima onesta
Se riesce: pochi punti l'anno sopra i contanti, con poco legame con la borsa; più dello SPY negli stessi anni è improbabile. Probabilità di passare tutto: circa 3%.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Inizio**: i prezzi cominciano il 4 gennaio 2016, quindi la formazione di aprile 2015 non si può fare. Conto e SPY partono tutti e due dalla formazione di aprile 2016; il 2016 si giudica su quei mesi.
* **Bilanci**: prima le voci già in casa (`dati/conti/`, `dati/conti_voci/`), poi la SEC per quello che manca; sempre il primo valore depositato.
* **Quote**: il numero che conta è il conto da 10.000 $, comprati con le frazioni e venduti allo scoperto a quote intere; accanto, come informazione, le frazioni anche per i corti.
* **Banche comprate da altre banche**: chi viene acquistato durante l'anno esce all'ultimo prezzo; i prestiti acquistati con una fusione restano nella crescita, come nello studio, e si riporta quante delle 30 vendute hanno fatto una fusione nei tre anni.
