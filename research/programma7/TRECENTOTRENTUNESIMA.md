# Prova 331 — le sorelle e la marea accanto a F5, solo quando scattano

Regole scritte dalla sessione principale il 30 dicembre 2026, **prima di calcolare qualunque conto insieme**. Richiesta del proprietario dello stesso giorno: «cerca subito strategie che guadagnano quando F5 perde».

## Da dove viene, detto chiaro
* Le due compagne sono la 330 (le sorelle di chi esplode) e la 329 (la marea). I loro risultati sul 2021-2024 da sole e a quota fissa **sono già noti**: non passano, ma guadagnano nelle settimane in cui la base perde. Questa prova cambia solo **come si usano**. Per questo sul 2021-2024 il risultato è generoso: la prova pulita è il 2025-2026.
* **Nessuna scelta fra le versioni già viste**: ogni compagna entra come media in parti uguali delle sue tre varianti (A, B e C, un terzo ciascuna), con le regole e i segnali com'erano.

## Il conto
1. **Leva come le altre strategie** (decisione del proprietario del 7 dicembre: tutte al 300%): a pieno carico la compagna ha 150% di monete comprate e 150% di Bitcoin venduto sulla sua quota; cioè le posizioni e i guadagni delle prove 329 e 330 per 1,5. Sotto il pieno carico è in proporzione: `u(t)` = quota di carico al giorno t, fra 0 e 1 (valore comprato aperto diviso il suo massimo di 1.000 USDT nelle prove di partenza).
2. **Quota** `q` = 20% del conto per compagna (la quota della regola del 15 dicembre). Quando la compagna è ferma, il suo 20% **resta alla base**: ogni giorno la base lavora a `1 − Σ q × u(t)` e la compagna a `q`. Il totale non supera mai il 300%.
3. **Tempi**: `u(t)` si conosce all'apertura delle 00:00 del giorno t (le entrate e le uscite delle due compagne sono decise con i giorni chiusi). La base si riduce o si rialza a quell'apertura.
4. **Costo dei passaggi**: ogni variazione della parte di base paga `|variazione| × 3 × 0,07%` (tutto a mercato con lo scarto delle monete piccole), in aggiunta alle spese già dentro le serie.
5. **Serie**: base giornaliera al 300% con lo stop (`base_F5`, `confronto_T1s_F5`, `base_G1`, le stesse della 318); compagne giorno per giorno rifatte dal codice della 329 e della 330 (valutazione alle aperture delle 00:00, spese e funding compresi). Controllo di parità: sommate a settimana e con la leva di partenza devono ridare le settimane salvate (scarto sotto 0,0001).

## Le tre versioni (e nessun'altra)
| | Accanto alla base |
|---|---|
| **A** | le sorelle, 20% quando scattano |
| **B** | la marea, 20% quando scatta |
| **C** | tutte e due, 20% ciascuna quando scattano (al massimo il 40%) |

## Criteri, per ogni base (F5, F5 con la tendenza, G1), 208 settimane 2021-2024
Quelli della prova 224, applicati alla serie settimanale del conto insieme: (a) Sharpe almeno +0,10 sulla base; (b) discesa non peggiore; (c) non più anni negativi; (d) Sharpe e discesa meglio della base con il 20% di Bitcoin; (e) guadagno di Sharpe sopra il 95° percentile di 200 mescolamenti (le settimane della compagna, guadagno e carico insieme, rimescolate; seme 331). In più:
(f) **batte la stessa compagna a quota fissa** 80/20 (C: 60/20/20) alla stessa leva, in Sharpe: è la regola del 15 dicembre per chi scambia secondo il periodo;
(g) **guadagno annuo non più basso della base**: l'obiettivo è guadagnare di più.
Si riporta anche, senza che decida, il confronto a parità di discesa: la base con il 20% di Bitcoin riportata con la leva alla discesa della versione, e la base da sola ridotta alla discesa della versione.

**Passa** una versione che ha tutti i sette sì con almeno una base. Se ne mancano solo uno o due, il risultato va al proprietario com'è, con scritto quali: la scelta di aprire il 2025-2026 in quel caso è sua.

## Controlli scritti prima
1. I tre gruppi di settimane (F5 sotto −5%, da −5% a sotto 0, da 0 in su): guadagno medio della versione meno quello della base.
2. **Un giorno di ritardo** delle compagne (entrate e uscite), con lo stesso carico spostato.
3. **Senza il 2021** (il 60-75% del guadagno della 330 viene da lì): Sharpe e guadagno annuo sul 2022-2024 contro la base.
4. Quanti giorni la compagna è attiva, carico medio, costo dei passaggi per anno, esposizione massima.
5. **1.000 USDT**: con il 20% del conto la vendita di Bitcoin della compagna può stare sotto il minimo (100 USDT): si riporta quante volte e quanto cambia il guadagno se in quei giorni la copertura non si fa.

## Il giorno in cui crolla tutto
La compagna è comprata sulle piccole e venduta sul Bitcoin: in un crollo in cui le piccole scendono più del Bitcoin perde insieme alle comprate della base. Si riportano i 10 giorni peggiori e quanto ne porta la compagna.

## Il periodo chiuso (scritto ora)
Una versione e una base sole: se più di una passa, quella con il guadagno di Sharpe più alto nello sviluppo. Dopo la revisione, una volta sola, stesso codice, sul 2025-2026: passa se il conto insieme ha netto positivo, guadagno annuo e Sharpe sopra la base da sola, discesa non peggiore della base di più di 2 punti, e la compagna da sola è in guadagno sul periodo **e** nelle settimane in cui F5 perde più del 5%.

## Consegna
`trecentotrentunesima.py`, `RISULTATI_TRECENTOTRENTUNESIMA.md`, `risultati_trecentotrentunesima/` (settimane e giorni delle versioni, carico), nove righe (tre versioni per tre basi) in `research/trials/trecentotrentunesima.csv`.

## Chiuso prima del calcolo
(da compilare dopo la verifica di strategy-researcher)
