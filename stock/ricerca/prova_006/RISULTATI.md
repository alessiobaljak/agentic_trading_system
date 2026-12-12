# Prova 6: la notte fra azioni, risultati (periodo di sviluppo, fino al 31 dicembre 2024)

Codice `prova.py` (dalla radice: `python3 -m stock.ricerca.prova_006.prova`), scelte in `VERIFICA.md`, registro delle varianti `varianti.csv` (9 righe: 3 varianti x 3 modi di costo, tutte riuscite), serie in `risultati/`, numeri completi `risultati/risultati.json`. Seme: nessuno (calcolo deterministico). Non giudico la credibilità. Universo: le 500 azioni per scambi del mese prima (correzione del 12 dicembre). Sharpe su 252 giorni, senza tasso senza rischio.

## Esito secondo l'esame scritto prima: NESSUNA variante passa (con metà costi, il verdetto).

| Variante | Costi | Giorni | Rend. annuo | Sharpe | Discesa max | t robusto | Prob. non fortuna | Costo medio/giorno | Giorni in guadagno | Anni non positivi | Sharpe SPY (stessi giorni) | Beta giorno/notte | Alfa annuo (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 W=21 | metà costi (verdetto) | 2204 | -8.5% | -1.27 | -55.9% | -3.88 | 0.00 | 0.0518% | 42.7% | 2016,2017,2018,2019,2022,2023,2024 | 0.86 | -0.04/-0.08 | -8.1% (-3.4) |
| 1 W=21 | costi pieni | 2204 | -18.1% | -2.89 | -82.9% | -8.82 | 0.00 | 0.0956% | 35.8% | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | 0.86 | -0.04/-0.08 | -19.1% (-7.9) |
| 1 W=21 | senza costi | 2204 | 4.2% | 0.64 | -8.9% | 1.97 | 0.97 | 0.0000% | 52.4% | 2016,2018,2019,2024 | 0.86 | -0.04/-0.08 | 5.0% (2.1) |
| 2 W=63 | metà costi (verdetto) | 2204 | -6.1% | -0.92 | -45.9% | -2.80 | 0.00 | 0.0521% | 45.6% | 2016,2017,2018,2019,2022,2023,2024 | 0.86 | -0.03/-0.04 | -5.7% (-2.5) |
| 2 W=63 | costi pieni | 2204 | -16.0% | -2.61 | -79.2% | -7.94 | 0.00 | 0.0962% | 38.3% | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | 0.86 | -0.03/-0.04 | -16.8% (-7.3) |
| 2 W=63 | senza costi | 2204 | 7.1% | 1.08 | -9.2% | 3.28 | 1.00 | 0.0000% | 55.9% | 2019,2023 | 0.86 | -0.03/-0.04 | 7.5% (3.2) |
| 3 W=252 | metà costi (verdetto) | 2036 | -2.4% | -0.32 | -27.1% | -0.96 | 0.17 | 0.0520% | 49.7% | 2017,2018,2019,2022,2023 | 0.85 | -0.00/0.00 | -2.2% (-0.9) |
| 3 W=252 | costi pieni | 2036 | -12.6% | -1.93 | -68.1% | -5.78 | 0.00 | 0.0960% | 42.0% | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | 0.85 | -0.00/0.00 | -13.2% (-5.5) |
| 3 W=252 | senza costi | 2036 | 11.3% | 1.59 | -8.6% | 4.76 | 1.00 | 0.0000% | 58.3% | 2023 | 0.85 | -0.00/0.00 | 10.9% (4.5) |

## Dettagli per variante (metà costi)

* 1 W=21: motivi di bocciatura: netto non positivo; anni non positivi 2016,2017,2018,2019,2022,2023,2024; t robusto -3.88 sotto 3; probabilita' 0.00 sotto 0,80; Sharpe più alto dello SPY: False; probabilità di battere lo SPY 0.00; 5 anni peggiori (media x252): [(2016, -18.9), (2019, -13.8), (2018, -13.5), (2024, -13.2), (2023, -10.8)]; 2020-2024: Sharpe -0.57, annuo -5.2%, discesa -37.6%; probabilità con 10 famiglie (non ufficiale): 0.00; giorni saltati (meno di 100 titoli o senza segnale) 59; uscite senza apertura (notte = 0) 12.
* 2 W=63: motivi di bocciatura: netto non positivo; anni non positivi 2016,2017,2018,2019,2022,2023,2024; t robusto -2.80 sotto 3; probabilita' 0.00 sotto 0,80; Sharpe più alto dello SPY: False; probabilità di battere lo SPY 0.00; 5 anni peggiori (media x252): [(2023, -15.9), (2019, -13.6), (2018, -13.1), (2016, -10.0), (2022, -9.4)]; 2020-2024: Sharpe -0.35, annuo -3.2%, discesa -37.6%; probabilità con 10 famiglie (non ufficiale): 0.00; giorni saltati (meno di 100 titoli o senza segnale) 59; uscite senza apertura (notte = 0) 24.
* 3 W=252: motivi di bocciatura: netto non positivo; anni non positivi 2017,2018,2019,2022,2023; t robusto -0.96 sotto 3; probabilita' 0.17 sotto 0,80; Sharpe più alto dello SPY: False; probabilità di battere lo SPY 0.00; 5 anni peggiori (media x252): [(2023, -13.5), (2019, -11.5), (2018, -9.2), (2017, -2.6), (2022, -0.5)]; 2020-2024: Sharpe 0.13, annuo 0.7%, discesa -27.1%; probabilità con 10 famiglie (non ufficiale): 0.00; giorni saltati (meno di 100 titoli o senza segnale) 227; uscite senza apertura (notte = 0) 27.

## Il lordo contro i costi
Senza costi tutte e tre le varianti hanno Sharpe positivo (0,64, 1,08, 1,59, più alto con la finestra più lunga) ma i costi (due scambi al giorno su 100 titoli, anche a metà costi) mangiano più del lordo: come nella prova 1. Il costo medio per giorno sta nella tabella; a metà costi il netto è negativo in tutte e tre.

## Variante migliore e vicine
Con i costi dell'esame la «migliore» è la 3 (W=252: Sharpe -0,32, annuo -2,4%), ma non passa; le vicine (W=63, W=21) peggiorano in modo ordinato con la finestra più corta: nessuna zona di passaggio.

## Controlli dei dati (scritti, non tolti)
Giorni di borsa 2264 (2016-01-04 - 2024-12-31), titoli 1472, aperture zero o negative 0, notti oltre il 40%: 684 su 2814637 (per anno {'2016': 36, '2017': 42, '2018': 40, '2019': 59, '2020': 160, '2021': 117, '2022': 68, '2023': 67, '2024': 95}), salti di chiusura oltre il 40%: 1474, titoli con meno di 60 giorni di storia 2, membri eleggibili mediani per giorno 497, buchi di calendario oltre 4 giorni: nessuno.

## Anomalie e possibili errori
* Notti oltre il 40%: poche ma concentrate (2020: 160); con 100 posizioni da peso 1% una notte del +100% su un corto pesa -1% in un giorno: la discesa max del lordo resta bassa (circa 9%), quindi non dominano. Non verificato titolo per titolo.
* Il filtro dei 5 $ usa chiusure aggiustate: può togliere titoli con frazionamenti successivi (limite del caricatore, anche nel filtro mensile).
* Uscite o buchi: la notte vale 0 (poche: 12, 24, 27 casi su milioni): una vera uscita dalla borsa con perdita è sottostimata.
* Lo sguardo nel futuro: universo del mese di segnale, 5 $, storia, mediana degli scambi e segnale usano solo dati fino alla chiusura del giorno di entrata.

## Varianti non previste che proporrei (non eseguite)
* Scambiare solo se il segnale supera una soglia o tenere i titoli che restano nello stesso lato (meno scambi: oggi il costo è l'unico ostacolo, lordo Sharpe 0,6-1,6).
* Solo le 100 azioni più scambiate (costo 0,01%) invece dei 100 titoli su 500.
* Il segnale più lungo dei 252 giorni (il lordo sale con W).

## Domande aperte
* Il costo a metà (aste) è un'ipotesi: anche a metà il netto è negativo, quindi la domanda non cambia l'esito, ma conta per una prova con meno scambi.
* Il beta contro la notte dello SPY è l'allineamento giusto; l'esame scritto dice «rendimenti giornalieri»: ho richiesto entrambi, passano entrambi.
* Il conto «10 famiglie» è un'approssimazione non ufficiale (V da 3 varianti).

## Letture delle regole che ho dovuto scegliere
Vedi `VERIFICA.md`, punti 1-16 (scritto prima del calcolo, dopo il quale nessuna scelta è stata cambiata). In più: `git log` non leggibile (blocco dell'area), verificato solo `git status` pulito.
