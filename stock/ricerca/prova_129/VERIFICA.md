# Prova 129: verifica dei dati e dei conti

Comando: `PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_129.verifiche_prova129`. **17 controlli superati su 17**
(`risultati/verifiche.json`). Sono controlli di chi ha eseguito la prova: non sostituiscono la revisione di backtest-auditor.

| Controllo | Esito |
|---|---|
| Niente dopo il 31/12/2024; periodo chiuso non aperto | sì |
| Nessuna colonna di rendimenti futuri salvata | sì |
| Completezza: 20 giorni a caso riscaricati (10 di acquisti, 10 di vendite) | 20 identici |
| Copertura continua di acquisti e vendite dal 28/7/2003 | buco più lungo: 1 giorno di borsa |
| SPY e SSO senza buchi (7/2006-2024); SSO coerente con due volte lo SPY | sì; scarto massimo 6,6% il 13/10/2008 |
| Società che comprano, che vendono e rango rifatti a forza bruta su 25 giorni a caso | 0 diversi |
| Nessuno sguardo avanti: senza i depositi dopo il 2018-12-31, 2020-03-13, 2022-05-13 il segnale precedente non cambia | sì |
| Ordine sempre il giorno di borsa dopo la decisione (949 settimane) | sì |
| Senza mai quota «di più» il conto è lo SPY | scarto massimo 2e-16 |
| Quadratura a mano di 6 casi veri | scarto massimo 8e-17 |
| Registro: tutte le varianti, nessun errore | 50 righe |

## Quadratura a mano (dettaglio in `risultati/quadratura_casi.txt`)

| Caso | Decisione | Società / rango | Rendimento a mano | Nel file | SPY |
|---|---|---|---|---|---|
| V1, 16/3/2020, entrata al 150% | 13/3 | 1391 / 95,0 | -11,198% | -11,198% | -10,942% |
| V1, 23/3/2020, debito su 3 giorni (interessi 0,0302%) | 20/3 | 1568 / 100,0 | -3,870% | -3,870% | -2,557% |
| V3, 10/12/2018, da SPY a SSO (costo 0,072%) | 7/12 | 1249 / 83,0 | +0,328% | +0,328% | +0,190% |
| V2, 24/12/2018, entrata al 200% | 21/12 | 1403 / 93,1 | -4,615% | -4,615% | -2,642% |
| V6, 1/8/2016, discesa al 50% | 29/7 | 1160 / 16,3 | -0,036% | -0,036% | -0,083% |
| V1, 20/7/2020, ritorno al 100% | 17/7 | 1212 / 76,4 | +0,724% | +0,724% | +0,808% |

La quadratura parte dai prezzi Yahoo (apertura, chiusura, rettificata), dalle righe di OpenInsider e dal tasso dei buoni del Tesoro; i pesi
della sera prima vengono dal motore della prova.
