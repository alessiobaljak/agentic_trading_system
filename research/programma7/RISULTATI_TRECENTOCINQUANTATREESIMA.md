# Prova 353: il tasso dei prestiti in dollari digitali come misura della leva (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. La principale (A, venduto quando il tasso è alto) perde; B perde; C è positiva ma ha un anno in perdita, non arriva ai due voti minimi e fa peggio del comprato sempre.
Il 2025-2026 non è stato guardato. Nessun minuto riletto né scaricato: serve solo se una versione passa.

| versione | netto | t robusto (da 3) | probabilità (da 0,80) | ogni anno positivo | netto positivo | esito |
|---|---|---|---|---|---|---|
| A | -59.1% | -1.18 | 0.121 | no | no | NON PROMETTENTE: netto non positivo; anni non positivi 2021,2023,2024; t robusto -1.18 sotto 3; probabilita' che non sia fortuna 0.12 sotto 0,80 |
| B | -68.7% | -0.78 | 0.219 | no | no | NON PROMETTENTE: netto non positivo; anni non positivi 2022,2024; t robusto -0.78 sotto 3; probabilita' che non sia fortuna 0.22 sotto 0,80 |
| C | +24.8% | 0.73 | 0.764 | no | sì | NON PROMETTENTE: anni non positivi 2022; t robusto 0.73 sotto 3; probabilita' che non sia fortuna 0.76 sotto 0,80 |

## La prova come è scritta
`TRECENTOCINQUANTATREESIMA.md`, compreso «Chiuso prima del calcolo» (impronta al momento del calcolo: c372759a). Bitcoin ed Ether, 50% del conto ciascuno, decisione il lunedì alle 01:00 a mercato, commissione 0,05% e scarto 0,01% per lato, funding vero.
A: venduto quando il tasso è alto. B: anche comprato quando è basso. C: comprato quando non è alto.

## Implementazione
`research/programma7/trecentocinquantatreesima.py` (non salvato in git: niente commit). Risultati in `research/programma7/risultati_trecentocinquantatreesima/` (`riassunto.json`, `settimane.csv`, `giorni.csv`, `operazioni.csv`).
Seme 353.

## Versioni provate
Tre (A, B, C), una riga ciascuna in `research/trials/trecentocinquantatreesima.csv`. Comprato sempre, solo USDC ed estrazioni sono controlli, non versioni.

