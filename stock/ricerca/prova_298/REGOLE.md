# Prova 298: la rottura dopo la pausa (il metodo di Kristjan Qullamägi), sulle sole barre giornaliere (regole scritte il 31/12, prima di ogni calcolo)

## Perché dovrebbe funzionare
Un titolo che è salito molto in poche settimane e poi si ferma, con oscillazioni strette, e riparte con scambi forti, spesso continua: la notizia che l'ha fatto salire viene assorbita a tappe e i fondi grandi
comprano per settimane. Chi paga: chi vende alla prima rottura per prendere un guadagno piccolo. La perdita di ogni operazione è limitata dallo stop, il guadagno si lascia correre.

## Fonte
Video su YouTube che spiegano le regole (le cifre di guadagno dichiarate non contano come prova): «Kristjan Qullamaggie's exact breakout setup explained», youtube.com/watch?v=DP_8O752KGM; «QULLAMAGGIE Stock
Breakout Trading Strategy Explained», youtube.com/watch?v=9_4HLIKLJyY; «Kristjan Qullamaggie's Opening Range Breakout Strategy», youtube.com/watch?v=YgHf3ipfDmQ (autori e date dei canali non letti: la ricerca ha
dato solo titoli, descrizioni e commenti). I numeri precisi qui sotto sono **una mia traduzione** in regole giornaliere: l'originale entra dentro la giornata e usa il giudizio dell'occhio.

## Parenti (solo il nome, numeri non aperti)
134 «Tendenza azione per azione: comprare al nuovo massimo con uno stop che sale»; 111 «Stocks on the Move»; 124 e 127 «Stocks in Play»; 16 «Vicino al massimo dell'anno». La domanda diversa: conta la **pausa stretta
dopo una salita forte**, con tenuta breve, vendita a metà e uscita sulla media a 10 giorni.

## Dati
`ricerca/serie_complete.py` (`barre()`, `attacca_serie()`), con `correggi()`; QQQ da Alpaca o Yahoo per il filtro del mercato; SPY totale da `dati/SPY.csv`. Il segnale usa solo chiusure, aperture e dollari scambiati
(già in casa). Conteggio di prova sulle sole chiusure (nessun rendimento): circa 2.500-7.800 segnali l'anno fra il 2016 e il 2024 (37.249 in tutto, fondi ancora dentro, senza il filtro del mercato).

## Universo (alla chiusura del giorno del segnale)
Società legate da `attacca_serie()`, fondi quotati esclusi (nomi con ETF, ETN, Fund, Trust in `dati/titoli_alpaca.csv`), prezzo non corretto da 5 $, mediana a 20 sedute prima dei dollari scambiati da 10 milioni.

## Segnale (noto alla chiusura del giorno t; C = chiusura corretta)
1. Base: le 10 sedute da t-10 a t-1; M = chiusura più alta, m = più bassa; m almeno 0,85 × M.
2. Salita prima: M diviso la chiusura più bassa delle 50 sedute da t-60 a t-11 almeno 1,30.
3. Rottura: C(t) sopra M, sopra la media delle 50 chiusure precedenti, dollari scambiati almeno 1,5 volte la mediana a 20 sedute.
4. Mercato: QQQ(t) sopra la sua media a 10 giorni e media a 10 sopra la media a 20.
5. Se i segnali sono più dei posti liberi: prima la salita più forte a 60 sedute.

## Entrata, uscita, quote
* Entrata all'asta d'apertura di t+1. Non si entra se l'apertura è oltre il 10% sopra C(t) o sotto C(t-1).
* Stop: chiusura sotto C(t-1) → si vende all'apertura seguente.
* Dalla quinta seduta: se la chiusura è sopra il prezzo d'entrata si vende metà all'apertura seguente (una volta sola).
* Uscita del resto: prima chiusura sotto la media a 10 giorni (dalla quinta seduta) → apertura seguente.
* Peso: si rischia lo 0,5% del conto per operazione, peso = 0,005 / ((entrata − stop) / entrata), al massimo 20% a titolo. Posizioni già aperte non si ritoccano.
* **Versione 1 — FISSATA**: come sopra, somma dei pesi al massimo 100%.
* Versione 2: senza la vendita a metà, uscita sotto la media a 20 giorni.
* Versione 3: come la 1 con somma dei pesi al massimo 200% (debito al 6,75%, margine dello README).
* Spese di `stock/README.md`: scarto 0,05% per lato (0,02% per le 100 più scambiate) anche alle aperture, per prudenza; tasse SEC e FINRA; dividendi; margine. Solo lungo. I contanti rendono gli interessi.
  Azioni a frazioni: con 10.000 $ tutte le posizioni si possono aprire; si conta quante sarebbero sotto 1 azione intera.

## L'esame (tutto obbligatorio, con `ricerca/giudizio.py`)
Sul 2016-2024 (le prime 60 sedute del 2016 servono solo a scaldare), versione 1:
1. criterio del proprietario: più guadagno dello SPY degli stessi giorni e discesa peggiore non superiore;
2. le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. probabilità dell'esame almeno 0,80, t robusto almeno 3;
4. **nessun anno del 2016-2024 in perdita**, contato oltre gli interessi (anche col guadagno composto);
5. segnale rimescolato: 100 giri in cui, negli stessi giorni e nello stesso numero, si comprano titoli presi a caso dall'universo, con le stesse uscite (stop = C(t-1)) e gli stessi pesi; il criterio 1 passa al massimo 5 volte.

## Secondo periodo (dal 1/1/2025, chiuso: si apre solo se passa tutto e il revisore dice PASS)
Stesso codice, versione 1: rende più dello SPY degli stessi giorni con discesa non superiore; guadagno oltre gli interessi positivo; Sharpe almeno metà di quello del primo periodo; discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Le rotture che tornano indietro subito sono la maggioranza e gli stop, con gli scarti, mangiano i pochi grandi vincitori; il guadagno viene solo dagli anni di mercato euforico e c'è un anno in perdita; l'entrata
all'apertura dopo, invece che durante la giornata, arriva tardi.

## Nota della sessione (31/12/2026, prima di ogni calcolo)
* **Periodo**: conto e SPY partono tutti e due dalla prima seduta in cui un segnale è possibile dopo il riscaldamento (primavera 2016) e vanno fino al 31 dicembre 2024; il 2016 si giudica su quei mesi.
* **Peso**: se l'entrata è vicinissima allo stop vale il tetto del 20%. Il peso si calcola sul prezzo d'apertura, che al momento dell'ordine non si conosce: si usa C(t) per decidere quante azioni comprare.
* **Uscite all'apertura**: se quel giorno il titolo non ha scambi, si vende alla prima apertura dopo; se la serie finisce, all'ultimo prezzo.
* **Segnale rimescolato**: i titoli a caso devono rispettare solo l'universo e la regola dell'apertura (non oltre il 10% sopra C(t), non sotto C(t-1)); chi non la rispetta si sostituisce con un altro a caso.
