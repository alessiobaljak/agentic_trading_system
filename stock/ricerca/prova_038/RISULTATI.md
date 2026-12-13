# Prova 38: gli schemi giornalieri dello scanner della skill, 6 varianti (rapporto)

Dati e codice: `stock/ricerca/prova_038/`. Regole: `REGOLE.md` (commit 82b2c90), letture scelte: `VERIFICA.md`. Non giudico la credibilità: la valuta il revisore; la promozione la decide il proprietario.

## Riepilogo
* Varianti calcolate **6** su 6 (fallite: 0); registro `varianti.csv`. Giorni di borsa nella serie: 2245 (dal 2016-02-01 al 31/12/2024); titoli: i 500 più scambiati del mese prima, con i filtri dello scanner.
* **Esito secondo l'esame scritto prima** (`prova_001/esame.py` con confronto SPY a 0,80 **e** probabilità con sconto N = 6 almeno 0,80): 1_breakout_20d: **non promettente**; 2_bull_flag: **non promettente**; 3_reclaim_ma20: **non promettente**; 4_oversold: **non promettente**; 5_oversold_bounce: **non promettente**; 6_tutti_insieme: **non promettente**.
* Sharpe netto: 1_breakout_20d -1.28; 2_bull_flag -0.98; 3_reclaim_ma20 -1.24; 4_oversold -0.48; 5_oversold_bounce -0.04; 6_tutti_insieme -1.23. Sharpe dello SPY sugli stessi giorni: 0.89.
* Rendimento medio annuo (somma dei guadagni netti dei giorni diviso 5.000 $, senza composizione): 1_breakout_20d -13.8%; 2_bull_flag -10.8%; 3_reclaim_ma20 -12.4%; 4_oversold -7.2%; 5_oversold_bounce -0.5%; 6_tutti_insieme -13.7%.

## La prova come è scritta (citata) e scala di tempo
«Gli schemi giornalieri dello scanner della skill, così come sono [...] con la catena della skill dopo: entrata con `trader-entry` sul livello dello schema, uscita con `trader-exit`, grandezza con `trader-budget`, limiti con `trader-risk` (valori di serie)». Schemi: `breakout_20d`, `bull_flag`, `reclaim_ma20`, `oversold`, `oversold_bounce`; filtri: prezzo almeno 5 $ (e, dal codice, almeno 1.000.000 azioni scambiate), elenco per dollari scambiati. Entrata alla prima barra da 5 minuti chiusa sopra il livello fra le 09:45 e le 15:30, al prezzo d'apertura del minuto dopo; stop = metà dell'intervallo d'apertura; obiettivo 2R; chiusura alle 15:55; conto 5.000 $, rischio 50 $, ordine massimo 4.000 $, posizione massima 75%, riserva 10%, al massimo 3 trade al giorno; costi 0,02% per lato più tasse. Scala di tempo: **giorni** per riconoscere lo schema (chiusure giornaliere), **minuti** per entrata e uscita (barre da 5 minuti e al minuto), tutto dentro la seduta.

