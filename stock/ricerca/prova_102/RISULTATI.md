# Prova 102: vendi a maggio come rotazione dei settori (2016-2024, 18 dicembre 2026)
**Cosa può sbagliare**: solo 9 anni e 9 stagioni; i settori Alpaca `_all` cominciano il 4/1/2016 (si entra a gennaio 2016 pagando i costi, la prima stagione è parziale); V4 letta 50% lungo e 50% corto senza leva; pesi dei settori uguali solo al cambio, poi liberi; l'esame sulle varianti vicine (N = 9) è una mia lettura (6 + le famiglie 20, 85, 86).
**Esito: NON promettente.** Nessuna variante passa (t robusto da 3, anni positivi, battere lo SPY con 0,80). Sei varianti registrate, nessun errore; regole in `REGOLE.md`, letture in `VERIFICA.md`, codice `prova.py` (commit: HEAD, codice non ancora committato), test `test_prova102_regole.py` (5 verdi), registro `varianti.csv`.
SPY tenuto 2016-2024: Sharpe oltre i contanti 0,73, +12,2% l'anno oltre i contanti, discesa -33,8%. Tipo di serie: V1, V2, V3, V5 e controllo = C0; V4 (in pari) = E.

| Var | Giorni | Annuo oltre contanti | Discesa | Sharpe | t robusto | Prob. sconto N=9 (N=6 / N=101) | Batte SPY | Anni negativi | Costo medio l'anno |
|---|---|---|---|---|---|---|---|---|---|
| V1 SPY / contanti | 2264 | +6,5% | -33,8% | 0,51 | 1,65 | 0,70 (0,75 / 0,45) | 0,24 | 2018, 2022 | 0,13% |
| V2 SPY / IEF | 2264 | +5,0% | -33,8% | 0,40 | 1,30 | 0,59 (0,64 / 0,33) | 0,14 | 2018, 2022 | 0,27% |
| V3 ciclici / difensivi | 2264 | +9,2% | -37,5% | 0,60 | 1,86 | 0,78 (0,82 / 0,55) | 0,34 | 2018, 2022 | 0,29% |
| V4 lungo-corto in pari | 2264 | +0,4% | -19,3% | 0,09 | 0,28 | 0,24 (0,28 / 0,08) | 0,02 | 2020, 2022 | 0,29% |
| V5 SPY / difensivi | 2264 | +9,5% | -33,8% | 0,63 | 2,09 | 0,81 (0,85 / 0,59) | 0,37 | 2018, 2022 | 0,27% |

**Variante migliore: V5** (Sharpe 0,63, t 2,09, prob. con sconto 0,81 ma sotto lo SPY: 0,37; 2018 -0,8%, 2022 -18,0%). Vicine: V3 (0,60) e V1 (0,51) dicono lo stesso; V5 e V3 sono quasi la stessa cosa (correlazione con lo SPY 0,91 e 0,88; beta V3 0,85), il guadagno viene dall'inverno e dalla quota di borsa tenuta, non dalla rotazione: lo SPY solo in inverno perde contro lo SPY tenuto.
**V4**: beta verso lo SPY -0,00, correlazione -0,01, ma nessun guadagno (+0,4%); i ciclici contro i difensivi non rendono più d'inverno (inverni: +0,7, +3,3, +2,8, +2,3, -4,5, +8,0, -7,6, -0,2, +2,5, +1,7%; estati negative in 3 su 9).
**Controllo a caso (924 calendari)**: la V1 è alla posizione 453 su 924 (rango 0,51, mediana 0,50, 95° percentile 0,97, migliore 1,19 con gennaio, aprile-luglio e novembre); 921 calendari su 924 hanno Sharpe positivo: il calendario novembre-aprile non si distingue dal caso. Condizione «nel 5% più alto»: NO.
**Accanto**: 2018, 2020, 2022 oltre i contanti (SPY -6,4, +17,9, -19,8): V1 -9,0, +1,0, -15,1; V3 -1,8, +4,1, -17,0; V5 -2,1, +10,7, -18,3; V4 +4,4, -9,5, -6,4. Inverni della V1 (da aprile 2016 a dicembre 2024, due parziali): +3,3, +12,6, +2,6, +8,1, -4,3, +27,2, -10,1, +5,1, +17,5, +2,2%; estati V1 tutte fra -1,8 e +0,5%. Correlazione con la prova 20: V1 0,39, V3 0,44, V5 0,45, V4 0,04. Tutti i numeri in `risultati/risultati.json`, serie in `risultati/rendimenti_giornalieri.csv`, 924 Sharpe in `risultati/calendari_924.csv`.
**Anomalie**: nessun errore di motore o dati (nessun vuoto, nessuna data mancante). Il primo `varianti.csv` (6 righe) è stato cancellato per un errore mio: il rendimento dello SPY tenuto del 4/1/2016 non includeva la notte; rifatto da capo prima di ogni lettura. Il registro attuale ha le 6 righe della corsa giusta (violazione della regola «sola aggiunta» da riportare).
**Varianti non previste che proporrei (non eseguite)**: nessuna.
**Letture scelte**: vedi `VERIFICA.md` (13 punti).
