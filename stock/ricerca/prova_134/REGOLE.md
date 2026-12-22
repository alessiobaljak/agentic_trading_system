# Prova 134: tendenza azione per azione (nuovo massimo, stop che sale), regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Wilcox e Crittenden 2005, «Does Trend Following Work on Stocks?»; Zarattini, Pagani e Wilcox 2025, «Does Trend-following Still Work on Stocks?» (SSRN 5084316; riassunti: concretumgroup.com/does-trend-following-still-work-on-stocks/, cxoadvisory.com/momentum-investing/all-time-high-trend-following): meno del 7% delle operazioni fa quasi tutto il guadagno; chi vende per incassare presto (effetto disposizione) regala la coda lunga. Dichiarato dagli autori: rendimenti lordi 1991-2024 circa 15% contro 11% del mercato, i costi pesano sui conti piccoli. **Mai provata**: la 16 e la 111 ordinano le azioni e ruotano, qui non c'è classifica: ogni posizione esce solo dal suo stop, e nei ribassi il conto si svuota da solo.

## Primo passo: controllo dei dati (prima di ogni rendimento)
Barre giornaliere Alpaca dal 2016 di tutte le azioni ordinarie, **anche uscite dalla borsa** (niente ETF, fondi, unità SPAC, privilegiate). Contare per anno quante società uscite hanno le barre; controllare frazionamenti, simboli riusati e che un titolo sparito non continui con un'altra società. I prezzi sono dati di borsa del loro giorno, ma l'aggiustamento è fatto oggi: i filtri sul prezzo usano il prezzo non aggiustato. Se mancano le società uscite, fermarsi e scriverlo.

## Regole comuni alle varianti
* Universo, rivisto ogni mese con i 42 giorni precedenti: prezzo non aggiustato almeno 10 $, controvalore medio almeno 20 milioni di $, le prime 1.000 per controvalore.
* Entrata: chiusura aggiustata maggiore o uguale alla più alta chiusura dal 4/1/2016 (almeno 252 giorni di storia; il testo usa il massimo di sempre, che qui non c'è). Si compra all'apertura dopo.
* Stop: il più alto fra lo stop di ieri e (chiusura - k x ATR a 42 giorni); non scende mai. Chiusura sotto lo stop: si vende all'apertura dopo. k = 10 come nello studio del 2005 [Probabile: il moltiplicatore va ricontrollato sull'articolo prima del calcolo; se è diverso si annota in AMBIGUITA.md prima di calcolare].
* Al massimo 40 posizioni; peso inverso alla volatilità a 42 giorni, tetto 5%; se i segnali superano i posti, prima il controvalore più alto. Liquidità ferma ai contanti.
* Titolo sparito: uscita all'ultima chiusura; accanto il caso con -30% quando non è un'acquisizione riconoscibile (ultimo mese non fermo).

## Varianti (6)
| V | Regola |
|---|---|
| V1 | k=10, somma dei pesi al massimo 100% |
| V2 | k=10, somma dei pesi al massimo 150% |
| V3 | k=5, 100% |
| V4 | come V1 ma entrata sul massimo delle ultime 252 chiusure |
| V5 | come V1, la parte non usata va nello SPY |
| V6 | SPY 100% più V1 al 50% |

Controllo: entrate a caso nell'universo, stesso numero per giorno e stesso stop (200 volte). Giudizio dal 2017. Versione **fissata ora** per il periodo chiuso: **V5**.

## Periodo, esame, costi, consegne (uguali per le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
