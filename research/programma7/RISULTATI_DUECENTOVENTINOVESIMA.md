# Prova 229 (SE): il selettore fra G1, G11, G1 neutra e F5 — risultati

Regole `DUECENTOVENTINOVESIMA.md` (commit d01646a; verifica e calcolo di strategy-researcher). Codice `duecentoventinovesima.py` e `duecentoventinovesima_chiuso.py` (commit 28f88da). Registro delle varianti `research/trials/duecentoventinovesima.csv`.

### Riepilogo

Sviluppo (4 gennaio 2021 - 31 dicembre 2024): **nessuna variante è promettente**; A, B e C passano 1 punto su 5 (anni negativi). Periodo chiuso (1° gennaio 2025 - 14 dicembre 2026, 713 giorni): **nessuna variante regge** (composto sotto F5 da sola e sotto le quattro a quote fisse). Nessun ritocco. Il giudizio di credibilità non è mio.

### La prova come è scritta e scala di tempo

Decisione ogni giorno alle 00:00 UTC, valida per il giorno; i primi 365 giorni si tiene F5. A: terzili di distacco e velocità sui 365 giorni prima (distacco alto G11, altrimenti velocità alta G1, velocità bassa F5, altrimenti resta; G1 neutra se il Bitcoin perde più del 15% in 7 giorni). B: ridge (alfa 10) stimata ogni primo del mese. C: alberi (profondità 3, 200, passo 0,05, seme 229). Spese del cambio 0,07% x somma dei pesi spostati. Serie portate a settimane da lunedì a domenica (somma dei giorni).

### Implementazione

`research/programma7/duecentoventinovesima.py`, `duecentoventinovesima_chiuso.py`; risultati in `risultati_duecentoventinovesima/`. Controllo di parità (208 settimane, media assoluta in punti, soglia 0,10): F5 0,0155 (contro `risultati_controllo_parita`), G1 0,0216, G11 0,0312, G1 neutra 0,0208: ok. La F5 giornaliera somma al conto di `terza.conto` entro 1e-9.

### Varianti provate

6 calcoli (A, B, C e le tre con spese doppie, solo sensibilità) più 3 righe di esito; il primo avvio si era interrotto per un errore di indici nel controllo interno (corretto) e il secondo si era fermato alla parità col vecchio file di F5 (regole poi ricommittate). Periodo chiuso: 3 righe `vault_`.

### Risultati, periodo di sviluppo (1458 giorni)

| | Sharpe | annuo | discesa | anni negativi | cambi | spese cambi (punti/anno) | esame | probabilità | t robusto | percentile caso (p95) | punti su 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 | 2.03 | +62.6% | -26.9% | 0 | | | | | | | |
| G1 | 1.84 | +54.5% | -28.8% | 0 | | | | | | | |
| G11 | 2.01 | +63.9% | -28.5% | 0 | | | | | | | |
| G1N | 1.93 | +55.1% | -23.1% | 0 | | | | | | | |
| quote_fisse | 2.11 | +59.0% | -25.7% | 0 | | | | | | | |
| perfetta | 7.28 | +258.6% | -3.4% | 0 | | | | | | | |
| A | 1.71 | +55.5% | -39.9% | 0 | 248 | 4.31 | NON PROMETTENTE: | 0.33 | 2.81 | 42 (1.94) | 1 |
| B | 1.62 | +49.8% | -26.9% | 0 | 116 | 2.11 | NON PROMETTENTE: | 0.27 | 2.57 | 11 (2.05) | 1 |
| C | 1.75 | +53.9% | -28.9% | 0 | 288 | 4.69 | NON PROMETTENTE: | 0.35 | 2.87 | 60 (1.96) | 1 |

Quota di giorni (F5 / G1 / G11 / G1 neutra): A 48% / 20% / 31% / 2%; B 59% / 2% / 33% / 6%; C 53% / 12% / 29% / 6%.
Sharpe con spese doppie: A 1.58, B 1.88, C 1.72.
Quanto della distanza fra quote fisse e scelta perfetta si recupera (rendimento annuo; Sharpe): A -1.8%; -7.6%; B -4.6%; -9.5%; C -2.6%; -6.8% (negativo: sotto le quote fisse).
Composto per anno: A 2021 +209.2%, 2022 +53.6%, 2023 -0.3%, 2024 +57.0%; B 2021 +209.2%, 2022 +19.3%, 2023 +4.1%, 2024 +57.7%; C 2021 +209.2%, 2022 +35.3%, 2023 +3.6%, 2024 +64.2%.
Punti (1 esame, 2 Sharpe +0,10 sopra F5 e quote fisse, 3 discesa non più profonda di F5, 4 anni negativi, 5 sopra il 95° del caso): tutte e tre solo il 4.

Terzili di A (rendimento medio giornaliero, punti per mille):

```
  misura terzile  giorni   F5   G1  G11  G1N migliore
distacco   basso     349 1.26 1.17 1.13 1.16       F5
distacco   medio     371 1.17 0.92 0.85 0.76       F5
distacco    alto     373 1.10 0.89 0.90 0.73       F5
velocita   basso     333 1.08 0.74 0.35 0.93       F5
velocita   medio     386 1.35 1.47 1.81 1.05      G11
velocita    alto     374 1.08 0.72 0.61 0.65       F5
```
Il perché non regge: con distacco alto G11 non è migliore (F5 meglio in 5 terzili su 6); G11 vince solo con velocità media.

### Risultati, periodo chiuso (dal 1° gennaio 2025 al 14 dicembre 2026, 713 giorni, conti sui giorni; Sharpe su 365)

