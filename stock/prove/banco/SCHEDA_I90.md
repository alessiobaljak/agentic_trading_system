# Scheda I90 — le società staccate dalle aziende dell'S&P 500 che restano fuori dall'indice

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I90 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando un'azienda dell'S&P 500 stacca una sua parte e la quota da sola, i fondi indice ricevono le azioni nuove e, se la società nuova non
entra nell'indice, le vendono: il prezzo parte basso, e negli anni dopo le società staccate rendono più del mercato.

* Cusatis, Miles e Woolridge, «Restructuring through Spinoffs: The Stock Market Evidence», *Journal of Financial Economics* 33 (1993):
  rendimenti anomali positivi per le società staccate **fino a tre anni** dopo lo stacco, quasi tutti in quelle poi comprate da altri.
  **Non riletto in questa scheda** (riga del registro e revisore del 4 dicembre).

## 2. La forma

**C**, **comprato**, **N = 756** giorni di borsa (tre anni, l'orizzonte dello studio), o fino al 31 dicembre 2024.

## 3. L'evento esatto

* **Cos'è:** una scissione (`spin_offs`) nelle azioni societarie di Alpaca con il titolo d'origine membro dell'S&P 500 alla data dello
  stacco e il titolo nuovo **non membro** dell'S&P 500 alla chiusura del suo primo giorno di scambi regolari (la data dello stacco).
* **Quando è pubblico:** la scissione è annunciata mesi prima, ma il titolo nuovo si compra solo dal primo giorno di scambi regolari.
* **Ingresso:** all'apertura del giorno di borsa **dopo** il primo giorno di scambi del titolo nuovo si compra il titolo nuovo per il 2% del
  conto e si vende lo SPY per lo stesso valore, se la sua chiusura del primo giorno è almeno 5 dollari.
* **Uscita:** all'apertura dopo 756 giorni di borsa; prima, se il titolo sparisce (come la prova 70), o alla chiusura del 31 dicembre 2024.
* Se il titolo nuovo entra nell'S&P 500 dopo l'ingresso, la posizione resta (la regola guarda solo il primo giorno). Al massimo 40 aperti.

## 4. I dati

* Azioni societarie di Alpaca: le scissioni con il simbolo nuovo e la data ci sono già (`dati/alpaca.py`, `azioni_societarie_di_piu`).
* Membri dell'S&P 500 giorno per giorno come le prove 30 e 70; prezzi giornalieri di Alpaca, aziende sparite comprese.
* Nessun caricatore nuovo. Scissioni dal 4 gennaio 2016 al 31 dicembre 2024 (circa 50 secondo il revisore, non contate).

## 5. La famiglia

**«entrate e uscite dagli indici»** (prova 8), con la I89.

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 4 dicembre: gli studi dopo il 1989 non trovano niente; il guadagno originale stava solo nelle aziende
poi comprate; la prova 8 ha già smentito il rimbalzo dopo le vendite dei fondi indice (−1,56% per evento, t −0,8); con circa 50 eventi
servirebbe uno Sharpe sopra 1.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Tre anni:** l'orizzonte dello studio («fino a tre anni»); gli eventi dopo il 2021 restano aperti meno, fino al 31 dicembre 2024.
* **Il giorno dopo il primo giorno di scambi:** le contrattazioni «quando emesse» prima dello stacco non sono in Alpaca; il primo giorno ha
  l'asta d'apertura del titolo nuovo, che non si usa.
* **I costi** del titolo nuovo: lo scarto misurato dove c'è, altrimenti quelli della forma (5 punti base più 2); la versione con i costi
  doppi.
* **Il titolo d'origine** (anche lui sale nello studio) non si compra: una sola variante.
