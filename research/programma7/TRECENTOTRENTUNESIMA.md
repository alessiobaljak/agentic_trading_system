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
Verifica di strategy-researcher del 30 dicembre 2026, senza nessun conto insieme calcolato; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Compagne per giorno** (apertura di t → apertura dopo): la 330 rifacendo il suo conto senza la somma settimanale, in un file nuovo; la 329 dalle operazioni salvate (spese d'entrata il giorno d'entrata, d'uscita la domenica). Parità: somma dei netti giornalieri / 1.000 per settimana. La base (dalle 23 alle 23) è allineata.
2. **Formula**: `r(t) = (1 − Σ q·u) × base + Σ q × 1,5 × c − passaggi`. La leva 1,5 va su guadagno, spese e funding; `c` contiene già il carico. `u` = valore d'entrata aperto / 1.000, senza rinormalizzare la C della marea; media di `c` e `u` sulle tre varianti. Settimana = prodotto dei giorni da lunedì.
3. **Passaggi**: variazione della quota di base × 3 × 0,07%, al giorno t; l'ultimo rientro si paga il 29 dicembre 2024. Lo stop resta quello della base da sola: limite dichiarato.
4. **Criterio (e)**: si rimescolano settimane intere di `c`, `u` e costo dei passaggi; nella C lo stesso rimescolamento per le due compagne; seme 331, 200 giri, maggiore stretto. Criteri (a)-(d) come nella funzione `compagna` della 305.
5. **Criterio (f)**: stesso conto con la base fissa all'80% (C: 60%) e la compagna a 1,5, ferma quando è ferma. **Criterio (g)**: rendimento composto annuo sui quattro anni, maggiore o uguale.
6. **Parità di discesa**: rendimenti settimanali per un fattore, anche sopra 1, fino alla stessa discesa. Gruppi sulle settimane di F5; differenza dalla base in esame. Senza il 2021: lunedì dal 2022.
7. **Ritardo**: entrata e uscita un giorno dopo, per tutte e due le compagne (l'uscita della marea al martedì, mai oltre il 30 dicembre 2024).
8. **1.000 USDT**: con un quinto del conto un ordine vale 5 USDT per variante (1 per la marea che compra tutto, sotto il minimo di 5; Ethereum chiede 20): si riporta quanta parte non si potrebbe comprare. Per il Bitcoin: ordine netto della media, le vendite sotto 100 non si fanno, i riacquisti sì.
9. **Tetto**: il 300% può essere superato di poco per il movimento dei prezzi e per il Bitcoin arrotondato della 330: si riporta il massimo.
10. **Attività** (cancello, giorni attivi 2021 / 2022 / 2023 / 2024): sorelle 348 / 284 / 285 / 312; marea 76 / 38 / 37 / 53.

## Apertura del periodo chiuso (30 dicembre 2026, sera; scritto prima di aprire)
Il proprietario, alla domanda rimasta nella chat su F5 con le sorelle: «hai aperto il 2025-2026? Comunque se una strategia passa 2021-2024 apri in auto, non chiudere». La prova aveva 5 criteri su 7 e la scelta era sua (sezione dei criteri): si apre. La chiusura decisa dopo la prova 332 è superata: gli anni
vecchi informano, non bloccano.
* **Cosa**: la versione **C** (sorelle e marea quando scattano) con la base **F5**, la più alta per guadagno di Sharpe. Una sola versione, una volta sola, con lo stesso codice; niente ritocchi.
* **Quando**: lunedì dal 30 dicembre 2024 al 21 dicembre 2026, ultima uscita il 28 dicembre 2026 (o l'ultimo lunedì con i dati interi, scritto prima di aprire). Capitale da 1 per tutti e due.
* **Passa, e va nel paper**, se tutti: (1) conto insieme positivo; (2) guadagno annuo e Sharpe sopra F5 da sola; (3) discesa non peggiore di F5 di più di 2 punti; (4) le compagne da sole in guadagno sul periodo e nelle settimane in cui F5 perde più del 5%; e, chiesti dalla revisione perché il criterio di prima era debole, (5) Sharpe sopra F5 con il 20% di Bitcoin;
  (6) il guadagno in più resta positivo senza la sua settimana migliore.
* **Si riporta senza decidere**: il guadagno di Sharpe (la revisione chiedeva +0,2), le sorelle contro 300 scelte a caso, ogni anno da solo, lo stop sul conto intero al posto di quello della base, un giorno di ritardo, F5 con la tendenza come base.
* **Prima di aprire**: il programma si scrive, si prova sul 2021-2024 (deve ridare la 331 identica) e lo rivede backtest-auditor; poi `vault.segna_apertura(331, …)`.
* **Il programma** (`trecentotrentunesima_vault.py`, strategy-researcher, 30 dicembre 2026 sera): sul 2021-2024 ridà la 331 identica con le basi salvate (scarto massimo 4,9e-13). Punti chiusi dalla sessione principale prima di aprire: (1) «le compagne da sole in guadagno» vuol dire **la somma delle due**, e si riporta anche ciascuna;
  (2) «senza la settimana migliore» si misura sui **guadagni composti**, e si riporta anche la somma delle differenze; (3) la soglia dell'1% del peso di F5 senza candele a 1 ora va bene; **l'ultima uscita è lunedì 30 novembre 2026** (100 settimane): a dicembre le candele a 1 ora sono intere solo per metà delle monete (guardate solo le date, nessun prezzo), e 84 monete con mesi mancanti nel 2025-2026 sono state scaricate prima di aprire; la settimana del 30 dicembre 2024 conta nel 2025. Conto e base usano le **stesse candele di oggi** (la base rifatta oggi è
  un po' diversa da quella salvata: 132,44% contro 132,48% l'anno), così il confronto è alla pari.
* **Revisione del programma** (backtest-auditor, 30 dicembre 2026, `audits/reports/2026-12-30-PROVA_331_APERTURA.md`): PASS, nessun problema Bloccante o Alto. Prima di aprire si scaricano le candele a 1 ora delle 125 monete che ne mancavano. Se il programma si ferma per dati mancanti si completano i dati e si rilancia senza toccare il codice, purché nessun numero sia stato
  mostrato. **Da sapere prima di leggere l'esito**: con queste regole un vantaggio vero dà «sì» nel 36-50% dei casi e uno nullo nel 14-16%; un «no» da solo non dimostra che l'idea è falsa.
* **Esito (aperto il 30 dicembre 2026 alle 21:54 UTC, una volta sola): non passa**, 2 punti su 6 (`risultati_trecentotrentunesima/vault_risultati.json`). Positiva sì, discesa entro 2 punti sì; guadagno e Sharpe sopra F5 no (+43,9% contro +80,6%, 1,19 contro 1,65), compagne in guadagno no (−26,8% composto, −29,0 punti sommati), sopra F5 + 20% Bitcoin no (1,48), guadagno in più senza la
  settimana migliore no. Nelle 13 settimane in cui F5 perde oltre il 5% le compagne aggiungono 0,9 punti in media: aiutano ancora lì, ma costano molto di più nelle altre. Le sorelle vere stanno al 37° percentile di 300 scelte a caso: nel 2021-2024 le battevano tutte.
