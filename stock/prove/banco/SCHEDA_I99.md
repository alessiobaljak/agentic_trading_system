# Scheda I99 — le obbligazioni anticipano la borsa: SPY solo quando salgono tutte e due

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I99 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Il rendimento passato dei titoli di Stato di un paese prevede la sua borsa, con lo stesso segno: se negli ultimi 12 mesi i titoli di
Stato hanno reso più dei contanti, la borsa tende a salire. Unito alla tendenza della borsa stessa (12 mesi), dà una regola che batte la
sola tendenza.

* Pitkäjärvi, Suominen e Vaittinen, «Cross-Asset Signals and Time Series Momentum», *Journal of Financial Economics* 136 (2020) 63-85:
  testo della rivista non libero; letta l'appendice degli autori (https://drive.google.com/file/d/17-Ej_wyDxdtpmdnLN8JXlgx8cFYnK2nx,
  dal sito di Pitkäjärvi, sezione D, il 7 dicembre): nel portafoglio «XTSMOM» il peso della borsa del paese c è (segno(Re − Rf) +
  segno(Rb − Rf)) / (2N), con Re e Rb i rendimenti degli ultimi 12 mesi della borsa e dei titoli di Stato e Rf i contanti dello stesso
  paese; 12 mesi di formazione, un mese tenuto; Sharpe 0,89 contro 0,56-0,63 della sola tendenza (tabella D1, 20 paesi, borse e
  obbligazioni insieme).
* La tesi di dottorato di Pitkäjärvi («Essays on Time Series Momentum», Aalto 2023, sintesi letta) conferma il verso.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**, solo gli Stati Uniti.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa D di ogni mese.
* **I tre rendimenti dei 12 mesi**, dalla chiusura dell'ultimo giorno di borsa dello stesso mese dell'anno prima alla chiusura di D:
  Re = SPY (chiusure rettificate per i dividendi), Rb = **IEF** (titoli di Stato americani da 7 a 10 anni, chiusure rettificate), Rf = i
  contanti (il DTB3 del banco, composto giorno per giorno sugli stessi giorni).
* **Il peso dello studio** per la borsa americana: (segno(Re − Rf) + segno(Rb − Rf)) / 2, cioè +1, 0 o −1.
* **Dentro** (SPY al 98%) se il peso è **+1** (tutti e due sopra i contanti); **fuori** se è 0 o −1 (la forma B non vende l'indice
  allo scoperto). Un rendimento uguale ai contanti conta come «non sopra» (segno 0).

## 4. I dati

* SPY e IEF rettificati di Yahoo (`stock/dati/yahoo.py`, come `p054.spy`) per i 12 mesi del 2015, che Alpaca non ha; dal 2016 Yahoo per
  tutti e due i rendimenti, così la regola usa una fonte sola. Gli ordini e la serie della prova restano quelli del banco (Alpaca).
* DTB3 di FRED (già nel banco). Nessun caricatore nuovo. Decisioni da fine gennaio 2016.

## 5. La famiglia

**«tendenza»** (prove 5 e 26): è la tendenza a 12 mesi dello SPY con un secondo segnale preso dai titoli di Stato.

## 6. La previsione scritta prima (non decide)

Revisore del 5 dicembre (`REGISTRO.md`, riga I99): con i tassi del 2016-2024 il segnale delle obbligazioni è quasi sempre negativo
proprio negli anni buoni delle borse (0 mesi su 12 nel 2022 per tutti i 13 paesi guardati): non potrebbe battere lo SPY né entrare
nella miscela. La prova 5 (la sola tendenza a 12 mesi dello SPY) è bocciata: Sharpe 0,70 contro 0,85.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Un paese al posto di 20, e dentro o fuori al posto di comprato o venduto**: la forma B; il peso 0 (segnali discordi) e −1 stanno in
  contanti.
* **IEF al posto dell'indice dei titoli a 10 anni dello studio**: il fondo gratuito più vicino con la storia dal 2002.
* **Nessun mese saltato** fra la formazione e la tenuta: lo studio usa 12 mesi e poi tiene il mese dopo.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: IEF parte nel 2002; se l'idea passa uno dei due esami, si calcola anche il
  2003-2015 prima del revisore; sono quasi tutti anni dello studio: si leggono e basta.
