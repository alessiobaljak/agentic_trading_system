# Prova 185: più SPY nei giorni in cui le società pagano più dividendi tutte insieme, un po' meno negli altri
Regole scritte il 25/12/2026 dallo scout, prima di ogni calcolo. Controllato solo che i dati rispondano. Nessun rendimento né segnale guardato.

## Idea e fonti
Chi incassa un dividendo lo reinveste in buona parte subito e comprando senza guardare il prezzo. Se in un giorno si pagano molti dividendi, arrivano molti soldi su tutta la borsa.
Hartzmark e Solomon, «Market-Wide Predictable Price Pressure», *American Economic Review* 2025 (https://www.aeaweb.org/doi/10.1257/aer.20231725; versione di lavoro https://nber.org/system/files/working_papers/w30688/w30688.pdf): nei giorni con pagamenti alti la borsa rende di più (riassunti: circa +5 punti base nei primi 50 giorni dell'anno, +13 nei primi 5, https://alphaarchitect.com/can-investment-flows-affect-prices-yep/), anche fuori dagli Stati Uniti. Chi perde: chi vende quel giorno a chi reinveste in automatico, e viceversa.
Diversa dalla 159 (singolo titolo che paga, contro lo SPY) e dalla 15 (mese del dividendo): qui si guarda la somma di tutti i pagamenti e si compra il mercato. Nel registro non c'è.
Lo studio finisce intorno al 2020: quasi tutto il nostro periodo è dopo i suoi dati.

## Dati
* Dividendi: Alpaca `v1/corporate-actions` (`cash_dividend`), campi `payable_date`, `ex_date`, `rate`, per l'universo `dati_comuni.universo_mensile(500)` (società uscite comprese). Riscaricare: il file della 15 non ha `payable_date`.
  `payable_date` c'è solo dal 2020 (controllato su 5 titoli: nessuna nel 2016-2019, 7 su 10 nel primo semestre 2020, poi tutte). Solo dividendi ordinari, non speciali, non di società estere.
* Azioni in circolazione: `dati/p22_sec` (`dei:EntityCommonStockSharesOutstanding`, si usa l'ultimo valore con `filed` prima di g); per i simboli mancanti la stessa fonte SEC (User-Agent «ricerca-azioni contatto@example.com»).
* Prezzi: SPY, QQQ, IWM, aste ufficiali (`ricerca/scarica_aste.py`), aggiustati per i dividendi col rapporto barra «all» / barra «raw».
Primo controllo, prima di ogni rendimento: quota di titoli-pagamento con azioni note per anno (minimo 85%, altrimenti «non misurabile»); 50 date di pagamento a caso confrontate con i comunicati SEC (almeno 95% uguali, come il passo 0 della 159).

## Segnale (tutto noto alla chiusura di g-1)
* `D(g)` = somma su tutti i titoli con pagamento nel giorno di borsa g (primo giorno di borsa da `payable_date`) di `rate` x azioni, divisa per la somma di prezzo x azioni di tutto l'universo alla chiusura di g-2. Si contano solo pagamenti con `ex_date` <= g-1.
* **Giorno ricco**: `D(g)` supera l'80° percentile dei `D` delle 63 sedute da g-63 a g-1 (un trimestre, il ciclo dei dividendi).
* **Giorni esclusi** (restano a esposizione bassa): le ultime 3 sedute del mese, già usate dalla 153.

## Regola
Esposizione allo SPY: nei giorni ricchi alta, negli altri bassa. Si cambia all'asta di chiusura di g-1 e si torna all'asta di chiusura dell'ultimo giorno ricco consecutivo. Debito 6,75% l'anno su 360 giorni solo sopra il 100%; contanti liberi agli interessi (`ricerca/contanti.py`).

## Versioni: 4, la prima fissata
| V | Alta | Bassa | Nota |
|---|---|---|---|
| **V0 (fissata)** | 1,8 | 0,8 | esposizione media circa 1: misura solo la scelta del giorno |
| V1 | 1,5 | 1,0 | SPY sempre intero, aggiunta di 0,5 |
| V2 | 2,0 | 1,0 | SPY sempre intero, aggiunta di 1 |
| V3 | come V0 | | senza escludere le ultime 3 sedute |

## Spese e periodo
Spese di riferimento 0,01% per lato sullo SPY all'asta più tassa SEC; accanto 0,005% e 0,02%.
Sviluppo **1/7/2020 - 31/12/2024** (il primo trimestre con le date serve per la soglia). Niente 2016-2019: la data di pagamento non c'è; va scritto in cima ai risultati, insieme al fatto che c'è un solo anno di ribasso (2022). Nessun dato dal 2025 (`ricerca/vault.py`).

## Confronto, esame, lettura scritta prima
Confronto: SPY comprato e tenuto negli stessi giorni, **e** SPY con esposizione costante uguale alla media della versione (senza questo, V1 e V2 vincono solo perché hanno più borsa).
Esame: `ricerca/prova_001/esame.py`, `esame(x, confronto=SPY, contanti=contanti, sharpe_versioni=[V0,V1,V2,V3], n_versioni=4)`, e lo stesso con confronto SPY a esposizione costante. Si riporta anche l'esame della serie differenza.
La **V0** passa solo se, con 0,01% per lato, valgono tutte:
1. criterio del proprietario: rendimento composto sopra lo SPY degli stessi giorni e discesa peggiore non superiore;
2. almeno 1 punto l'anno sopra lo SPY, con la differenza positiva in almeno 4 anni su 5;
3. probabilità, con lo sconto, di battere lo SPY a esposizione costante almeno 0,80 (t robusto della differenza riportato);
4. resta positiva togliendo i 5 giorni migliori della differenza.
V1-V3 si riportano e non sostituiscono la V0.

## Rimescolati e controlli
* 20 rimescolamenti: la serie dei giorni ricchi si sposta in cerchio dentro ogni anno di un numero a caso di sedute (almeno 5); si conta in quanti passano le condizioni 1, 2 e 4 e dove sta il vero. Vale solo se passano al massimo 1 su 20 e il vero supera il 95° percentile.
* Da riportare: rendimento medio dello SPY nei giorni ricchi e negli altri; in quanti giorni ricchi cadono il primo del mese e la metà del mese; la stessa regola su QQQ e IWM (conferma su altri titoli: se su tutti e due la differenza è negativa, la prova non passa).

## Periodo chiuso
2025-2026: una volta sola, solo dopo il PASS scritto di backtest-auditor, V0 senza cambiamenti; si legge il criterio del proprietario sugli stessi giorni.

## Stima e tempo
Guadagno atteso: +1,5 punti l'anno sopra lo SPY se regge, probabilità 0,15 (circa 0,2). Stima, non misura. Lordo atteso a giorno ricco circa 8 punti base contro 2 di spese sul pezzo mosso.
Cosa può farla fallire: effetto diminuito dopo la pubblicazione; pochi anni; il segnale si confonde con certi giorni del mese. Tempo: circa 1 ora (scarico 20 minuti).