## Controlli sul calcolo
- Conteggi uguali alle regole: settimane alte 18, 9, 29, 14; basse 14, 21, 1, 14; entrate in «alto» 4, 2, 6, 6 per moneta. **Pochi casi in tutti gli anni** (meno di 30 operazioni).
- Stato rifatto con i tassi tagliati a ogni lunedì: nessuna differenza. Segnale sempre calcolabile, nessuna ora e nessun giorno di funding mancanti.
- Lordo rifatto a parte in modo semplice (da apertura a apertura, senza spese): A -71,0% contro -69,2%, B -76,8% contro -73,7%, C +62,4% contro +68,3%, comprato sempre +252,6% contro +259,9%.
- `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 passati.

## Risultati per versione e per anno
Percentuali sul conto. Spese e funding per anno sono la somma dei pesi giornalieri sul conto; funding con segno meno = incassato. Vincite e perdite in percentuale del conto all'entrata. Un'operazione sta nell'anno in cui è entrata.

### A (principale)

| anno | netto composto | somma settimane | lordo | spese | funding pagato | spese / funding in USDT | discesa | entrate | durata giorni | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-2024 | -59.1% | -67.3% | -69.2% | +2.4% | -30.1% | 15 / -210 | -59.1% | 36 | 27.2 | 52.8% | +2.7% | -7.3% |
| 2021 | -44.6% | -48.7% | -54.0% | +0.6% | -18.8% | 5 / -147 | -44.6% | 8 | 31.5 | 37.5% | +1.7% | -11.2% |
| 2022 | +15.1% | +17.3% | +15.0% | +0.3% | -0.3% | 2 / -2 | -14.5% | 4 | 31.5 | 100.0% | +3.6% | - |
| 2023 | -10.4% | -6.4% | -14.8% | +0.7% | -5.8% | 4 / -34 | -29.5% | 12 | 35.0 | 58.3% | +3.1% | -5.8% |
| 2024 | -28.5% | -29.4% | -31.6% | +0.8% | -5.2% | 4 / -28 | -36.6% | 12 | 15.2 | 41.7% | +2.0% | -5.5% |

Sharpe -0.51 su 52 settimane, -0.44 su 365 giorni. Discesa ai prezzi peggiori -59.5%. Senza i cinque giorni migliori -77.9%. Fuori dall'esame (1-3 gennaio 2021, 30-31 dicembre 2024) +0.0%. Spesa media per operazione +0.1% del conto. Uscite: {'cambio di segnale': 36}. Tre operazioni peggiori: -17.7%, -16.1%, -15.3%. Ritocchi saltati perché sotto il minimo: 36; somma delle posizioni dopo un ordine fino al 106% del conto.

### B

| anno | netto composto | somma settimane | lordo | spese | funding pagato | spese / funding in USDT | discesa | entrate | durata giorni | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-2024 | -68.7% | -71.7% | -73.7% | +4.6% | -21.6% | 31 / -138 | -81.8% | 76 | 22.1 | 57.9% | +3.8% | -7.4% |
| 2021 | -10.7% | +4.6% | -20.6% | +1.4% | -12.8% | 16 / -107 | -51.5% | 22 | 20.4 | 59.1% | +5.3% | -7.3% |
| 2022 | -54.5% | -63.8% | -53.8% | +1.1% | +0.4% | 6 / 5 | -66.5% | 18 | 23.3 | 55.6% | +2.6% | -10.9% |
| 2023 | -2.4% | +2.2% | -6.9% | +0.8% | -5.5% | 3 / -22 | -24.8% | 14 | 31.0 | 64.3% | +3.3% | -5.6% |
| 2024 | -21.2% | -14.6% | -23.1% | +1.3% | -3.7% | 6 / -13 | -39.3% | 22 | 17.2 | 54.5% | +3.5% | -5.7% |

Sharpe -0.38 su 52 settimane, -0.32 su 365 giorni. Discesa ai prezzi peggiori -81.9%. Senza i cinque giorni migliori -84.2%. Fuori dall'esame (1-3 gennaio 2021, 30-31 dicembre 2024) +0.0%. Spesa media per operazione +0.1% del conto. Uscite: {'cambio di segnale': 74, 'cambio di lato': 2}. Tre operazioni peggiori: -24.3%, -17.8%, -17.2%. Ritocchi saltati perché sotto il minimo: 66; somma delle posizioni dopo un ordine fino al 108% del conto.

### C

| anno | netto composto | somma settimane | lordo | spese | funding pagato | spese / funding in USDT | discesa | entrate | durata giorni | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-2024 | +24.8% | +79.4% | +68.3% | +2.2% | +27.9% | 25 / 377 | -78.9% | 36 | 53.7 | 61.1% | +9.2% | -9.1% |
| 2021 | +18.2% | +42.0% | +39.4% | +0.5% | +16.2% | 7 / 241 | -51.8% | 8 | 82.2 | 37.5% | +23.4% | -8.6% |
| 2022 | -56.1% | -66.3% | -55.0% | +0.3% | +2.3% | 2 / 20 | -64.3% | 4 | 115.5 | 50.0% | +17.4% | -27.1% |
| 2023 | +94.2% | +71.9% | +100.2% | +0.6% | +2.4% | 5 / 18 | -16.7% | 10 | 28.0 | 80.0% | +5.1% | -1.2% |
| 2024 | +23.9% | +31.8% | +33.9% | +0.8% | +7.0% | 11 / 98 | -33.8% | 14 | 38.0 | 64.3% | +6.2% | -5.7% |

Sharpe 0.37 su 52 settimane, 0.38 su 365 giorni. Discesa ai prezzi peggiori -80.7%. Senza i cinque giorni migliori -35.4%. Fuori dall'esame (1-3 gennaio 2021, 30-31 dicembre 2024) +0.3%. Spesa media per operazione +0.1% del conto. Uscite: {'cambio di segnale': 34, 'fine periodo': 2}. Tre operazioni peggiori: -28.8%, -25.5%, -15.9%. Ritocchi saltati perché sotto il minimo: 116; somma delle posizioni dopo un ordine fino al 103% del conto.

### Comprato sempre (riferimento)

| anno | netto composto | somma settimane | lordo | spese | funding pagato | spese / funding in USDT | discesa | entrate | durata giorni | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021-2024 | +105.6% | +151.4% | +259.9% | +0.3% | +56.1% | 5 / 875 | -76.2% | 2 | 1456.0 | 100.0% | +52.8% | - |
| 2021 | +81.7% | +95.2% | +153.3% | +0.2% | +33.4% | 2 / 536 | -51.1% | 2 | 1456.0 | 100.0% | +52.8% | - |
| 2022 | -64.9% | -84.5% | -64.0% | +0.0% | +2.4% | 0 / 32 | -67.7% | 0 | - | - | - | - |
| 2023 | +102.2% | +80.1% | +119.2% | +0.0% | +8.1% | 0 / 85 | -23.3% | 0 | - | - | - | - |
| 2024 | +59.3% | +60.6% | +80.1% | +0.1% | +12.2% | 2 / 222 | -38.5% | 0 | - | - | - | - |

Sharpe 0.61 su 52 settimane, 0.60 su 365 giorni. Discesa ai prezzi peggiori -78.2%. Senza i cinque giorni migliori +4.1%. Fuori dall'esame (1-3 gennaio 2021, 30-31 dicembre 2024) +0.3%. Spesa media per operazione +0.3% del conto. Uscite: {'fine periodo': 2}. Tre operazioni peggiori: +31.1%, +74.4%. Ritocchi saltati perché sotto il minimo: 212; somma delle posizioni dopo un ordine fino al 103% del conto.

## Controlli scritti prima (informano, non bloccano)

### 200 estrazioni (stati dei lunedì ruotati)
| versione | netto vero | estrazioni con netto almeno uguale | netto delle estrazioni (5%, metà, 95%) | t vero | estrazioni con t almeno uguale | t delle estrazioni (5%, metà, 95%) |
|---|---|---|---|---|---|---|
| A | -59.1% | 55.5% | -82.9%, -56.8%, +1.3% | -1.18 | 66.5% | -2.07, -0.81, 0.36 |
| B | -68.7% | 70.5% | -90.3%, -44.9%, +72.1% | -0.78 | 68.5% | -1.81, -0.10, 1.06 |
| C | +24.8% | 62.0% | -44.5%, +50.3%, +246.5% | 0.73 | 63.0% | -0.05, 0.92, 1.75 |

In tutte e tre le versioni più di metà delle estrazioni a caso fa almeno quanto il segnale vero.

### C contro il comprato sempre
C: netto +24.8%, Sharpe settimanale 0.37. Comprato sempre: +105.6%, 0.61. C non fa meglio.

### Solo USDC
| versione | netto | t robusto | probabilità | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| A | -73.6% | -1.89 | 0.031 | -44.6% | +4.7% | -30.2% | -34.8% |
| B | -80.5% | -1.23 | 0.111 | -31.1% | -41.6% | -29.5% | -31.4% |
| C | -21.3% | 0.31 | 0.621 | +18.2% | -60.5% | +60.6% | +4.9% |

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni e il controllo con solo USDC; nessun altro calcolo. Aggiungere il comprato a tasso basso (B) non migliora A. Con solo USDC le tre versioni fanno peggio.

## Anomalie e possibili errori
- Nessun errore trovato nei dati o negli strumenti.
- I ritocchi sotto il minimo (50 USDT su Bitcoin, 20 su Ether) si saltano: per questo la somma delle posizioni può restare poco sopra il 100%.
- La liquidazione non è simulata; il conto non va mai a zero, nemmeno ai prezzi peggiori.
- L'esame conta 208 settimane meno quelle ferme prima della prima operazione, e le settimane efficaci dipendono dal legame fra settimane (A: 276).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
I nove punti di «Chiuso prima del calcolo». In più: all'ordine del lunedì il valore del conto è calcolato all'apertura delle 01:00, prima delle spese; prima le chiusure, poi le riduzioni e le aperture. Ritardo di un'ora e conto severo non erano fra i controlli scritti e non sono stati fatti.

## Fatti per la scheda
- I tassi di `lettori.tassi_ethereum()` non hanno giorni mancanti dentro ogni serie; Compound in USDT parte dal 16 aprile 2020, Aave versione 2 da dicembre 2020, la versione 3 da gennaio-febbraio 2023.
- Bitcoin ed Ether nel 2021-2024 hanno tutte le ore delle candele e tutti i giorni di funding.
