# Scheda I13 — la deriva dopo i comunicati su tutto l'S&P 500

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I13 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Dopo un comunicato sui risultati accolto bene, l'azione continua a salire per settimane; dopo uno accolto male continua a scendere: il
mercato reagisce troppo poco alle notizie dei conti.

* Chan, Jegadeesh e Lakonishok, «Momentum Strategies», *Journal of Finance* 51 (1996); bozza NBER Working Paper 5375 (1995),
  https://www.nber.org/papers/w5375 : il segnale è il rendimento anomalo intorno al comunicato più recente, i titoli si dividono ogni
  mese.
* La prova 10 (solo le 10 più grandi) e la prova 34 (le piccole) usavano la reazione al comunicato; la riga del registro chiede tutto
  l'S&P 500.

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il comunicato:** per ogni membro, l'8-K con la voce 2.02 della SEC più recente con data di deposito d **nei 92 giorni prima di D** e
  con il giorno di borsa dopo d non oltre D.
* **La reazione** = (chiusura del giorno di borsa dopo d / chiusura del giorno di borsa prima di d) − (lo stesso rapporto per lo SPY),
  chiusure rettificate. È la finestra di `stock/dati/bilanci.py`: contiene il comunicato della sera prima del deposito e quello del
  mattino.
* **Il verso:** si compra il 20% con la reazione **più alta**, si vende allo scoperto il 20% **più bassa**; al massimo 50 per lato. Senza
  un comunicato nei 92 giorni, il titolo resta fuori; con meno di 100 titoli con il segnale, quel mese in contanti.

## 4. I dati

* `prove/dati/P030_comunicati.csv.gz` (date degli 8-K 2.02 dei membri, 2016-2024) e i prezzi di Alpaca. Nessun caricatore nuovo: il
  problema dei codici SEC delle aziende uscite, scritto nella riga, è superato dal file della prova 30, che ha le date di 691 dei 708
  simboli passati per l'indice nel 2016-2024 (`P028_membri.csv.gz`), comprese aziende uscite come TWX, AGN, MON, CELG (contati il 7
  dicembre, senza guardare prezzi). I simboli senza date restano senza segnale.
* Decisioni da fine gennaio 2016 (a gennaio i titoli con il segnale saranno pochi: contanti) a fine novembre 2024.

## 5. La famiglia

**«comunicato»** (prove 10, 30, 34 e 58; la prova 34 la chiamava «bilanci»).

## 6. La previsione scritta prima (non decide)

Dalla riga del registro (chiusa senza prova il 19 novembre, riaperta il 7 dicembre): la deriva è già mancata sulle 10 più grandi (prova
10: −0,50% a evento, t −0,5) e sulle piccole (prova 34: −0,33% al mese, t −0,41), dove gli studi la danno più forte; Martineau (2022) la
dà sparita nelle grandi. Nessun t stimato per questa forma.

## 7. I punti che la forma lascia aperti, chiusi prima

* **La reazione e non la sorpresa sugli utili:** la sorpresa misurata con le stime degli analisti non c'è gratis; quella con gli utili
  dell'anno prima chiederebbe gli utili trimestrali (caricatore del lotto 2). La reazione del prezzo è il dato che abbiamo e quello delle
  prove 10 e 34.
* **La finestra dal giorno prima al giorno dopo il deposito** invece di quella dello studio (da due giorni prima al giorno dopo il
  comunicato): la data del deposito non è l'ora del comunicato.
* **Tenuta un mese:** lo studio tiene 6 mesi; la forma A rifà la scelta ogni mese con il comunicato più recente, quindi un titolo resta
  dentro finché il suo comunicato è il più recente e la sua reazione resta fra le estreme.
* **Decili, pesi uguali dello studio** → il 20% e i pesi uguali della forma A.
