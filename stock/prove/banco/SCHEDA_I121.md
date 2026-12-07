# Scheda I121 — le anomalie dei conti tenute solo nei giorni del comunicato

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I121 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le azioni che le anomalie dicono di comprare guadagnano soprattutto nei giorni dei comunicati sui risultati (quando il mercato scopre di
avere sbagliato), e quelle da vendere perdono soprattutto in quei giorni. Tenere le posizioni solo intorno ai comunicati prende la parte
grande dell'effetto con meno giorni di mercato.

* Engelberg, McLean e Pontiff, «Anomalies and News», *Journal of Finance* 73 (2018); copia dell'autore:
  https://joeyengelberg.com/papers/anomalies_news.pdf (sezione 3: la variabile Net = numero dei lati comprati meno numero dei lati
  venduti in cui sta l'azione, su 97 anomalie a quinti; tabelle 3, 4 e 5).

## 2. La forma

**C** (un evento, il titolo seguito per N giorni, coperto con lo SPY), con **N = 3** giorni di borsa e il verso deciso dal punteggio.

## 3. Il segnale esatto

* **Il punteggio Net** di ogni membro, all'ultima chiusura di mese prima dell'ingresso: le **tre** anomalie dei conti che abbiamo già,
  calcolate come nelle loro prove (redditività lorda, prova 31; emissione netta, prova 39; somiglianza dei bilanci, prova 41). Per ognuna
  il membro sta nel lato comprato (il 20% migliore), nel lato venduto (il 20% peggiore) o in nessuno. **Net = lati comprati − lati
  venduti**, da −3 a +3.
* **L'evento:** la data prevista del comunicato = data di deposito di un 8-K con la voce 2.02 della SEC **più 364 giorni** (come la prova
  30); se non è un giorno di borsa, il giorno di borsa dopo. È nota da un anno.
* **L'ingresso:** all'apertura del giorno di borsa **prima** della data prevista: se Net ≥ **+2** si compra il titolo per il 2% del conto e
  si vende lo SPY per lo stesso valore; se Net ≤ **−2** si vende allo scoperto il titolo e si compra lo SPY. Gli altri non entrano.
* **L'uscita:** all'apertura del terzo giorno di borsa dopo l'ingresso (si tengono il giorno prima, il giorno e il giorno dopo la data
  prevista).
* Al massimo 40 eventi aperti; oltre, saltati e contati. Titoli: l'S&P 500 del giorno dell'ingresso.

## 4. I dati

* `prove/dati/P030_comunicati.csv.gz` (date degli 8-K 2.02), `P031_redditivita.csv.gz`, `P039_azioni.csv.gz`, `P039_codici.csv.gz`,
  `P041_somiglianze.csv.gz`: già nel repository. Prezzi di Alpaca. Nessun caricatore nuovo.
* Le prove 39 e 41 partono a gennaio 2017: ingressi da **febbraio 2017** al 31 dicembre 2024.

## 5. La famiglia

**«comunicato»** (prove 30, 34 e 58).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN.md`, allegato 6): nelle grandi il guadagno per operazione è stimato in **4-5 punti base** contro
circa **20 di costi**; la data prevista del comunicato è giusta solo nel 68% dei casi (prova 30); per le anomalie dei prezzi lo studio
trova il contrario (il lato venduto sale nel giorno dei conti).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Tre anomalie al posto di 97:** solo quelle dei conti che sono già nostre. Niente anomalie dei prezzi: lo studio stesso mostra che nei
  giorni dei conti il loro lato venduto sale (tabella 5). È la semplificazione più grossa.
* **«Net alto» e «Net basso»:** lo studio usa i quinti di Net giorno per giorno; con tre anomalie Net ha solo 7 valori: si prende la
  maggioranza (almeno due su tre d'accordo).
* **La data prevista e non quella vera:** lo studio usa le date vere, che si sanno solo dopo; qui la data dell'anno prima più 364 giorni.
* **Tre giorni** (dal giorno prima al giorno dopo): la finestra di tre giorni dello studio; la reazione al comunicato depositato la sera
  cade dentro (`stock/dati/bilanci.py`).
