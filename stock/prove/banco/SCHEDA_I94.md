# Scheda I94 — la riserva di chi compra azioni a debito (il credito libero nei conti a margine)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I94 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi compra azioni a debito, quando i prezzi salgono, si trova un credito che potrebbe ritirare o reinvestire. Se lo lascia fermo nel
conto (non reinveste i guadagni), è prudente: quando questa riserva è alta rispetto all'economia, l'indice nei mesi dopo rende meno.

* Deuskar, Kumar e Poland, «Margin Credit and Stock Return Predictability», versione del 1° settembre 2016, copia della NYU Stern:
  https://www.stern.nyu.edu/sites/default/files/assets/documents/DKP_Margin_Credit_20160901.pdf (sezioni 2, 3 e 5, letta il 7
  dicembre): il credito nei conti a margine diviso il PIL nominale prevede rendimenti più bassi; R² fuori campione 7,45% al mese; Sharpe
  1,0 per chi decide fra indice e buoni con la previsione (1994-2014); evita gran parte dei crolli del 2001 e del 2008.
* Pubblicato come «Signal on the Margin», *Review of Finance* 24(5), 2020, 1039-1077 (solo l'abstract,
  https://ideas.repec.org/a/oup/revfin/v24y2020i5p1039-1077..html: «margin capacity», la capacità di debito in eccesso, più alta → S&P
  500 più basso).

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**.

## 3. Il segnale esatto

* **Il credito:** C(m) = «Free Credit Balances in Customers' Securities Margin Accounts» del mese m (statistiche dei conti a margine di
  FINRA, milioni di dollari). Nella tabella dello studio: «the total amount available for withdrawal held by investors in margin
  accounts». Non si sommano i crediti dei conti in contanti.
* **Quando è pubblico:** FINRA pubblica il mese m «generally [...] on the third week of the month following»: all'ultimo giorno di borsa
  del mese M si usa C(M−1) (lo stesso ritardo dello studio: «we use the June 1995 numbers for August 1995»).
* **Il PIL nominale, come era noto allora:** dalla banca dati in tempo reale della Fed di Filadelfia (NOUTPUT, annate trimestrali):
  per una decisione in un mese del trimestre Q si prende l'**annata del trimestre Q−1** e il suo **ultimo valore** (per esempio, a fine
  agosto 2016 l'annata del secondo trimestre 2016, il cui ultimo valore è il primo trimestre 2016). È il ritardo dello studio.
* **Il segnale:** x(M) = C(M−1) / PIL.
* **Dentro** (SPY al 98%) se x(M) ≤ la **mediana dei valori di x alle 60 fine mese prima** (con meno di 60 quelle che ci sono, almeno
  12; con meno di 12, fuori); fuori altrimenti. Il verso è quello dello studio: più credito fermo, rendimenti più bassi.

## 4. I dati

* FINRA, «Margin Statistics»: file https://www.finra.org/sites/default/files/2021-03/margin-statistics.xlsx (gratuito, colonne «Year-Month»,
  «Debit Balances in Customers' Securities Margin Accounts», «Free Credit Balances in Customers' Cash Accounts», «Free Credit Balances in
  Customers' Securities Margin Accounts»), da gennaio 1997 a ottobre 2026 (visto il 5 dicembre). Si leggono solo i mesi fino a novembre
  2024.
* Fed di Filadelfia, Real-Time Data Set: https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/data-files/xlsx/noutputqvqd.xlsx
  (gratuito; una colonna per annata, da NOUTPUT65Q4 a NOUTPUT26Q4).
* **Caricatore nuovo** (`stock/dati/margine.py`): i due file, senza chiave. SPY di Alpaca, DTB3 del banco. Decisioni da fine gennaio
  2016 (la mediana chiede x dal 2011: c'è).

## 5. La famiglia

**«SPY dentro o fuori»** (la forma delle prove 15, 16, 49, 50 e 69).

## 6. La previsione scritta prima (non decide)

Revisore del 5 dicembre (`REGISTRO.md`, riga I94): è la quinta prova «SPY al 98% o al 49% secondo una variabile» (15, 16, 49 e 50
bocciate, correlazione con la miscela 0,8); lo studio regge quasi tutto sul 2008.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il testo pubblicato (2020) non si legge**: si usa la definizione della versione 2016, l'unica letta («margin credit»: il credito
  libero nei conti a margine).
* **Prima del 1997** i dati sono della borsa di New York, che non abbiamo: non servono (la mediana chiede solo 5 anni).
* **Il cambio di FINRA del 13 aprile 2021** (nuove indicazioni su come calcolare questi saldi, scritte nella pagina): si usa la serie
  com'è pubblicata; se il salto è grande, i mesi a cavallo pesano sulla mediana: si scrive nei risultati, non si corregge.
* **Dentro o fuori con la mediana** (la regola della prova 69) al posto della regressione dello studio e del peso fra −0,5 e 1,5.
* **Il 2016-2024 è dopo il campione dello studio** (1984-2014): vale come prova fuori campione.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, si calcola anche il 2002-2015 (la mediana
  chiede 5 anni dal 1997) prima del revisore; fino al 2014 sono anni dello studio: si leggono e basta.
