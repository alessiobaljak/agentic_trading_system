# Prova 180 — BP: il prezzo del prestito delle monete (chi vuole vendere allo scoperto) come segnale (idea 175)

Regole scritte il 7 dicembre 2026 da strategy-scout, **prima di ogni calcolo**. Non toccano il registro (lo aggiorna la sessione principale).

## Il perché forte
* **Dato mai usato** (`--cerca prestit`, `borrow`: nessuna voce). OKX pubblica, gratis e senza chiave, il tasso orario con cui si remunera il prestito di ogni moneta
  (`GET /api/v5/finance/savings/lending-rate-history?ccy=<MONETA>`, campo `lendingRate`; 183 monete oggi; verificato il 7 dicembre 2026: SOL ha un tasso che varia,
  storia oraria fino ad almeno il 2021). Quando molti vogliono prendere in prestito una moneta (per venderla allo scoperto o per fare leva), il tasso sale: è la
  **domanda di vendita allo scoperto**, misurata con un prezzo vero e non con un conteggio di posizioni.
* Studio: Cohen, Diether e Malloy, «Supply and Demand Shifts in the Shorting Market», Journal of Finance 2007: un aumento della domanda di prestito titoli
  anticipa rendimenti più bassi nei mesi dopo; Engelberg, Reed e Ringgenberg, «How are shorts informed?», Journal of Financial Economics 2012. Nelle crypto nessuno
  l'ha provato con i prestiti (il funding è un'altra cosa: è il prezzo della leva sul perpetuo, non del prestito della moneta).
* **Perché dovrebbe guadagnare in giorni diversi da G1**: G1 vende le monete con il funding alto (folla che compra); il tasso di prestito misura invece la folla che
  **vende** (o che prende leva con la moneta in prestito). Le due liste possono coincidere poco, e quando il lato venduto di G1 rimbalza, la moneta con prestito caro è
  la candidata a un rimbalzo da chiusura di vendite allo scoperto. Questa è un'ipotesi, si misura (criterio di correlazione sotto).

## Dati e universo
* Tassi orari OKX per le monete che hanno **sia** il tasso **sia** il perpetuo di Binance con candele giornaliere (stesso pannello di G1: `research/data/p6g_pannello.pkl`,
  100 monete per volume). Tasso del giorno = media delle 24 ore fino alle 00:00 UTC.
* **Cancello 0 (prima di ogni rendimento)**: per ogni giorno si contano le monete con tasso variabile (non fisso al minimo, deviazione dei 30 giorni sopra 0).
  Se in meno del 60% dei giorni da gennaio 2022 ci sono almeno 15 monete variabili, la prova si ferma al conteggio («pochi dati»; il conto sale di 1).
* Le monete senza tasso non entrano; nessuna sostituzione con altre fonti.

## Segnale (unico, nessun parametro da cercare)
Variazione del tasso: **d = media dei 3 giorni fino alle 00:00 meno media dei 30 giorni precedenti**, divisa per la deviazione dei 30 giorni (più 0,001 per non dividere per zero).

## Le 2 varianti (fisse)
* **A, neutra di giorno**: ogni giorno, fra le monete variabili, **long il quinto con d più alto** (prestito che rincara: l'ipotesi è il rimbalzo da vendite allo scoperto
  affollate), **short il quinto con d più basso**; metà capitale per gamba, pesi uguali, tetto 10% per moneta.
* **A', verso della letteratura**: come A ma con i segni scambiati (short il quinto con d più alto). **Si prova perché il verso non è noto in crypto**, dove i perpetui
  liquidi cambiano la storia; entrano **tutte e due nel conto**; si riporta come strategia solo quella dichiarata prima, nessuna delle due si sceglie dal risultato:
  se passano tutte e due l'esame, è un segnale che il dato è solo volatilità e va al revisore come tale.
Esecuzione all'apertura della candela giornaliera dopo il segnale (00:00 UTC), tenuta un giorno.

## Costi
0,05% a mercato per lato (0,02% con ordine limite nella variante in cui le entrate sono tutte a limite: non provata qui), scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre,
funding vero, confermati dal proprietario il 7 novembre.

## Periodo e conto delle prove
* Dal 1° gennaio 2022 (prima i tassi sono quasi tutti fissi: verificare nel cancello) al 30 novembre 2026. **1 famiglia nuova, 2 varianti: 342 → 344**
  (se si ferma al cancello 0: +1). Probabilità di riuscita detta onestamente: circa 5%.

## L'esame e i criteri
Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7; verdetto con `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`): Sharpe corretto da 0,80
con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate. **In più, criterio scritto del 7 dicembre:**
* **Correlazione con G1 sugli stessi giorni**: rendimenti giornalieri di G1 = variazione giorno su giorno di `capitale_inizio_giorno_senza_stop` in
  `research/programma7/risultati_capitale_finale/giorni_G1_G1.csv.gz` (colonna `giorno` = giorni dal 1° gennaio 1970), agganciati per data. Si riporta la correlazione
  (Pearson e Spearman) su tutti i giorni e su due sottoinsiemi: i **giorni in cui G1 perde** e i **giorni in cui la media delle 100 monete sale più del 3%**
  (quelli di PERDITE_G1_F5.md, famiglia B). **Serve correlazione sotto 0,3 su tutti i giorni**; sopra, la strategia è G1 con un altro nome e non va in portafoglio.
* **Sharpe dopo G1 (intercetta)**: regressione del rendimento della strategia su quello di G1; l'intercetta annualizzata deve avere t da 2.
* Miscela 50/50 con G1 (ogni anno): Sharpe e peggior anno, riportati accanto a G1 sola; non è un criterio di passaggio ma serve all'allocatore.

## Cosa si consegna
`research/programma7/centottantesima.py` (scarico OKX in `research/data/okx_prestiti/`, cancello 0, prova), `RISULTATI_CENTOTTANTESIMA.md` (giorni con monete variabili, tabella
A e A': rendimento l'anno, Sharpe, anni positivi, t, Sharpe corretto, correlazioni con G1 e con la media di mercato), ogni variante in `research/trials/`.
A schermo al massimo 20 righe. Dati fuori da git. In avanti: lo scarico si riesegue ogni giorno (gratuito) per avere i giorni nuovi senza ritocchi.

## Riga del registro proposta
`180: BP: il prestito delle monete come segnale (OKX, tasso orario di 183 monete, mai usato): ogni giorno long il quinto che rincara di più e short il quinto che rincara meno (A) e il contrario (A'), 100 monete, un giorno, dal 2022; cancello 0 sui giorni con almeno 15 monete variabili; criterio: correlazione con G1 sotto 0,3 e Sharpe dopo G1 con t da 2 (CohenDietherMalloy 2007).`
