# Prova 27: allarmi e richieste nei documenti depositati alla SEC (azioni americane): risultati

## Riepilogo
* **Esito secondo l'esame scritto prima: NON promettente. Nessuna delle 36 varianti è candidata** (in nessuna delle letture: sconto con N = 36, famiglie, solo giudicabili, prestito 3% per tutti).
* 36 varianti calcolate, 0 fallite. **Giudicabili (60 eventi o più): 21; «pochi eventi» (non candidabili): 15** (4.02 e 4.01, NT 10-K e NT 10-Q, 2.04: come previsto dalle regole).
* Solo 8 varianti su 36 hanno Sharpe positivo (netto); la migliore, 0,55, è un caso senza valore (3 giorni con posizione). Le famiglie con più eventi (3.02 e il gruppo cassa, 2.05, 13D) hanno Sharpe negativo.
* Il vero limite è la potenza statistica, come scritto nelle regole: con «almeno 5 titoli attivi» la posizione è spesso ferma. Giorni con posizione su 2.201: tenuta 5 da 0 a 106, tenuta 21 da 0 a 1.475, tenuta 63 da 0 a 2.174; 10 varianti non hanno nemmeno un giorno con posizione (Sharpe 0,00 esatto).
* Il lato attivisti (13D, lungo): 321 eventi con tenuta 5, ma le tenute 21 e 63 perdono (Sharpe −0,79 e −1,10, −9,6% l'anno): le azioni oggetto di un SC 13D non battono lo SPY in questo calcolo (ipotesi, non misurata: l'effetto attorno al deposito è già nel prezzo all'entrata del giorno dopo).

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_027/REGOLE.md` (commit 30478d1, non modificate) e `griglia.py` (36 varianti). Scala di tempo: giorni di borsa, entrata alla chiusura del primo giorno di borsa strettamente dopo la data di deposito,
guadagno dal giorno ancora dopo, tenuta 5, 21 o 63 giorni; lato corto = azioni con evento attivo vendute a pesi uguali (0,5 del capitale) e SPY comprato (0,5); lato lungo = 13D comprati e SPY venduto; meno di 5 titoli attivi: posizione ferma.
Periodo di sviluppo 2016-2024 (serie dal 5 aprile 2016, primo giorno con titoli ammessi, al 31 dicembre 2024: 2.201 giorni, giorni fermi inclusi). Esame: `prova_001/esame.py` non modificato, N = 36, famiglie con `conto.gruppi` (33 gruppi).

## Implementazione
* Codice: `prova.py` (eventi → titoli attivi → motore della prova 18 con H = 1 + gamba SPY propria + prestito 10% per il 30% «non prestabile» come la 21), `scarica.py`, `controllo_13d.py`, `scrivi.py`, `test_prova27.py` (3 prove, passano).
* Commit di lancio: 1b9b702 (il codice della prova non era ancora committato al lancio; lo commette la sessione principale). Seme 21 per il prestito, nessun altro caso.
* Dati: `dati/p27_sec/` (1.292 società, `data.sec.gov`, nessun 403, nessuna società non risolta); i file della 22 e della 18 non toccati. Periodo chiuso: `vault.controlla_serie` su pannello e serie, nessuna riga dopo il 31/12/2024.
* Letture delle regole scelte: `VERIFICA.md` (14 punti).

## Varianti provate
36 (griglia intera, nessuna in più). Registro: `stock/ricerca/prova_027/varianti.csv` (36 righe, una per variante, in sola aggiunta). Risultati completi: `risultati/risultati.json`, `risultati/serie_nette.csv.gz`, `risultati/tabella.md`, `risultati/controllo_13d.txt`.

## Risultati (per variante; rendimento annuo composto, discesa più grande, Sharpe su 252 giorni, costo medio in punti base al giorno)
| variante | famiglia | eventi grezzi | entrati | giorni con posizione | rendimento annuo composto | discesa max | Sharpe | t robusto | prob. con sconto (N=36) | prob. famiglie | batte SPY | beta | Sharpe senza costi | Sharpe prestito 3% | costo (punti base/giorno) | anni non positivi | candidata |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VOCE_4_02|tenuta=5|lato=corto|contro=spy | allarme contabile | 24 | 24 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_4_02|tenuta=21|lato=corto|contro=spy | allarme contabile | 24 | 24 (pochi) | 13 | -1.40% | -14.5% | -0.45 | -0.95 | 0.00 | 0.00 | 0.00 | -0.00 | -0.44 | -0.45 | 0.01 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_4_02|tenuta=63|lato=corto|contro=spy | allarme contabile | 24 | 23 (pochi) | 61 | -0.75% | -25.9% | -0.11 | -0.24 | 0.03 | 0.04 | 0.01 | -0.00 | -0.09 | -0.10 | 0.03 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_4_01|tenuta=5|lato=corto|contro=spy | allarme contabile | 55 | 55 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_4_01|tenuta=21|lato=corto|contro=spy | allarme contabile | 55 | 54 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_4_01|tenuta=63|lato=corto|contro=spy | allarme contabile | 55 | 52 (pochi) | 26 | -0.86% | -8.9% | -0.52 | -0.96 | 0.00 | 0.00 | 0.00 | -0.00 | -0.50 | -0.51 | 0.02 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| NT_10K|tenuta=5|lato=corto|contro=spy | allarme contabile | 37 | 37 (pochi) | 3 | -0.02% | -0.6% | -0.08 | -0.61 | 0.00 | 0.00 | 0.00 | -0.00 | -0.04 | -0.08 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| NT_10K|tenuta=21|lato=corto|contro=spy | allarme contabile | 37 | 37 (pochi) | 19 | 0.13% | -0.6% | 0.34 | 1.08 | 0.10 | 0.15 | 0.04 | -0.00 | 0.39 | 0.34 | 0.01 | 2016,2017,2018,2020,2021,2022,2023,2024 | no |
| NT_10K|tenuta=63|lato=corto|contro=spy | allarme contabile | 37 | 37 (pochi) | 142 | 2.91% | -12.6% | 0.53 | 1.39 | 0.32 | 0.38 | 0.20 | -0.03 | 0.56 | 0.54 | 0.07 | 2016,2017,2018,2020,2021,2023,2024 | no |
| NT_10Q|tenuta=5|lato=corto|contro=spy | allarme contabile | 30 | 30 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| NT_10Q|tenuta=21|lato=corto|contro=spy | allarme contabile | 30 | 30 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| NT_10Q|tenuta=63|lato=corto|contro=spy | allarme contabile | 30 | 28 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| GRUPPO_CONTABILE|tenuta=5|lato=corto|contro=spy | allarme contabile | 143 | 138 | 6 | -0.29% | -3.3% | -0.29 | -0.87 | 0.00 | 0.00 | 0.00 | -0.00 | -0.26 | -0.29 | 0.01 | 2016,2018,2019,2021,2022,2023,2024 | no |
| GRUPPO_CONTABILE|tenuta=21|lato=corto|contro=spy | allarme contabile | 143 | 132 | 119 | -3.49% | -30.4% | -0.54 | -1.25 | 0.00 | 0.00 | 0.00 | -0.03 | -0.51 | -0.54 | 0.09 | 2016,2017,2018,2020,2021,2024 | no |
| GRUPPO_CONTABILE|tenuta=63|lato=corto|contro=spy | allarme contabile | 143 | 122 | 614 | 0.04% | -22.1% | 0.06 | 0.16 | 0.04 | 0.05 | 0.01 | -0.08 | 0.14 | 0.08 | 0.34 | 2016,2018,2020,2021,2023,2024 | no |
| VOCE_3_01|tenuta=5|lato=corto|contro=spy | allarme di cassa | 73 | 73 | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_3_01|tenuta=21|lato=corto|contro=spy | allarme di cassa | 73 | 71 | 10 | -0.32% | -3.4% | -0.46 | -1.03 | 0.00 | 0.00 | 0.00 | 0.00 | -0.44 | -0.46 | 0.01 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_3_01|tenuta=63|lato=corto|contro=spy | allarme di cassa | 73 | 65 | 125 | -1.76% | -21.8% | -0.29 | -0.85 | 0.00 | 0.00 | 0.00 | -0.01 | -0.26 | -0.29 | 0.07 | 2016,2017,2018,2019,2020,2021,2023,2024 | no |
| VOCE_2_04|tenuta=5|lato=corto|contro=spy | allarme di cassa | 51 | 50 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_2_04|tenuta=21|lato=corto|contro=spy | allarme di cassa | 51 | 49 (pochi) | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_2_04|tenuta=63|lato=corto|contro=spy | allarme di cassa | 51 | 46 (pochi) | 90 | 0.18% | -5.0% | 0.13 | 0.51 | 0.01 | 0.02 | 0.00 | -0.00 | 0.22 | 0.16 | 0.05 | 2016,2017,2019,2020,2021,2022,2023,2024 | no |
| VOCE_2_06|tenuta=5|lato=corto|contro=spy | allarme di cassa | 99 | 99 | 0 | 0.00% | 0.0% | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_2_06|tenuta=21|lato=corto|contro=spy | allarme di cassa | 99 | 98 | 9 | 0.04% | -0.6% | 0.14 | 0.96 | 0.00 | 0.00 | 0.00 | -0.00 | 0.19 | 0.15 | 0.01 | 2016,2017,2018,2019,2021,2022,2023,2024 | no |
| VOCE_2_06|tenuta=63|lato=corto|contro=spy | allarme di cassa | 99 | 94 | 314 | -0.75% | -6.8% | -0.25 | -0.83 | 0.00 | 0.00 | 0.00 | 0.01 | -0.10 | -0.21 | 0.17 | 2016,2019,2020,2021,2022,2023,2024 | no |
| VOCE_3_02|tenuta=5|lato=corto|contro=spy | allarme di cassa | 565 | 547 | 46 | -1.80% | -19.6% | -0.37 | -1.33 | 0.00 | 0.00 | 0.00 | -0.01 | -0.33 | -0.36 | 0.08 | 2017,2018,2020,2021,2022,2023,2024 | no |
| VOCE_3_02|tenuta=21|lato=corto|contro=spy | allarme di cassa | 565 | 488 | 953 | 0.63% | -34.5% | 0.11 | 0.29 | 0.06 | 0.08 | 0.03 | -0.13 | 0.27 | 0.15 | 0.67 | 2016,2017,2018,2019,2020,2024 | no |
| VOCE_3_02|tenuta=63|lato=corto|contro=spy | allarme di cassa | 565 | 441 | 2033 | -2.93% | -39.6% | -0.20 | -0.60 | 0.00 | 0.01 | 0.00 | -0.19 | 0.04 | -0.12 | 1.11 | 2016,2018,2019,2020,2023,2024 | no |
| GRUPPO_CASSA|tenuta=5|lato=corto|contro=spy | allarme di cassa | 785 | 765 | 106 | -1.51% | -16.7% | -0.27 | -0.74 | 0.00 | 0.00 | 0.00 | -0.01 | -0.19 | -0.26 | 0.16 | 2016,2017,2018,2021,2023,2024 | no |
| GRUPPO_CASSA|tenuta=21|lato=corto|contro=spy | allarme di cassa | 785 | 695 | 1475 | -1.61% | -33.2% | -0.10 | -0.29 | 0.01 | 0.02 | 0.00 | -0.14 | 0.14 | -0.04 | 1.01 | 2016,2017,2018,2019,2020,2022 | no |
| GRUPPO_CASSA|tenuta=63|lato=corto|contro=spy | allarme di cassa | 785 | 625 | 2174 | -1.73% | -26.9% | -0.13 | -0.40 | 0.01 | 0.01 | 0.00 | -0.15 | 0.17 | -0.03 | 1.14 | 2016,2018,2019,2020,2023,2024 | no |
| VOCE_2_05|tenuta=5|lato=corto|contro=spy | ristrutturazione | 236 | 235 | 2 | -0.06% | -0.5% | -0.49 | -1.02 | 0.00 | 0.00 | 0.00 | -0.00 | -0.46 | -0.49 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | no |
| VOCE_2_05|tenuta=21|lato=corto|contro=spy | ristrutturazione | 236 | 232 | 209 | 0.29% | -9.5% | 0.10 | 0.27 | 0.04 | 0.06 | 0.01 | -0.01 | 0.21 | 0.12 | 0.18 | 2016,2019,2020,2021,2023 | no |
| VOCE_2_05|tenuta=63|lato=corto|contro=spy | ristrutturazione | 236 | 225 | 1466 | -4.52% | -36.7% | -0.54 | -1.88 | 0.00 | 0.00 | 0.00 | -0.07 | -0.29 | -0.46 | 0.81 | 2016,2019,2020,2021,2023 | no |
| SC_13D|tenuta=5|lato=lungo|contro=spy | investitori attivisti | 330 | 321 | 3 | 0.09% | -0.0% | 0.55 | 1.02 | 0.26 | 0.35 | 0.12 | -0.00 | 0.56 | 0.55 | 0.00 | 2016,2018,2019,2020,2021,2022,2023,2024 | no |
| SC_13D|tenuta=21|lato=lungo|contro=spy | investitori attivisti | 330 | 310 | 382 | -3.36% | -26.5% | -0.79 | -2.32 | 0.00 | 0.00 | 0.00 | 0.00 | -0.67 | -0.79 | 0.22 | 2016,2018,2019,2020,2021,2022,2023,2024 | no |
| SC_13D|tenuta=63|lato=lungo|contro=spy | investitori attivisti | 330 | 294 | 1975 | -9.61% | -61.6% | -1.10 | -3.50 | 0.00 | 0.00 | 0.00 | 0.04 | -0.90 | -1.10 | 0.70 | 2016,2018,2019,2021,2022,2023,2024 | no |

Lettura: «entrati» = eventi che entrano davvero (dopo ammesso il giorno di entrata e dopo la regola «uno solo ogni H giorni»); «grezzi» = prima di quest'ultima regola. «(pochi)» = sotto 60 entrati.
Sharpe senza costi e con prestito 3% per tutti sono nella tabella (la differenza fra prestito 3% e 3%+10% sul 30% è al massimo 0,10 di Sharpe; non cambia nessuna candidatura).
Soglia dello Sharpe di confronto (N = 36, V di tutte le varianti): 0,72 annuo.

## Variante migliore e sua sensibilità alle varianti vicine
Per Sharpe: SC_13D tenuta 5 (0,55): non è un risultato, ha posizione in 3 giorni su 2.201 (t robusto 1,02, probabilità con sconto 0,26, 8 anni su 9 non positivi). Fra quelle con posizione per mesi: NT 10-K tenuta 63 (Sharpe 0,53, 142 giorni con posizione,
37 eventi: «pochi eventi», probabilità con sconto 0,32, probabilità di battere lo SPY 0,20, 7 anni su 9 non positivi); vicina (tenuta 21): 0,34 con 19 giorni. Nessuna regge: la sensibilità non è da guardare, non c'è un risultato da proteggere.

## Anomalie e possibili errori di motore o dati
* Gli 8-K «già in casa» della 22 contenevano solo la voce 2.02: i dati sono stati riscaricati (VERIFICA.md punto 1). Nessun errore di motore trovato.
* 10 varianti su 36 non hanno nessun giorno con almeno 5 titoli attivi: serie tutta a zero, Sharpe 0,00 esatto, non un risultato.
* Il 13D della lista della società può essere depositato dalla società stessa come investitore: nessun filtro, come scritto. Gli SC 13D con il nome «SCHEDULE 13D» dal 18/12/2024 non sono scaricati (VERIFICA.md punto 3).
* Alcune società escono dalla borsa senza CIK (6,9% delle righe della 22): restano fuori, come nelle regole.

## Varianti non previste che proporrei (non eseguite)
* Eventi senza il minimo di 5 titoli (posizione sempre attiva a pesi per evento, come cohorti da 1/H della 18): per i 4.02, i NT e i 2.04 il minimo di 5 rende la serie quasi sempre ferma e nasconde l'eventuale effetto.
* Le stesse regole sulle 1.500 azioni dopo le prime 500 (dove gli allarmi sono molto più frequenti, ma i costi e il prestito sono peggiori: servirebbe il motore della 21).
* Ingresso alla chiusura dello stesso giorno del deposito quando l'ora di accettazione (`acceptanceDateTime`) è dopo le 16:00 non serve (già il giorno dopo); ingresso il giorno stesso per i depositi fino alle 15:30 sarebbe una regola diversa (guarda l'ora): da proporre solo con un perché forte.
* Lato inverso per i 13D (corto): non proposto, sarebbe una scelta a posteriori dal risultato.

## Domande aperte
1. Il minimo di 5 titoli attivi (regole) rende le varianti con pochi eventi quasi vuote: lo si tiene anche nelle prossime prove sullo stesso tipo di eventi?
2. «Probabilità con sconto»: ho usato come la 22 N = 36 con V di tutti gli Sharpe calcolati; con le famiglie (33 gruppi) e con le sole varianti giudicabili l'esito è lo stesso (0 candidate). Va bene questa lettura anche per l'esame finale?
3. Correlazione con le candidate delle altre prove: non fatta (nessuna candidata, e non ho letto i risultati delle altre prove).
4. Il nome «SCHEDULE 13D» dal 18 dicembre 2024 (le regole dicono dopo il periodo di sviluppo): vanno scaricati gli ultimi 9 giorni di borsa del 2024?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (punti 1-14): dati riscaricati con tutte le voci; solo moduli originali; pesi 0,5/0,5 con insieme giornaliero e ricalcolo ogni giorno; entrata il primo giorno STRETTAMENTE dopo il deposito e solo se il titolo è ammesso; un evento ogni H giorni per titolo;
titoli con più simboli: l'evento vale per ognuno; serie dal primo giorno ammesso con giorni fermi contati (un anno senza posizioni = non positivo); «pochi eventi» sugli eventi entrati; prestito 3% con 30% a 10% (seme 21) come lettura che decide, 3% per tutti accanto;
candidata = esame + beta + SPY + probabilità con sconto N = 36 (V di tutti gli Sharpe), con le due letture alternative calcolate accanto.
