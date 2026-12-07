# Scheda I93 — la pressione degli speculatori nei future (rapporti della CFTC)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I93 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Dove gli speculatori grandi sono stati a lungo comprati (e chi si copre venduto), il prezzo del future tende a salire: gli speculatori
sono pagati per l'assicurazione che danno. Vale per materie prime, valute e indici di borsa.

* Fan, Fernandez-Perez, Fuertes e Miffre, «Speculative Pressure», *Journal of Futures Markets* 40 (2020), pp. 575-597, versione accettata
  su City Research Online (City, University of London), letta: equazione 1 (pressione = media delle ultime 52 settimane di (L − S) / (L + S)
  dei «non commercial»), sezione 3.1 (ogni fine mese il segnale standardizzato dentro ogni classe; comprati i positivi, venduti i negativi,
  tenuti un mese; si usa la data di pubblicazione del venerdì); risultati per classe: materie prime 4,12% l'anno (t 2,62), valute 2,51%
  (t 2,45), indici 4,03%; niente nelle obbligazioni.

## 2. La forma

**D** (rotazione fra fondi), **k = 7** (il terzo più alto dei 21 fondi: i terzi sono una delle prove di robustezza dello studio).

## 3. Il segnale esatto

* **I fondi e i mercati della CFTC** (codici del rapporto «Legacy, futures only», da controllare sul nome del mercato nel file prima del
  calcolo):
  * indici: SPY 13874A, QQQ 209742, DIA 124603, IWM 23977A o 239742 (ogni settimana quello con più contratti aperti), EWJ 240741, EFA 244041,
    EEM 244042;
  * materie prime: GLD 088691, SLV 084691, USO 067651, UNG 023651, CORN 002602, WEAT 001602, SOYB 005602, CPER 085692;
  * valute: FXE 099741, FXY 097741, FXB 096742, FXF 092741, FXA 232741, FXC 090741.
* **Pubblico quando:** ogni rapporto (posizioni del martedì) si considera pubblico il **primo giorno di borsa dopo il venerdì** della sua
  settimana; nelle settimane della chiusura del governo (dicembre 2018 - gennaio 2019) solo dalla data vera di pubblicazione dei
  recuperi della CFTC, altrimenti si toglie.
* **Il segnale:** alla chiusura dell'ultimo giorno di borsa del mese, per ogni fondo, la media degli ultimi 52 rapporti pubblici di
  (L − S) / (L + S), con L e S le posizioni lunghe e corte dei «non commercial»; poi, **dentro la sua classe**, (valore − media della
  classe) / deviazione standard della classe.
* Si comprano i **7 con il valore standardizzato più alto**, pesi uguali, 98% del conto; si tiene un mese.

## 4. I dati

* **Caricatore nuovo:** i file annuali della CFTC del rapporto «Legacy, futures only» (`deacotAAAA.zip` sul sito della CFTC), gratis,
  dal 2015 al 2024. Fuori dal repository come gli altri dati.
* Chiusure rettificate di Alpaca dei 21 fondi; DTB3 di FRED. Decisioni da fine gennaio 2016 (52 settimane dal 2015) a fine novembre 2024.

## 5. La famiglia

**Nuova: «posizioni nei future (CFTC)»**, con la I98.

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 5 dicembre l'aveva scartata così: con 21 fondi il segnale quasi non cambia (IWM venduto 108 mesi su
108, EEM comprato 108 su 108): diventa una scommessa fissa, non un segnale.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Solo il terzo più alto comprato**, a pesi uguali: lo studio compra e vende con pesi proporzionali al segnale, classe per classe, e le
  unisce con pesi di media e varianza (stimati su 60 mesi): qui niente stime di pesi.
* **I fondi al posto dei future:** i fondi delle valute seguono il cambio più il tasso, non il future; quelli delle materie prime hanno i
  loro rinnovi. È il limite di usare quello che si compra sul conto.
* **Lo standard dentro la classe** (come lo studio, che lavora classe per classe); il confronto fra classi viene solo dopo.
* **Le obbligazioni** restano fuori (lo studio non trova niente lì).
