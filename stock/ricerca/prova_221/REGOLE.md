# Prova 221: la società che alza le proprie previsioni (regole scritte il 30 dicembre 2026, prima di ogni rendimento)

## Perché dovrebbe funzionare
La direzione che alza le previsioni dà un'informazione nuova, e il mercato la assorbe lentamente (Ng, Tuna e Verdi, «Management forecast credibility and
underreaction to news», Review of Accounting Studies 18, 2013, dati 1996-2008). Dall'altra parte: chi vende dopo il primo balzo perché «è già salito».
Il 2016-2024 è dopo il loro campione. Parenti (solo nomi; prove 22, 27, 90, 100, 130, 184, 195, 215). Domanda diversa: conta la frase della società
«alziamo le previsioni», non la sorpresa degli utili, il giudizio degli analisti o il calendario dei conti.

## Dati
* Ricerca a testo intero della SEC (`https://efts.sec.gov/LATEST/search-index`, moduli 8-K, allegati compresi). Controllato il 30 dicembre: risponde per 2016-2024,
  qualche risposta 500 (si riprova fino a 5 volte; se una frase-anno non risponde mai, si ferma la prova). Al massimo 2 richieste al secondo, User-Agent del codice.
* Frasi fisse: "raises guidance", "raised its guidance", "raising guidance", "raising our guidance", "raises outlook", "raised its outlook",
  "raising our outlook", "increases guidance", "raises full-year", "raising its full-year", "raising our full-year", "raises its full-year",
  "raised its full-year", "raises fiscal year", "raising fiscal year". Un deposito conta una volta sola.
* Ora di arrivo: `acceptanceDateTime` dell'archivio depositi della SEC (attenzione al fuso: convertita a New York).
* Società dalla serie di prezzi con `ricerca/legame.py` (`attacca()`); barre giornaliere Alpaca passate da `correggi()` (`ricerca/rettifiche.py`), via le barre a volume zero.
* Le notizie storiche di Alpaca NON si usano: la prova piccola (`conta_notizie.py`) non ha reso nessuna notizia prima di aprile 2026.

## Controllo dei dati prima di ogni rendimento
50 depositi a caso (seme 221) letti: la frase deve voler dire che la società alza DAVVERO le proprie previsioni (non «se», non di altri, non un titolo di rischio).
Sotto 40 giusti su 50 la prova si ferma. Almeno 150 eventi ammessi per anno, altrimenti si ferma.

## Universo e segnale
Azioni ordinarie (niente fondi), prezzo di chiusura ≥ 5 $ e scambio mediano delle 20 sedute prima ≥ 10 milioni di dollari. Si scarta una società già entrata
nelle 20 sedute precedenti. Il segnale è noto all'ora di arrivo del deposito.

## Entrata, uscita, quote, spese
* Entrata all'apertura della prima seduta che comincia almeno 2 minuti dopo l'arrivo. Uscita alla chiusura della N-esima seduta.
* Ogni giorno le posizioni hanno peso uguale min(5%, 1/numero aperte); il resto in contanti. Allo scoperto: SPY per lo stesso valore dei comprati. Conto 10.000 $.
* Spese di `stock/README.md`: scarto 0,02% per lato sulle 100 più scambiate e su SPY, 0,05% sulle altre (entrate e uscite non contate in asta, per le frazioni
  di azione); tassa SEC e FINRA sulle vendite; prestito SPY 3% l'anno; dividendi (incassati sui comprati, pagati su SPY); margine dei corti come nel README;
  nessun debito (lungo al massimo 100%), il ricavato dei corti non dà interessi.

## Versioni (3, fissata la A)
* **A (fissata)**: N = 40 sedute, coperta con SPY.
* B: N = 10 sedute, coperta con SPY.
* C: N = 40, senza SPY allo scoperto e con la parte non investita in SPY (la sostituzione dello SPY).

## Lettura (scritta prima)
1. Criterio del proprietario: rendimento annuo composto più dello SPY degli stessi giorni (2016-2024) con discesa massima non peggiore.
2. Probabilità di battere lo SPY almeno 0,80, tutti e due i numeri (`README.md`): Sharpe sopra quello dello SPY (`prova_001/esame.py`, `confronto_spy`) e serie differenza
   (versione meno SPY) con lo sconto per le 3 versioni.
3. Segnale rimescolato: 100 giri (semi 0-99) in cui a ogni evento si mette un titolo a caso dello stesso universo e giorno; il criterio 1 passa al massimo in 5.
4. Esame intero con `giudizio.py`: `esame(x, confronto=spy, contanti=..., sharpe_versioni=[A,B,C], n_versioni=3)`; al massimo un anno in perdita oltre gli interessi,
   t robusto ≥ 3, probabilità ≥ 0,80.

**2025-2026** (solo se passa tutto e il revisore dà PASS): stesso codice, versione A; rende più dello SPY con discesa non peggiore.
**La fa fallire**: uno qualunque dei quattro punti. In più si riporta, fuori dal voto: eventi con e senza conti trimestrali (voce 2.02) separati, e A contro SPY in 2018 e 2022.

## Cosa si consegna
`AMBIGUITA.md`, `varianti.csv`, `RISULTATI.md` con ogni condizione e il suo numero, la tabella delle versioni contro lo SPY, il conteggio degli eventi per anno.

## Stima prima del calcolo (ipotesi, non un dato)
Se riesce: 4-8 punti l'anno oltre i contanti, coperta. Probabilità di passare l'esame: circa 8%; di battere anche lo SPY con la versione coperta: circa 2%.
