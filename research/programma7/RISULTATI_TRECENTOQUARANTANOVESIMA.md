# Prova 349: risultati (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. Il 2025-2026 non è stato letto.

* A: netto +79.0%; t robusto 1.34; probabilità 0.91; NON PROMETTENTE: anni non positivi 2024; t robusto 1.34 sotto 3.
* B: netto -43.8%; t robusto -0.59; probabilità 0.28; NON PROMETTENTE: netto non positivo; anni non positivi 2022,2023,2024; t robusto -0.59 sotto 3; probabilita' che non sia fortuna 0.28 sotto 0,80.
* C: netto -47.0%; t robusto -0.42; probabilità 0.33; NON PROMETTENTE: netto non positivo; anni non positivi 2021; t robusto -0.42 sotto 3; probabilita' che non sia fortuna 0.33 sotto 0,80.

## La prova come è scritta
`TRECENTOQUARANTANOVESIMA.md` con la sezione «Chiuso prima del calcolo» (salvataggio cf426c6a). Nessuna copia qui.

## Implementazione
Programma `trecentoquarantanovesima.py` (motore), `due.py` (esame, controlli, registro), `tre.py` (controllo indipendente di A). In cartella temporanea, non salvati in git.

## Versioni provate
Tre (349A, 349B, 349C), registro `trials/349.csv`.

## Risultati per versione e per anno

| versione | anno | netto | entrate | durata giorni | vinte | vincita media | perdita media | lordo USDT | spese USDT | funding pagato USDT |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | +2.9% | 639 | 9.4 | 52% | +20.2% | -21.2% | 49 | 53 | -32 |
| A | 2022 | +40.9% | 738 | 9.4 | 53% | +13.4% | -13.3% | 460 | 69 | 12 |
| A | 2023 | +28.5% | 726 | 9.3 | 52% | +11.0% | -10.5% | 530 | 89 | -17 |
| A | 2024 | -3.9% | 581 | 9.7 | 49% | +14.3% | -13.8% | 9 | 93 | -9 |
| B | 2021 | -3.5% | 4311 | 1.4 | 49% | +7.8% | -7.5% | 273 | 344 | -34 |
| B | 2022 | -7.5% | 5019 | 1.4 | 50% | +5.2% | -5.2% | 223 | 317 | -14 |
| B | 2023 | -22.4% | 4761 | 1.4 | 49% | +4.3% | -4.4% | 79 | 300 | -34 |
| B | 2024 | -18.9% | 3923 | 1.5 | 51% | +5.4% | -5.7% | 77 | 212 | -2 |
| C | 2021 | -72.4% | 308 | 9.3 | 51% | +12.7% | -23.7% | -758 | 13 | -43 |
| C | 2022 | +37.9% | 373 | 9.1 | 61% | +10.0% | -11.0% | 124 | 9 | 14 |
| C | 2023 | +15.6% | 353 | 9.5 | 59% | +8.5% | -9.3% | 100 | 11 | 12 |
| C | 2024 | +20.4% | 296 | 9.6 | 60% | +10.3% | -12.8% | 87 | 14 | -5 |

Funding negativo = incassato. Conto di partenza 1.000 USDT.

### Versione A
Finale 1790 USDT; discesa -36.9% (ai prezzi peggiori -46.3%); Sharpe 0.64 sui giorni, 0.68 sulle settimane; lordo 1048, spese 304, funding -46; costo medio per lato 0.070%.
Entrate 2684, uscite per tipo {'fuori classifica': 1836, 'cambio lato': 829, 'fine': 14, 'sparita': 5}. Ordini saltati per i minimi 291, ore mancanti 0. Esposizione lorda media 0.99 (massima 1.58), netta da -0.22 a 0.18; moneta più grande 0.26 del conto.
Perdite peggiori (moneta, entrata, lato, USDT, sulla posizione): [['CRVUSDT', '2021-01-11', -1, -130.7, -1.6], ['CHZUSDT', '2021-03-01', -1, -130.1, -1.61], ['ENJUSDT', '2021-03-01', -1, -118.7, -1.47], ['SKLUSDT', '2021-03-08', -1, -104.1, -1.59], ['ALPHAUSDT', '2021-01-18', -1, -88.3, -1.11]].
Conteggi per anno: {'2021': {'mediana': 46.0, 'minimo': 29, 'posti': 860, 'decisioni_con_5': 52, 'flussi_oltre_1': 19}, '2022': {'mediana': 50.0, 'minimo': 44, 'posti': 1000, 'decisioni_con_5': 52, 'flussi_oltre_1': 3}, '2023': {'mediana': 48.0, 'minimo': 43, 'posti': 960, 'decisioni_con_5': 52, 'flussi_oltre_1': 3}, '2024': {'mediana': 42.0, 'minimo': 35, 'posti': 818, 'decisioni_con_5': 52, 'flussi_oltre_1': 6}}.
Controlli:
* solo_long: netto 2.077, discesa -0.481, sh_giorni 0.827, sh_settimane 0.824, somma_settimane 1.577
* solo_short: netto -0.754, discesa -0.819, sh_giorni -0.478, sh_settimane -0.472, somma_settimane -0.918
* senza_5_giorni: netto 0.211, discesa -0.44, sh_giorni 0.313, sh_settimane 0.32, somma_settimane 0.324
* ore_02: netto 0.796, discesa -0.39, sh_giorni 0.643, sh_settimane 0.668, somma_settimane 0.741; anni 2021 +4.7%, 2022 +41.4%, 2023 +28.6%, 2024 -5.6%
* senza_flussi_oltre_1: netto 0.886, discesa -0.365, sh_giorni 0.693, sh_settimane 0.752, somma_settimane 0.768; anni 2021 +2.9%, 2022 +41.2%, 2023 +29.6%, 2024 +0.1%
* a_caso: mediana -0.361, p5 -0.711, p95 0.559, quota_sotto_la_vera 0.96, positive 0.185
* cinque_ricche: quota 1.446, usdt 1141.875, netto_usdt 789.632, chi ['STORJUSDT', 'FETUSDT', 'MATICUSDT', 'FTMUSDT', 'MASKUSDT']

