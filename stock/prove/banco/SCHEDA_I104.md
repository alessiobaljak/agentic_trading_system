# Scheda I104 — lo SPY solo il giorno dopo un salto della paura (VIX)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I104 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando l'incertezza sale di colpo (il VIX salta sopra la sua media recente), il prezzo dell'indice scende più del dovuto perché nessuno
vuole tenere il rischio; il giorno dopo, quando l'incertezza si scioglie almeno in parte, l'indice rende molto più del solito. È lo stesso
premio che spiega il rialzo prima dei comunicati della Fed.

* Hu, Pan, Wang e Zhu, «Premium for Heightened Uncertainty: Explaining Pre-Announcement Market Returns», *Journal of Financial Economics*
  (2022); versione NBER Working Paper 25817 (rivista marzo 2020), https://www.nber.org/papers/w25817, letta il 6 dicembre e
  riletta il 7: sezione 5, equazioni 6 e 7, tabella 5. Il giorno t+1 è «di paura alta» se VIX(t) − μ(t−1) ≥ 3 (punti di VIX),
  con μ la media mobile esponenziale dei VIX passati con fattore 0,3; in media 8,5 giorni l'anno; rendimento dell'S&P 500 quel giorno
  +57,22 punti base (t 3,24) nel 1994-2018, +48,04 (t 2,71) nel 1986-2018.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **giornaliero**.

## 3. Il segnale esatto

* **Ogni giorno di borsa t**, con le chiusure del VIX della CBOE:
  μ(t−1) = (1 − 0,3) × [VIX(t−1) + 0,3·VIX(t−2) + 0,3²·VIX(t−3) + …], la somma su tutte le chiusure dal 2 gennaio 1990 (la formula 7
  dello studio, troncata all'inizio della serie; con il fattore 0,3 i giorni lontani non contano).
* **Acceso** alla chiusura di t se **VIX(t) − μ(t−1) ≥ 3,0** punti; spento altrimenti.
* **Dentro** (SPY al 98%) dall'apertura del giorno dopo un segnale acceso; si esce all'apertura del giorno dopo la prima chiusura con il
  segnale spento (con due salti di fila si resta dentro). Fuori tutti gli altri giorni.
* **Quando è pubblico:** la chiusura del VIX esce alle 16:15 di New York, prima dell'apertura dopo, dove la forma B esegue: nella prova
  porta la data del giorno.

## 4. I dati

* VIX della CBOE: https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv, gratuito, dal 2 gennaio 1990
  (`p059.indice_cboe`, già nostro). SPY di Alpaca, DTB3 del banco. Nessun caricatore nuovo. Decisioni dal 4 gennaio 2016.

## 5. La famiglia

**«volatilità»** (prove 15, 44 e 52): una regola sul VIX per entrare e uscire.

## 6. La previsione scritta prima (non decide)

Revisore del 6 dicembre (`REGISTRO.md`, riga I104): i numeri dello studio sono giusti, ma i casi sono pochi (circa 8 l'anno) e l'effetto
vero non regge ai controlli; la famiglia della volatilità è già provata (44, 52). Stando nell'indice circa 8 giorni l'anno, il guadagno
oltre i contanti è piccolo anche se l'effetto c'è.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Si perde la notte**: lo studio misura il rendimento da chiusura a chiusura del giorno dopo (comprando alle 16:00 con il VIX delle
  15:45, tabella 6); la forma B compra all'apertura dopo e vende all'apertura del giorno seguente. È la lettura della forma, più prudente.
* **Il fattore 0,3 e la soglia 3,0**: la variante principale dello studio («baseline»), scelta da loro per avere circa tanti giorni quanti
  i comunicati della Fed; nessun altro numero.
* **Il 2016-2018 è dentro il campione dello studio** (fino a maggio 2018): non è una conferma per quei tre anni.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, si calcola anche quello prima del
  revisore; sono anni dello studio: si leggono e basta.
