# Prova 327: comprare le società andate male prima dell'assemblea annuale

Calcolata il 1° gennaio 2027. Solo dati fino al 31 dicembre 2024.

## Riepilogo
**La lettura non passa. Esame intero: no.** La versione fissata (V1) perde lo 0,78% l'anno contro il +14,41% dello SPY. La V2 (con lo SPY sotto) rende l'11,42% l'anno, meno dello SPY, con una discesa un poco peggiore.

## Controlli dei dati (fatti prima dei rendimenti)
- **Data dell'assemblea**: 49 giuste su 50 casi presi a caso (seme 327), lette nel documento; soglia 45. Elenco in `controllo50.csv`. L'errore (Medtronic 2017, presa la data di spedizione) è stato corretto: cambiano 4 casi su 3.523.
- **Filtro dei 12 mesi**: le barre partono il 4 gennaio 2016; il filtro si calcola dal gennaio 2017 (primo acquisto 6 gennaio 2017). Il 2016 non ha operazioni.
- **Avvisi**: 3.523 passano il filtro, tutti scaricati; 3.389 con una data buona (96%), 134 saltati.

| Anno | Avvisi nell'indice (tutte le società) | Passano il filtro | Data buona | Saltati | di cui due date | fuori 20-70 giorni | non trovata | straordinaria |
|---|---|---|---|---|---|---|---|---|
| 2016 | 5.336 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2017 | 5.425 | 433 | 422 | 11 | 7 | 3 | 0 | 1 |
| 2018 | 5.876 | 430 | 421 | 9 | 6 | 1 | 0 | 2 |
| 2019 | 5.137 | 458 | 444 | 14 | 10 | 0 | 2 | 2 |
| 2020 | 5.257 | 437 | 412 | 25 | 12 | 3 | 4 | 6 |
| 2021 | 5.263 | 434 | 415 | 19 | 14 | 2 | 1 | 2 |
| 2022 | 5.836 | 411 | 397 | 14 | 9 | 1 | 1 | 3 |
| 2023 | 6.312 | 470 | 445 | 25 | 14 | 3 | 2 | 6 |
| 2024 | 5.707 | 450 | 433 | 17 | 11 | 4 | 1 | 1 |

- Come si riducono gli avvisi: 25.065 di società fuori dalle 1.500, 11.594 senza serie di prezzi collegata, 6.888 non fra i peggiori, 1.586 di fondi, 1.267 del 2016, 226 di titoli senza 12 mesi (`conteggi_filtro.csv`).
- Aste di chiusura: 1.827 usate in V1, 16 mancanti (usata la chiusura). Salti di prezzo anomali nelle posizioni: nessuno.
- Rettifiche: usato l'elenco completato alle 05:50 del 1° gennaio; nessun rendimento era stato calcolato con quello vecchio.
- Il conto torna: titoli +5.012 $, IWM venduto circa -4.352 $, spese -2.091 $, interessi +739 $, finale 9.318 $.

## La prova come è scritta
`REGOLE.md`. Letture in `AMBIGUITA.md`.

## Implementazione
`comune.py` (prezzi, universo, filtro), `scarica.py` (indice e avvisi), `estrai.py` (data), `controllo50.py`, `aste.py`, `conto.py`. Dati in `dati/p327/` (61 MB). Non salvati in git.

## Versioni provate
Due: V1 (fissata) e V2. Registro: `varianti.csv` (comprese le righe di sola informazione e il segnale rimescolato).

## Risultati (2016-2024, 10.000 $)
| | Operazioni | L'anno | Discesa più grande | Sharpe (252) | Spese (con prestito e debito) | Conto finale |
|---|---|---|---|---|---|---|
| V1 | 914 | -0,78% | -28,0% | -0,01 | 2.091 $ | 9.318 $ |
| V2 | 914 | +11,42% | -34,8% | 0,65 | 4.618 $ | 26.423 $ |
| SPY | | +14,41% | -33,7% | 0,84 | | 33.525 $ |

| Condizione scritta prima | V1 | V2 |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | no (rende meno) | no (rende meno, discesa peggiore) |
| 2. Probabilità che lo Sharpe batta lo SPY (0,80) | 0,002 | 0,269 |
| 2. Probabilità della differenza, con lo sconto (0,80) | 0,004 | 0,056 |
| 3. Rimescolato: giri che passano il criterio (massimo 5 su 100) | 0 su 200 | |
| 4. t robusto (3) | -0,60 | 1,85 |
| 4. Probabilità dell'esame, con lo sconto (0,80) | 0,09 | 0,799 |
| 4. Anni in perdita oltre gli interessi (0) | 7 | 2 |