### Versione B
Finale 562 USDT; discesa -55.6% (ai prezzi peggiori -60.5%); Sharpe -0.37 sui giorni, -0.26 sulle settimane; lordo 652, spese 1173, funding -84; costo medio per lato 0.070%.
Entrate 18014, uscite per tipo {'fuori classifica': 12214, 'cambio lato': 5782, 'fine': 14, 'sparita': 4}. Ordini saltati per i minimi 5190, ore mancanti 6. Esposizione lorda media 0.98 (massima 1.25), netta da -0.16 a 0.12; moneta più grande 0.16 del conto.
Perdite peggiori (moneta, entrata, lato, USDT, sulla posizione): [['SANDUSDT', '2021-10-30', -1, -84.8, -1.33], ['STORJUSDT', '2021-03-27', -1, -75.4, -1.14], ['CHZUSDT', '2021-03-07', -1, -73.4, -1.0], ['ANKRUSDT', '2021-03-11', -1, -65.7, -0.9], ['MATICUSDT', '2021-01-06', -1, -62.0, -0.6]].
Conteggi per anno: {'2021': {'mediana': 46.0, 'minimo': 29, 'posti': 6036, 'decisioni_con_5': 365, 'flussi_oltre_1': 12}, '2022': {'mediana': 50.0, 'minimo': 44, 'posti': 7032, 'decisioni_con_5': 365, 'flussi_oltre_1': 4}, '2023': {'mediana': 48.0, 'minimo': 43, 'posti': 6782, 'decisioni_con_5': 365, 'flussi_oltre_1': 3}, '2024': {'mediana': 42.0, 'minimo': 34, 'posti': 5740, 'decisioni_con_5': 366, 'flussi_oltre_1': 6}}.
Controlli:
* solo_long: netto 0.671, discesa -0.687, sh_giorni 0.507, sh_settimane 0.498, somma_settimane 1.064
* solo_short: netto -0.842, discesa -0.87, sh_giorni -0.753, sh_settimane -0.661, somma_settimane -1.28
* senza_5_giorni: netto -0.631, discesa -0.657, sh_giorni -0.804, sh_settimane -0.646, somma_settimane -0.756
* ore_02: netto -0.531, discesa -0.694, sh_giorni -0.529, sh_settimane -0.395, somma_settimane -0.502; anni 2021 +9.4%, 2022 -21.0%, 2023 -25.8%, 2024 -26.8%
* senza_flussi_oltre_1: netto -0.465, discesa -0.573, sh_giorni -0.408, sh_settimane -0.295, somma_settimane -0.365; anni 2021 -7.3%, 2022 -8.0%, 2023 -22.2%, 2024 -19.3%
* a_caso: mediana -0.822, p5 -0.92, p95 -0.639, quota_sotto_la_vera 0.995, positive 0.0
* cinque_ricche: quota -1.354, usdt 593.073, netto_usdt -438.011, chi ['MANAUSDT', 'CRVUSDT', 'SKLUSDT', 'LRCUSDT', 'SNXUSDT']

