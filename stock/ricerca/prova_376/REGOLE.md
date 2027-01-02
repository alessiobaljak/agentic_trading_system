# Prova 376: le prove sui fondi grandi rifatte con le spese vere
Scritta il 2 gennaio 2027, prima di rifare qualunque conto. Idea del proprietario, 2 gennaio 2027: «per rendere alcune strategie profittevoli dobbiamo capire come ridurre i costi dei trade, possa essere anche questa una strategia per fare funzionare le nostre strategie» (refusi corretti).

## Perché
La misura della prova 375 (114 giorni, 2016-2024) dice che un ordine a mercato su SPY costa circa 0,002% e su QQQ 0,003%. Le prove vecchie contavano 0,02% per lato, alcune di più. Chi compra e vende SPY e QQQ quasi ogni giorno è stato giudicato con spese da 4 a 10 volte più alte del vero: può essere stato bocciato per una spesa che non esiste. Non c'è nessuna regola nuova: **stesso codice, stesse versioni, cambia solo il costo**.

## Che cosa si rifà
Tutte le versioni su **SPY, QQQ, IWM, TQQQ** (e IEF, TLT dove ci sono) di queste prove; quelle su azioni singole no:
* in giornata: **8** (ultima mezz'ora), **14**, **19** (fabbrica: solo le versioni su SPY, QQQ, IWM), **68**, **89** (area di rumore), **126** (primi 5 minuti), **164** (presa e stop), **343**;
* di notte o di pochi giorni: **1**, **17**, **57**, **84**, **135**, **222**, **239**, **279**, **314**, **317**, **361**.
Una prova che non si può rifare perché mancano i dati in casa o il codice non gira si scrive con il motivo, senza riscaricare niente di grande (al massimo le barre al minuto di un fondo che manca).

## Le spese (uguali per tutte)
* Per lato, su ogni ordine a mercato fra le 9:35 e le 16:00: **SPY e QQQ 0,005%, IEF 0,0054%**. IWM, TQQQ, TLT: prima si misurano con lo stesso programma della 375 (`prova_375/misura.py`, stessa regola: il più alto fra il 90° percentile e 0,005%; i risultati in questa cartella).
* Ordini nei primi cinque minuti (9:30-9:35): il doppio. Ordini partiti da uno stop: **0,01% in più** per lo scivolamento, oltre al prezzo che la prova già usa (il minuto dopo, mai il prezzo esatto dello stop).
* Tassa SEC e FINRA sulle vendite, debito 6,75% l'anno su ciò che resta aperto di notte oltre il conto, interessi sui contanti come in ogni prova. Aste: zero scarto, 0,0043 $ per azione per lato.
* Accanto, sempre: lo stesso conto con 0,01% e con 0,02% per lato, e senza spese.

## Leva in giornata
Chi chiude tutto prima della sera non paga debito. Per le prove in giornata che a leva 1 passano da sole le condizioni 2 e 3 qui sotto, si calcolano anche leva 2 e leva 4 (il massimo in giornata). Nessun'altra versione.

## Il giudizio, scritto prima
Gli anni che contano sono quelli dal 2021 (`stock/VAULT.md`); tutto il 2016-2024 si riporta.
Per ogni prova passa **solo la versione fissata allora** (se non c'era una versione fissata, quella che la prova chiamava migliore nel 2016-2020, ricalcolata qui solo su quegli anni: mai scelta guardando il 2021-2024). La fabbrica 19 segue la stessa regola: una versione sola, la migliore del 2016-2020.
1. Più dello SPY degli stessi giorni nel 2016-2024, con discesa non peggiore.
2. Esame intero con `stock/ricerca/giudizio.py` (nessun anno in perdita dal 2021, t robusto da 3, probabilità da 0,80; `n_versioni` = le versioni della prova d'origine su questi fondi).
3. Le due probabilità contro lo SPY da 0,80.
* **Chi passa 1, 2 e 3** va al revisore, poi 2025-2026 come sempre.
* **Mattoni**: chi passa la 2 ma rende meno dello SPY perché sta fuori mercato quasi sempre non si butta: si scrive in `MATTONI.md` (guadagno l'anno, discesa, ore in cui usa il conto, somiglianza con lo SPY e con la regola sul VIX). Serve al regista, che usa solo strategie che hanno passato il loro esame.
* Si rifanno circa 19 prove: con tante, qualcuna può passare per fortuna. Si scrive quante versioni in tutto, e per chi passa anche il conto sui due pezzi 2016-2020 e 2021-2024 separati.
* Il 2025-2026 resta chiuso qui. Per le prove che l'hanno già visto a dicembre 2026 si scrive «già visto», senza riaprirlo.

## Quando è fallita
Se nessuna prova passa la 2, le spese non erano il problema: si scrive così.