Con i giorni efficaci mai sopra i giorni veri (2.264): t -0,55 e 1,65; probabilità sopra lo SPY 0,003 e 0,291. L'esito non cambia.
Anni in perdita col guadagno composto: gli stessi (V1: 2016, 2017, 2018, 2019, 2022, 2023, 2024; V2: 2018, 2022). Il 2016 della V1 è solo contanti (zero oltre gli interessi).
Solo 2017-2024 (informazione): V1 -0,92% l'anno, V2 11,16% contro 14,72% dello SPY; esito uguale.

### Per anno
| Anno | V1 conto | V1 oltre interessi | V2 conto | V2 oltre interessi | SPY | Acquisti V1 |
|---|---|---|---|---|---|---|
| 2016 | +0,3% | 0,0% | +13,6% | +13,2% | +12,0% | 0 |
| 2017 | -9,1% | -10,0% | +13,8% | +12,8% | +21,7% | 113 |
| 2018 | -3,3% | -5,3% | -8,7% | -10,6% | -4,6% | 114 |
| 2019 | -10,8% | -12,8% | +20,8% | +18,8% | +31,2% | 127 |
| 2020 | +35,9% | +35,6% | +32,8% | +32,5% | +18,3% | 111 |
| 2021 | +1,7% | +1,7% | +27,8% | +27,8% | +28,7% | 116 |
| 2022 | -8,9% | -10,9% | -23,9% | -25,9% | -18,2% | 104 |
| 2023 | -3,2% | -8,3% | +20,4% | +15,2% | +26,2% | 112 |
| 2024 | -3,0% | -8,1% | +19,1% | +14,0% | +24,9% | 117 |

### Operazioni
- Per operazione, in media: titolo +1,81%, IWM sugli stessi giorni +1,15%, differenza +0,66%; differenza mediana -0,24%. Il conto a mente supponeva 1,5% netto.
- La media della differenza viene dal 2020 (+6,7%) e dal 2021 (+2,5%); nel 2017 e 2019 è sotto -1%.
- Casi 3.389, aperti 914: 2.410 persi per mancanza di posto (affollamento di primavera), 37 per la regola del calo forte di IWM, 20 per il tetto del 200% e 7 per azioni intere.
- Posti occupati in media 10,9 su 20; comprato medio 51%, venduto medio 51%.

## Sensibilità (sola informazione)
| L'anno | V1 | V2 |
|---|---|---|
| Prestito zero | +0,44% | +12,40% |
| Prestito cinque volte (15%) | -6,95% | +8,45% |
| Debito compensato dal ricavato | -0,79% | +13,36% |
| Aste senza scarto | -0,25% | +11,80% |
| Chiusure giornaliere al posto delle aste | -0,74% | +11,42% |

Nessuna cambia l'esito. Il conto senza i titoli difficili da prestare non si applica: si vende solo IWM.

**Date spostate** (200 giri): rendimento l'anno mediano -2,71%, dal -7,05% al +1,51% (dal 5° al 95° valore su cento). La V1 vera a chiusure (-0,74%) sta sopra 167 giri su 200. Avvertenza: le date spostate si affollano meno e fanno più operazioni (1.248 contro 914 circa), quindi il confronto non isola del tutto l'effetto assemblea.

## Anomalie e possibili errori
- Fra un ribilanciamento mensile e l'altro comprato più venduto è arrivato al 214% (venduto fino al 105% del conto). All'apertura resta al 200%. Nessuna chiusura forzata.
- `prova_309/dati.py` applica le rettifiche solo alla prima serie di ogni simbolo; qui si applicano a tutte (`comune.py`). Lo strumento comune non è stato toccato.
- I giorni efficaci dell'esame superano i giorni veri (difetto già noto).

## Non verificato
- Che IWM oggi sia vendibile allo scoperto su Alpaca (l'elenco dei titoli in casa non ha i fondi di quella borsa).
- Le aste sono quelle dei dati di Alpaca; lo scarto d'asta non è stato misurato sul conto demo.
- Quante società vere si perdono fra gli 11.594 avvisi senza serie (in gran parte non quotate).
- La data è stata controllata sulle date accettate, non sui casi saltati.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-18), scritte prima dei rendimenti.
