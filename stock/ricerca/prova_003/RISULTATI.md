# Prova 3: la deriva dopo la reazione agli utili — risultati (12 dicembre 2026)

## Riepilogo
Esito secondo l'esame scritto prima: **nessuna delle 3 varianti passa** (non promettente). Tutte e tre mancano di quasi ogni criterio: t robusto
(−1,17 / −0,31 / 0,28), probabilità sotto 0,80, anni non positivi, Sharpe sotto lo SPY tenuto (0.87). Beta nel limite per tutte. Il
lordo dei costi è già vicino a zero (V1 1.6% l'anno, V2 0.1%, V3 2.1%). Non giudico la credibilità.

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_003/REGOLE.md` (con la «Correzione prima del calcolo»: universo mensile dei 500 titoli più scambiati). Giorno di reazione = volume
≥ 3 volte la mediana dei 60 giorni prima, distanza ≥ 55 giorni, fuori terzi venerdì e entrata/uscita dall'indice; reazione relativa allo SPY; lungo
≥ +S, corto ≤ −S; entrata all'apertura di R+1, uscita alla chiusura di R+H; azione contro SPY nello stesso valore, 1/50 per parte, al massimo 50
posizioni. Varianti: 1) S 4%, H 20; 2) S 4%, H 40; 3) S 8%, H 20. Scala di tempo: giornaliera (252 giorni l'anno), periodo di sviluppo 2016-2024, serie dal
2016-04-01 (primo giorno con una posizione).

## Implementazione
`stock/ricerca/prova_003/prova.py` (esame importato da `prova_001/esame.py` senza modifiche), scelte in `VERIFICA.md` (scritto prima del calcolo).
Commit: non fatto da me (il lavoro è nel disco, da committare dalla sessione principale). Seme: nessuno (nessun caso).

## Varianti provate
3 in tutto (le tre scritte), nessuna fallita. Registro: `stock/ricerca/prova_003/varianti.csv`. Rendimenti giornalieri netti: `risultati/rendimenti_variante_<n>.csv`;
operazioni: `risultati/operazioni_variante_<n>.csv`; eventi: `risultati/eventi_reazione.csv`; esami completi: `risultati/esami.json`; controlli dati:
`risultati/controlli_dati.json`.

## Risultati (netti dei costi, 2016-2024)
| Var. | Operazioni entrate | Giorni | Rend. annuo | Discesa max | Sharpe | t robusto (20 rit. / 65 rit.) | Prob. non fortuna | Prob. con 10 famiglie (non ufficiale) | Beta | Alfa annuo | Giorni in guadagno | Prob. di battere SPY | Costi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3556 (1563 lunghe, 1993 corte) | 2203 | -0.77% | -26.8% | -0.09 | -0.31 / -0.34 | 0.38 | 0.03 | -0.07 | 0.26% (t 0.11) | 49.5% | 0.00 | lordo 1.62% costi 2.38% |
| 2 | 2337 (1047 lunghe, 1290 corte) | 2203 | -2.77% | -30.9% | -0.38 | -1.17 / -1.28 | 0.12 | 0.00 | -0.04 | -2.19% (t -0.94) | 49.8% | 0.00 | lordo 0.06% costi 2.83% |
| 3 | 2188 (1050 lunghe, 1138 corte) | 2203 | 0.67% | -24.1% | 0.09 | 0.28 / 0.28 | 0.61 | 0.10 | -0.06 | 1.61% (t 0.72) | 50.9% | 0.01 | lordo 2.14% costi 1.47% |

SPY tenuto sugli stessi giorni: rendimento annuo 15.2%, Sharpe 0.87, discesa -33.8%.
Anni (rendimento annuo): V1: 2016 -5.6%, 2017 6.4%, 2018 -1.3%, 2019 -2.6%, 2020 -8.3%, 2021 4.8%, 2022 -13.9%, 2023 4.5%, 2024 7.9%. V2: 2016 -10.7%, 2017 4.4%, 2018 -0.5%, 2019 -2.3%, 2020 -2.1%, 2021 -2.4%, 2022 -16.7%, 2023 -2.1%, 2024 5.6%. V3: 2016 -4.5%, 2017 3.3%, 2018 2.2%, 2019 0.2%, 2020 -8.3%, 2021 6.5%, 2022 -10.6%, 2023 7.5%, 2024 8.5%.
5 anni peggiori: V1 2022 -13.9%, 2020 -8.3%, 2016 -5.6%, 2019 -2.6%, 2018 -1.3%; V2 2022 -16.7%, 2016 -10.7%, 2021 -2.4%, 2019 -2.3%, 2023 -2.1%; V3 2022 -10.6%, 2020 -8.3%, 2016 -4.5%, 2019 0.2%, 2018 2.2%.
Ultimi 5 anni (2020-2024): V1 annuo -0.99%, Sharpe -0.10, discesa -26.8%; V2 annuo -3.54%, Sharpe -0.41, discesa -29.3%; V3 annuo 0.72%, Sharpe 0.07, discesa -24.1%.
Costo medio per operazione: costi annui divisi per le operazioni entrate per anno (entrata, uscita, prestito, tassa): V1 ≈ 2.38% del capitale l'anno su ~395 operazioni l'anno.
Eventi: 7233 giorni di reazione accettati nell'universo; 4240 con reazione ≥4% (2220 con ≥8%). Tutte le varianti hanno ≥ 300 operazioni: misurabili.
Posti finiti: V1 ha saltato 682 segnali, V2 1901, V3 32 (50 posizioni).

## Variante migliore e sensibilità
La migliore per Sharpe è la 3 (S 8%, H 20): Sharpe 0,09, t 0,28, comunque non passa (anni negativi 2016, 2020, 2022). Le vicine: soglia più bassa (V1) e durata
doppia (V2) peggiorano; ogni modifica verso il passato lungo di più perde. Non c'è un punto stabile positivo.

## Anomalie e possibili errori di motore o dati
* 1474 salti oltre il 40% in un giorno nei prezzi dell'universo (si sono guardati, non tolti): molti titoli piccoli; non è stato indagato se alcuni sono errori di dati.
* Il volume di Alpaca è aggiustato per i frazionamenti (non grezzo): vedi VERIFICA.md punto 1.
* Non ho potuto verificare con git log che REGOLE.md sia committato (blocco dell'area sulla storia di git).
* Nessun buco in SPY, nessuna apertura a zero, nessun duplicato, 2 titoli con meno di 60 barre.

## Varianti non previste che proporrei (non eseguite)
* Distanza «55 giorni di calendario» invece di 55 barre (più eventi, VERIFICA.md punto 2).
* Dato vero delle date degli annunci e della sorpresa (abbonamento, non richiesto): la data dal volume include molte notizie non legate agli utili.
* Solo il lato lungo o solo il lato corto (non previsto dalle regole).

## Domande aperte
1. REGOLE.md è committato? Non ho potuto controllare con git log (blocco dell'area).
2. «Giorni» per distanza e finestra: ho letto giorni di borsa (barre); se si voleva il calendario, il numero di eventi cambia.
3. Entrata/uscita dall'indice: senza indice ho usato come sostituto il primo/ultimo giorno del mese in cui un titolo entra/esce dall'universo mensile.

## Letture delle regole che ho dovuto scegliere
Sono le 16 voci di `VERIFICA.md` (le principali: giorni di borsa, giorno di reazione precedente = ultimo accettato, sostituto dell'indice, chiusura prezzo minima su R−1 e R, pesi fissi
sul capitale iniziale, serie dal primo giorno con posizione, due vendite per posizione per la tassa SEC, prestito per notti tenute).
