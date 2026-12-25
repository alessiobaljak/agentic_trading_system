# Prova 188: il modello della notte rifatto per tenere le azioni da una chiusura alla successiva, eseguibile con ordini normali
Regole scritte il 25/12/2026 dalla sessione principale, prima di ogni calcolo. Nessun rendimento di questa forma è stato guardato.

## Perché
La 176 V2 guadagna solo fra l'asta di chiusura e quella d'apertura. Misura del 25/12 (`stock/STATO.md`): chi non può usare le aste paga in media 0,044% di mezzo scarto alle 15:58, ma 0,36% alle 9:31 e 0,11% alle 10:30: l'uscita del mattino mangia tutto. Le aste vere di Alpaca stanno in un piano con deposito minimo e
commissioni, e sul demo non esistono. Se si entra e si esce **sempre negli ultimi minuti prima della chiusura**, lo scarto è piccolo tutte e due le volte, il piano gratuito basta e il demo la può eseguire davvero.
Cosa si sa già: di notte 30,4% l'anno (176 V2, 2018-2024), di giorno 21,5% con il modello della 177 (non entrata: 2022 −14,4%, 2023 −6,9%); la notte e il giorno dello stesso titolo tirano spesso in versi opposti (Lou, Polk e Skouras, «A Tug of War», https://personal.lse.ac.uk/polk/research/TugOfWar.pdf). Un modello allenato
direttamente sul giorno intero sceglie i titoli in cui i due pezzi non si annullano. Mai provato: 162 e 177 allenano notte e giorno separati; 4, 10 e 112 usano il solo rimbalzo.
**Dichiarazione**: i 25 dati d'ingresso e i parametri sono quelli scelti nella 175-176 guardando lo stesso 2018-2024 per la notte. Il 2018-2024 non è quindi del tutto cieco.

## Dati
* Righe, posti e 25 dati d'ingresso della 176 V2 (`T.F`), noti alle 15:45: `dati/p176_500_sviluppo.parquet`, `dati/p176_sviluppo.parquet`; elenco completo con le società uscite: `dati/p176d/tavola.parquet` e `prova_176/completo_sviluppo.py`. Il giudizio usa l'elenco completo.
* Rendimento da chiusura a chiusura: aste di chiusura ufficiali per il fattore di dividendi e frazionamenti, passato da `ricerca/rettifiche.py` (`correggi`). Titolo uscito dalla borsa: ultimo prezzo noto; se l'uscita non è una fusione in contanti riconoscibile, −30% sui comprati e 0 sui venduti (prudente).
* Niente dopo il **31/12/2024** (`ricerca/vault.py`).

## Modello
Come `prova_176/insieme.py` (`anni`): i 1.500 titoli insieme, posti dentro ogni gruppo, 5 `HistGradientBoostingRegressor` con gli stessi parametri e semi, `early_stopping=False`; ogni anno 2018-2024 allenato dal 2016 alla fine dell'anno prima, togliendo le ultime sedute pari all'orizzonte più 5. Cambia solo il bersaglio:
rendimento da chiusura a chiusura su H sedute, meno quello dello SPY negli stessi giorni, tagliato a ±5% per H = 1, ±9% per H = 3, ±11% per H = 5.

## Portafoglio
Ogni giorno alle 15:45 si ordinano i titoli per previsione. Leva 1: metà conto in 25 comprati, metà in 25 venduti allo scoperto, a pesi uguali. Niente corti sotto −7% nel giorno né su titoli non facili da prestare (`vietati()`), come la 176; prezzo minimo 5 $.
**Cuscinetto**: un titolo in mano resta finché la sua previsione è fra le prime 100 (comprati) o le ultime 100 (venduti) del giorno; i posti liberi vanno ai migliori non in mano. I pesi si rimettono pari ogni giorno solo per i titoli che cambiano (gli altri lasciano correre il peso, fra 1% e 3%).
Scambi al prezzo dell'asta di chiusura peggiorato dello scarto: si decide alle 15:45 e si ordina alle 15:57-15:59 (fra le 15:58 e l'asta il prezzo si muove in media di 0,005%, misura del 25/12).

## Versioni: 4
| Versione | Bersaglio | Cuscinetto |
|---|---|---|
| **V0 fissata** | H = 1 | sì (100) |
| V1 | H = 3 | sì (100) |
| V2 | H = 5 | sì (100) |
| V3 | H = 1 | no: 25 e 25 nuovi ogni giorno |

## Spese (`stock/README.md`)
0,02% per lato sulle 100 più scambiate, 0,05% sulle altre, su ogni compravendita; tassa SEC 0,00206% sulle vendite; prestito 3% l'anno sui corti ogni giorno di calendario; interessi sui contanti come `contanti_giornalieri`, su metà conto come la 176. Accanto: spese per 1,5 e per 0.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. Rifatta la V2 della 176 con lo stesso codice (bersaglio notte): previsioni uguali a quelle salvate entro 1e-6.
2. Il rendimento da chiusura a chiusura è uguale a (1 + notte) × (1 + giorno) − 1 con le aste ufficiali, entro 0,05% nel 99% delle righe; elenco delle 20 differenze più grandi.
3. Nessuna riga usa un prezzo dopo le 15:45 nei dati d'ingresso; il bersaglio di allenamento finisce prima dell'anno di prova.

## Esame e lettura, scritti prima
Sviluppo 2/1/2018 - 31/12/2024. `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)`.
La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. almeno 5 anni positivi su 7 e nessun anno sotto −10%;
3. t robusto del rendimento oltre i contanti almeno 3;
4. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza);
5. con le spese per 1,5 rende ancora più dei contanti di almeno 5 punti l'anno;
6. senza il 2020 il guadagno annuo resta almeno la metà.
V1-V3 si riportano e non sostituiscono la V0.
**Rimescolati**: 20 volte le previsioni di V0 si rimescolano fra i titoli dello stesso giorno e dello stesso gruppo, tenendo il cuscinetto; la prova vale solo se le condizioni 1-6 passano al massimo 1 volta su 20.
**Quanto è fragile** (si riporta, non si sceglie): V0 rifatta con altri 5 gruppi di 5 semi; minimo, mediana e massimo del guadagno annuo.

## Da riportare comunque
Rotazione media al giorno e giorni medi in mano; guadagno per posizione al giorno prima e dopo le spese, comprati e venduti separati; quanto viene dalla notte e quanto dal giorno; correlazione giornaliera con la 176 V2 e con lo SPY; giorni e mesi in guadagno; eseguibilità con 10.000 $ in azioni intere (come `conto_finale.py`).

## Periodo chiuso
Una volta sola, dopo il PASS scritto di backtest-auditor, per la V0 con lo stesso codice (2025-2026: periodo già aperto per la famiglia della notte, 172-176, quindi non del tutto pulito: si scrive).

## Stima e tempo (stime, non misure)
Guadagno V0: 10% l'anno. Probabilità di passare tutta la lettura: **0,12**. Rischio principale: i titoli che salgono di notte scendono di giorno e il resto non paga le spese.
Tempo: bersagli e controlli 15 minuti, modelli 7 anni × 3 bersagli circa 25 minuti, conto 10, rimescolati e semi 40.
