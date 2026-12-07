# Scheda I109 — il prezzo giusto dell'indice: rendimento atteso diviso per il rischio

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I109 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quanto conviene tenere l'indice dipende dal rendimento che ci si aspetta **diviso per il rischio** (la quota di Merton: rendimento atteso
oltre i contanti diviso per la varianza). Le due metà le abbiamo già, prese da due studi: il rendimento atteso dal premio per la paura
(la varianza attesa dal VIX meno quella vera, prova 69) e il rischio dalla varianza vera recente (prova 15). L'idea le mette nel loro
rapporto: si sta dentro quando il premio per ogni unità di rischio è alto rispetto al solito.

* La riga del registro (6 dicembre) non nomina uno studio; il revisore la legge così: «la parte del rischio è già la prova 15; le
  previsioni del rendimento (premio della varianza e simili) non reggono dopo gli studi».
* Il rendimento atteso: Bollerslev, Tauchen e Zhou, «Expected Stock Returns and Variance Risk Premia», *Review of Financial Studies* 22
  (2009) (lo studio della prova 69). Il rischio: Moreira e Muir, «Volatility-Managed Portfolios», *Journal of Finance* 72 (2017) (lo
  studio della prova 15). Il rapporto: Merton (1969), la quota ottima = rendimento atteso / (avversione × varianza).

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa D di ogni mese (come la prova 69).
* **La varianza attesa:** A = (chiusura del VIX di D / 100)², all'anno (prova 69).
* **La varianza vera:** V = 252 × la media dei quadrati dei rendimenti giornalieri in logaritmi dello SPY delle ultime **21 sedute** fino
  a D compresa (prova 69).
* **Il rapporto:** Q(D) = (A − V) / V: il premio per la paura diviso per il rischio.
* **Dentro** (SPY al 98%) se Q(D) ≥ la **mediana dei valori di Q alle 60 fine mese prima** (D escluso; con meno di 60 quelle che ci
  sono, almeno 12; con meno di 12, fuori); fuori altrimenti. Sono le stesse regole della prova 69, con il rapporto al posto della
  differenza: nessun numero nuovo.
* **Quando è pubblico:** la chiusura del VIX esce alle 16:15 di New York, prima dell'apertura dopo, dove la forma B esegue (la prova 69
  eseguiva alla chiusura del giorno dopo; il banco esegue all'apertura).

## 4. I dati

* VIX della CBOE (`p059.indice_cboe`, dal 1990) e SPY rettificato di Yahoo (`p054.spy`, dal 1993) per la varianza vera, così la mediana
  dei 60 mesi prima del 2016 ha i suoi dati (Alpaca parte nel novembre 2015). Gli ordini e la serie della prova restano quelli del banco.
* DTB3 del banco. Nessun caricatore nuovo. Decisioni da fine gennaio 2016.

## 5. La famiglia

**«il prezzo della paura»** (prova 69), con la volatilità della prova 15.

## 6. La previsione scritta prima (non decide)

Revisore del 6 dicembre (`REGISTRO.md`, riga I109): la parte del rischio è già nella miscela (prova 15); le previsioni del rendimento con il
premio della varianza non reggono dopo gli studi (Goyal, Welch e Zafirov, RFS 37, 2024). Già noto prima di questa scheda: la prova 69 (la
sola differenza, con la stessa mediana) è bocciata, con il segnale che nel 2016-2024 va al contrario dello studio.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Una sola misura del rapporto**, (A − V) / V, con le definizioni della prova 69, che nessuno ha scelto guardando questi conti.
* **Dentro o fuori** al posto della quota continua di Merton: la forma B; si perde la parte «quanto», resta il «quando».
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, si calcola anche quello prima del
  revisore, come per la prova 69; il 1994-2007 è il campione dello studio del rendimento atteso: si legge e basta.