### Versione C
Finale 530 USDT; discesa -74.0% (ai prezzi peggiori -75.0%); Sharpe -0.26 sui giorni, -0.23 sulle settimane; lordo -446, spese 47, funding -23; costo medio per lato 0.070%.
Entrate 1330, uscite per tipo {'fuori classifica': 1319, 'fine': 7, 'sparita': 4}. Ordini saltati per i minimi 452, ore mancanti 0. Esposizione lorda media 0.92 (massima 1.55), netta da -0.33 a 0.16; moneta più grande 0.25 del conto.
Perdite peggiori (moneta, entrata, lato, USDT, sulla posizione): [['CRVUSDT', '2021-01-11', -1, -131.6, -1.72], ['ALPHAUSDT', '2021-01-18', -1, -77.5, -1.24], ['CHZUSDT', '2021-03-01', -1, -62.7, -1.49], ['ENJUSDT', '2021-03-01', -1, -56.4, -1.34], ['SKLUSDT', '2021-03-08', -1, -46.5, -1.39]].
Conteggi per anno: {'2021': {'mediana': 46.0, 'minimo': 29, 'posti': 860, 'decisioni_con_5': 52, 'flussi_oltre_1': 19}, '2022': {'mediana': 50.0, 'minimo': 44, 'posti': 1000, 'decisioni_con_5': 52, 'flussi_oltre_1': 3}, '2023': {'mediana': 48.0, 'minimo': 43, 'posti': 960, 'decisioni_con_5': 52, 'flussi_oltre_1': 3}, '2024': {'mediana': 42.0, 'minimo': 35, 'posti': 818, 'decisioni_con_5': 52, 'flussi_oltre_1': 6}}.
Controlli:
* vendite_senza_copertura: netto -0.754, discesa -0.819, sh_giorni -0.478, sh_settimane -0.472, somma_settimane -0.918
* senza_5_giorni: netto -0.658, discesa -0.819, sh_giorni -0.609, sh_settimane -0.521, somma_settimane -0.776
* ore_02: netto -0.481, discesa -0.743, sh_giorni -0.269, sh_settimane -0.221, somma_settimane -0.339; anni 2021 -72.8%, 2022 +38.2%, 2023 +15.9%, 2024 +19.3%
* senza_flussi_oltre_1: netto -0.442, discesa -0.734, sh_giorni -0.23, sh_settimane -0.199, somma_settimane -0.295; anni 2021 -71.8%, 2022 +38.8%, 2023 +16.2%, 2024 +22.5%
* a_caso: mediana -0.629, p5 -0.799, p95 -0.298, quota_sotto_la_vera 0.84, positive 0.01
* cinque_ricche: quota -0.319, usdt 149.676, netto_usdt -469.544, chi ['STORJUSDT', 'APEUSDT', 'GMTUSDT', 'PORTALUSDT', 'ENSUSDT']

## Sensibilità alle versioni vicine
Solo il confronto fra A, B e C (tabella sopra). Nessun altro calcolo.

## Anomalie e possibili errori
* Nella versione C la contabilità per moneta contava due volte la copertura: fermata da un controllo, corretta prima di registrare C. Il risultato del conto non cambiava; A e B non hanno copertura.
* In C 0,11 USDT di commissione di chiusura della copertura non è assegnato a nessuna operazione (è nel conto).
* Una posizione venduta può perdere più del 100% del suo valore; la liquidazione della singola moneta non è simulata (conto unico, mai vicino allo zero).
* In C il passo di 0,001 Bitcoin lascia scoperto in media circa il 5% del conto alla decisione.
* In A la «decisione in contanti» contata è la chiusura finale del 30 dicembre 2024.
* Riserve: elenco dei portafogli e dei 200 gettoni di oggi; copertura del 2021 non provata; BAND, IOTX, WAXP, FLUX hanno una rete propria.
* `NEIRO` = `NEIROUSDT` come da regola; che sia il gettone giusto non è verificato.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole scelte
* |flusso| sopra 1: tolto il risultato di prezzo, funding e spese delle posizioni segnate, e la loro parte di copertura; una chiusura è attribuita alla decisione nuova se la moneta vi è segnata.
* Entrata un'ora più tardi: anche le uscite alle 02:00, quantità ai prezzi di quell'ora.
* Cinque monete più ricche: contributo in USDT per moneta, con la parte di copertura, sul netto totale.
* Esposizione: 50% per lato alla decisione. Segnale: universo e volumi fino a d-1, saldo alle 00:00 di d, ordine all'1:00.
* 2018-2020 non fatti; minuti non riletti perché nessuna versione passa.
* Il programma ha le date del 2021-2024 scritte dentro: per un eventuale periodo chiuso andrebbero rese parametri (non serve, non passa).

## Fatti per la scheda
* Con XRP e gli esclusi fuori, le monete fra le 100 con la serie del saldo su Ethereum sono in mediana 46, 50, 48 e 42 dal 2021 al 2024.
