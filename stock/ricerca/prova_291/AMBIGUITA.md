# Prova 291: letture scelte e chiuse

Scritto il 31/12/2026 alle 10:18 UTC, prima di ogni rendimento. Nessuna cambia la domanda della prova.

## Universo, segnale, ora
1. «Fra le 1.500 più scambiate»: fra le serie di `barre_complete` legate (`attacca_serie`) a una società che ha depositato un 10-K o 10-Q negli ultimi 15 mesi (così fondi quotati e certificati esteri restano fuori), una serie per società (la più
   scambiata), per controvalore delle 63 sedute fino al giorno prima della formazione. Poi i filtri: SIC fuori da 6000-6999, prezzo almeno 5 $, ricerca positiva.
2. Prezzo, controvalore e documenti: tutti al giorno prima della formazione (l'ordine d'asta si manda prima delle 15:50). Si scambia all'asta di chiusura del giorno della formazione.
3. «Ultimo 10-K»: 10-K, 10-K/A, 10-KT, 10-KT/A accettati prima del giorno della formazione e da non più di 15 mesi; si prende l'esercizio più recente, e per quello l'ultima versione che ha la voce. Voce: `ResearchAndDevelopmentExpense`, altrimenti
   `ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost`; `qtrs=4`, dollari, `ddate` uguale alla fine dell'esercizio. Le altre voci di ricerca non si usano.
4. Numero di azioni: frontespizio (da `depositato`; se manca, 75 giorni dopo la data), la data più recente, non più vecchia di 15 mesi; se manca, `EntityCommonStockSharesOutstanding` poi `CommonStockSharesOutstanding` di `conti/`.
5. Frazionamenti fra la data del numero di azioni e il giorno del prezzo: elenco di Alpaca (`/v1/corporate-actions`, frazionamenti, raggruppamenti, dividendi in azioni), salvato in `dati/p291/`; un evento vale se anche il prezzo grezzo o il
   rapporto di correzione fanno il salto. Scorpori non si toccano.
6. Nota sul numero di azioni: «ultimo bilancio depositato» = ultimo 10-K o 10-Q (e rettifiche) accettato prima della formazione che ha la voce `WeightedAverageNumberOfSharesOutstandingBasic` per il suo periodo (il periodo più corto). I due numeri si
   confrontano come depositati. Se la media manca, il titolo resta (la regola di esclusione non è verificata) e si conta.

## Conto
7. «La copertura e le leve si riportano alla quota ogni fine mese»: alla fine di ogni mese ogni gamba torna al 100% del conto (i lunghi in proporzione, senza tornare a pesi uguali; lo SPY corto a quote intere; i corti della C in proporzione, a
   quote intere). I pesi uguali si rifanno solo all'ultima seduta di aprile.
8. Il primo giorno della serie è la prima seduta di maggio 2016 (le spese d'entrata stanno lì). Al 31/12/2024 si valuta ai prezzi del giorno, senza chiudere.
9. Titolo che sparisce (le barre finiscono): venduto o ricomprato all'ultimo prezzo il giorno dopo, con le tasse; i soldi restano contanti fino al ribilancio di fine mese, che li ridà alla gamba in proporzione. Se la stessa società continua in un'altra
   serie con lo stesso prezzo grezzo (cambio di simbolo), la posizione continua lì.
10. Asta: prezzo d'asta di chiusura (in casa o scaricato) se entro il 10% della chiusura della barra, altrimenti la barra; si conta. Fra un ribilancio e l'altro si valuta alla chiusura delle barre corrette («all»: dividendi dentro, incassati dai
    lunghi e pagati dai corti), passate da `correggi()`.
11. SPY: rendimento totale da `dati/SPY.csv` (Yahoo), per il confronto e per la gamba corta.

## Dove stanno i costi di `stock/README.md`
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca | 0 |
| Tassa SEC | `conto.py`, `spese()`: 20,60 $ per milione venduto |
| Tassa FINRA | `spese()`: 0,000166 $ per azione venduta, al massimo 8,30 $ |
| Registro degli scambi 0,000003 $ | dentro lo 0,0043 $ (trascurabile, molto sotto) |
| Aste | `spese()`: 0,0043 $ per azione per lato; scarto 0 (accanto: più 0,05% per lato) |
| Scarto fuori dalle aste (0,02%, 0,05%, 0,10%) | non c'è nessuno scambio fuori dalle aste; la riga «scarto» accanto lo copre |
| Prestito dei corti | 3% l'anno sul valore, 360 giorni; accanto 0. Titoli difficili: non si sa quali lo erano; il conto a lotti interi di 100 azioni è accanto, per informazione, sulla C |
| Dividendi | nei prezzi corretti (lunghi incassano, corti pagano) |
| Adesione a operazioni volontarie 100 $ | nessuna adesione: si vende o si tiene, costo 0 |
| Debito oltre il 100% | 6,75% su 360 giorni sui lunghi oltre il conto; il ricavato dei corti non lo riduce (accanto: compensato) |
| Margine | `conto.py`: ogni giorno, lunghi 25%, SPY 30%, corti il più alto fra 5 $/azione e 30% (sotto 5 $: 2,50 $ e 100%); sotto il minimo chiusura forzata |
| Interessi sui contanti | solo sui contanti liberi (conto meno lunghi, se positivo), buoni del Tesoro a 3 mesi (`contanti.py`) |
| Conto | 10.000 $; lunghi a frazioni, corti a quote intere |

## Lettura ed esame
12. Le due probabilità: lo Sharpe sopra quello dello SPY (`probabilita_di_battere_lo_spy`) e la serie differenza con lo sconto per 3 versioni, come da `stock/README.md`. Accanto, con i giorni efficaci mai sopra i veri.
13. Segnale rimescolato: 100 giri, seme 291; a ogni formazione 50 società a caso fra quelle dell'universo con la misura, con la stessa copertura SPY e le stesse spese.
14. «Senza i 5 migliori»: i 5 titoli che hanno guadagnato più dollari nella A escono dalle scelte e subentrano i successivi.