## Implementazione (file, commit)
`schemi.py` (gli schemi dello scanner per tutti i giorni, vettorizzati), `segnali.py` (lista dei titoli segnalati per giorno, `risultati/segnali.csv.gz`), `scarica.py` (minuti dei soli titoli-giorno con segnale e non già nei file delle prove 19 e 37, in `stock/ricerca/dati/p38_min_*`), `motore.py` (copia di quello della 37 più l'entrata a livello), `prova.py` (6 varianti, registro, esame, sconto), `scrivi.py`, `test_prova038_schemi.py` e `test_prova038_giorno.py` (schemi ed entrata a livello confrontati con le funzioni delle skill importate come libreria; giorno). Commit di base al lancio: 0547eb9 (il codice della prova è committato dalla sessione principale dopo il rapporto).

## Varianti provate
Totale **6** (nessun'altra): 1_breakout_20d; 2_bull_flag; 3_reclaim_ma20; 4_oversold; 5_oversold_bounce; 6_tutti_insieme. Registro: `stock/ricerca/prova_038/varianti.csv` (una riga per variante, in sola aggiunta). Serie nette: `risultati/serie_nette.csv.gz`; operazioni: `risultati/operazioni.csv.gz`; numeri: `risultati/risultati.json`.

## Risultati
| variante | operazioni | rend. annuo (somma) | rend. annuo (composto) | discesa max | discesa max $ | Sharpe | t robusto | p vs SPY | p sconto N=6 | p sconto N=58 | anni non positivi | passa esame e confronto | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1_breakout_20d | 6343 | -13.8% | -13.4% | -73.3% | -6377 | -1.28 | -3.58 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023 | no | no |
| 2_bull_flag | 4728 | -10.8% | -10.7% | -63.7% | -4801 | -0.98 | -2.77 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2022,2023,2024 | no | no |
| 3_reclaim_ma20 | 5888 | -12.4% | -12.1% | -69.3% | -5687 | -1.24 | -3.90 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | no | no |
| 4_oversold | 4802 | -7.2% | -8.0% | -58.4% | -3896 | -0.48 | -1.40 | 0.00 | 0.00 | 0.00 | 2017,2018,2022,2023,2024 | no | no |
| 5_oversold_bounce | 3493 | -0.5% | -1.3% | -40.2% | -2509 | -0.04 | -0.14 | 0.00 | 0.01 | 0.01 | 2017,2018,2021,2022 | no | no |
| 6_tutti_insieme | 6691 | -13.7% | -13.3% | -73.9% | -6465 | -1.23 | -3.65 | 0.00 | 0.00 | 0.00 | 2016,2017,2018,2019,2020,2022,2023 | no | no |

Sharpe su 252 giorni di borsa. Il t robusto usa i giorni efficaci (ritardi 20); con 65 ritardi: 1_breakout_20d -3.35; 2_bull_flag -2.89; 3_reclaim_ma20 -4.42; 4_oversold -1.48; 5_oversold_bounce -0.13; 6_tutti_insieme -3.76. «p vs SPY» = probabilità di battere lo SPY (senza sconto). N = 58 = 6 + 4 (prova 37) + 48 (famiglia della prova 19). Motivi per cui l'esame non è passato: 1_breakout_20d: netto non positivo; anni non positivi 2016,2017,2018,2019,2020,2021,2022,2023; t robusto -3.58 sotto 3; probabilita' 0.00 sotto 0,80 | 2_bull_flag: netto non positivo; anni non positivi 2016,2017,2018,2019,2022,2023,2024; t robusto -2.77 sotto 3; probabilita' 0.00 sotto 0,80 | 3_reclaim_ma20: netto non positivo; anni non positivi 2016,2017,2018,2019,2021,2022,2023,2024; t robusto -3.90 sotto 3; probabilita' 0.00 sotto 0,80 | 4_oversold: netto non positivo; anni non positivi 2017,2018,2022,2023,2024; t robusto -1.40 sotto 3; probabilita' 0.08 sotto 0,80 | 5_oversold_bounce: netto non positivo; anni non positivi 2017,2018,2021,2022; t robusto -0.14 sotto 3; probabilita' 0.44 sotto 0,80 | 6_tutti_insieme: netto non positivo; anni non positivi 2016,2017,2018,2019,2020,2022,2023; t robusto -3.65 sotto 3; probabilita' 0.00 sotto 0,80.

### Com'è fatta l'operazione media
| variante | operazioni | quota vinti (netto) | quota vinti (lordo) | R medio lordo | R medio netto | tocca l'obiettivo | tocca lo stop | nessuno dei due | netto medio $ | costo medio $ | costo medio (punti base) | valore medio $ | peggiore $ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1_breakout_20d | 6343 | 34.2% | 34.4% | -0.023 | -0.198 | 29.0% | 63.6% | 7.4% | -0.97 | 0.77 | 4.2 | 1816 | -58 |
| 2_bull_flag | 4728 | 37.8% | 38.2% | 0.021 | -0.107 | 25.8% | 54.0% | 20.2% | -1.01 | 0.96 | 4.2 | 2255 | -56 |
| 3_reclaim_ma20 | 5888 | 34.7% | 35.0% | 0.001 | -0.185 | 30.5% | 63.2% | 6.4% | -0.94 | 0.80 | 4.2 | 1876 | -55 |
| 4_oversold | 4802 | 39.5% | 40.0% | 0.022 | -0.038 | 20.6% | 49.0% | 30.5% | -0.67 | 0.90 | 4.3 | 2108 | -67 |
| 5_oversold_bounce | 3493 | 40.4% | 41.1% | 0.044 | -0.021 | 20.7% | 48.0% | 31.3% | -0.07 | 0.98 | 4.3 | 2310 | -65 |
| 6_tutti_insieme | 6691 | 34.5% | 34.7% | -0.010 | -0.179 | 29.9% | 63.2% | 7.0% | -0.91 | 0.73 | 4.2 | 1716 | -58 |

### Giorni in guadagno
| variante | giorni della serie | giorni con operazioni | giorni in guadagno (su tutti i giorni) | giorni in guadagno (fra quelli con operazioni) | volatilità annua |
|---|---|---|---|---|---|
| 1_breakout_20d | 2245 | 2178 | 35.9% | 37.0% | 10.8% |
| 2_bull_flag | 2245 | 1902 | 34.5% | 40.7% | 10.9% |
| 3_reclaim_ma20 | 2245 | 2173 | 34.7% | 35.8% | 10.0% |
| 4_oversold | 2245 | 1931 | 36.4% | 42.4% | 15.0% |
| 5_oversold_bounce | 2245 | 1589 | 29.9% | 42.3% | 12.7% |
| 6_tutti_insieme | 2245 | 2234 | 36.8% | 37.0% | 11.2% |

### Rendimento medio annuo per anno (somma, senza composizione)
| variante | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| 1_breakout_20d | -16.0% | -3.9% | -26.7% | -7.2% | -12.2% | -0.4% | -46.7% | -14.4% | 3.3% |
| 2_bull_flag | -27.7% | -20.8% | -15.6% | -7.4% | 15.6% | 4.4% | -19.5% | -13.5% | -14.0% |
| 3_reclaim_ma20 | -17.2% | -9.2% | -26.5% | -9.9% | 2.7% | -15.6% | -9.0% | -8.8% | -18.5% |
| 4_oversold | 4.1% | -4.4% | -45.3% | 1.0% | 2.9% | 12.4% | -4.5% | -4.2% | -25.9% |
| 5_oversold_bounce | 6.1% | -5.5% | -40.1% | 7.3% | 19.4% | -0.0% | -5.2% | 7.9% | 5.7% |
| 6_tutti_insieme | -20.1% | -9.2% | -35.3% | -8.4% | -8.9% | 3.9% | -32.0% | -17.1% | 3.3% |

### Dall'idea all'ordine (somma su tutti i giorni)
«titoli con lo schema» = titoli-giorno liquidi con lo schema; «segnali» = quelli che chiudono sopra il livello dentro la seduta; i rifiuti sono prima dell'ordine (non contano fra le 3 operazioni del giorno).

| variante | titoli con lo schema | senza minuti | segnali | piano rifiutato (stop non sotto l'entrata o troppo stretto) | rifiutata dalla misura | blocco del rischio | senza minuto d'entrata | giorni-entrata con perdita già realizzata ≥ 150 $ |
|---|---|---|---|---|---|---|---|---|
| 1_breakout_20d | 141898 | 0 | 108335 | 12040 | 15715 | 2 | 0 | 0 |
| 2_bull_flag | 35100 | 0 | 15844 | 2205 | 2073 | 3 | 0 | 0 |
| 3_reclaim_ma20 | 55038 | 0 | 49914 | 12981 | 7458 | 0 | 0 | 0 |
| 4_oversold | 35565 | 0 | 21540 | 3 | 3855 | 6 | 0 | 0 |
| 5_oversold_bounce | 18699 | 0 | 10963 | 4 | 1599 | 4 | 0 | 0 |
| 6_tutti_insieme | 268201 | 0 | 194250 | 18486 | 22248 | 4 | 0 | 0 |

Motivi del rifiuto della misura: 1_breakout_20d: rifiutato: contanti 15712, rifiutato: rischio 3 | 2_bull_flag: rifiutato: contanti 2073 | 3_reclaim_ma20: rifiutato: contanti 7458 | 4_oversold: rifiutato: contanti 3855 | 5_oversold_bounce: rifiutato: contanti 1599 | 6_tutti_insieme: rifiutato: contanti 22245, rifiutato: rischio 3. Giorni a chiusura anticipata riconosciuti: 18.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe netto: **5_oversold_bounce**, Sharpe -0.04, 3493 operazioni, probabilità con sconto N = 6: 0.01. Le varianti sono schemi diversi, non parametri vicini: non c'è un intorno di parametri da guardare; la sesta (tutti insieme) è la somma dei cinque insiemi di segnali con gli stessi limiti del giorno. Sharpe di ogni variante: 1_breakout_20d -1.28; 2_bull_flag -0.98; 3_reclaim_ma20 -1.24; 4_oversold -0.48; 5_oversold_bounce -0.04; 6_tutti_insieme -1.23.

## Anomalie e possibili errori di motore o dati
* **Nessun errore di motore o dati trovato** nel codice della skill né nelle regole. Cose da sapere:
* Mezze giornate: il riconoscimento copiato dalla prova 37 (volume dalle 13:00) non scattava sul mio insieme di titoli (rapporto 0,53 il 25/11/2016, per i minuti dell'asta di chiusura alle 13:00-13:04); l'ho corretto nel mio codice (si contano i minuti dal 13:05) e ora trova 18 giorni, gli stessi 18 della prova 37 (controllato solo la lista delle date). Non ho toccato i file della 37.
* Stop molto vicini: lo stop = metà dell'intervallo dei primi 15 minuti dà un rischio mediano di 0,34-0,36% del prezzo per `breakout_20d` e `reclaim_ma20` (0,52% bandiera, 0,75-0,80% ipervenduto): il costo (0,04% di scarto più tasse) vale 13-19% del rischio per i livelli e 6% per l'ipervenduto. È la conseguenza delle regole, non un errore. Il rischio da 50 $ non è mai il limite: la quantità la limitano la posizione massima (3.750 $) e i contanti (la seconda e la terza operazione aperte insieme ricevono i contanti rimasti, mediana 800 $ circa per i livelli).
* Il filtro del volume (1.000.000 azioni) toglie 9-14% dei titoli-giorno; calcolato su volumi e prezzi aggiustati di Alpaca (VERIFICA, riga 3).
* Un solo schema (`oversold`, `oversold_bounce`) usa l'entrata ORB; gli altri tre entrano anche dalla barra 09:40-09:45 (mediana: la barra 09:40). Molte entrate dei livelli sono quindi subito dopo l'apertura, con l'intervallo d'apertura appena chiuso.
* Nessun titolo-giorno senza minuti (`senza minuti` = 0): tutti i minuti dei titoli segnalati sono stati trovati o scaricati.
* Periodo: la prima scansione valida è a metà marzo 2016 (servono 30 barre nei 3 mesi); la serie parte dal 1° febbraio 2016 con giorni a zero fino ad allora.

## Varianti non previste che proporrei (non eseguite)
* Livello di `breakout_20d` = le 20 chiusure prima di t (lettura dello scanner, già rotte ieri) invece della chiusura di ieri.
* Stop più largo (per esempio il fondo dell'intervallo d'apertura, `--stop or-low`, o una percentuale) per ridurre il peso dei costi sul rischio.
* Un'operazione sola al giorno con il titolo più scambiato, per non spezzare i contanti fra tre posizioni aperte insieme.
* Lo scanner sull'universo intero (circa 6.000 titoli) invece dei 500 più scambiati.

## Domande aperte
* Il livello di `breakout_20d` letto alla lettera («fino a t», t compreso) diventa la chiusura di ieri: è questa la lettura voluta dal proprietario?
* Lo stop di serie per i livelli non esiste nella skill (VERIFICA, riga 1): è accettato quello delle regole (metà dell'intervallo)?
* Prezzi e volumi aggiustati per i frazionamenti nei filtri dello scanner (5 $, 1.000.000 azioni): vanno bene o servono i dati non aggiustati?

## Letture delle regole che ho dovuto scegliere (elenco)
Le righe 1-12 di `VERIFICA.md`: (1) stop `or-mid` per i livelli; (2) livello = chiusura di t; (3) filtro volume 1.000.000 dal codice; (4) finestra di 3 mesi per l'RSI; (5) t = giorno prima, universo del mese di g, titolo senza barra in t non scansionato; (6) tutti i segnalati, primi 3 per ora; (7) barra 09:40-09:45 valida per i livelli; (8) resto come la prova 37; (9) un'operazione al massimo per titolo nella variante «tutti insieme»; (10) sconto N = 58 con i 4 Sharpe della prova 37 (letti dal suo risultati.json, che esisteva al momento del lancio) e i 48 della prova 19; (11) «promettente» = esame con SPY a 0,80 e probabilità con sconto N = 6 almeno 0,80; (12) minuti riusati dalle prove 19 e 37, il resto scaricato.

