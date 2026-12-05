# Prova 64 — comprare call invece delle azioni: il 90% in buoni del Tesoro e il 10% in call a tre mesi sull'S&P 500

Regole scritte il 5 dicembre 2026 **prima di qualsiasi calcolo** (idea I84 di `REGISTRO.md`; il proprietario, 3 dicembre: «una
strategia per comprare stock usando le call option?»), committate prima del programma. Contano come **2 prove** (la strategia da sola, e
la miscela con lei). Valgono le regole di `METODO.md`: contanti al tasso dei buoni del Tesoro, Sharpe oltre i contanti, due campioni per
le idee sugli indici, le tre letture accanto all'esame. Nessun dato guardato prima di scrivere (gli indici SPX e VIX della CBOE si sono
scaricati per la prova 59, senza guardare valori).

## Perché

Una call costa poco rispetto all'azione, guadagna con la salita e perde al massimo il suo prezzo. Il 90% in buoni del Tesoro e il 10% in
call sta nel mercato con la perdita limitata dall'inizio. **Contro, dagli studi:** chi compra opzioni paga in media più di quanto
rendono (Coval e Shumway, Journal of Finance 56, 2001; il premio per il rischio di volatilità, Carr e Wu 2009): ci si aspetta che perda
contro il tenere lo SPY. La prova serve a sapere **quanto** costa questa assicurazione rovesciata, e se nelle cadute forti la perdita
limitata vale il prezzo.

**Sospetti scritti prima.**
* **I prezzi delle opzioni non sono veri**: le opzioni di Alpaca ci sono solo dal febbraio 2024. Qui il prezzo si calcola con la formula
  di Black e Scholes, con la volatilità dal VIX. Il VIX di solito è sopra la volatilità delle opzioni a soldi (per l'inclinazione), quindi
  le call si pagano un po' più care del vero, ma si rivendono anche più care: l'errore va nei due sensi e non si sa di quanto.
* Il VIX misura i 30 giorni, la call è a tre mesi: si usa il VIX per tutte le scadenze (semplice e fissato prima).
* Il 10% non è scelto sui dati: è la forma «90/10» delle guide sulle opzioni.

## I dati

* **SPX** (l'indice S&P 500 senza dividendi, quello su cui si scrivono le opzioni) e **VIX**: chiusure della CBOE
  (`https://cdn.cboe.com/api/global/us_indices/daily_prices/{SIMBOLO}_History.csv`), come la prova 59.
* **SPY** rettificato da Yahoo per il confronto; **DTB3** di FRED per i contanti e per il tasso della formula. Nessun prezzo nel repository.

## La regola

* **Il cambio:** il primo giorno di borsa di ogni mese, alla chiusura: si vende la call che si ha (con la scadenza fra circa due mesi) al
  suo prezzo di quel giorno, e si compra una call nuova sull'SPX **a soldi** (prezzo d'esercizio uguale alla chiusura dell'SPX) con
  scadenza **91 giorni di calendario** dopo, per il **10% del valore del conto** (frazioni di contratto ammesse: è un conto in proporzione).
  Il resto in contanti al tasso dei buoni del Tesoro.
* **Il prezzo della call**, ogni giorno (per il valore del conto e per il cambio): Black e Scholes europea con S = chiusura dell'SPX, il
  prezzo d'esercizio e la scadenza della call, σ = VIX/100 della stessa chiusura, r = DTB3 del giorno (in punti percentuali, diviso 100),
  dividendo q = 1,8% l'anno fisso (circa quello dell'S&P 500 nel periodo; fissato qui, prima).
* **Se il conto non ha il cambio** (la call vale zero alla vendita), si compra lo stesso il 10% del valore del conto.
* **Periodi:** decide dal 4 gennaio 2016 al 31 dicembre 2024; da leggere con lo stesso esame dal 3 gennaio 1994 al 31 dicembre 2015.
  Il periodo chiuso non si usa.

## I costi (fissati prima)

A ogni compravendita della call: metà di uno scarto pari al **2% del prezzo** della call (opzioni a soldi, più strette di quelle lontane
della prova 59), con un minimo di 0,05 punti dell'indice per metà scarto; commissioni come la prova 59 (1 dollaro per opzione XSP, un
decimo dell'SPX: 0,1 punti dell'SPX per ogni call SPX). Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-63; lo Sharpe oltre i contanti dalla prova 59)

**Da sola, sul 2016-2024:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con
tutte le serie del conto; (3) Sharpe sopra zero con i costi doppi; (4) almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i
trimestri e l'asticella oltre i contanti.

**Per entrare nella miscela:** le condizioni di sempre (Sharpe sopra zero anche con i costi doppi; correlazione con la miscela della prova
25 sotto 0,3; miscela nuova ¾ + ¼ più alta della miscela e dello SPY; t della parte almeno 1,3 anche senza marzo 2020; 80% di 2000
campionamenti a blocchi di 20 giorni).

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; il guadagno e la perdita massima contro lo SPY; quanto
è costata in tutto l'«assicurazione» (premi pagati meno valore recuperato); i mesi con la call a zero; il 2020 e il 2022 a parte; la
versione con il 20% in call; il 1994-2015 con lo stesso esame.

**Se passa uno dei due esami:** revisore separato, e prima di tutto i prezzi veri delle opzioni (Alpaca dal 2024) per misurare quanto il
modello sbaglia; il periodo chiuso una volta (la famiglia «comprare opzioni» non l'ha mai usato).
