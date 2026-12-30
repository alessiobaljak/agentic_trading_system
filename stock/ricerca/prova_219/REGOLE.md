# Prova 219: l'effetto contrasto sui conti (dopo una sorpresa brutta di ieri, comprare chi pubblica oggi; dopo una bella, venderlo)

Regole scritte il 30 dicembre 2026 da strategy-scout, **prima di ogni calcolo**: nessun rendimento visto. Area azioni.

## Perché dovrebbe funzionare
Chi legge i conti di oggi li confronta senza accorgersene con quelli appena visti. Se ieri le società grandi hanno sorpreso molto in bene, la notizia di oggi sembra
più piccola di quanto è e il prezzo reagisce troppo poco; se ieri hanno deluso, sembra migliore. Paga chi compra o vende all'annuncio con il metro sbagliato. L'effetto
si conosce il giorno prima e dura una seduta: le entrate e le uscite stanno tutte nelle aste.

Fonte: Hartzmark e Shue, «A Tough Act to Follow: Contrast Effects in Financial Markets», Journal of Finance 73 (2018), NBER w23883. Gli autori riportano per la
regola un guadagno oltre il mercato del 7-15% l'anno (diapositive: jacobslevycenter.wharton.upenn.edu, «Hartzmark-Presentation»), su dati precedenti al 2016 circa:
il 2016-2024 è quasi tutto nuovo per loro [la data finale esatta del loro campione non è verificata]. Pubblicata nel 2018: può essersi consumata.

**Parenti, solo per nome**: prove 22, 91, 98, 100, 195, 215. Nessuna usa la sorpresa di **altre** società del giorno prima per decidere il verso su chi pubblica oggi.

## Dati (controllati il 30 dicembre 2026 con richieste piccole)
* **Sorpresa**: DoltHub, `post-no-preference/earnings`, tabella `eps_history` (`act_symbol`, `period_end_date`, `reported`, `estimate`), interfaccia pubblica senza
  chiave. Contati i soli titoli con i due valori: 2.095 al 30 settembre 2016, 2.936 al 31 dicembre 2016, 3.173 al 31 dicembre 2017, 3.358 al 31 dicembre 2020, 3.423
  al 30 giugno 2024. La prima chiusura è il 31 luglio 2016. Ci sono anche società poi uscite (TWTR, SIVB, ATVI, FRC). Si scaricano solo i trimestri chiusi entro il
  30 settembre 2024, più quelli pubblicati entro il 31 dicembre 2024.
* **Giorno e ora dell'annuncio**: moduli 8-K voce 2.02 della SEC con l'ora di accettazione (gratuiti; SEC non ricontrollata oggi). La tabella `earnings_calendar` di
  DoltHub parte dal 2020: serve solo come controllo.
* **Prezzi**: barre giornaliere di Alpaca dal 2016, corrette e non corrette, con le regole di `stock/README.md` (`correggi()`, volume zero buttato, `simboli_noti()`,
  società presa con `legame.attacca()`).

**Controlli da fare prima di ogni rendimento** (se falliscono, ci si ferma):
1. su 40 annunci a caso, `reported` confrontato con il comunicato o con i numeri dei bilanci: coincidono almeno 34;
2. intorno ai frazionamenti, utile, stima e prezzo stanno sulla stessa base (se la sorpresa divisa per il prezzo salta del fattore del frazionamento, si corregge o si scarta);
3. almeno 1.000 annunci con data e sorpresa in ogni trimestre dal 2017.

## Definizioni
* **Giorno di reazione** di un annuncio: la seduta stessa se l'8-K è accettato prima delle 09:30 di New York, la seduta dopo se è accettato dalle 16:00 in poi. Gli
  annunci accettati fra le 09:30 e le 16:00 si escludono da tutto.
* **Sorpresa**: (`reported` − `estimate`) / prezzo non corretto alla chiusura di 3 sedute prima del giorno di reazione; tagliata a ±0,10.
* **Società grandi**: le prime 300 per dollari scambiati (media di 60 sedute fino al giorno prima).
* **Segnale del giorno t**: media, pesata per i dollari scambiati, delle sorprese delle società grandi con giorno di reazione **t-1**. Servono almeno 3 società, altrimenti
  niente. È noto prima dell'apertura di t-1, quindi ben prima dell'entrata.
