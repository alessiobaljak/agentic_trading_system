# Prova 270 sul periodo chiuso (G1, G11, G1N su Bybit e su Binance alla pari)

Regole: sezione finale di `DUECENTOSETTANTESIMA.md` (7416e4c); apertura scritta in `research/vault/aperture.json` (7abd5a0); programma `duecentosettantesima_chiuso.py` (34aba80),
lanciato una sola volta (comando «chiuso»). Risultati: `risultati_duecentosettantesima_chiuso/` (`risultati_chiuso.json`, `giorni_<G1|G11|G1N>_<bybit|binance_mercato>.csv.gz`). Nessun giudizio.

**Scostamento dalle regole, da segnalare:** le regole dicono dal 30 dicembre 2024; il programma ha usato dal **31 dicembre 2024** (`dal = GIORNO_INIZIO_CHIUSO + 1`, con
`GIORNO_INIZIO_CHIUSO` già il 30 dicembre: errore mio nel passo 1, non visto perché il passo 1 non toccava quel ramo). Manca un solo giorno (il 30 dicembre); il 31 dicembre 2024
compare come «anno 2024» nelle tabelle degli anni (un giorno). Non rilanciato, come chiesto.

Ultimo giorno usato: **17 dicembre 2026** (giorno 20804). 717 giorni (31 dicembre 2024 - 17 dicembre 2026), 300%, tutto a mercato, senza stop; Binance rifatta con lo stesso codice
sul pannello aperto, partenza continua dallo sviluppo per entrambe. Monete in media = monete con posizione al giorno; l'universo di Bybit è in media 99,7 monete per lunedì.

| | guadagno l'anno composto | l'anno (somma) | composto totale | Sharpe 365 | discesa a fine giorno | 2025 | 2026 | monete in media |
|---|---|---|---|---|---|---|---|---|
| G1 Bybit | +22,3% | +28,5% | +48,6% | 0,70 | -39,5% | +109,2% | -28,1% | 53,0 |
| G1 Binance (mercato) | +102,0% | +77,1% | +298,1% | 2,10 | -30,8% | +151,0% | +57,4% | |
| G11 Bybit | +4,6% | +12,8% | +9,1% | 0,31 | -52,0% | +78,5% | -37,9% | 52,6 |
| G11 Binance (mercato) | +98,1% | +75,7% | +283,1% | 1,99 | -31,3% | +142,1% | +58,1% | |
| G1N Bybit | +16,6% | +21,6% | +35,1% | 0,61 | -31,2% | +77,6% | -22,9% | 53,0 |
| G1N Binance (mercato) | +74,5% | +61,6% | +198,6% | 1,79 | -33,0% | +107,0% | +43,2% | |

(2026 fino al 17 dicembre; il giorno 31 dicembre 2024: G1 Bybit -1,2%, Binance +0,8%.)

Correlazione giornaliera e miscela metà e metà (un conto per borsa):
* G1: correlazione 0,55; miscela +59,9% l'anno, Sharpe 1,54, discesa -26,9%; 2025 +132,4%, 2026 +8,5%.
* G11: correlazione 0,59; miscela +46,3%, Sharpe 1,25, discesa -36,7%; 2025 +110,7%, 2026 +0,9%.
* G1N: correlazione 0,53; miscela +44,7%, Sharpe 1,37, discesa -22,8%; 2025 +93,9%, 2026 +6,9%.

Le basi già calcolate di G1 su Binance (G1 a limite e con lo stop del conto vero), sui 706 giorni dal 1° gennaio 2025: `giorni_chiuso_G1_senza_regola.csv.gz` e `strategia_G1.csv.gz`
sono la stessa serie: +116,4% l'anno composto, Sharpe 2,28, discesa -30,0%, 2025 +163,7%, 2026 +67,7%, correlazione con G1 Bybit 0,56.

### Letture scelte
Partenza continua dallo sviluppo (approvata); ultimo giorno dal LEGGIMI di Bybit; il codice è quello della 270 senza cambiamenti dei parametri.
