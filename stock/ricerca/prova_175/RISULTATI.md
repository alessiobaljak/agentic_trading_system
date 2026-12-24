# Prova 175: segnale semplice più modello ad alberi, notte alle aste (24/12/2026)
Revisione: `stock/revisioni/2026-12-24-prova-175.md` (backtest-auditor: numeri veri, PASS sul calcolo per le due versioni). Rendimenti oltre gli interessi, leva 1.

| | A+T5 (fissata prima) | T5 da solo | SPY tenuto |
|---|---|---|---|
| 2018-2024 | 22,7% l'anno, Sharpe 2,63, t 6,9, discesa −6,9% | 25,2%, 2,72, t 7,2, −6,6%, ogni anno in guadagno | 13,6% composto, −33,8% |
| 2025-10/12/2026 | 13,8%, Sharpe 0,85, **t 1,18**, −11,0% | 20,2% (17,2 e 21,9), Sharpe 1,36, t 1,89, −8,4% | 11,3% composto, −18,8% |
| Conto da 10.000 $, leva 2, azioni intere, 2025-2026 | 19,0% l'anno | 38,0%, discesa −13,1% | 11,3%, −18,8% |

**Esito: la versione fissata prima NON passa** la lettura scritta (t almeno 1,5; a leva 2 scende più dello SPY). **Il T5 da solo è buono in tutti e due i periodi ma è stato scelto dopo aver visto il 2025-2026**: serve un controllo su dati mai guardati (prova 176, titoli dal 501 al 1.500).
**Da dire sempre insieme al T5** (dal revisore): nel 2025-2026 si muove in parte con la borsa (0,44 volte lo SPY di notte; tolto il mercato resta 15,6% l'anno, t 1,6); ogni 0,01% di scarto per lato toglie 5 punti l'anno a leva 1 (si azzera a 0,04-0,05%); il 2020-2021 fa il 61% dello sviluppo, attesa onesta 13-17% l'anno a leva 1;
58% di giorni buoni, sotto i 60 della definizione di «vincente».
**Difetto trovato dal revisore e corretto nel codice comune** (`aste.py`): il fattore dei dividendi di oggi usava la chiusura di oggi. Rifatto giusto: T5 25,0% e 19,8%, A+T5 22,4% e 13,5%.
