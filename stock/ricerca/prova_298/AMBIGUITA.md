# Prova 298: ambiguità chiuse prima di ogni rendimento

Scritte il 31/12/2026 fra le 14:22:59 e le 14:24:12 (ora universale; la seconda è il primo conto registrato), prima di lanciare qualunque conto. Ambiguità che cambiano la domanda: nessuna. Le regole non citano risultati di altre prove né del 2025-2026.

## Letture scelte
1. **Calendario**: le sedute sono quelle di `dati/SPY.csv` dal 4/1/2016. Le finestre (10, 50, 10+50 sedute, mediane a 20, medie) chiedono tutte le barre presenti: chi ha un buco non dà segnale. Il primo giorno di segnale possibile è la 61ª seduta; conto e SPY partono da quella seduta.
2. **Universo**: solo serie con società (`attacca_serie()`), nome senza le parole intere ETF, ETN, Fund, Trust (senza badare alle maiuscole) in `titoli_alpaca.csv`, come è scritto: restano fuori anche alcune società vere con «Trust» nel nome. Prezzo = `c_r(t)` almeno 5 $; mediana dei dollari sulle 20 sedute prima di t almeno 10 milioni.
3. **Una società una volta**: due segnali della stessa società lo stesso giorno: resta la serie più scambiata. Non si apre una seconda posizione su una società già in portafoglio (quelle in vendita alla stessa asta comprese).
4. **Salita a 60 sedute** (ordine dei segnali): C(t) / C(t-60).
5. **Peso** (nota della sessione): 0,005 / ((C(t) - C(t-1)) / C(t)), al massimo 20%; azioni = peso × conto a C(t) / C(t). Il prezzo d'entrata, per la vendita a metà, è l'apertura di t+1.
6. **Posti liberi**: la somma dei pesi è il valore a C(t) delle posizioni che restano (tolte quelle o le metà che si vendono domattina) sul conto a C(t). I segnali entrano in ordine; l'ultimo si riduce allo spazio rimasto; finito lo spazio, gli altri non entrano. Posizioni già aperte mai ritoccate.
7. **Apertura fuori dai limiti**: l'ordine non si esegue e il posto resta vuoto quel giorno (non si passa al segnale dopo, che al momento dell'ordine non aveva spazio). Senza barra a t+1 non si entra.
8. **Quinta seduta**: la seduta d'entrata è la prima; si contano le sedute di borsa. La vendita a metà scatta alla prima chiusura, dalla quinta, sopra il prezzo d'entrata. Se lo stesso giorno scatta lo stop o la media, si vende tutto.
9. **Stop**: chiusura sotto C(t-1), dal giorno d'entrata. **Media**: a 10 (versione 2: 20) chiusure, quella del giorno compresa.
10. **Serie finita**: alla prima seduta dopo l'ultima barra di tutta la serie si vende all'ultimo prezzo (con le spese). A fine 2024 le posizioni restano aperte, al valore di chiusura. Chi non ha scambi il giorno della vendita si vende alla prima apertura dopo.
11. **100 più scambiate**: le prime 100 dell'universo del giorno prima dello scambio per mediana dei dollari a 20 sedute.
12. **Prezzi**: `o_a`, `c_a` di `barre_complete.parquet` passati da `correggi()` su tutte le serie dei simboli elencati. Sono corretti per dividendi e frazionamenti: i dividendi sono dentro il prezzo.
13. **QQQ**: `dati/QQQ.csv` (Yahoo, prezzo corretto), fino al 31/12/2024.
14. **Segnale rimescolato**: in ogni giorno di segnale si comprano tanti titoli a caso quante sono le entrate vere di quel giorno, ciascuno col **peso dell'entrata vera che sostituisce** («gli stessi pesi»: per un titolo a caso con C(t) sotto C(t-1) la formula del peso non esiste), stop = C(t-1), stessa somma massima del 100%, stesse uscite della versione 1. Estrazione dall'universo del giorno, senza le società già in portafoglio; chi non rispetta la regola dell'apertura si sostituisce. Seme 298.
15. **Le due probabilità**: (a) `probabilita_di_battere_lo_spy` dell'esame; (b) l'esame sulla serie differenza strategia meno SPY, con gli Sharpe delle differenze delle tre versioni e `n_versioni=3`.
16. **Anni in perdita**: per l'esame, somma dei rendimenti giornalieri oltre i contanti; accanto, rendimento composto dell'anno del conto meno rendimento composto dei contanti.
17. **Criterio 1**: rendimento composto totale e discesa peggiore dei conti interi (non al netto dei contanti), SPY con dividendi (`Adj Close`), stessi giorni.

## Dove sta ogni costo di `stock/README.md` (in `prova.py`)
| Voce | Dove |
|---|---|
| Commissione | zero |
| Scarto 0,05% per lato (0,02% le 100 più scambiate), anche alle aperture | `costo()` |
| Tassa SEC 20,60 $ per milione venduto | `costo()`, vendite |
| Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ | `costo()`, vendite, azioni ai prezzi veri |
| Aste: 0,0043 $ per azione per lato | `costo()` |
| Dividendi | dentro i prezzi corretti |
| Interessi sui contanti | `contanti.py`, sui contanti positivi |
| Debito 6,75% l'anno su 360 giorni | sui contanti negativi, per giorni di calendario |
| Margine dei lunghi 25% | controllo a ogni chiusura; sotto il minimo si chiude tutto alla chiusura |
| Scarto fuori seduta, corti, prestito, fondi al 30%, adesioni a operazioni volontarie | non servono: solo lungo, solo società, solo aste d'apertura, nessuna adesione |

## Limiti dichiarati
* La regola «non sotto C(t-1)» non si può scrivere in un ordine d'asta limite (il limite ferma solo il tetto): con soldi veri andrebbe approssimata. Si calcola come è scritta.
* A frazioni: si conta quante entrate sarebbero sotto 1 azione intera.

## Aggiunta del 31/12/2026 dopo il primo calcolo (fra le 14:24:12 e le 14:25:14, ora universale): errore mio, corretto
Il primo calcolo non contava nello spazio occupato le posizioni la cui serie finisce il giorno dopo (un'informazione che all'ora dell'ordine non si conosce). Corretto in `prova.py` e tutto ricalcolato: le prime tre righe di `varianti.csv` sono il calcolo di prima, le tre seguenti quello buono. Nessuna lettura delle regole è cambiata.
