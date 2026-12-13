# Prova 45: il ribilanciamento di fine mese e di fine trimestre dei fondi pensione (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Fondi pensione e fondi bilanciati hanno pesi fissi (per esempio 60% azioni, 40% obbligazioni) e li riportano a posto **in date di calendario**: ultimi giorni del mese e soprattutto del trimestre.
Se le azioni hanno battuto le obbligazioni da quando hanno ribilanciato l'ultima volta, devono **vendere azioni e comprare obbligazioni**; se è il contrario, il contrario. Le quantità sono grandi e
note in anticipo, e non dipendono da un parere: **chi è costretto a vendere** ottiene un prezzo peggiore, e chi fornisce liquidità incassa. La posizione cambia lato ogni volta: guadagna con qualunque direzione della borsa.
Fonti: Harvey, Mazzoleni e Melone 2025, «The Unintended Consequences of Rebalancing», NBER Working Paper 33554 (SSRN 5122748): con le azioni sopra peso circa −17 punti base sul rendimento delle azioni del giorno dopo e +3 sulle
obbligazioni, effetto che sparisce in un paio di settimane; Etula, Rinne, Suominen e Vaittinen 2020, «Dash for Cash: Month-End Liquidity Needs and the Predictability of Stock Returns», *Review of Financial Studies* 33(1).
**Cercato nel registro** (ribilanciamento, rebalancing, Harvey, Mazzoleni, Etula, trimestre): la prova 20 ha «ultimo giorno del trimestre» e «vetrina di fine periodo», ma **senza** il segnale
del ribilanciamento (quanto le azioni hanno battuto le obbligazioni) e senza cambiare lato; la 2 è il giro del mese (solo lungo). Stessa finestra di calendario, segnale diverso: il revisore lo giudichi.
Famiglia nuova: **ribilanciamento dei fondi bilanciati**.

## Dati
`ricerca/dati/SPY.csv` (Yahoo, rendimento totale), `ricerca/dati/p28_yahoo_IEF.csv` (obbligazioni 7-10 anni, da luglio 2002). Periodo **3 gennaio 2003 – 31 dicembre 2024** (22 anni, 264 mesi, 88 trimestri).

## Segnale e operatività
* Giorno 0 = ultimo giorno di borsa del mese (o del trimestre). **Deriva** `D` = rendimento totale SPY − rendimento totale IEF dalla chiusura del giorno 0 del periodo precedente alla chiusura del **giorno −4**
  (segnale con i dati fino a −4, ordine alla chiusura del giorno −3).
* `D > 0` (azioni sopra peso, pressione di vendita): **venduto SPY**; `D < 0`: **comprato SPY**; `D = 0`: niente.
* Finestra A: dalla chiusura del giorno −3 alla chiusura del giorno 0. Finestra B: dalla chiusura del giorno 0 alla chiusura del giorno +2 (il «giorno dopo» dello studio).
* Forma 1: solo SPY (lordo 1,0). Forma 2: SPY contro IEF, mezzo capitale per gamba, gamba opposta (SPY venduto → IEF comprato). Dividendi dentro il rendimento totale.
* Costi: 0,02% per lato su SPY e IEF; SEC 20,60 $ per milione venduto; prestito SPY 0,3% l'anno. Nessuna leva.
* **Cambi di posizione all'anno**: calendario mensile 24; trimestrale 8. Mai sopra 24.

## Varianti (tutte e sole queste, 8)
{mensile, trimestrale} × {finestra A, B} × {forma 1, forma 2}. **Conti accanto, non varianti**: solo i casi «azioni sopra peso» (solo corto) e «azioni sotto peso» (solo lungo); rendimento medio per evento in punti base,
quanti eventi, quota positiva; correlazione con la prova 20 (stessa finestra, direzione fissa).

## L'esame
`ricerca/prova_001/esame.py`, sconto **N = 8**, ogni anno positivo, t robusto ≥ 3 con gli eventi come unità (settimane efficaci), batte lo SPY con probabilità ≥ 0,80 (in pari: anche Sharpe accanto).
Guadagno atteso modesto (stima nostra 1-3% l'anno lordo: l'esposizione dura pochi giorni): la prova dice se l'effetto dello studio regge ancora nei nostri dati e dopo i costi, e se vale come pezzo da affiancare ad altre
strategie (correlazione con le altre candidate). Candidata → backtest-auditor → periodo chiuso (2025-2026).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe), `varianti.csv`, test del motore (un trimestre a mano).
