# Prova 294: le società con un consigliere in comune (regole scritte il 31 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare, e la fonte
Un consigliere che siede in due società porta nelle due le stesse decisioni, le stesse informazioni e la stessa qualità. Quando una delle due va bene o male, chi guarda l'altra lo capisce in ritardo, perché nessuno segue la mappa
dei consigli. Chi perde dall'altra parte: chi vende o compra il secondo titolo senza guardare il primo.
* Burt, Hrdlicka e Harford, «How Much Do Directors Influence Firm Value?», Review of Financial Studies, 2020, 33(4), 1818-1847. Riassunto degli autori (corpgov.law.harvard.edu, 23 luglio 2019): rete 1996-2015, ordinando ogni mese
  sul rendimento del mese prima delle società collegate, lunghi i migliori e corti i peggiori, pesando per il valore di borsa, 9% l'anno oltre i fattori. Pesando tutte uguali, secondo una scheda di replica
  (paperswithbacktest.com), niente. Il 2016-2024 è dopo il loro campione.
* Capitolo di tesi di A. Burt (Università di Washington, 2017), letto solo dai riassunti della ricerca web: 6,5% l'anno; circa 15% filtrando con le operazioni del consigliere comune (come sia fatto il filtro non l'ho letto:
  la terza versione qui sotto è una costruzione nostra).
* Domanda diversa dalle parenti (82, 94, 214, 230, 250, 276): il legame sono le **persone nei consigli**, dato mai usato come legame.

## Dati
* SEC, «Insider Transactions Data Sets» (moduli 3, 4 e 5), file trimestrali gratuiti
  `https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip` (controllati il 31/12/2026: circa 14 MB l'uno, risposta 200). Si usano `REPORTINGOWNER.tsv` (persona = `RPTOWNERCIK`,
  ruolo = `RPTOWNER_RELATIONSHIP` che contiene «Director»), `SUBMISSION.tsv` (`ISSUERCIK`, `FILING_DATE`), `NONDERIV_TRANS.tsv` (codici P e S, solo per la versione 3). Trimestri 2014-2024.
* Prezzi e società: `stock/ricerca/serie_complete.py` (`barre()`, `attacca_serie()`), corretti con `rettifiche.correggi()`; barre a volume zero fuori. SPY da `ricerca/dati/SPY.csv`.
* Valore di borsa: `ricerca/dati/azioni_frontespizio.parquet` (solo dopo `depositato`), dove manca `ricerca/dati/conti/`, come in `stock/README.md`.
* Settore: codice SIC della SEC per società (`https://data.sec.gov/submissions/CIKxxxxxxxxxx.json`, campo `sic`; è quello di oggi: si scrive come limite).
* Conteggio fatto (nessun rendimento): fra le 1.500 più scambiate, dicembre 2016: 1.206 società hanno almeno una collegata (mediana 5, 3.878 coppie); novembre 2024: 1.169 (mediana 5, 3.431 coppie).

## Universo
Ogni fine mese: le 1.500 serie con più dollari scambiati nel mese, con società nota, chiusura ad almeno 5 $, senza fondi quotati (elenco proprio). Più classi della stessa società contano una volta sola (la più scambiata).

## Segnale (noto alla chiusura dell'ultima seduta del mese t)
* Consigliere di una società: persona che in un modulo **depositato negli ultimi 24 mesi** (data di deposito fino all'ultima seduta di t compresa) si dichiara «Director». Persone che risultano consiglieri di più di 10 società
  (di solito gestori di fondi) si scartano.
* Coppia collegata: due società dell'universo con almeno un consigliere in comune e **SIC di prime due cifre diverse** (così non è il settore).
* Punteggio di una società = media semplice, sulle sue collegate, del rendimento del mese t meno quello dello SPY.
* Quinto alto e quinto basso fra le società con almeno una collegata.

## Entrata, uscita, quote
Si cambia una volta al mese, **in asta di chiusura della prima seduta di t+1**; si tiene fino alla prima seduta del mese dopo. Pesi per valore di borsa, al massimo 10% per titolo (l'eccesso si ridistribuisce).
Primo acquisto: febbraio 2016.

| Versione | Lato lungo | Lato corto |
|---|---|---|
| **V1 (fissata)** | 100% quinto alto | 100% quinto basso |
| V2 | 100% quinto alto | niente |
| V3 | 100% quinto alto, solo società dove un consigliere comune ha comprato azioni di quella società sul mercato (codice P) in un modulo depositato negli ultimi 6 mesi | 100% quinto basso, solo dove un consigliere comune ne ha vendute (codice S), stessa finestra |

In V3, se un lato ha meno di 10 società quel lato pesa al massimo 10% per società e il resto resta in contanti.

## Spese (`stock/README.md`)
In asta: scarto 0, commissione di 0,0043 $ per azione per lato; tasse di vendita SEC e FINRA; corti: prestito 3% l'anno (le difficili si scartano se il segno c'è; accanto, solo come informazione, prestito zero), dividendi
pagati; margine dei corti e chiusura forzata come nel file; 6,75% sul debito oltre il 100% (il ricavato dei corti non lo riduce); contanti con gli interessi (`contanti.py`). Conto di partenza 10.000 $: dire quante posizioni
corte non si aprono a quote intere.

## Lettura, scritta prima
1. **Criterio del proprietario**: V1 rende più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra quello dello SPY, e serie differenza con lo sconto per le **sole 3 versioni di questa prova**), con `stock/ricerca/prova_001/esame.py` (`contanti=`,
   `sharpe_versioni=`, `n_versioni=3`).
3. **Segnale rimescolato**: 200 giri, ogni mese i punteggi si mescolano fra le società collegate di quel mese; il criterio 1 passa al massimo in 5 giri su 100.
4. **Esame intero** (`stock/ricerca/giudizio.py`), obbligatorio: nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

Accanto, solo come informazione: i fattori (mercato, grandezza, valore, slancio) della serie V1, e il quinto alto senza il filtro del settore.

## Nel 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice, V1: rende più dello SPY degli stessi giorni con discesa peggiore non superiore, e il guadagno netto è positivo. Altrimenti niente paper.

## Cosa la farebbe fallire
Il mercato ha imparato dopo il 2015; il vantaggio sta nelle piccole che qui pesano poco; un anno di slancio che si rovescia (il punteggio somiglia allo slancio di settore); un vantaggio di 6-9 punti l'anno che da solo non
basta a battere uno SPY forte. Se V1 non passa e V2 sì per il solo mercato, non passa: conta V1.

## Stima onesta
Se riesce: 8-12% l'anno più gli interessi, poco legato alla borsa. Probabilità di passare tutto: bassa, circa 3 su 100.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Gennaio 2016**: i prezzi cominciano il 4 gennaio, quindi il rendimento del mese di gennaio 2016 si conta dalla chiusura del 4 gennaio, per i titoli e per lo SPY. I moduli SEC si leggono dal primo trimestre 2014.
* **Quote**: il conto è di 10.000 $ e in ogni lato ci sono più di 200 titoli. Il numero che conta è quello del conto vero: lato lungo con le frazioni, lato corto a quote intere (arrotondate per difetto), quello che non si apre resta fuori.
  Il lato lungo **non** si riduce per pareggiare. Accanto, solo come informazione: la stessa V1 con le frazioni anche per i corti, e l'esposizione netta media.
* **Segnale rimescolato**: 5 giri su 100 vuol dire al massimo 10 su 200.
