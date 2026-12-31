# Prova 291: la spesa in ricerca che i conti chiamano costo

Scritta il 31 dicembre 2026 (strategy-scout-azioni), prima di ogni rendimento.

## Perché dovrebbe funzionare
* Le regole contabili segnano la ricerca come costo dell'anno: la società che spende tanto in ricerca rispetto a quanto vale in borsa sembra poco redditizia, spesso dopo un periodo brutto, e il mercato non conta quello che sta
  costruendo. Chi vende per i conti deboli lascia il premio a chi resta.
* Fonte: Chan, Lakonishok e Sougiannis, «The Stock Market Valuation of Research and Development Expenditures», Journal of Finance, 2001: le società con molta ricerca rispetto al valore di borsa rendono di più negli anni dopo.
* Contro: studio vecchio e noto; sono spesso società in perdita e molto mosse (biotecnologie, tecnologia cadute).

## Parenti (solo nome) e domanda diversa
149 (biotecnologie sotto la cassa), 22 (qualità dei bilanci), 275 (vicine per brevetti). Nessuna usa la spesa in ricerca sul valore di borsa (parole cercate: spese di ricerca, spesa in ricerca, Sougiannis, innovazion, intangibil, immaterial).

## Dati (controllati il 31/12/2026)
* `ricerca/dati/conti_voci/` (2012-2024): voci `ResearchAndDevelopmentExpense*`, annuali (`qtrs=4`), dai 10-K, con l'ora `accettato`. Società con ricerca positiva: circa 1.660-2.080 l'anno (contate nel 2014, 2015, 2017, 2019, 2021, 2023).
* Azioni in circolazione: `dati/azioni_frontespizio.parquet`, poi `dati/conti/`. Prezzi: `ricerca/serie_complete.py` con `correggi()`.
* Prima del calcolo: quante società dell'universo hanno la misura a ogni formazione. Sotto 200, ci si ferma.

## Universo, segnale, ora
Azioni ordinarie americane non finanziarie (SIC fuori da 6000-6999), fra le 1.500 più scambiate, prezzo almeno 5 $, con ricerca positiva nell'ultimo 10-K accettato negli ultimi 15 mesi. Se la stessa società ha più voci si prende
`ResearchAndDevelopmentExpense`, se manca quella «ExcludingAcquiredInProcessCost». Misura: ricerca dell'anno / valore di borsa (prezzo grezzo per azioni note a quel giorno). Formazione: **ultima seduta di aprile**, con i documenti
accettati entro il giorno prima; si scambia all'asta di chiusura. La prima formazione è all'ultima seduta di aprile 2016 (prima non ci sono i prezzi di Alpaca): la serie va da maggio 2016 a dicembre 2024, e il 2016 è un anno parziale.
Si tiene un anno. Pesi uguali alla formazione, ribilanciati una volta l'anno (la copertura e le leve si riportano alla quota ogni fine mese).

## Versioni
| Versione | Cosa compra | Cosa vende allo scoperto |
|---|---|---|
| **A (fissata)** | le 50 con più ricerca sul valore, 100% | SPY, 100% |
| B | le 50 con più ricerca sul valore, 100% | niente |
| C | le 50 con più ricerca sul valore, 100% | le 50 con meno (fra chi fa ricerca), 100% |

## Spese
Tasse SEC e FINRA, 0,0043 $ per azione per lato nelle aste (accanto 0,05% per lato), prestito 3% sui corti (accanto 0), dividendi, debito 6,75% sui lunghi oltre il 100%, margine di `stock/README.md` (forti salti di biotecnologie nei corti
della C), interessi solo sui contanti liberi. Titolo che sparisce: ultimo prezzo scambiato, e si conta.

## Conto da 10.000 $
Lunghi a frazioni. Nella C ogni corto è circa 200 $ a quote intere: si dice quante non si potrebbero aprire. SPY corto a quote intere.

## Lettura scritta prima (sulla A)
1. Più dello SPY degli stessi giorni con una discesa non superiore.
2. Le due probabilità almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. 100 giri con la misura assegnata a caso fra le società dell'universo (quelle con ricerca): il punto 1 passa al massimo in 5.
4. Esame intero (`giudizio.py`): nessun anno 2016 (parziale)-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## 2025-2026
Solo dopo lettura, esame e PASS del revisore: stesso codice, una volta; la A rende più dello SPY con discesa non superiore e netto positivo.

## Cosa la farebbe fallire
Uno dei punti 1-4; guadagno fatto da meno di 5 titoli (si riporta il risultato senza i 5 migliori, per informazione).

## Stima dello scout, non misurata
Se riesce: 3-8 punti l'anno senza mercato. Probabilità di passare tutto: circa 3%.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
Il numero di azioni è a volte vecchio dopo fusioni e scorpori e gonfierebbe la misura proprio nel gruppo scelto. Un titolo resta fuori se il numero del frontespizio e la media pesata delle azioni dell'ultimo bilancio depositato
(`WeightedAverageNumberOfSharesOutstandingBasic`, in `ricerca/dati/conti/`) distano di oltre 2 volte, o se uno dei due è sotto 1 milione. Si scrive quanti escono così. Nient'altro cambia.
