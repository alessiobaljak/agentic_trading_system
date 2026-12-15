# Prova 67: controllo dei dati (solo date, simboli e presenza dei prezzi; nessun rendimento)

Righe della tabella con entrata in vigore fra il 4/1/2016 e il 31/12/2024: 206. Elenco intero in `eventi.csv` (colonne: E, A, n = giorni di borsa fra A e E, gambe e motivi).
Pagina: 2026-12-15T14:02:56+00:00 stato 200 byte 143731

## Eventi per anno e quanti esclusi
anno | righe | senza data | E-A fuori 1-15 o 1 | tenuti | entrata valida | uscita valida | coppia valida
--- | --- | --- | --- | --- | --- | --- | ---
2016 | 30 | 2 | 4 | 24 | 23 | 1 | 1
2017 | 29 | 2 | 1 | 26 | 20 | 9 | 8
2018 | 23 | 0 | 1 | 22 | 21 | 6 | 6
2019 | 26 | 0 | 0 | 26 | 22 | 5 | 5
2020 | 20 | 1 | 0 | 19 | 13 | 9 | 8
2021 | 20 | 0 | 2 | 18 | 18 | 9 | 9
2022 | 22 | 1 | 0 | 21 | 14 | 7 | 5
2023 | 17 | 2 | 0 | 15 | 10 | 8 | 6
2024 | 19 | 0 | 0 | 19 | 13 | 12 | 9

## Eventi esclusi per motivo
* tenuto: 190
* escluso: senza data : 8
* escluso: E-A = N giorni di borsa : 5
* escluso: E-A = 1 giorno di borsa : 3

## Gambe scartate per motivo (eventi tenuti)
Entrata:
* VALIDA: 154
* simbolo riusato o storia insufficiente: vuoto di N giorni di borsa nei: 19
* gamba assente nella riga: 14
* simbolo riusato: nome Alpaca [...] senza «ihs»: 1
* simbolo riusato: nome Alpaca [...] senza «ansys»: 1
* simbolo riusato: nome Alpaca [...] senza «quintilesims»: 1
Uscita:
* motivo non valido per il corto (fusione, spin-off, fallimento, altro): 108
* VALIDA: 66
* gamba assente nella riga: 12
* simbolo riusato o storia insufficiente: vuoto di N giorni di borsa nei N giorni : 3
* simbolo riusato: nome Alpaca [...] senza «owensillinois»: 1

## Simboli scartati come riusati o con storia insufficiente (26 eventi con almeno una gamba): elenco intero in `eventi.csv`
Scartati per nome Alpaca diverso: MAA (simbolo riusato: nome Alpaca ['O-I Glass, Inc.'] senza «owen); INFO (simbolo riusato: nome Alpaca ['Harbor PanAgora Dynamic Large); ANSS (simbolo riusato: nome Alpaca ['Leverage Shares 1X Short Anth); Q (simbolo riusato: nome Alpaca ['Qnity Electronics, Inc.'] sen)

## Giorni da A a E (eventi tenuti)
{2.0: 7, 3.0: 45, 4.0: 36, 5.0: 33, 6.0: 34, 7.0: 4, 9.0: 2, 10.0: 11, 11.0: 18}

## Lettura letterale dei siti di S&P (senza spindices.com): eventi che avrebbero perso la data
Per anno: {2016: 2, 2019: 15, 2020: 12}, totale 29 (scelta: spindices.com contato come S&P, VERIFICA.md 3).

## Posizioni per variante (solo date)
* V1: tenuti 153, senza gamba valida 36, non migrazioni 0, n troppo corto 0, senza barra all'ingresso 1, saltati per posti pieni 0, massimo di gambe insieme 5, uscita per fine dati o titolo uscito 0/0; per anno {2016: 22, 2017: 20, 2018: 21, 2019: 22, 2020: 13, 2021: 18, 2022: 14, 2023: 10, 2024: 13}
* V2: tenuti 66, senza gamba valida 124, non migrazioni 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 4, uscita per fine dati o titolo uscito 0/1; per anno {2016: 1, 2017: 9, 2018: 6, 2019: 5, 2020: 9, 2021: 9, 2022: 7, 2023: 8, 2024: 12}
* V3: tenuti 57, senza gamba valida 133, non migrazioni 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 8, uscita per fine dati o titolo uscito 0/1; per anno {2016: 1, 2017: 8, 2018: 6, 2019: 5, 2020: 8, 2021: 9, 2022: 5, 2023: 6, 2024: 9}
* V4: tenuti 57, senza gamba valida 133, non migrazioni 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 8, uscita per fine dati o titolo uscito 0/1; per anno {2016: 1, 2017: 8, 2018: 6, 2019: 5, 2020: 8, 2021: 9, 2022: 5, 2023: 6, 2024: 9}
* V5: tenuti 60, senza gamba valida 36, non migrazioni 94, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 4, uscita per fine dati o titolo uscito 0/0; per anno {2016: 2, 2017: 8, 2018: 6, 2019: 5, 2020: 8, 2021: 10, 2022: 5, 2023: 6, 2024: 10}
* V6: tenuti 57, senza gamba valida 133, non migrazioni 0, n troppo corto 0, senza barra all'ingresso 0, saltati per posti pieni 0, massimo di gambe insieme 8, uscita per fine dati o titolo uscito 0/1; per anno {2016: 1, 2017: 8, 2018: 6, 2019: 5, 2020: 8, 2021: 9, 2022: 5, 2023: 6, 2024: 9}

## Errore dei dati trovato dopo il calcolo (dichiarato, non corretto, non aggirato)
Il simbolo EVHC (entrata del 2 dicembre 2016, AmSurg-Envision): la serie Alpaca passa da 22,6 dollari (30 novembre 2016) a 70,6 (9 dicembre): salto di circa +210% in un giorno
dopo la fusione; la serie unisce due società con lo stesso simbolo (nome Alpaca uguale, nessun vuoto, salto sotto 50 volte: la regola del simbolo riusato non lo vede).
Colpisce solo la variante 4 (l'unica che tiene oltre l'entrata in vigore): +10,4% nel 2016 con un solo evento. Le altre varianti escono prima del salto. Nessun altro evento ha un giorno oltre il 25% o un totale oltre il 50%.
