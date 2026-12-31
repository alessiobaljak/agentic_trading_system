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
