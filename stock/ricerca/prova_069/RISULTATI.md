# Prova 69: put vendute su TQQQ e SOXL nei giorni rossi (simulazione con Black-Scholes), risultati

**Cosa può sbagliare (da REGOLE.md, ripetuto):** il prezzo di ogni opzione è calcolato con Black-Scholes con una volatilità e uno scarto denaro-lettera **stimati**, non misurati: (a) l'inclinazione e la struttura per scadenze vere sono solo due numeri fissi (1,05 e 0,80); (b) per SOXL il premio per il rischio di volatilità è un numero scelto da noi (10%): il risultato di SOXL, e quindi quasi tutto il risultato (214 put su 239 nella variante 1), dipende da quella scelta; (c) gli scarti sono stimati e nei crolli si allargano molto; (d) aste, sospensioni e assegnazione anticipata ignorate; (e) nessun passo degli strike; (f) chiusura del fondo alle 16:00 contro quella del VXN alle 16:15. **Un risultato positivo non è una prova**: qualunque «passa» va rifatto con prezzi veri di opzioni prima del paper (e si dice al proprietario il costo del dato).

## Riepilogo
**Nessuna delle 6 varianti passa l'esame (non promettente).** La migliore per Sharpe oltre i contanti è la variante 1 (regola del post com'è): Sharpe 0,92, 22,0% l'anno sul conto (19,6% oltre i contanti), discesa massima -44,3%, t robusto 2,75 (2,97 senza il tetto ai giorni veri: sotto 3 in tutti e due i modi), probabilità con sconto N=7 0,96 (passa), ma **2022 negativo (-23,6%)**, e non batte né il titolo tenuto (probabilità 0,63) né lo SPY (0,70), entrambe sotto 0,80.
**Prima riga obbligatoria: la strategia perde sia nel marzo 2020 (-36,6% dal 20 febbraio al 31 marzo, discesa -44,1%) sia nel 2022 (-23,6%), anche se meno del titolo tenuto (-65,4% e -82,0%).** Vendere assicurazione: 42 operazioni vinte di fila prima della peggiore perdita (-69881 dollari, SOXL, assegnata il 2024-08-12).
La simulazione usa prezzi teorici: nessun «passa» sarebbe una prova, e qui non passa nessuna. Sensibilità: scarti raddoppiati e l'altra volatilità peggiorano tutte le varianti (Sharpe della variante 1: 0,75 e 0,70).

## La prova come è scritta (citata) e scala di tempo
Regole: `stock/ricerca/prova_069/REGOLE.md` (commit 8549be0 dato dalla sessione principale). «Post Instagram: entrare solo nei giorni rossi; volatilità implicita sopra il 50%; solo SOXL e TQQQ; vendere put a 30 giorni; obiettivo 5% a operazione; chiudere al 50% del premio guadagnato; reinvestire tutto; mai sopra gli utili; 30% sempre in contanti; mai oltre il 30% del conto per posizione; circa tre volte al mese; LEAP solo quando l'RSI settimanale tocca 30; unire put coperte dai contanti e LEAP». Simulazione con Black-Scholes, 6 varianti, 2016-2024 (Alpaca parte dal 4 gennaio 2016), conto di partenza 100.000 dollari, esame oltre i contanti con sconto N=7 e i due confronti (titolo tenuto, SPY).
**Scala di tempo**: giorni di borsa; segnale alla chiusura, ordine all'apertura del giorno dopo; put a 30 giorni, LEAP a 365; RSI a 14 settimane; conto giornaliero, Sharpe su 252 giorni. Nessun seme (nessuna casualità).

