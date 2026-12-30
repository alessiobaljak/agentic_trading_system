# Prova 331: le sorelle e la marea accanto a F5 solo quando scattano. Risultati sul 2021-2024

## Riepilogo
Nessuna versione ha tutti i sette sì con nessuna base: **non passa**. Mancano solo due criteri (d, e) alla **A con F5** e alla **C con F5**: per le regole il risultato va al proprietario com'è e la scelta di aprire il 2025-2026 è sua. Nessun dato dal 2025 è stato letto. Il risultato sul 2021-2024 è generoso (le compagne erano già note).

## La prova come è scritta (citata) e scala di tempo
Scala: giorno (da apertura ad apertura, 00:00 UTC), criteri sulle 208 settimane.

> Regole scritte dalla sessione principale il 30 dicembre 2026, **prima di calcolare qualunque conto insieme**. Richiesta del proprietario dello stesso giorno: «cerca subito strategie che guadagnano quando F5 perde».
> 
> ## Da dove viene, detto chiaro
> * Le due compagne sono la 330 (le sorelle di chi esplode) e la 329 (la marea). I loro risultati sul 2021-2024 da sole e a quota fissa **sono già noti**: non passano, ma guadagnano nelle settimane in cui la base perde. Questa prova cambia solo **come si usano**. Per questo sul 2021-2024 il risultato è generoso: la prova pulita è il 2025-2026.
> * **Nessuna scelta fra le versioni già viste**: ogni compagna entra come media in parti uguali delle sue tre varianti (A, B e C, un terzo ciascuna), con le regole e i segnali com'erano.
> 
> ## Il conto
> 1. **Leva come le altre strategie** (decisione del proprietario del 7 dicembre: tutte al 300%): a pieno carico la compagna ha 150% di monete comprate e 150% di Bitcoin venduto sulla sua quota; cioè le posizioni e i guadagni delle prove 329 e 330 per 1,5. Sotto il pieno carico è in proporzione: `u(t)` = quota di carico al giorno t, fra 0 e 1 (valore comprato aperto diviso il suo massimo di 1.000 USDT nelle prove di partenza).
> 2. **Quota** `q` = 20% del conto per compagna (la quota della regola del 15 dicembre). Quando la compagna è ferma, il suo 20% **resta alla base**: ogni giorno la base lavora a `1 − Σ q × u(t)` e la compagna a `q`. Il totale non supera mai il 300%.
> 3. **Tempi**: `u(t)` si conosce all'apertura delle 00:00 del giorno t (le entrate e le uscite delle due compagne sono decise con i giorni chiusi). La base si riduce o si rialza a quell'apertura.
> 4. **Costo dei passaggi**: ogni variazione della parte di base paga `|variazione| × 3 × 0,07%` (tutto a mercato con lo scarto delle monete piccole), in aggiunta alle spese già dentro le serie.
> 5. **Serie**: base giornaliera al 300% con lo stop (`base_F5`, `confronto_T1s_F5`, `base_G1`, le stesse della 318); compagne giorno per giorno rifatte dal codice della 329 e della 330 (valutazione alle aperture delle 00:00, spese e funding compresi). Controllo di parità: sommate a settimana e con la leva di partenza devono ridare le settimane salvate (scarto sotto 0,0001).
> 
> ## Le tre versioni (e nessun'altra)
> | | Accanto alla base |
> |---|---|
> | **A** | le sorelle, 20% quando scattano |
> | **B** | la marea, 20% quando scatta |
> | **C** | tutte e due, 20% ciascuna quando scattano (al massimo il 40%) |
> 
> ## Criteri, per ogni base (F5, F5 con la tendenza, G1), 208 settimane 2021-2024
> Quelli della prova 224, applicati alla serie settimanale del conto insieme: (a) Sharpe almeno +0,10 sulla base; (b) discesa non peggiore; (c) non più anni negativi; (d) Sharpe e discesa meglio della base con il 20% di Bitcoin; (e) guadagno di Sharpe sopra il 95° percentile di 200 mescolamenti (le settimane della compagna, guadagno e carico insieme, rimescolate; seme 331). In più:
> (f) **batte la stessa compagna a quota fissa** 80/20 (C: 60/20/20) alla stessa leva, in Sharpe: è la regola del 15 dicembre per chi scambia secondo il periodo;
> (g) **guadagno annuo non più basso della base**: l'obiettivo è guadagnare di più.
> Si riporta anche, senza che decida, il confronto a parità di discesa: la base con il 20% di Bitcoin riportata con la leva alla discesa della versione, e la base da sola ridotta alla discesa della versione.
> 
> **Passa** una versione che ha tutti i sette sì con almeno una base. Se ne mancano solo uno o due, il risultato va al proprietario com'è, con scritto quali: la scelta di aprire il 2025-2026 in quel caso è sua.
> 
> ## Controlli scritti prima
> 1. I tre gruppi di settimane (F5 sotto −5%, da −5% a sotto 0, da 0 in su): guadagno medio della versione meno quello della base.
> 2. **Un giorno di ritardo** delle compagne (entrate e uscite), con lo stesso carico spostato.
> 3. **Senza il 2021** (il 60-75% del guadagno della 330 viene da lì): Sharpe e guadagno annuo sul 2022-2024 contro la base.
> 4. Quanti giorni la compagna è attiva, carico medio, costo dei passaggi per anno, esposizione massima.
> 5. **1.000 USDT**: con il 20% del conto la vendita di Bitcoin della compagna può stare sotto il minimo (100 USDT): si riporta quante volte e quanto cambia il guadagno se in quei giorni la copertura non si fa.
> 
> ## Il giorno in cui crolla tutto
> La compagna è comprata sulle piccole e venduta sul Bitcoin: in un crollo in cui le piccole scendono più del Bitcoin perde insieme alle comprate della base. Si riportano i 10 giorni peggiori e quanto ne porta la compagna.
> 
> ## Il periodo chiuso (scritto ora)
> Una versione e una base sole: se più di una passa, quella con il guadagno di Sharpe più alto nello sviluppo. Dopo la revisione, una volta sola, stesso codice, sul 2025-2026: passa se il conto insieme ha netto positivo, guadagno annuo e Sharpe sopra la base da sola, discesa non peggiore della base di più di 2 punti, e la compagna da sola è in guadagno sul periodo **e** nelle settimane in cui F5 perde più del 5%.
> 
> ## Consegna
> `trecentotrentunesima.py`, `RISULTATI_TRECENTOTRENTUNESIMA.md`, `risultati_trecentotrentunesima/` (settimane e giorni delle versioni, carico), nove righe (tre versioni per tre basi) in `research/trials/trecentotrentunesima.csv`.
> 
> ## Chiuso prima del calcolo
> Verifica di strategy-researcher del 30 dicembre 2026, senza nessun conto insieme calcolato; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.
> 
> 1. **Compagne per giorno** (apertura di t → apertura dopo): la 330 rifacendo il suo conto senza la somma settimanale, in un file nuovo; la 329 dalle operazioni salvate (spese d'entrata il giorno d'entrata, d'uscita la domenica). Parità: somma dei netti giornalieri / 1.000 per settimana. La base (dalle 23 alle 23) è allineata.
> 2. **Formula**: `r(t) = (1 − Σ q·u) × base + Σ q × 1,5 × c − passaggi`. La leva 1,5 va su guadagno, spese e funding; `c` contiene già il carico. `u` = valore d'entrata aperto / 1.000, senza rinormalizzare la C della marea; media di `c` e `u` sulle tre varianti. Settimana = prodotto dei giorni da lunedì.
> 3. **Passaggi**: variazione della quota di base × 3 × 0,07%, al giorno t; l'ultimo rientro si paga il 29 dicembre 2024. Lo stop resta quello della base da sola: limite dichiarato.
> 4. **Criterio (e)**: si rimescolano settimane intere di `c`, `u` e costo dei passaggi; nella C lo stesso rimescolamento per le due compagne; seme 331, 200 giri, maggiore stretto. Criteri (a)-(d) come nella funzione `compagna` della 305.
> 5. **Criterio (f)**: stesso conto con la base fissa all'80% (C: 60%) e la compagna a 1,5, ferma quando è ferma. **Criterio (g)**: rendimento composto annuo sui quattro anni, maggiore o uguale.
> 6. **Parità di discesa**: rendimenti settimanali per un fattore, anche sopra 1, fino alla stessa discesa. Gruppi sulle settimane di F5; differenza dalla base in esame. Senza il 2021: lunedì dal 2022.
> 7. **Ritardo**: entrata e uscita un giorno dopo, per tutte e due le compagne (l'uscita della marea al martedì, mai oltre il 30 dicembre 2024).
> 8. **1.000 USDT**: con un quinto del conto un ordine vale 5 USDT per variante (1 per la marea che compra tutto, sotto il minimo di 5; Ethereum chiede 20): si riporta quanta parte non si potrebbe comprare. Per il Bitcoin: ordine netto della media, le vendite sotto 100 non si fanno, i riacquisti sì.
> 9. **Tetto**: il 300% può essere superato di poco per il movimento dei prezzi e per il Bitcoin arrotondato della 330: si riporta il massimo.
> 10. **Attività** (cancello, giorni attivi 2021 / 2022 / 2023 / 2024): sorelle 348 / 284 / 285 / 312; marea 76 / 38 / 37 / 53.
> 

## Implementazione
`research/programma7/trecentotrentunesima.py` (non committato; regole feb44ff; seme 331). Parità delle compagne con le settimane salvate: scarto massimo 2.6e-16; giorni attivi uguali al cancello. `tests/test_vault.py` passa; tutte le serie salvate passano `controlla_serie`.

## Varianti provate
Tre versioni per tre basi, nove righe in `research/trials/trecentotrentunesima.csv`, più una riga di errore: la prima corsa si è fermata dopo la parità per un nome sbagliato nel mio codice, prima di ogni conto insieme. Lancio: `python3 -W ignore -m research.programma7.trecentotrentunesima --registra`.

## Risultati

### Base F5

| | guadagno l'anno % | discesa % | Sharpe | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| base da sola | +132.5 | -40.5 | 2.04 | +415.7 | +57.2 | +50.8 | +139.0 |
| base con 20% Bitcoin | +112.5 | -26.1 | 2.20 | +315.1 | +20.1 | +70.1 | +140.5 |
| **A** | +151.8 | -34.0 | 2.34 | +526.5 | +62.8 | +56.2 | +152.3 |
| A a quota fissa | +131.0 | -31.8 | 2.31 | +471.5 | +50.1 | +45.7 | +127.6 |
| **B** | +133.6 | -38.3 | 2.13 | +432.8 | +56.3 | +42.6 | +151.0 |
| B a quota fissa | +107.3 | -31.5 | 2.12 | +335.7 | +44.5 | +38.1 | +112.4 |
| **C** | +152.3 | -31.6 | 2.42 | +539.3 | +62.0 | +47.7 | +164.9 |
| C a quota fissa | +103.6 | -22.0 | 2.41 | +369.9 | +37.3 | +32.8 | +100.3 |

| versione | a | b | c | d | e | f | g | guadagno di Sharpe | 95° percentile del caso | percentile del vero |
|---|---|---|---|---|---|---|---|---|---|---|
| A | sì | sì | sì | no | no | sì | sì | +0.297 | +0.315 | 90.5 |
| B | no | sì | sì | no | no | sì | sì | +0.086 | +0.150 | 70.0 |
| C | sì | sì | sì | no | no | sì | sì | +0.383 | +0.449 | 88.5 |

Controlli (settimane).

| versione | F5 sotto −5% (21) | da −5% a 0 (57) | da 0 (130) | ritardo: guadagno/discesa/Sharpe, sì | senza 2021: versione / base / base+Bitcoin (guadagno, Sharpe) | stessa discesa: base+Bitcoin (fattore, guadagno) | stessa discesa: base (fattore, guadagno) | 1.000 USDT senza le vendite sotto 100 | discesa giornaliera versione / base |
|---|---|---|---|---|---|---|---|---|---|
| A | +1.9 | +0.1 | -0.1 | +135.1/-36.2/2.24, 6 | +85.8 1.93 / +78.3 1.71 / +70.0 1.86 | 1.35, +167.9 | 0.82, +103.1 | +156.7/-32.9/2.39 | -35.2 / -41.9 |
| B | +0.8 | -0.0 | -0.1 | +117.9/-38.4/1.97, 2 | +77.5 1.71 / +78.3 1.71 / +70.0 1.86 | 1.56, +203.6 | 0.94, +122.0 | +133.6/-38.3/2.13 | -39.8 / -41.9 |
| C | +2.7 | +0.1 | -0.3 | +119.7/-34.0/2.15, 4 | +85.1 1.93 / +78.3 1.71 / +70.0 1.86 | 1.24, +149.2 | 0.75, +93.0 | +155.5/-30.4/2.46 | -32.8 / -41.9 |

### Base F5 con la tendenza

| | guadagno l'anno % | discesa % | Sharpe | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| base da sola | +209.3 | -33.7 | 2.19 | +260.6 | +140.4 | +191.8 | +261.9 |
| base con 20% Bitcoin | +169.6 | -21.8 | 2.32 | +215.2 | +70.9 | +190.9 | +237.2 |
| **A** | +232.0 | -25.6 | 2.44 | +366.5 | +144.0 | +191.8 | +265.8 |
| A a quota fissa | +192.5 | -21.8 | 2.45 | +331.0 | +112.5 | +149.9 | +219.9 |
| **B** | +213.5 | -29.2 | 2.28 | +297.4 | +137.6 | +165.9 | +284.7 |
| B a quota fissa | +162.9 | -25.9 | 2.27 | +229.6 | +104.9 | +136.8 | +198.7 |
| **C** | +235.4 | -24.7 | 2.53 | +407.7 | +141.3 | +165.8 | +288.6 |
| C a quota fissa | +144.7 | -15.7 | 2.59 | +282.3 | +79.5 | +100.6 | +160.3 |

| versione | a | b | c | d | e | f | g | guadagno di Sharpe | 95° percentile del caso | percentile del vero |
|---|---|---|---|---|---|---|---|---|---|---|
| A | sì | sì | sì | no | no | no | sì | +0.252 | +0.265 | 92.0 |
| B | no | sì | sì | no | no | sì | sì | +0.094 | +0.117 | 84.0 |
| C | sì | sì | sì | no | no | no | sì | +0.347 | +0.359 | 92.5 |

Controlli (settimane).

| versione | F5 sotto −5% (21) | da −5% a 0 (57) | da 0 (130) | ritardo: guadagno/discesa/Sharpe, sì | senza 2021: versione / base / base+Bitcoin (guadagno, Sharpe) | stessa discesa: base+Bitcoin (fattore, guadagno) | stessa discesa: base (fattore, guadagno) | 1.000 USDT senza le vendite sotto 100 | discesa giornaliera versione / base |
|---|---|---|---|---|---|---|---|---|---|
| A | +1.5 | +0.0 | -0.1 | +211.5/-25.7/2.35, 6 | +196.4 2.40 / +193.9 2.28 / +155.9 2.39 | 1.20, +219.1 | 0.73, +136.0 | +238.4/-25.7/2.48 | -31.7 / -35.7 |
| B | +0.7 | -0.1 | -0.1 | +192.8/-32.3/2.14, 2 | +189.7 2.28 / +193.9 2.28 / +155.9 2.39 | 1.39, +273.1 | 0.85, +166.3 | +213.5/-29.2/2.28 | -32.9 / -35.7 |
| C | +2.2 | -0.0 | -0.2 | +194.0/-23.6/2.29, 3 | +192.1 2.40 / +193.9 2.28 / +155.9 2.39 | 1.15, +206.1 | 0.70, +128.6 | +239.5/-24.6/2.55 | -30.8 / -35.7 |

### Base G1

| | guadagno l'anno % | discesa % | Sharpe | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| base da sola | +103.3 | -43.8 | 1.79 | +333.7 | +51.1 | +6.9 | +144.0 |
| base con 20% Bitcoin | +89.9 | -28.3 | 1.93 | +252.6 | +17.0 | +30.1 | +142.1 |
| **A** | +119.1 | -38.8 | 2.00 | +421.8 | +55.3 | +12.7 | +152.4 |
| A a quota fissa | +106.9 | -34.6 | 2.04 | +391.7 | +45.6 | +10.7 | +131.3 |
| **B** | +103.1 | -41.9 | 1.82 | +337.8 | +51.4 | +1.4 | +153.3 |
| B a quota fissa | +85.9 | -34.7 | 1.87 | +276.0 | +40.4 | +4.9 | +115.6 |
| **C** | +118.5 | -36.8 | 2.02 | +423.1 | +55.6 | +6.9 | +161.9 |
| C a quota fissa | +87.2 | -24.3 | 2.13 | +317.2 | +34.4 | +8.1 | +102.5 |

| versione | a | b | c | d | e | f | g | guadagno di Sharpe | 95° percentile del caso | percentile del vero |
|---|---|---|---|---|---|---|---|---|---|---|
| A | sì | sì | sì | no | no | no | sì | +0.203 | +0.316 | 14.5 |
| B | no | sì | sì | no | no | no | no | +0.029 | +0.115 | 10.5 |
| C | sì | sì | sì | no | no | no | sì | +0.224 | +0.400 | 9.0 |

Controlli (settimane).

| versione | F5 sotto −5% (21) | da −5% a 0 (57) | da 0 (130) | ritardo: guadagno/discesa/Sharpe, sì | senza 2021: versione / base / base+Bitcoin (guadagno, Sharpe) | stessa discesa: base+Bitcoin (fattore, guadagno) | stessa discesa: base (fattore, guadagno) | 1.000 USDT senza le vendite sotto 100 | discesa giornaliera versione / base |
|---|---|---|---|---|---|---|---|---|---|
| A | +1.5 | +0.1 | -0.0 | +105.5/-41.6/1.88, 3 | +64.1 1.50 / +58.0 1.35 / +54.5 1.52 | 1.44, +141.4 | 0.86, +86.1 | +123.4/-37.7/2.04 | -40.1 / -45.3 |
| B | +0.6 | -0.1 | -0.1 | +91.5/-42.6/1.71, 2 | +57.2 1.34 / +58.0 1.35 / +54.5 1.52 | 1.58, +159.6 | 0.95, +96.7 | +103.1/-41.9/1.82 | -43.5 / -45.3 |
| C | +2.1 | +0.0 | -0.1 | +93.1/-40.9/1.78, 2 | +63.3 1.49 / +58.0 1.35 / +54.5 1.52 | 1.35, +130.4 | 0.80, +79.6 | +121.3/-35.7/2.05 | -38.1 / -45.3 |

### Attività, costi, parti delle compagne (percentuali del conto, somme dell'anno)

| versione | anno | giorni attivi | carico medio (somma delle compagne) | lordo | spese | funding | netto | costo dei passaggi | esposizione massima |
|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | 348 | 0.56 | +46.7 | -4.3 | -2.4 | +40.0 | 2.6 | 307% |
| A | 2022 | 284 | 0.26 | +5.3 | -1.9 | +0.5 | +3.8 | 1.6 | 304% |
| A | 2023 | 285 | 0.30 | +6.2 | -2.3 | +0.0 | +3.9 | 1.9 | 304% |
| A | 2024 | 312 | 0.33 | +14.0 | -2.5 | -0.4 | +11.1 | 1.9 | 307% |
| B | 2021 | 76 | 0.20 | +15.8 | -1.4 | -1.5 | +12.9 | 1.5 | 310% |
| B | 2022 | 38 | 0.10 | +0.5 | -0.7 | +0.1 | -0.2 | 0.8 | 304% |
| B | 2023 | 37 | 0.10 | -0.6 | -0.8 | +0.1 | -1.3 | 0.8 | 312% |
| B | 2024 | 53 | 0.14 | +5.1 | -1.0 | -0.1 | +4.1 | 1.1 | 305% |
| C | 2021 | 348 | 0.76 | +62.5 | -5.7 | -3.9 | +52.9 | 3.8 | 318% |
| C | 2022 | 293 | 0.36 | +5.7 | -2.7 | +0.6 | +3.7 | 2.3 | 306% |
| C | 2023 | 289 | 0.40 | +5.5 | -3.0 | +0.1 | +2.6 | 2.6 | 316% |
| C | 2024 | 313 | 0.47 | +19.1 | -3.5 | -0.5 | +15.1 | 2.8 | 307% |

Entrate, durata, quota vinte e uscite per tipo delle singole compagne non sono rifatte: sono quelle delle prove 329 e 330 (stesse operazioni, parità esatta).

### 1.000 USDT
* A: ordini di moneta 5322, mediana 10 USDT, sotto il minimo 270 (5% del valore); vendite di Bitcoin 613, sotto 100 e quindi non fatte 484.
* B: ordini di moneta 4681, mediana 1 USDT, sotto il minimo 2863 (21% del valore); vendite di Bitcoin 52, sotto 100 e quindi non fatte 0.
* C: ordini di moneta 9723, mediana 6 USDT, sotto il minimo 2938 (8% del valore); vendite di Bitcoin 606, sotto 100 e quindi non fatte 440.

Le monete non comprabili non sono tolte dal conto: si riporta solo la quota. Il cambio del guadagno senza le vendite di Bitcoin è nella tabella dei controlli; dove migliora, è perché resta una scommessa al rialzo scoperta, non un merito.

## Il giorno in cui crolla tutto
I 10 giorni peggiori di ogni versione e base sono in `risultati.json`. Con la base F5:

**A**

| giorno | versione % | base sola % | base ridotta % | compagne % | carico |
|---|---|---|---|---|---|
| 2021-02-13 | -11.5 | -16.2 | -13.0 | +1.5 | 1.00 |
| 2021-01-30 | -9.9 | -13.4 | -11.2 | +1.3 | 0.83 |
| 2021-02-11 | -9.8 | -14.7 | -11.8 | +2.0 | 1.00 |
| 2021-01-06 | -9.0 | -12.8 | -10.6 | +1.6 | 0.83 |
| 2024-03-01 | -7.7 | -10.9 | -9.1 | +1.4 | 0.83 |
| 2022-10-29 | -7.0 | -7.2 | -7.0 | +0.0 | 0.17 |
| 2021-01-05 | -6.6 | -8.1 | -6.5 | -0.1 | 1.00 |
| 2021-01-19 | -5.5 | -5.4 | -4.9 | -0.5 | 0.42 |
| 2021-05-28 | -5.5 | -5.2 | -4.5 | -1.0 | 0.67 |
| 2023-03-29 | -4.8 | -4.8 | -4.8 | +0.0 | 0.00 |

**B**

| giorno | versione % | base sola % | base ridotta % | compagne % | carico |
|---|---|---|---|---|---|
| 2021-01-30 | -13.4 | -13.4 | -13.4 | +0.0 | 0.00 |
| 2021-02-13 | -12.7 | -16.2 | -13.4 | +0.8 | 0.85 |
| 2021-02-11 | -11.2 | -14.7 | -12.2 | +1.1 | 0.85 |
| 2024-03-01 | -10.9 | -10.9 | -10.9 | +0.0 | 0.00 |
| 2021-01-06 | -10.2 | -12.8 | -10.5 | +0.3 | 0.89 |
| 2021-01-05 | -8.1 | -8.1 | -8.1 | +0.0 | 0.00 |
| 2022-10-29 | -7.2 | -7.2 | -7.2 | +0.0 | 0.00 |
| 2024-10-14 | -6.2 | -6.2 | -6.2 | +0.0 | 0.00 |
| 2023-12-22 | -6.2 | -6.2 | -6.2 | +0.0 | 0.00 |
| 2024-03-09 | -6.2 | -6.2 | -6.2 | +0.0 | 0.00 |

**C**

| giorno | versione % | base sola % | base ridotta % | compagne % | carico |
|---|---|---|---|---|---|
| 2021-01-30 | -9.9 | -13.4 | -11.2 | +1.3 | 0.83 |
| 2021-02-13 | -8.0 | -16.2 | -10.2 | +2.2 | 1.85 |
| 2024-03-01 | -7.7 | -10.9 | -9.1 | +1.4 | 0.83 |
| 2022-10-29 | -7.0 | -7.2 | -7.0 | +0.0 | 0.17 |
| 2021-01-05 | -6.6 | -8.1 | -6.5 | -0.1 | 1.00 |
| 2021-01-06 | -6.4 | -12.8 | -8.4 | +2.0 | 1.73 |
| 2021-02-11 | -6.2 | -14.7 | -9.3 | +3.1 | 1.85 |
| 2021-05-28 | -6.0 | -5.2 | -3.5 | -2.5 | 1.62 |
| 2021-02-14 | -5.9 | +0.0 | +0.0 | -5.9 | 1.85 |
| 2021-01-19 | -5.5 | -5.4 | -4.9 | -0.5 | 0.42 |

## Variante migliore e sensibilità
Con la regola scritta nessuna è scelta per il periodo chiuso. La più vicina: C con F5 (guadagno di Sharpe più alto fra le due con 5 sì), poi A con F5. Vicine: con un giorno di ritardo C con F5 scende da +152,3% l'anno e Sharpe 2,42 a +119,7% e 2,15 (sotto la base, +132,5%); A con F5 scende a +135,1% e 2,24. Il guadagno dipende quindi dall'entrare subito.

## Anomalie e limiti
* Su F5 il criterio (d) cade sulla discesa (la base con il 20% di Bitcoin ha −26%); portata alla stessa discesa, la base con Bitcoin rende più di A e B, ma meno di C (149,2% contro 152,3%; corretto dopo la revisione del 30 dicembre: prima c'era scritto «di ogni versione»; con F5 con la tendenza rende meno di A e di C).
* C il 14 febbraio 2021: −5,9% tutto dalle compagne mentre la base è ferma per lo stop. Il rientro alla base ferma paga comunque i passaggi (regola 3); lo stop è quello della base da sola.
* Il 300% è superato di poco (massimo 318%). Il valore è calcolato solo alle 00:00: niente perdite dentro il giorno.
* Il Bitcoin delle compagne non è compensato con quello della base.
* Nessun errore di motore o dati trovato.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
* A con F5 e C con F5 mancano di due criteri (d, e): il proprietario vuole aprire il 2025-2026, e per quale delle due?
* Per il 2025-2026 servono le serie base giornaliere di quel periodo rifatte con lo stesso codice: oggi i file si fermano al 29 dicembre 2024.

## Letture delle regole scelte
Oltre ai dieci punti di «Chiuso prima del calcolo»:
1. (g) e le tabelle: guadagno annuo composto su 52 settimane.
2. 1.000 USDT: monete sommate per giorno d'entrata fra le varianti (e fra le due compagne nella C); minimi del listino in casa; obiettivo del Bitcoin senza l'arrotondamento della 330; spese della copertura a ordine netto.
3. Esposizione: 3 × quota della base più comprate e Bitcoin delle compagne al prezzo delle 00:00.
4. Parità di discesa: sulla discesa settimanale.
5. Il rientro finale dei passaggi pesa sul 29 dicembre 2024.