| | composto | discesa | Sharpe | cambi | spese cambi (punti/anno) |
|---|---|---|---|---|---|
| F5 | +160.9% | -21.0% | 1.93 | | |
| G1 | +169.7% | -20.9% | 2.19 | | |
| G11 | +168.4% | -20.0% | 2.11 | | |
| G1N | +122.7% | -22.4% | 1.90 | | |
| quote_fisse | +157.1% | -20.0% | 2.20 | | |
| perfetta | +10314.6% | -6.9% | 9.66 | | |
| A | +133.6% | -24.0% | 1.81 | 161 | 6.66 |
| B | +106.4% | -26.3% | 1.52 | 51 | 1.30 |
| C | +98.7% | -18.6% | 1.48 | 176 | 5.17 |

Criterio delle regole (composto almeno F5 e quote fisse; discesa entro 1,5 volte quella dello sviluppo, sui giorni): A: composto>=F5 False, >=quote fisse False, discesa True (sviluppo -40.4%) -> regge False; B: composto>=F5 False, >=quote fisse False, discesa True (sviluppo -27.5%) -> regge False; C: composto>=F5 False, >=quote fisse False, discesa True (sviluppo -29.6%) -> regge False.
Quota di giorni (F5 / G1 / G11 / G1N): A 47% / 21% / 31% / 2%; B 57% / 23% / 11% / 8%; C 44% / 22% / 18% / 16%. Le scelte fino al 31 dicembre 2024 coincidono con quelle dello sviluppo (0 differenze per A, B, C).

Ultimi 10 giorni (5-14 dicembre 2026): rendimento composto A +0.4%, B -0.8%, C +1.5%; F5 +2.9%, G1 -1.6%, G11 -0.3%, G1 neutra -0.7%.

| giorno | F5 | G1 | G11 | G1N | A sceglie | A | B sceglie | B | C sceglie | C |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-05 | +2.49% | +2.82% | +4.07% | +2.84% | G1N | +2.77% | G11 | +4.02% | F5 | +2.49% |
| 2026-12-06 | +0.53% | -1.46% | -2.17% | -1.16% | G1N | -1.16% | G11 | -2.17% | F5 | +0.53% |
| 2026-12-07 | -2.15% | -2.02% | -1.96% | -1.98% | G1N | -1.98% | G11 | -1.96% | F5 | -2.15% |
| 2026-12-08 | -0.54% | -1.75% | -2.04% | -1.75% | G1N | -1.75% | G11 | -2.04% | F5 | -0.54% |
| 2026-12-09 | -0.43% | -0.34% | +0.38% | -0.35% | G1N | -0.35% | G11 | +0.38% | G11 | +0.29% |
| 2026-12-10 | +0.82% | +0.20% | +0.04% | +0.62% | F5 | +0.76% | G11 | +0.04% | G11 | +0.04% |
| 2026-12-11 | +3.07% | +1.72% | +0.64% | +1.60% | F5 | +3.07% | G1N | +1.58% | G11 | +0.64% |
| 2026-12-12 | -0.62% | -1.79% | -1.59% | -1.75% | F5 | -0.62% | G1N | -1.75% | G11 | -1.59% |
| 2026-12-13 | -0.82% | +0.27% | +0.86% | +0.21% | F5 | -0.82% | G1N | +0.21% | G11 | +0.86% |
| 2026-12-14 | +0.62% | +0.89% | +1.63% | +1.10% | F5 | +0.62% | G1N | +1.10% | G1N | +1.00% |

(Il rendimento della variante nei giorni di cambio comprende la spesa del cambio.)

### Variante migliore e sensibilità

Nessuna variante batte F5 da sola né le quote fisse in nessuno dei due periodi. Fra le tre, C ha lo Sharpe più alto nello sviluppo (1,75), A il composto più alto nel chiuso (+133,6%). Le differenze fra A, B e C sono piccole rispetto al rumore (percentili del caso 42, 11, 60).

### Anomalie e possibili errori di motore o dati

Nessuna. Il file di F5 delle regole era precedente alla correzione di parità: sostituito dalle regole con `risultati_controllo_parita` (commit d01646a). L'esame conta le tre varianti nelle famiglie per correlazione, come la prova 228 (N non cresce se si fondono con F5).

### Varianti non previste che proporrei (non eseguite)

Nessuna.

### Domande aperte

Nessuna.

### Chiuso prima del calcolo (letture accettate dalla sessione principale)

1. Settimana = somma dei netti giornalieri (come `prima.per_settimana`).
2. La serie di A, B, C comprende anche i primi 365 giorni con F5 tenuta; numeri dal giorno 365 in poi in `risultati.json` (`base_dal_giorno_365`), solo da mostrare.
3. F5 giornaliera: rendimento «compra e tieni» dal lunedì (somma settimanale esatta); spese nel lunedì; pesi nominali del lunedì per le spese di cambio.
4. A: la «strategia del giorno prima» è lo stato della regola; la G1 neutra è un'uscita che non cambia la memoria. Terzile alto = sopra il taglio dei 2/3, basso = sotto 1/3, tagli sui 365 giorni prima.
5. B e C: «andamento proprio» = quello della strategia stessa (5 e 20 giorni, composto) più le 8 misure del mercato; con spese doppie anche la soglia di cambio raddoppia.
6. Recupero della distanza = (variante - quote fisse)/(perfetta - quote fisse), su rendimento annuo e su Sharpe.
7. Periodo chiuso: composto e discesa sui giorni; nello sviluppo salvata anche la discesa giornaliera per il tetto di 1,5 volte.
8. L'esame conta le tre varianti nelle famiglie per correlazione, come la 228.
9. Gli ultimi due giorni dello sviluppo (30 e 31 dicembre 2024) stanno in una settimana incompleta: nei file giornalieri, non nei settimanali.