## Implementazione (file, commit)
`stock/ricerca/prova_069/`: `scarica.py` (dati), `prova.py` (Black-Scholes, simulazione, varianti, controlli, esame), `scrivi.py` (questo file), `VERIFICA.md` (ambiguità chiuse prima di ogni rendimento), `test_prova069_simulazione.py` (14 test), `risultati/` (`varianti.csv`, `varianti.json`, `operazioni.csv`, `rendimenti_giornalieri_conto.csv`, `esposizione_giornaliera.csv`). Esame: `prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; sconto: `prova_018/conto.py`. **Non committato** (come richiesto): il commit nel registro delle varianti è quello di partenza con la nota «codice non ancora committato».

## Varianti provate
Totale **6 varianti previste** + **12 controlli** (scarti raddoppiati, altra volatilità, per ciascuna delle 6; sigla K, fuori dal conto di N) = 18 righe in `risultati/varianti.csv`, tutte registrate, nessuna fallita. Una sola esecuzione registrata (prima una esecuzione di controllo senza registrazione, stessi numeri).
* 1 regola del post (delta -0,30, due titoli)
* 2 con le LEAP
* 3 solo SOXL
* 4 solo TQQQ
* 5 K al 10% sotto l'apertura
* 6 controllo senza filtri, un titolo al mese

## Risultati (conto in dollari fittizi; oltre i contanti = guadagno meno gli interessi DTB3)

| variante | operazioni (put / LEAP) | assegnate | Sharpe oltre i contanti | rend. annuo conto | rend. annuo oltre contanti | discesa max | t robusto | prob. N=7 (N=6 / N=71) | prob. batte titolo | prob. batte SPY | anni non positivi | esito |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 regola del post (delta -0,30, due titoli) | 239 (239 / 0) | 22 (9%) | 0,92 | 22,0% | 19,6% | -44,3% | 2,75 | 0,96 (0,97 / 0,89) | 0,63 | 0,70 | 2022 | non promettente |
| 2 con le LEAP | 238 (237 / 1) | 23 (10%) | 0,84 | 20,6% | 18,2% | -44,3% | 2,51 | 0,95 (0,95 / 0,85) | 0,54 | 0,62 | 2022 | non promettente |
| 3 solo SOXL | 233 (233 / 0) | 24 (10%) | 0,86 | 20,9% | 18,5% | -44,3% | 2,59 | 0,95 (0,96 / 0,86) | 0,59 | 0,64 | 2022 | non promettente |
| 4 solo TQQQ | 127 (127 / 0) | 16 (13%) | 0,39 | 7,7% | 5,6% | -30,8% | 1,17 | 0,63 (0,65 / 0,39) | 0,12 | 0,16 | 2017,2022 | non promettente |
| 5 K al 10% sotto l'apertura | 221 (221 / 0) | 24 (11%) | 0,85 | 20,1% | 17,8% | -44,2% | 2,55 | 0,95 (0,95 / 0,85) | 0,56 | 0,63 | 2022 | non promettente |
| 6 controllo senza filtri, un titolo al mese | 107 (107 / 0) | 13 (12%) | 0,64 | 8,1% | 6,0% | -16,5% | 1,93 | 0,86 (0,87 / 0,68) | 0,32 | 0,40 | 2018,2022 | non promettente |

Confronti (oltre i contanti, 2016-2024): SPY tenuto Sharpe 0,73, 12,2% l'anno. Titolo tenuto (50 e 50 ribilanciato a fine mese per 1, 2, 5, 6; SOXL per 3; TQQQ per 4): V1 Sharpe 0,80, 37,2% l'anno, discesa -86%; V3 Sharpe 0,78, 33,4% l'anno, discesa -91%; V4 Sharpe 0,79, 35,0% l'anno, discesa -82%.

### Rendimento per anno solare oltre i contanti (composto)

| variante | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 20,3% | 8,1% | 29,6% | 37,1% | 11,3% | 31,4% | -25,2% | 47,2% | 34,0% |
| V2 | 20,3% | 8,1% | 29,6% | 37,1% | 11,3% | 31,4% | -32,6% | 47,4% | 34,0% |
| V3 | 17,4% | 8,1% | 20,2% | 38,3% | 10,2% | 32,6% | -25,6% | 49,5% | 34,0% |
| V4 | 6,8% | -0,0% | 7,7% | 11,0% | 15,2% | 18,6% | -23,9% | 16,7% | 5,2% |
| V5 | 19,2% | 4,8% | 26,4% | 37,0% | 13,8% | 29,5% | -29,5% | 43,2% | 35,3% |
| V6 | 0,0% | 7,4% | -1,3% | 4,4% | 20,8% | 13,3% | -9,2% | 6,6% | 14,8% |

### Marzo 2020 (dal 20 febbraio al 31 marzo) e 2022, a parte (obbligatorio)

| variante | marzo 2020: conto | discesa | put assegnate e perdita (su conto) | titolo tenuto | 2022: conto | discesa | put assegnate e perdita (su conto a inizio anno) | titolo tenuto |
|---|---|---|---|---|---|---|---|---|
| V1 | -36,6% | -44,1% | 2 (-84,223 $; -33,7%) | -65,4% (discesa -74%) | -23,6% | -38,3% | 11 (-186,172 $; -52,1%) | -82,0% (discesa -85%) |
| V2 | -36,6% | -44,1% | 2 (-84,223 $; -33,7%) | -65,4% (discesa -74%) | -31,2% | -44,1% | 12 (-179,647 $; -50,3%) | -82,0% (discesa -85%) |
| V3 | -36,6% | -44,1% | 2 (-76,908 $; -33,7%) | -70,9% (discesa -80%) | -24,1% | -38,7% | 12 (-170,014 $; -52,1%) | -85,8% (discesa -90%) |
| V4 | -19,9% | -30,8% | 1 (-17,015 $; -12,6%) | -59,7% (discesa -69%) | -22,4% | -28,0% | 10 (-68,954 $; -37,3%) | -79,2% (discesa -81%) |
| V5 | -36,5% | -44,0% | 2 (-79,217 $; -33,8%) | -65,4% (discesa -74%) | -28,1% | -42,4% | 12 (-187,750 $; -55,7%) | -82,0% (discesa -85%) |
| V6 | 1,4% | -1,3% | 0 (0 $; 0,0%) | -65,4% (discesa -74%) | -7,3% | -16,5% | 3 (-35,992 $; -22,5%) | -82,0% (discesa -85%) |

Rendimento per mese del 2022 (gennaio-dicembre): V1: -7,8% -0,9% 2,0% -8,8% 8,4% -14,6% 3,4% -8,1% -6,0% -0,6% 6,7% 2,4%; V2: -7,8% -0,9% 2,0% -8,8% 9,5% -19,2% 6,7% -11,4% -10,3% -1,4% 9,6% -0,2%; V3: -7,8% -0,9% 2,0% -8,8% 8,4% -14,6% 3,4% -8,9% -5,4% -0,8% 6,6% 2,4%; V4: -1,4% -0,0% 0,1% -13,8% -0,4% -7,6% 6,6% -2,8% -8,3% 6,2% 3,6% -5,4%; V5: -8,0% -1,1% 1,7% -13,2% 8,0% -15,1% 4,1% -8,3% -6,5% -0,7% 7,7% 2,4%; V6: -4,8% 0,9% 1,9% -6,7% 1,8% -8,0% -1,6% 1,7% 1,8% 2,0% 1,3% 2,9%.

### Accanto, senza giudicare

| variante | rend. medio per put (su garanzia) | quota del tempo con posizione | giorni sotto l'acqua | correlazione con lo SPY | Sharpe totale (con contanti) | stesso titolo, stessa esposizione media: esposizione, annuo oltre, discesa | serie di operazioni vinte prima della peggiore perdita |
|---|---|---|---|---|---|---|---|
| V1 | 3,02% | 63% | 1273 su 2264 | 0,72 | 1,00 | 28%, 17,3%, -36% | 42 (subito prima: 42); peggiore -69,881 $ il 2024-08-12 (SOXL) |
| V2 | 3,02% | 64% | 1297 su 2264 | 0,74 | 0,92 | 28%, 17,2%, -36% | 42 (subito prima: 42); peggiore -63,044 $ il 2024-08-12 (SOXL) |
| V3 | 2,92% | 62% | 1246 su 2264 | 0,71 | 0,95 | 28%, 20,6%, -41% | 42 (subito prima: 42); peggiore -64,409 $ il 2024-08-12 (SOXL) |
| V4 | 1,79% | 31% | 1100 su 2264 | 0,74 | 0,50 | 14%, 7,1%, -16% | 17 (subito prima: 9); peggiore -17,015 $ il 2020-03-30 (TQQQ) |
| V5 | 3,11% | 59% | 1246 su 2264 | 0,72 | 0,94 | 26%, 16,1%, -34% | 36 (subito prima: 36); peggiore -54,074 $ il 2024-08-12 (SOXL) |
| V6 | 1,70% | 44% | 1416 su 2264 | 0,55 | 0,85 | 13%, 8,3%, -19% | 31 (subito prima: 1); peggiore -16,387 $ il 2022-07-05 (SOXL) |

Put aperte per anno e per titolo (variante 1): 2016: SOXL 13, TQQQ 3; 2017: SOXL 8; 2018: SOXL 19, TQQQ 3; 2019: SOXL 25, TQQQ 1; 2020: SOXL 25, TQQQ 8; 2021: SOXL 22, TQQQ 6; 2022: SOXL 34, TQQQ 2; 2023: SOXL 32, TQQQ 2; 2024: SOXL 36.

### Controlli (sigla K: s = tutti gli scarti raddoppiati; v = l'altra stima della volatilità; non giudicano)

| variante | Sharpe con scarti x2 | annuo | marzo 2020 | 2022 | Sharpe con l'altra volatilità | annuo | marzo 2020 | 2022 |
|---|---|---|---|---|---|---|---|---|
| V1 (principale 0,92) | 0,75 | 18,2% | -37,8% | -30,5% | 0,70 | 17,3% | -35,1% | -21,0% |
| V2 (principale 0,84) | 0,74 | 17,9% | -37,8% | -32,0% | 0,64 | 16,0% | -35,1% | -28,0% |
| V3 (principale 0,86) | 0,69 | 16,6% | -37,8% | -30,9% | 0,60 | 14,8% | -34,0% | -29,4% |
| V4 (principale 0,39) | 0,30 | 6,1% | -21,1% | -24,2% | 0,31 | 5,7% | -21,9% | -23,7% |
| V5 (principale 0,85) | 0,73 | 17,4% | -37,6% | -32,3% | 0,71 | 17,2% | -26,8% | -21,6% |
| V6 (principale 0,64) | 0,57 | 7,5% | 1,1% | -7,8% | 0,28 | 4,6% | -8,5% | -16,6% |

## Variante migliore e sua sensibilità alle varianti vicine
Migliore: **variante 1** (Sharpe 0,92). Le vicine: con le LEAP 0,84 (le LEAP quasi non entrano: l'RSI settimanale tocca 30 solo 4 volte in nove anni, marzo 2020 per tutti e due i fondi e maggio e giugno 2022 per TQQQ; ne entra una sola, a maggio 2022, che perde 25.145 dollari; le altre trovano i limiti pieni di put), solo SOXL 0,86, strike al 10% sotto l'apertura 0,85: tutte vicine, tutte con il 2022 negativo. Solo TQQQ (0,39) è molto più debole: la volatilità di TQQQ (3 × VXN) è sotto il 50% quasi sempre nel 2017 (nessuna put), 2023 e 2024 e le put sono poche (127 in nove anni). Il controllo senza filtri (variante 6, una put al mese) rende meno (8,1% l'anno, Sharpe 0,64) ma perde molto meno nel 2020 (1,4%) e nel 2022 (-7,3%): non mostra che i filtri del post (giorno rosso, volatilità, 5%) portino un vantaggio sul rischio; portano più dimensione e più rendimento ma anche le perdite di coda (30% del conto per posizione, più posizioni insieme).
Quasi tutto il risultato dipende da SOXL e dal premio del 10% scelto da noi sulla volatilità realizzata: con la stima alternativa (SOXL = 3 × 1,3 × VXN) lo Sharpe della variante 1 scende a 0,70 e quello della 3 a 0,60.

## Anomalie e possibili errori di motore o dati
* **Nessun errore trovato nel motore**: controllati i frazionamenti (vedi VERIFICA.md), il delta di tutte le put vendute è -0,300 (differenza sotto 0,001), il conto senza operazioni cresce solo dei contanti (test), nessun dato dopo il 31 dicembre 2024.
* **Alpaca parte dal 4 gennaio 2016** (non dal 2015 come scritto nelle regole): niente riscaldamento per σ20 di SOXL (primo dato circa 1° febbraio 2016) e per l'RSI settimanale (primo dato aprile 2016); nel 2016 e per le LEAP il segnale è quindi più povero (VERIFICA.md 1).
* **Il t robusto della variante 1 è 2,97 con l'esame di prova_001 e 2,75 con il tetto ai giorni veri** (stessa scelta delle prove 60-68: i giorni efficaci non superano quelli veri): sotto 3 in entrambi i modi, ma vicino.
* **Anni a rendimento zero**: la variante 4 non ha nessuna put nel 2017 (rendimento oltre i contanti esattamente zero) e conta come anno non positivo; vale per l'esame scritto («ogni anno positivo»).
* **SOXL domina**: nella variante 1, 214 put su 239 sono su SOXL, perché la sua volatilità (1,10 × σ20) è quasi sempre più alta di 3 × VXN. La variante 1 è quindi quasi la 3.
* **Il 5% del premio sulla garanzia** non blocca molto: 239 put in nove anni (26 l'anno, quasi il tetto di 36). Il tetto vero è quello dei 3 al mese.
* Il 90% delle put si chiude al 50% (215 su 239); le 22 assegnate (9%) perdono quasi tutto il guadagno: due assegnazioni del marzo 2020 valgono -33,7% del conto, 11 del 2022 -52,1% del conto di inizio anno (risultato di ciascuna put assegnata, premio compreso).
* La discesa massima (-44%) e la peggiore perdita singola (-69.881 dollari su una put SOXL del 12 agosto 2024) arrivano con dimensioni che crescono con il conto (reinvestire tutto): un conto piccolo avrebbe lotti da 100 azioni (limite scritto, non simulato).

## Varianti non previste che proporrei (non eseguite)
1. Rifare la variante 1 con **prezzi veri di opzioni** (Cboe DataShop, HistoricalOptionData.com, FirstRate Data: a pagamento, costo da chiedere al proprietario): è l'unico modo di sapere se il premio per il rischio di volatilità c'è davvero sui fondi a leva.
2. Dimensione ridotta dopo ogni assegnazione o dopo una discesa del conto oltre una soglia (il rischio di coda è proprio nell'effetto leva del reinvestire tutto).
3. Un filtro di tendenza (fondo sopra la media a 200 giorni) per non vendere put nei ribassi del 2022: da provare solo come prova nuova con le sue regole.

## Domande aperte
1. Si vuole spendere per i prezzi veri di opzioni (proposta 1) prima di decidere qualunque cosa su questa idea? La simulazione non può rispondere alla domanda sul premio per il rischio di volatilità.
2. L'esame chiede ogni anno positivo: per le strategie con quasi nessuna operazione in un anno (variante 4, 2017) l'anno a zero conta come negativo. Conferma la lettura letterale?
3. Alpaca non ha dati del 2015: va bene lasciare il riscaldamento mancante (VERIFICA.md 1) o si vuole il 2015 da un'altra fonte per le prove future con indicatori a lunga finestra?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (scritta prima di ogni rendimento), punti 1-19. Le principali: dimensione sul valore del conto alla chiusura del segnale; garanzia e premio per azione aggiustata con F = raw/split; il 5% si controlla all'ordine con il prezzo di apertura; la chiusura al 50% usa il prezzo teorico contro il premio incassato dopo lo scarto; valutazione di fine giorno al prezzo di chiusura (put) o di vendita (LEAP) con mezzo scarto; assegnazione senza assegnazione anticipata; confronto del titolo tenuto senza costi; esposizione media = garanzie sul valore del conto; N=7 con V dalle 6 varianti (come le prove 60-68); un anno senza operazioni a rendimento oltre i contanti zero conta come non positivo.
