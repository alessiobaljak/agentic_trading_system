# Prova 273: i soldi già incassati dai clienti e non ancora contati come ricavo

Regole scritte dallo scout il 31 dicembre 2026, prima di ogni calcolo. Visti solo conteggi di società (`conta_casi.py`), nessun prezzo e nessun rendimento.

## Perché dovrebbe funzionare
Chi incassa in anticipo (abbonamenti, licenze, contratti di servizio, acconti su commesse) scrive il denaro in bilancio come debito verso i clienti e lo conta come ricavo più avanti. Le spese
per ottenere quel contratto si pagano subito. Così, quando gli anticipi crescono, ricavi e margini di oggi sembrano peggiori di quelli che verranno; chi prevede il futuro dai margini di oggi
vende a poco. Paga chi legge solo il conto economico.

Fonte: Prakash e Sinha, «Deferred Revenues and the Matching of Revenues and Expenses», Contemporary Accounting Research 30(2), 2013, pagine 517-548 (comprate le società con gli anticipi in
crescita e vendute quelle in calo: circa 8,4% l'anno nella bozza di lavoro). Cautele: campione vecchio, rendimento lungo e corto insieme, qui solo la gamba comprata; dal 2018 la regola
contabile sui ricavi è cambiata.

Parenti nel registro: nessuna trovata (cercati anticipi, ricavi, differiti, arretrato, abbonamento, autori).

## Dati
* Bilanci: SEC, «companyfacts» (gratuito, `data.sec.gov`, al massimo 1 richiesta al secondo, User-Agent generico del codice) o i numeri già in `ricerca/dati/conti/` se contengono le voci.
  Provato il 31 dicembre 2026: le voci ci sono per 2.097 società (fine 2015), 2.823 (fine 2018), 3.082 (fine 2023).
* Conta il valore **come depositato la prima volta**, dal giorno del campo `filed`. Mai valori riscritti dopo.
* Prezzi: barre giornaliere di Alpaca (dal 2016), senza le barre a volume zero, con `correggi()` di `ricerca/rettifiche.py`; universo dei simboli da `simboli_noti()` di `ricerca/simboli.py`;
  società e serie legate con `attacca()` di `ricerca/legame.py`. SPY con dividendi da `ricerca/dati/SPY.csv`. Si riempiono i buchi come dice `stock/README.md`.

## Voci
* **Anticipi**, in quest'ordine: `ContractWithCustomerLiability`; altrimenti `...Current` più `...Noncurrent`; altrimenti `DeferredRevenue`; altrimenti `DeferredRevenueCurrent` più
  `DeferredRevenueNoncurrent` (se manca la parte non corrente vale zero, ma allora deve mancare anche l'anno prima).
* **Crescita G** = (anticipi alla data di bilancio meno anticipi della stessa data di un anno prima, tolleranza 20 giorni) diviso la media del totale attivo (`Assets`) alle due date.

## Universo
Ogni fine mese: fra le 1.500 azioni comuni più scambiate (media in dollari di 63 sedute), prezzo almeno 5 $, niente fondi quotati. Si escludono i codici di attività SEC 6000-6999 (banche,
assicurazioni, immobiliari). Serve: ultimo bilancio trimestrale o annuale depositato da non più di 130 giorni; anticipi almeno il 2% del totale attivo; totale attivo cresciuto di non più
del 25% nell'anno (le acquisizioni gonfiano la voce). Una società conta una volta sola (nome vecchio e nuovo, classi di azioni: la più scambiata).

## Segnale ed esecuzione
* Segnale: l'ultima seduta del mese, dopo la chiusura, con i soli bilanci depositati **prima** di quel giorno. Si ordinano per G le società ammesse; si prendono le **50 più alte** con G
  maggiore di zero (se sono meno di 50, il resto va in SPY).
* Entrata e ribilancio: asta d'apertura della seduta dopo. Chi è già in lista resta e si riporta al peso. Un titolo che smette di scambiare esce all'ultimo prezzo vero.
* Quote: pesi uguali, frazioni ammesse (solo comprati). Conto di partenza 10.000 $. Dividendi incassati. Contanti fermi all'interesse dei buoni del Tesoro.
* Spese (`stock/README.md`): commissione 0, scarto 0 nelle aste, 0,0043 $ per azione per lato, tasse SEC e FINRA sulle vendite.

## Versioni (due, fissate prima)
* **V1, quella che conta**: tutto il conto sulle 50 azioni.
* **V2**: metà SPY e metà le 50 azioni, ribilancio mensile.

## Periodo
Sviluppo: dal primo mese con 63 sedute di prezzi (circa aprile 2016) al 31 dicembre 2024.

## Lettura, scritta prima (V1)
Passa se valgono **tutte**:
1. rende più dello SPY degli stessi giorni, con discesa peggiore non superiore;
2. probabilità di battere lo SPY almeno 0,80 nei due modi di `stock/README.md` (Sharpe sopra quello dello SPY; serie differenza con lo sconto per le 2 versioni di questa prova);
3. segnale rimescolato: 100 giri in cui G è scambiato a caso fra le società ammesse dello stesso mese; il criterio 1 passa al massimo in 5 giri;
4. esame intero (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` e `n_versioni=2`, giudizio di `ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi,
   t robusto almeno 3, probabilità almeno 0,80. Il 2016 parziale conta come anno.

**2025-2026** (solo se passa e dopo il PASS del revisore, stesso codice): rende più dello SPY con discesa non superiore, netto positivo, Sharpe almeno metà di quello dello sviluppo,
discesa non oltre 1,5 volte.

**La fa fallire**: una sola condizione mancata. Anche: meno di 30 società ammesse in un mese su quattro (prova non misurabile).

## Cosa si consegna
`RISULTATI.md`, `varianti.csv`; quante società ammesse ogni anno, quante senza prezzi, quante uscite dalla borsa, quanto pesa il cambio di regola del 2018 (voci diverse fra le due date),
rendimento anche contro uno SPY a pari pesi (RSP) solo come informazione.

## Guadagno atteso (stima dello scout, non un dato)
Se vera: 2-5 punti l'anno sopra lo SPY. Probabilità che passi tutta la lettura: circa 1 su 12 (solo gamba comprata, studio di anni fa, t da 3 su nove anni è severo).
