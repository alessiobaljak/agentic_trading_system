# Scheda I119 — vendere la paura con due segnali e la taglia legata al VIX

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I119 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Il VIX di solito sopravvaluta la volatilità che arriva: chi vende volatilità incassa un premio. Si vende solo quando (1) il VIX è sopra la
volatilità che ci si aspetta dagli ultimi 10 giorni e (2) la curva del VIX è normale (il VIX a un mese sotto quello a tre mesi), e lo si
fa per una quota pari al VIX stesso: poca esposizione quando il VIX è basso e il crollo può essere enorme, di più quando il premio è
alto.

* Zarattini, Mele e Aziz, «The Volatility Edge» (2025), copia degli autori
  https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf (letta il 7 dicembre, sezione 4): eRV30 = deviazione
  standard degli ultimi 10 rendimenti giornalieri dello SPY × √252 × 100; eVRP = VIX − eRV30; «Strategy 4: eVRP + BoC + Sizing»: se eVRP
  > 0 e VIX < VIX3M, lungo l'indice inverso dei future sul VIX per una quota pari al VIX in per cento; se eVRP < 0 e VIX < VIX3M, metà;
  se eVRP < 0 e VIX > VIX3M, lungo la volatilità; altrimenti contanti; ribilanciamento solo oltre 2 punti dalla quota; ordini all'asta di
  chiusura con il segnale delle 15:45; costi 5 punti base.

## 2. La forma

**B** con due cambi, **da aggiungere al banco**: il fondo è **SVXY** (non lo SPY) e la quota non è il 98% ma quella della regola. Il resto
come la forma B: segnale alla chiusura, ordine all'apertura dopo, contanti al tasso, costi, esame. Passo **giornaliero**.

## 3. Il segnale esatto

* **Ogni giorno di borsa D**, alla chiusura:
  * eRV(D) = deviazione standard (campionaria, divisa per n − 1) dei 10 rendimenti giornalieri dello SPY (chiusure rettificate) che
    finiscono a D, × √252 × 100;
  * eVRP(D) = VIX(D) − eRV(D), con la chiusura del VIX della CBOE;
  * curva normale se VIX(D) < VIX3M(D) (chiusure della CBOE).
* **L'esposizione voluta** (sull'indice inverso dei future sul VIX, in frazione del conto):
  * eVRP > 0 e curva normale: E = VIX(D) / 100;
  * eVRP ≤ 0 e curva normale: E = 0,5 × VIX(D) / 100;
  * altrimenti: E = 0 (contanti).
* **La quota di SVXY** = E / L, con L la leva del fondo: 1 fino al 27 febbraio 2018 compreso, 0,5 dal 28 febbraio 2018 (ProShares ha
  dimezzato la leva alla chiusura del 27 febbraio 2018).
* **Gli ordini** all'apertura del giorno dopo, solo se l'esposizione che si ha (quota di SVXY alla chiusura di D × L) differisce da E di
  più di **2 punti** del conto (la soglia dello studio), oppure se E = 0 e si ha SVXY (si vende tutto). Il resto del conto in contanti.
* **Quando è pubblico:** VIX e VIX3M chiudono alle 16:15 di New York, prima dell'apertura dopo: portano la data del giorno.

## 4. I dati

* VIX (dal 1990) e VIX3M (dal 18 settembre 2009) della CBOE (`p059.indice_cboe`, già nostro). SPY e SVXY di Alpaca, DTB3 del banco.
  Nessun caricatore nuovo; serve l'allargamento del banco del punto 2. Decisioni dal 4 gennaio 2016 (i 10 giorni ci sono dal novembre 2015).

## 5. La famiglia

**«volatilità»** (prove 15, 44 e 52): la prova 52 vendeva già la volatilità con SVXY e la curva del VIX.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN.md`, allegato 4): dalla tabella 4 dello studio, 2016-2024, Sharpe oltre il tasso circa 0,69 contro
0,82 dell'S&P 500 della stessa tabella (circa 0,83 se i contanti rendono il tasso: un pareggio); senza il 2020 media 9,5% l'anno;
correlazione annua con l'S&P 500 0,44. La taglia piccola non cambia né lo Sharpe né la correlazione che avevano bocciato la prova 52; la
commissione di SVXY (1,15% con leva −0,5) costa circa 2,3% l'anno per unità di esposizione contro lo 0,8% dello studio.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il lato lungo della volatilità** (eVRP < 0 e curva rovesciata) **non c'è**: la forma tiene un fondo o i contanti. Lì si sta in
  contanti, come nello studio quando eVRP > 0 e la curva è rovesciata. È la semplificazione più grossa (nello studio aiuta nel 2020).
* **Un giorno più tardi** dello studio: segnale con le chiusure e ordine all'apertura dopo, come la prova 52 (lo studio usa i valori
  delle 15:45 e l'asta di chiusura dello stesso giorno, con dati al minuto non gratuiti).
* **SVXY al posto dell'indice inverso dello studio**: il fondo vero, con la sua commissione e il cambio di leva del 2018 (la quota si
  raddoppia dopo, per avere la stessa esposizione).
* **eVRP = 0 esatto** va con «≤ 0» (la strategia 3 dello studio scrive «≤ 0»).
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: VIX3M parte nel 2009 e SVXY nel 2011; se l'idea passa uno dei due esami, si
  calcola anche il 2012-2015 prima del revisore; sono anni dello studio (2005-2025): si leggono e basta.
