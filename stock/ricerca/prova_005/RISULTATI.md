# Prova 5: la settimana degli utili (rapporto, 12 dicembre 2026)

Non giudico la credibilità: la valuta il revisore.

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente**. Nessuna delle 3 varianti passa (nessuna ha t robusto 3, nessuna ha tutti gli anni positivi,
nessuna batte lo SPY per Sharpe). Il lordo è quasi zero nelle varianti 1 e 2 (circa +3,9% e +2,9% l'anno) e i costi (circa 3,6% l'anno) lo mangiano;
la variante 3 ha pochi dati (13 settimane tenute su 334).

## La prova come è scritta
Regole in `stock/ricerca/prova_005/REGOLE.md` (con la «Correzione prima del calcolo»): lungo i titoli la cui data di reazione dell'anno prima
(+364 giorni) cade nella settimana, uguale peso, valore azioni 1, corto SPY per lo stesso valore, almeno 10 titoli. Scala di tempo: giorni di borsa
(252 l'anno), posizioni da una settimana (var 1 e 3) o 3 giorni (var 2). Universo: 500 azioni per mese (`universo_mensile(500)`), 2016-2024; il primo anno
non ha previsioni, la serie parte nel 2017-2018. Mai giorni dopo il 31/12/2024 (`controlla_serie` prima di salvare).

## Implementazione
`prova.py` (stessa cartella), `VERIFICA.md` (scritto prima del calcolo), serie in `risultati/rendimenti_variante_*.csv`, esami completi in
`risultati/esami.json`, controlli dati in `risultati/controlli_dati.json`. Esame: `prova_001/esame.py` non modificato. Commit di partenza: 0a52b0b
(i file della prova non sono ancora committati).

## Varianti provate
3 varianti: registro `varianti.csv` (in sola aggiunta). Alla prima esecuzione la variante 3 è fallita per un errore di tipo di data nel mio codice
(Timestamp contro array); corretto il codice senza toccare nessun parametro, rieseguita solo la 3. Le 2 righe fallite restano nel registro (5 righe totali).

## Risultati (2016-2024, netto di costi; discesa composta)
| Var | posizioni | giorni | inizio | netto annuo | lordo annuo | costo annuo | Sharpe | discesa | t robusto | prob. | prob. 10 fam. (non ufficiale) | beta | alfa annuo (t) | giorni+ | Sharpe SPY | prob. batte SPY | ultimi 5 anni (Sharpe, annuo) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5895 | 1950 | 2017-04-03 | 0.004 | 0.039 | 0.036 | 0.02 | -0.410 | 0.06 | 0.53 | 0.07 | 0.04 | -0.002 (-0.04) | 0.326 | 0.82 | 0.01 | 0.20, 0.038 |
| 2 | 5654 | 1951 | 2017-03-31 | -0.008 | 0.029 | 0.037 | -0.06 | -0.329 | -0.17 | 0.43 | 0.04 | 0.02 | -0.011 (-0.23) | 0.191 | 0.82 | 0.01 | 0.14, 0.021 |
| 3 | 155 | 1558 | 2018-10-22 | 0.020 | 0.022 | 0.002 | 0.39 | -0.094 | 0.78 | 0.79 | 0.20 | 0.01 | 0.019 (0.75) | 0.022 | 0.80 | 0.19 | 0.53, 0.028 |

Anni (rendimento annuo, media x 252), 5 anni peggiori e motivi di bocciatura:
* V1: 2017 -0.183, 2018 -0.147, 2019 +0.122, 2020 +0.264, 2021 -0.151, 2022 -0.067, 2023 -0.033, 2024 +0.174 | peggiori: 2017, 2021, 2018, 2022, 2023 | anni non positivi 2017,2018,2021,2022,2023; t 0.06; probabilità 0,53; Sharpe non sopra lo SPY
* V2: 2017 -0.346, 2018 -0.106, 2019 +0.201, 2020 +0.149, 2021 -0.127, 2022 +0.016, 2023 +0.039, 2024 +0.025 | peggiori: 2017, 2021, 2018, 2022, 2024 | netto non positivo; anni non positivi 2017,2018,2021; t -0.17
* V3: 2018 +0.037, 2019 -0.025, 2020 +0.030, 2021 +0.013, 2022 -0.013, 2023 0.000, 2024 +0.108 | anni non positivi 2019,2022,2023; t 0.78; probabilità 0,79 (sotto 0,80 per poco); Sharpe non sopra lo SPY (0,39 contro 0,80)

Settimane e giorni: var 1, 267 settimane tenute su 406 con candidati (139 saltate sotto 10 titoli, mediana 18 titoli); var 2, 790 giorni tenuti su 1.914
con candidati (1.124 saltati sotto 10 titoli); var 3, 13 settimane tenute su 334 (321 saltate, mediana 11 titoli), 155 posizioni: sotto i 300 richiesti
per misurare (scritto, esame calcolato lo stesso).

## Variante migliore e sensibilità
Per Sharpe la 3 (0,39), ma su 13 settimane: non misurabile e comunque non passa. Le vicine, 1 (0,02) e 2 (-0,06): il segnale non c'è nemmeno con la
finestra stretta. Anche senza costi, 1 e 2 starebbero a +3-4% l'anno con discesa del 30-40%.

## Anomalie e possibili errori di motore o dati
* Molte settimane sotto i 10 titoli (i giorni di reazione a 3 volte il volume sono rari e la previsione dall'anno prima è rumorosa): 34% delle settimane
  con candidati saltate nella var 1, 96% nella var 3. Il minimo era scritto nelle regole.
* La serie contiene i giorni senza posizione (rendimento 0), come in prova 3: lo Sharpe è calcolato col capitale in parte fermo.
* Volume di Alpaca già aggiustato (non il grezzo); proxy dell'indice approssimato (VERIFICA punto 2).
* Non ho potuto verificare la data del commit di `REGOLE.md` (storia di git bloccata): è tracciato e non modificato.
* Nessun errore del motore o dei dati trovato.

## Varianti non previste che proporrei (non eseguite)
* Date vere degli utili (dato a pagamento) al posto della previsione dal volume.
* Peso fisso per finestra nella var 2 (invece di 1/m_t giornaliero) per ridurre i costi di ribilanciamento.
* Previsione con due anni prima (±364 da 2 anni) per avere più titoli per settimana.

## Domande aperte
* La lettura della var 2 (unione delle finestre, peso 1/m_t ogni giorno, giorni sotto 10 titoli a zero) è la mia (VERIFICA punto 6): va bene?
* Il minimo di 10 titoli è adatto con questa previsione (molte settimane saltate, soprattutto nella var 3)?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md`, punti 1-13.
