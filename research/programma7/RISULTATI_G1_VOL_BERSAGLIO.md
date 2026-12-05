# Risultati della prova 173: G1 con la volatilità a bersaglio (5 dicembre 2026)

Regole: `G1_VOL_BERSAGLIO.md` (scritte prima; una correzione del controllo di parità, vedi sotto, fatta prima di vedere numeri delle varianti).
Script `g1_vol_bersaglio.py`; serie e `esame.json` in `risultati_g1_vol_bersaglio/`; registro `trials/g1_vol_bersaglio.csv`.
Periodo: dal 24 gennaio 2021 (21° giorno) al 4 ottobre 2026, 297 settimane. G1 = G1 ricalcolato oggi sugli stessi giorni.

| | G1 | A (bersaglio 25%) | B (20%) |
|---|---|---|---|
| rendimento l'anno (somma dei giorni ×365) | +52,8% | +42,2% | +37,6% |
| volatilità | 26,7% | 22,5% | 20,2% |
| Sharpe giornaliero / sulle settimane | 1,98 / 1,94 | 1,88 / 1,82 | 1,86 / 1,78 |
| discesa massima (fine giorno) | −30,1% | −27,8% | −25,7% |
| giorno peggiore | −8,5% | −4,8% | −4,8% |
| peggior anno (rendimento annualizzato) | 2023 +7,6% | 2023 +7,3% | 2023 +8,2% |
| 2021 / 2026 | +103,9% / +35,1% | +66,7% / +29,7% | +58,4% / +23,7% |
| spese l'anno | 6,3% | 5,9% | 5,5% |
| fattore medio; giorni con fattore sotto 1 | 1 | 0,91; 644 | 0,84; 1.080 |

* Esame in vigore (`asticella.esame`, V simmetrica, settimane efficaci): **A** probabilità che non sia fortuna **0,68**, t robusto 3,73, ogni anno positivo; **B 0,65**, t robusto 3,67, ogni anno positivo; soglia 0,80, quindi **tutte e due non superano l'esame**. G1 stessi giorni, con lo stesso conto per famiglie: 0,545 (G1 giudicata una volta sola alla prova 57: 0,945).
* Contro G1: la differenza giornaliera è negativa, A −10,5 punti l'anno (t −3,1), B −15,1 (t −3,6). Sharpe sotto quello di G1 sia giornaliero sia sulle settimane. La discesa è più bassa (−27,8% e −25,7% contro −30,1%); il giorno peggiore dimezza.
* G1 rende di più proprio quando la variante la scala: nei 644 giorni con fattore sotto 1 (A) G1 fa +87% l'anno contro +37% negli altri; per B (1.080 giorni) +67% contro +37%. È la stessa cosa vista nelle prove 42 e 155: la volatilità alta di G1 arriva insieme ai suoi giorni migliori.
* Sensibilità (un giorno di ritardo nella stima): Sharpe giornaliero A 1,88, B 1,84; nessun cambio.
* Esame con la regola di prima del 27 novembre (non ufficiale): A 0,43, B 0,40.
* Tetto: il fattore non supera mai 1 (somma pesi 2,0 del conto vero e del demo): la variante può solo togliere esposizione.

## Parità
Il riferimento della prova 120 (`risultati_prima/giorni_G1.csv.gz`) non coincide più con G1 ricalcolato oggi: giorni con lordo diverso 2023: 104, 2025: 59, 2026: 202 (2021, 2022, 2024: 0). Sharpe giornaliero di G1 oggi 1,983 contro 1,978 del riferimento. Causa: il commit 732047e8 del 27 novembre (funding vero dopo il 31 ottobre, contratti non-monete fuori dal pannello, simboli rilanciati). Il primo lancio si è fermato qui (riga «G1_parita» nel registro); le regole sono state corrette prima di vedere numeri delle varianti.

## Esito
Né A né B passano l'esame in vigore (0,68 e 0,65 contro 0,80) e nessuna delle due batte G1. Nessun passo a backtest-auditor.
