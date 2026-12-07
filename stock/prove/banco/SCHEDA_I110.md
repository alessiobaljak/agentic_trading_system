# Scheda I110 — lo sconto dei fondi chiusi comprato e venduto, con il costo vero del prestito

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I110 di
`REGISTRO.md`, lotto 6 della coda della prova sui dati (dati da procurare). Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Un fondo chiuso si scambia a un prezzo diverso dal valore netto dei titoli che tiene; lo sconto torna verso il suo solito. La prova 67
ha comprato i più a sconto rispetto al loro solito contro PCEF: il segnale ordina i fondi (i più a sconto battono i più a premio di circa
l'1% al mese, t 4,95), ma la parte comprata da sola, tolto il mercato, non guadagna (prova 67b). Il guadagno starebbe nel **vendere i
fondi a premio**: qui si fa davvero, pagando il prestito vero di ogni fondo.

* Patro, Piccotti e Wu, *Journal of Financial Research* 40 (2017) (lo studio della prova 67, `prove/P067_sconto_dei_fondi_chiusi.md`).

## 2. La forma

**A** (comprati e venduti) **sui fondi chiusi della prova 67**, non sull'S&P 500: si usa il programma della prova 67 (universo, valori
netti, sconto, costi) con i lati e la taglia della forma A; passo **mensile**.

## 3. Il segnale esatto

* **I fondi, lo sconto e lo z:** quelli della prova 67, senza cambi (sconto p = ln(prezzo / valore netto) dello stesso giorno; z dello
  sconto sulle 252 sedute, aggiustato per la volatilità del fondo; gli stessi filtri di scambi e di valore netto «fermo»).
* **Prestabile** alla decisione: un fondo per cui la fonte del prestito (sotto) dà, per il giorno della decisione, una commissione e
  azioni disponibili maggiori di zero.
* **Ogni fine mese:** comprati i **20 con lo z più basso** (più a sconto rispetto al solito), venduti allo scoperto i **20 con lo z più
  alto fra i prestabili** (più a premio), a pesi uguali, 49% del conto per lato (forma A), tenuti un mese.
* **Il prestito:** ogni notte, per ogni fondo venduto, la commissione annua della fonte di quel giorno (o l'ultima nota) diviso 360, sul
  valore venduto. Se un fondo venduto smette di essere prestabile, si ricompra all'apertura dopo e si conta.
* **Costi:** quelli della prova 67 più il prestito vero; costi doppi con anche il prestito doppio.

## 4. I dati — la sezione che decide se la prova si fa

* **Gratis (già usati dalla prova 67):** valori netti dal Nasdaq (dal 2015), prezzi di Yahoo, PCEF, DTB3.
* **Il costo del prestito di ogni fondo, giorno per giorno, dal 2016: non è gratis.** Gratis ci sono solo gli ultimi 12 mesi
  (iBorrowDesk e ChartExchange nei piani gratuiti; Interactive Brokers pubblica solo il file del giorno), che cadono nel periodo chiuso e
  dopo. A pagamento (verifica della sessione del 6 dicembre 2026, `STATO.md`):
  * **ChartExchange**: piano API «Tier 1» **30 dollari al mese**, «complete history», con le commissioni di prestito di Interactive
    Brokers (60 richieste al minuto: i circa 200 fondi si scaricano in un mese); il piano «Investor» da 20 dollari al mese ha la storia
    completa ma solo dal sito;
  * **iBorrowDesk**: storia giornaliera dal **13 luglio 2015** con l'interfaccia a chiave (12 unità per simbolo per tutta la storia),
    circa **29 dollari al mese** secondo la verifica del 6 dicembre;
  * QuantConnect: dal gennaio 2018, solo dentro il suo cloud.
* **Costo per fare la prova: circa 30 dollari** (un mese di uno dei due piani), se lo scarico sta in un mese (da verificare sui limiti
  del piano prima di pagare). **La scelta passa al proprietario** (`METODO.md`, sezione 6): senza questi dati la prova non si fa, perché con
  il prestito fisso del banco (0,5% l'anno) il lato venduto sarebbe troppo ottimista proprio dove sta il dubbio.
* Caricatore nuovo solo se il proprietario compra (`stock/dati/prestito.py`, con la chiave nel segreto dell'ambiente, mai nel
  repository).

## 5. La famiglia

**«prezzo contro valore netto dei fondi chiusi»** (prove 67 e 67b).

## 6. La previsione scritta prima (non decide)

Revisore del 6 dicembre (`REGISTRO.md`, riga I110): la premessa non è dimostrata (il −0,47% al mese dei fondi a premio è contro PCEF
senza togliere il mercato, come il lato comprato della prova 67, che coperto davvero non guadagnava); gli studi (Muravyev, Pearson e
Pollet 2023; Drechsler e Drechsler 2014; Engelberg e altri 2025) dicono che il guadagno di chi vende i titoli cari da prestare se ne va
quasi tutto nella commissione; Alpaca presta solo i titoli facili.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Lo z della prova 67** e non lo sconto grezzo: la riga dice «più a sconto» e «più a premio»; si usa la misura della famiglia, già
  provata, per non scegliere sui dati.
* **20 per lato**, come la riga del registro, invece del 20% della forma A.
* **I fondi vivi oggi** (194, come la prova 67): resta il difetto dei sopravvissuti della prova 67; si scrive nei risultati.
* **La commissione della fonte** è quella di Interactive Brokers; un conto Alpaca non presta questi fondi: il demo, se mai, chiederebbe un
  altro conto.
