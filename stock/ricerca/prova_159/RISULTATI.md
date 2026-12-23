# Prova 159 (il giorno del pagamento del dividendo): NON INTERESSANTE, V1 rende meno dello SPY (17,5% l'anno contro 20,7%)
**Limiti.** Cinque anni (1/4/2020-31/12/2024), un solo ribasso (2022). Circa il 3% delle date può essere sbagliato; 173 eventi estratti su 250 senza documento, date non controllate.
La regola del passo 0 è stata cambiata dopo averne visto l'esito (77 documenti su 100 richiesti) ma prima dei rendimenti: 75 su 77, limite inferiore 0,920.
## Lettura fissata (V1, sugli stessi 1.196 giorni)
(1) rende più dello SPY: **NO** (-3,2 punti l'anno). (2) discesa non superiore: sì (-24,1% contro -24,5%). (3) sopra C1: sì (-3,2 contro -4,2). Non passa.
| V | annuo | contro SPY | discesa | Sharpe oltre contanti | lordo / netto per evento (punti base) | prob. con sconto 5 / 13 |
|---|---|---|---|---|---|---|
| SPY | 20,7% | | -24,5% | 1,01 | | |
| V1 quinto, un giorno | 17,5% | -3,2 | -24,1% | 0,86 | +2,5 / -11,9 | 0,92 / 0,49 |
| V2 metà | 8,1% | -12,6 | -27,5% | 0,38 | -6,2 / -20,7 | 0,65 / 0,14 |
| V3 uscita P+1 | 15,0% | -5,7 | -23,9% | 0,73 | -6,8 / -21,2 | 0,87 / 0,38 |
| V4 con rientro | 14,9% | -5,8 | -33,3% | 0,66 | +2,5; corto +11,7 / -2,7 | 0,84 / 0,32 |
| V5 doppio peso | 14,0% | -6,6 | -24,2% | 0,67 | +2,5 / -11,9 | 0,84 / 0,33 |
V1: anni conto/SPY 2020 41,6/46,9; 2021 26,2/28,7; 2022 -17,6/-18,2; 2023 23,3/26,2; 2024 18,3/24,9. t 2,22; probabilità di battere lo SPY 0,35.
Eventi 1.075 (158-241 l'anno); capitale impegnato medio 8-10%, 95° percentile 30-50%, massimo 90%. Spese 3,3% l'anno.
**Accanto.** Titoli a 0,07% / 0,10% per lato: -4,2 / -5,8 punti; SPY compensato -2,8; V4 con prestito al 3% -6,3. Pareggio solo con costo dei titoli negativo (-0,009%).
**Controlli.** C1 -4,2 punti; C3 P-2→P-1 -7,6, P→P+1 -6,4, P+1→P+2 -4,4. C2: su 1.000 rimescolamenti 5 battono lo SPY, 1 passa la lettura; V1 al 69° percentile.
C4 non riportato: solo 24 eventi con prospetto di reinvestimento (minimo 100).
**Dati.** Tolti: B, COR, AMTD, LMT 24/3/2021 e 23 eventi V1 col filtro 1/3-3 volte (comprende tagli veri di OXY, HAL, WFC, APA, HOG): `risultati/eventi_tolti.csv`.
