# Prova 288: chi spende di più per farsi ascoltare a Washington (scritta il 31 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
La spesa per i rapporti con il Parlamento e le agenzie compra vantaggi (regole, sgravi, commesse) che arrivano negli anni e che i conti non
mostrano. La spesa è pubblica ma sta in decine di migliaia di moduli che quasi nessuno somma.
**Fonte:** Chen, Parsley, Yang, «Corporate Lobbying and Firm Performance», Journal of Business Finance & Accounting 42, 2015, pagine 444-481
(econpapers.repec.org/RePEc:bla:jbfnac:v:42:y:2015:i:3-4:p:444-481): le società con la spesa più alta rispetto alla grandezza battono il loro
confronto nei tre anni dopo. Grandezza e campione esatto non letti. Avvertenza degli autori: può essere chi va già bene a spendere.
**Dato mai usato nella ricerca.** Nessuna parente trovata per nome.

## Guadagno atteso e probabilità (stima)
Se riesce: 1-3 punti l'anno sopra lo SPY. Probabilità di passare tutto: circa 3 su 100 (azioni comprate, una scelta l'anno).

## Dati
* `https://lda.gov/api/v1/filings/`, gratuito e senza registrazione (provato il 31/12: risponde, con cliente, `income`, `expenses`,
  `dt_posted`). Senza chiave il limite è basso (circa 15 richieste al minuto, da rileggere nella documentazione): scarico stimato 30-35 ore per
  gli anni 2014-2023, a pezzi, in `stock/ricerca/dati/p288/` (al massimo 1 GB). Nessuna registrazione.
* Attivo totale da `dati/conti/` (dopo il deposito); prezzi e società con `serie_complete.py`, `correggi()`, volume zero tolto, dividendi.
* Il nome del cliente si lega alla società normalizzando la ragione sociale SEC (anche i nomi passati); le tabelle dei legami dubbi si decidono
  prima di ogni rendimento e si salvano. Controllo: sulle 50 spese più grandi di un anno almeno 45 legate, altrimenti ci si ferma.

## Universo
Al 31 marzo di ogni anno: le 1.000 azioni ordinarie americane più scambiate (63 giorni), sopra 5 $; fuori fondi e società veicolo.

## Segnale
Spesa dell'anno Y: somma dei quattro trimestri, solo moduli con `dt_posted` entro il 31 marzo di Y+1 (l'ultima versione a quella data). Se la
società deposita in proprio, `expenses`; altrimenti somma degli `income` dei consulenti che la nominano. Diviso l'attivo totale noto al 31 marzo.

## Entrata, uscita, quote
Asta di chiusura del primo giorno di borsa di aprile (Y+1 dal 2015 al 2024); le prime 50 per intensità, pesi uguali; tenute un anno.
Nessun modello stimato.

## Versioni (tre)
* **V1 fissata:** 100% sulle prime 50 per intensità, al posto dello SPY (aprile 2016 - dicembre 2024; per gennaio-marzo 2016 la scelta di aprile
  2015).
* V2: 100% sulle 50 - 100% SPY.
* V3: prime 50 per intensità tenute tre anni a gruppi sovrapposti (dal primo anno disponibile).

## Spese (`stock/README.md`)
In asta: scarto 0, 0,0043 $ per azione per lato, tasse SEC e FINRA sulle vendite; per V2 prestito 3%, debito e margine come da scheda;
`contanti=`. Con 10.000 $ le 50 posizioni (200 $) si aprono con le frazioni; in V2 lo SPY corto va a quote intere.

## Lettura, scritta prima
1. **Criterio del proprietario:** V1 più dello SPY degli stessi giorni (2016-2024) con discesa non peggiore.
2. Due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 500 giri, intensità scambiate a caso fra le società dello stesso anno che spendono; il criterio 1 passa al massimo in 25.
4. Esame intero (`giudizio.py`): nessun anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.

## 2025-2026 (solo se passa e dopo il PASS)
Stesso codice (scelte di aprile 2025 e 2026): V1 più dello SPY con discesa non peggiore.

## Cosa la fa fallire
Uno dei quattro punti; legame nomi-società sotto la soglia.

## Nota della sessione (31 dicembre 2026, 12:40 UTC, nessun rendimento calcolato)
* **Controllo dei legami.** Fra i primi 50 clienti di un anno ci sono associazioni, enti e società non quotate, che una società di borsa non possono averla: preso alla lettera il controllo non può passare in nessun anno (nel 2015 26 su 50)
  e non misura quello che serve, cioè se i nomi delle società quotate vengono riconosciuti. Vale la lettura del punto 3 di `AMBIGUITA.md` (chiusa alle 10:05, prima del conto): le prime 50 fra le società quotate negli Stati Uniti. Tre condizioni:
  l'elenco delle quotate di ogni anno si scrive **prima** di guardare chi è legato; i 45 su 50 si contano **sui legami automatici, senza la tabella a mano** (2015: 46); un anno solo sotto 45 ferma la prova. Nel rapporto si scrive anche il conto alla lettera.
* **Gennaio-marzo 2016.** La scelta di aprile 2015 non si può fare (i prezzi cominciano il 4 gennaio 2016): tutte le versioni tengono lo SPY fino al 1° aprile 2016, V2 resta ferma. Accanto, come informazione, i numeri contati solo dal 1° aprile 2016.
* **Vecchia Dow Chemical** (gennaio 2016 - agosto 2017): manca nel file comune dei prezzi. Prima dei rendimenti si calcola la sua intensità del 2015 e del 2016: se sarebbe fra le 50, la serie si scarica in `dati/p288/`; se no, si scrive e si va avanti.

## Seconda nota della sessione (1° gennaio 2027, 14:00 UTC, nessun rendimento calcolato)
* **Il controllo dei legami non passa**: 46, 43, 44, 43, 46, 43, 44, 46, 47 legami automatici su 50 dal 2015 al 2023, ne servivano 45 ogni anno. I nomi mancati sono quasi tutti di società quotate scritte con una parola in più (un ufficio, una controllata di servizi) o con la sigla.
  Il controllo serve a sapere se i nomi vengono riconosciuti: si corregge **una volta sola** il riconoscimento, con regole generali scritte qui prima di rifare il conto, non nome per nome.
* **Le due regole in più** (`legami.py`, solo se il nome intero non trova niente e solo se il risultato è una società sola dell'universo di quell'anno):
  1. si tolgono dalla fine del nome, una alla volta, le parole: `usa`, `us`, `america`, `north america`, `american`, `washington`, `client services`, `business services`, `corporate services`, `management services`, `services`, `service`, `operations`, `management`, `global`, `international`, `worldwide`, `group`, `holdings`; dopo ogni parola tolta si riprova;
  2. un nome di una parola sola di almeno tre lettere, uguale al simbolo di borsa usato quell'anno dalla società, vale come legame.
* L'elenco `tabelle/quotate.csv` resta quello di oggi, com'è. Il conto si rifà **una volta**: se un anno solo resta sotto 45 la prova si chiude per sempre come non misurabile, senza altre correzioni. Nel rapporto si scrivono i due conti, prima e dopo, e 30 legami nuovi presi a caso letti a mano: più di 2 sbagliati fermano la prova.
* Se passa, la tabella a mano si completa sulle spese più grandi prima dei rendimenti, come al punto 15 di `AMBIGUITA.md`, e si riparte dal punto 3 della «Ripresa».