* **Basso o alto**: rispetto alla mediana dei segnali dei 250 giorni con segnale precedenti (almeno 60; prima non si opera).
* **Chi pubblica oggi**: titoli con giorno di reazione t, fra i 1.500 più scambiati, prezzo almeno 5 dollari.
* Il calendario si prende dalla data vera dell'8-K: le società annunciano la data settimane prima, ma quella lista storica non c'è gratis. È un limite dichiarato. Misura
  obbligatoria fuori dal criterio: su 2020-2024, quanti degli annunci usati erano in `earnings_calendar` alla stessa data.

## Entrata, uscita, quote
* Entrata all'asta di chiusura di t-1, uscita all'asta di chiusura di t.
* Segnale **basso**: comprati i titoli di chi pubblica, venduto SPY per lo stesso valore. Segnale **alto**: venduti allo scoperto i titoli, comprato SPY per lo stesso valore.
* Parti uguali, al massimo 10% del conto per titolo; lato dei titoli al massimo 100% (con meno di 10 annunci il resto non si usa). Lato SPY uguale: lordo massimo 200%.
  Titoli venduti solo se su Alpaca si possono vendere oggi o, per quelli usciti, se erano fra i 1.500 più scambiati (limite dichiarato).
* I soldi non usati rendono gli interessi sui contanti.
* **Spese** (`stock/README.md`): aste senza scarto; 0,0043 dollari per azione per lato; tasse SEC e FINRA sulle vendite; prestito 3% l'anno sui titoli venduti;
  dividendi pagati e incassati; debito 6,75% sui lunghi oltre il 100%, senza compensazione col ricavato dei corti; margini dei corti come da regola.

## Versioni (solo queste tre)
* **V1 (fissata)**: come sopra.
* **V2**: si opera solo quando il segnale è nel terzo basso (compra) o nel terzo alto (vende) dei 250 precedenti.
* **V3**: come V1, ma chi pubblica oggi solo fra i 500 più scambiati.

## Periodo
Sviluppo: dal primo giorno in cui il segnale ha 60 precedenti (atteso nei primi mesi del 2017) al 31 dicembre 2024. Il 2016 resta fuori perché il dato non c'è: scritto ora.
Casi attesi: qualche migliaio di annunci a trimestre, circa 150-200 giorni operativi l'anno [stima, da contare].

## Lettura scritta prima
La V1 passa se sono vere tutte:
1. **criterio del proprietario**: rende più dello SPY (con dividendi) negli stessi giorni, con una discesa più grande non superiore;
2. **le due probabilità di battere lo SPY, tutte e due almeno 0,80** (Sharpe sopra lo SPY e serie differenza con lo sconto), con `stock/ricerca/prova_001/esame.py`,
   `contanti=`, `sharpe_versioni=` e `n_versioni=3` (solo queste);
3. **segnale rimescolato**: si scambiano a caso i valori del segnale fra i giorni (stessi annunci, stesse spese); il criterio del punto 1 passa al massimo in 5 giri su 100;
4. **esame intero** (`stock/ricerca/giudizio.py`): al massimo un anno in perdita contando il guadagno oltre gli interessi sui contanti, t robusto almeno 3, probabilità
   almeno 0,80.

Misure da riportare, fuori dal criterio: guadagno medio per giorno prima e dopo le spese; lato compra e lato vende separati; i due lati senza la copertura con SPY.

**2025-2026** (si apre solo se passa tutto e dopo il revisore; stesso codice): rende più dello SPY degli stessi giorni con discesa non superiore, netto positivo, Sharpe
almeno la metà di quello dello sviluppo.

## Cosa la farebbe fallire
L'effetto consumato dopo la pubblicazione; un guadagno troppo piccolo per battere lo SPY, che nel periodo è salito molto, senza più di 200% di lordo; la stima di DoltHub
aggiornata dopo l'annuncio (i controlli non lo escludono del tutto); il lato venduto che dipende da titoli non prestabili.

## Stima di partenza (non è un risultato)
Se riesce: 8-18% l'anno oltre gli interessi. Probabilità che passi tutta la lettura: circa 0,08. Il perché: regola pubblicata, molto scambio attorno a un effetto di una
seduta, e l'asticella dello SPY alta per una strategia coperta.
