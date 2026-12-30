# Prova 228: il segnale delle società di servizi pubblici (difendersi prima delle discese)
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Idea per il desiderio del proprietario di strategie che reggono quando la borsa scende.

## Perché dovrebbe funzionare, e fonti
Quando i grandi investitori cominciano a temere, spostano denaro verso le società di elettricità e acqua (utili stabili, sensibili ai tassi) prima che scenda tutto il mercato. Fonte: Bilello e Gayed, «An Intermarket
Approach to Beta Rotation: The Strategy, Signal and Power of Utilities», premio Charles H. Dow 2014, SSRN 2417974. I dati dello studio finiscono nel 2013: il 2016-2024 è tutto successivo alla pubblicazione.
Parente per autore: 108 (domanda diversa: là il segnale è la media lunga dello SPY, qui la forza relativa di un settore).

## Dato e disponibilità
XLU, VTI, SPY, SSO: prezzi giornalieri con dividendi da Yahoo (controllati il 30 dicembre: 2015-2024 completi). Circa 470 settimane nel 2016-2024.

## Universo
I quattro fondi sopra.

## Segnale e ora
Alla chiusura dell'ultima seduta della settimana: rendimento totale delle ultime 20 sedute di XLU meno quello di VTI. Positivo: difesa. Negativo o zero: attacco. Noto dopo le 16:00.

## Entrata, uscita, quote, spese
All'apertura della prima seduta della settimana dopo; si cambia solo se cambia il segnale. Conto 10.000 $, tutto investito. Spese di `stock/README.md`: 0,02% per lato, tasse sulle vendite; nessun debito, nessun corto.

## Versioni (due; fissata V1)
* **V1 (fissata, come nello studio)**: difesa XLU, attacco VTI.
* V2: difesa XLU, attacco metà SPY e metà SSO.

## Lettura scritta prima (sulla V1, 2016-2024)
1. Rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=2`).
3. Segnale rimescolato: 100 giri spostando a caso nel tempo (a cerchio, almeno 26 settimane) la serie dei segnali settimanali: il criterio passa al massimo in 5.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80.

## Nel 2025-2026
Solo se passa e il revisore dice PASS; stesso codice: più dello SPY, discesa non superiore, netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Tassi in salita che colpiscono i servizi pubblici proprio nelle discese; troppi cambi settimanali; anni forti dei titoli tecnologici; sempre investito in azioni, quindi un anno di discesa generale resta in perdita.
