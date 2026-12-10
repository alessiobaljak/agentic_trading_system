# Scheda I95 — la correlazione attesa fra le azioni (indice COR3M della CBOE)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I95 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le opzioni sull'indice e quelle sulle singole azioni dicono quanto il mercato si aspetta che le azioni si muovano insieme nei prossimi
mesi. Quando questa correlazione attesa è alta, il rischio che non si può diversificare è alto e chi tiene l'indice chiede di più: nei
mesi dopo l'indice rende di più.

* Buss, Schönleber e Vilkov, «Expected Correlation and Future Market Returns», versione del 18 dicembre 2018 (convegno AEA 2019,
  https://topcat.aeaweb.org/conference/2019/preliminary/paper/H8b9eReG; poi CEPR Discussion Paper 12760), letta il 7 dicembre: la
  correlazione implicita prevede il rendimento oltre i contanti dell'S&P 500 fino a un anno, «with a consistently positive sign»; R² da
  circa 3,5% (1 mese) a circa 25% (9-12 mesi); fuori campione, con la regressione normale su 10 anni, R² 3,5% a 3 mesi e circa 11% a 9-12
  mesi (1996-2017, sezioni 2 e 4.2).
* La versione del 7 novembre 2017 («Expected Stock Returns and the Correlation Risk Premium», letta dal revisore il 5 dicembre) usava il
  premio per la correlazione (implicita meno realizzata); la versione dopo mette al centro la correlazione implicita, che è l'idea della
  riga del registro.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**.

## 3. Il segnale esatto

* **Il valore:** la chiusura dell'indice **COR3M** della CBOE (la correlazione implicita a 3 mesi delle 50 azioni più grandi
  dell'S&P 500) all'ultimo giorno di borsa D del mese. L'orizzonte di 3 mesi è quello per cui lo studio trova le prime previsioni fuori
  campione positive con la regressione normale.
* **Quando è pubblico:** la chiusura della CBOE esce dopo le 16:00 di New York, prima dell'apertura del giorno dopo, dove la forma B
  esegue: nella prova porta la data del giorno.
* **Dentro** (SPY al 98%) se COR3M(D) ≥ la **mediana delle chiusure di COR3M alle 60 fine mese prima** (D escluso; con meno di 60
  quelle che ci sono, almeno 12; con meno di 12, fuori); fuori altrimenti. Il verso è quello dello studio: correlazione attesa più alta,
  rendimenti più alti.

## 4. I dati

* COR3M della CBOE: https://cdn.cboe.com/api/global/us_indices/daily_prices/COR3M_History.csv, gratuito, dal 3 gennaio 2006
  (`p059.indice_cboe`, già nostro: nessun caricatore nuovo).
* SPY di Alpaca, DTB3 del banco. Decisioni da fine gennaio 2016 (la mediana chiede il 2011-2015: c'è).

## 5. La famiglia

**«il prezzo della paura»** (prova 69): una misura presa dai prezzi delle opzioni sull'indice che prevede il rendimento dell'indice; lo
studio stesso la confronta con il premio per la varianza della prova 69.

## 6. La previsione scritta prima (non decide)

Revisore del 5 dicembre (`REGISTRO.md`, riga I95): lo studio del 2017 usa il premio per la correlazione, non il livello; con il metodo
normale gli autori scrivono che i risultati sono «considerably weaker»; non pubblicato su rivista. La versione del 2018 scrive che con il
metodo normale la previsione «evaporates when the estimation window is shortened to 5 years or less» (la nostra mediana è di 5 anni).

## 7. I punti che la forma lascia aperti, chiusi prima

* **La misura della CBOE al posto di quella degli autori**: loro la ricavano da tutte le opzioni dell'S&P 500 e dei suoi titoli (con i
  pesi dell'indice); la CBOE dalle 50 più grandi. È la sola gratuita con la storia.
* **Dentro o fuori con la mediana** (la regola della prova 69) al posto della regressione su 10 anni dello studio: conta il verso.
* **Il 2016-2017 è dentro il campione dello studio** (1996-2017): non è una conferma per quei due anni.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: COR3M parte nel 2006; se l'idea passa uno dei due esami, si calcola anche il
  2011-2015 prima del revisore; sono anni dello studio: si leggono e basta.
* **Precisazione prima del calcolo (8 dicembre 2026)**, dopo la revisione separata dei lotti 3-5: **COR3M prima del 1° luglio 2021 è
  ricostruito dopo.** La CBOE ha cominciato a pubblicarlo il 1° luglio 2021 (comunicato «Cboe Announces Launch of New Cboe 3-Month
  Implied Correlation Index»); i valori dal 2006 sono calcolati dopo, con il metodo e le 50 azioni scelti nel 2021 (nel file apertura,
  massimo, minimo e chiusura sono uguali fino al 16 aprile 2021: un valore solo al giorno). I prezzi delle opzioni da cui viene erano
  pubblici, l'indice no. **La decisione resta sul periodo intero**, come dice questa scheda (sezioni 3 e 4); nei risultati si scrivono
  accanto, da leggere e senza cambiare l'esito: quante decisioni cadono prima del luglio 2021 (e quante dopo hanno nella mediana fine
  mese di prima), e **l'esame da sola rifatto sul solo periodo pubblicato** (dal 2 agosto 2021, il giorno degli ordini della prima decisione presa con un valore pubblicato, quella del 30 luglio 2021, al 31 dicembre 2024: precisazione dopo la seconda revisione, 8 dicembre 2026). Un esito che
  regge solo sugli anni ricostruiti va detto al revisore e al proprietario.
