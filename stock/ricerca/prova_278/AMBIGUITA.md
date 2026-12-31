# Prova 278: letture scelte prima di ogni rendimento
Scritto il 31 dicembre 2026 alle 03:52 UTC, prima di calcolare un qualsiasi rendimento (finora: una sola richiesta di prova all'archivio delle versioni della disoccupazione).

## Segnale
1. «Media degli ultimi 12 valori della stessa versione»: i 12 comprendono l'ultimo. Il confronto si fa in decimi interi (12 per l'ultimo valore contro la somma dei 12), senza errori di arrotondamento.
2. «Ultimo giorno di borsa del mese»: l'ultimo giorno presente in `SPY.csv`; la versione della disoccupazione si chiede con quella data.
3. «Media delle ultime 10 chiusure di fine mese»: compresa quella del giorno. «Con i dividendi» = colonna `Adj Close` di `SPY.csv` (Yahoo).
4. Fonte della disoccupazione: solo le richieste per data ad ALFRED, con due anni di valori per ogni data. Stati calcolati da novembre 1993 a novembre 2024.

## Esecuzione
5. Cambio all'apertura del primo giorno di borsa del mese dopo; apertura con i dividendi = `Open` per `Adj Close` / `Close`. La vecchia posizione prende la notte, la nuova il giorno.
6. Partenza: il conto da 10.000 $ è alla chiusura del 31/12/2015 nella posizione decisa a fine novembre 2015 (spese d'acquisto addebitate alla strategia, non allo SPY), così nessuno riceve in regalo lo scarto della notte del 4 gennaio 2016. Come informazione 1994-2015 stessa cosa dal 31/12/1993.
7. Spese della vendita finale: nessuna (il conto si segna al prezzo di chiusura).
8. Contanti: tasso di `contanti.py` del giorno di borsa prima, diviso 252; l'interesse di un giorno va a chi aveva i contanti alla chiusura precedente. Per il solo 1994-2005 (informazione) il tasso DTB3 si scarica in `dati/p278/` (il file di `contanti.py` parte dal 2006).

## V3 (corto)
9. Quote intere (Alpaca non fa corti a frazioni): parte intera di conto / prezzo all'apertura. Le quote restano ferme fino al ritorno in borsa (nessun ribilanciamento).
10. «Il ricavato non rende niente»: il ricavato non rende; il capitale proprio in contanti rende come in V1 (sul minore fra capitale proprio e valore del conto). La lettura opposta (nessun interesse) peggiorerebbe V3.
11. Prestito 3% l'anno su 360, per giorni di calendario, sul valore della chiusura precedente. Dividendi pagati nel giorno di stacco, ricavati da `Adj Close` e `Close`.
12. Margine ogni giorno alla chiusura: sotto il minimo, chiusura forzata alla chiusura; poi contanti fino al prossimo cambio di stato.

## Lettura ed esame
13. Criterio 1: rendimento composto e discesa massima (chiusure giornaliere) sui rendimenti totali; lo SPY è `Adj Close`, senza spese.
14. Criterio 2a: probabilità di `esame()` che lo Sharpe (oltre i contanti) superi quello dello SPY. Criterio 2b: `esame()` sulla serie giornaliera «versione meno SPY», senza togliere due volte i contanti, con gli Sharpe delle tre serie differenza e `n_versioni=3`. Tutte e due anche con giorni efficaci non sopra i giorni veri; vale la lettura più severa.
15. Criterio 3: si fanno scorrere in tondo i 108 stati mensili del 2016-2024 di un numero a caso fra 1 e 107 (seme 278, 1.000 estrazioni); la posizione di partenza è lo stato che precede il primo nel giro. Passa se il criterio 1 riesce in al massimo 50 su 1.000.
16. «Anni in perdita col guadagno composto»: guadagno composto del conto nell'anno meno quello dei contanti nell'anno.
17. «Valori vicini alla soglia»: distanza assoluta sotto 0,1 punti (lavoro) e sotto 0,5% (prezzo), elenco in `vicini_alla_soglia.csv`.

## Dove sta ogni costo di `stock/README.md` (in `conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca | 0 |
| Tassa SEC sulle vendite, 20,60 $ per milione | `spese()`, ogni vendita (anche la vendita allo scoperto), tutta la storia |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `spese()`, ogni vendita |
| Registro degli scambi 0,000003 $ per azione | `spese()`, ogni lato |
| Scarto 0,02% per lato su SPY e IEF | `spese()` |
| Aste (0,0043 $) | non si usano le aste: si paga lo scarto sull'apertura |
| Prestito 3% l'anno, accanto prestito zero | V3; la riga a prestito zero è solo informazione |
| Dividendi | lunghi: dentro `Adj Close`; corti: pagati in contanti |
| Adesione a operazioni volontarie (100 $) | non capita con SPY e IEF |
| Debito 6,75% | mai oltre il 100% di lunghi: non si paga |
| Margine e conto mai sotto zero | V3, controllo ogni chiusura (30%, minimo 5 $ a quota) |
| Quote intere allo scoperto | V3 |

Nota: README e regole non parlano di ritenuta sui dividendi per un conto svizzero; non è contata (vale anche per lo SPY di confronto).
