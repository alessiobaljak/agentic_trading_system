# Prova 297: letture delle regole, chiuse prima di ogni rendimento

Scritte il 31/12/2026 alle 14:24 (ora universale), prima di scaricare i moduli e prima di calcolare qualsiasi rendimento.

## Segnale
1. Persone: numeri distinti di chi segnala (`RPTOWNERCIK`) nella tavola `REPORTINGOWNER`, per società e giorno di operazione, con codice `F` in `NONDERIV_TRANS`, solo tipo di modulo «4». Un modulo firmato da più persone conta per tutte (lettura letterale); si conta quanto pesa.
2. Depositi: si contano solo le persone dei moduli depositati PRIMA del giorno d'entrata (data di deposito < D-1) e ne servono almeno 3. Un deposito in ritardo non entra nel conteggio.
3. Entrata di riferimento è la chiusura di D-1; i casi si scelgono una volta sola (dati fino alla chiusura di D-2) e valgono per le tre versioni, anche per la gamba che entra a D+3.
4. «Stesso mese e giorno dell'anno dopo»: il 29 febbraio diventa 1 marzo. Se non è seduta, la seduta seguente. Sedute = date di `dati/SPY.csv`.
5. «Due giorni previsti a meno di 15 sedute»: applicato dopo tutti i filtri (universo e grandezza), in ordine di data, contando dal primo tenuto.
6. Spesa per paga in azioni: `ShareBasedCompensation`, se manca per quella società e anno `AllocatedShareBasedCompensationExpense`. «Anno Y» = anno della data di fine del periodo dichiarata dalla SEC (per non usare un bilancio chiuso a metà dell'anno dopo). Si usa dal 1° maggio di Y+1 per un anno al massimo; se manca, il caso è fuori. Valori zero o negativi fuori.
7. Grandezza = spesa / 4 / mediana dei dollari scambiati nelle 60 sedute che finiscono a D-2 (almeno 20 sedute presenti). La stessa mediana per la soglia di 5 milioni. Prezzo non corretto di D-2 almeno 5 $.
8. Società con più serie di prezzi (classi di azioni): si usa la più scambiata, una posizione sola per società. La società di una serie si prende da `attacca_serie()` al giorno D-2.
9. Fondi esclusi: serie il cui nome in `dati/titoli_alpaca.csv` contiene le parole ETF, ETN, Fund o Trust (lettura letterale: esclude anche società con «Trust» nel nome). Chi non è nell'elenco resta.

## Entrata, uscita, quote
10. Prezzi d'asta di chiusura (`/v2/stocks/auctions`) per entrate e uscite; il valore giorno per giorno usa le barre corrette. Dove l'asta manca o è lontana dalla chiusura della barra grezza oltre il 5%, vale la barra, e si conta.
11. 8% del conto al valore della chiusura del giorno d'entrata; poi quantità fisse, niente riequilibri. Al massimo 12 posizioni comprate e 12 vendute (13 supererebbero il 100%). Le posizioni già aperte non si chiudono in anticipo: fra le nuove dello stesso giorno vince la grandezza più alta.
12. Comprate con frazioni; vendute a quote intere per difetto sul prezzo grezzo d'asta; se zero quote, non si apre (si conta).
13. SPY: ogni posizione porta una quantità di SPY opposta per lo stesso importo all'entrata, tolta all'uscita; si tiene solo la somma netta. Se la somma è venduta, quote intere (verso lo zero); se comprata, con frazioni.
14. Posizioni ancora aperte il 31/12/2024 o di una serie che finisce: chiuse all'ultima chiusura disponibile. Nessun caso con entrata oltre il 2024.

## Spese (dove sta ciascuna voce di `stock/README.md`)
| Voce | Dove |
|---|---|
| Commissione 0 | niente da togliere |
| Tassa SEC 20,60 $ per milione venduto | `conto.py`, funzione `spese`, sulle vendite, anche SPY, su tutto il periodo |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `conto.py`, `spese`, sulle vendite |
| Asta: scarto 0, più 0,0043 $ per azione per lato | `conto.py`, `spese` (nota della sessione: è la misura del criterio) |
| Scarto 0,02% (100 più scambiate e SPY) e 0,05% (altre) | `conto.py`, variante «con scarto», solo informazione |
| Prestito 3% l'anno sui corti (titoli e SPY) | `conto.py`, ogni giorno di calendario su 360 sul valore dei corti; variante prestito zero a parte |
| Difficili da prestare a lotti di 100 | il segno del passato non c'è: variante d'informazione con TUTTI i corti contati a lotti di 100 (limite superiore) |
| Dividendi | dentro i prezzi corretti di Alpaca (titoli) e `Adj Close` (SPY) |
| Adesione volontaria 100 $ | non si applica: nessuna adesione |
| Debito 6,75% su 360 | `conto.py`, sui comprati (titoli più SPY) oltre il 100% del conto; il ricavato dei corti non lo riduce |
| Margine (corti 30% o 5 $ a quota, sotto 5 $ 100% o 2,50 $; lunghi 25%, fondi 30%) | `conto.py`, controllo ogni chiusura; sotto il minimo si chiude tutto a quella chiusura |
| Contanti | `contanti.py` (tasso del giorno prima / 252 per seduta) sul conto meno il valore comprato, se positivo; il ricavato dei corti non rende |

## Esame
15. Criterio 1: guadagno totale 2016-2024 (interessi compresi) contro SPY totale (`Adj Close`) sugli stessi giorni, e discesa.
16. Probabilità sulla serie differenza: `esame(versione - SPY, sharpe_versioni=<le tre differenze>, n_versioni=3)`, valore con lo sconto.
17. Rimescolato: per ogni società e trimestre si estraggono a caso tante sedute quanti sono i casi veri, ad almeno 15 sedute fra loro, con la stessa grandezza; poi stessi filtri di prezzo, scambi e posti. Seme 297.
18. Informazione «resa per giorno del mese»: per caso, resa del titolo meno quella dello SPY fra D-1 e D+3, divisa per giorno del mese del giorno visto (1, 15, altri).
