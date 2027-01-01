# Prova 359: vendere la moneta che Binance rende prendibile in prestito

## Riepilogo
Nessuna delle tre versioni passa l'esame. Solo 2021-2024; il 2025-2026 non è stato letto. In ogni anno meno di 30 eventi: **pochi casi in tutti gli anni, pochissimi nel 2024**.
Le tabelle di questo file sono scritte dal programma dai suoi risultati. **Chi ha calcolato non le ha potute rileggere**: il blocco sull'indipendenza delle prove gli ha fermato la lettura di `rilettura.txt` e di `misure.json` nella sua cartella.
Ha visto a schermo: conto composto, somma, discesa, Sharpe e numero di operazioni per versione, i rendimenti per anno, l'esame e il controllo a caso.

## La prova come è scritta
`TRECENTOCINQUANTANOVESIMA.md` con «Chiuso prima del calcolo» (punti 1-10). Vendita a mercato del perpetuo, 10% del conto, al massimo 5 posizioni, copertura comprata in Bitcoin, uscita a tempo (A 7, B 3, C 30 giorni), senza stop.

## Implementazione
`research/programma7/trecentocinquantanovesima.py` (eventi, conto, controlli) e `trecentocinquantanovesima_rapporto.py` (questo file). Non salvati in git: il commit scritto nel registro è quello del momento del calcolo.
Rifare: `python3 -m research.programma7.trecentocinquantanovesima eventi | versioni | caso`, poi il modulo del rapporto. Seme 359.

## Eventi
60 eventi (18, 21, 17, 4), istanti 9, 13, 14, 4, come nelle regole chiuse. **Rilettura delle 60 monete sul testo: tolte 0**; tutte sono dichiarate nel titolo o nella frase come rese prendibili in prestito.
Durante il lavoro i testi in casa sono passati da 2.803 a 2.935 annunci (scarico di un'altra sessione, alle 21:10 UTC); i conteggi per anno e per istante sono rimasti uguali.

## Versioni provate
Tre, quelle dichiarate (A principale, B, C). Registro: `research/trials/359.csv`.

## Esame
| condizione | A | B | C |
|---|---|---|---|
| netto positivo (somma delle settimane) | no (-10,09%) | sì (+0,18%) | no (-44,60%) |
| ogni anno positivo | no (2021 -36,12%; 2022 +11,58%; 2023 +3,85%; 2024 -6,76%) | no (2021 -9,41%; 2022 +8,34%; 2023 +4,19%; 2024 -7,47%) | no (2021 -59,33%; 2022 +13,54%; 2023 -11,70%; 2024 -15,64%) |
| t robusto, serve 3 | -0,66 | 0,02 | -1,04 |
| probabilità che non sia fortuna, serve 0,80 | 0,24 | 0,51 | 0,12 |
| esito | NON PROMETTENTE | NON PROMETTENTE | NON PROMETTENTE |

Nella riga «ogni anno positivo» il numero è quello dell'esame: media delle settimane dell'anno per 52, dalla prima posizione in poi (gli zeri iniziali sono tolti). Il rendimento vero di ogni anno è nella tabella per anno.
B ha la somma delle settimane appena positiva e il conto composto in perdita.

## Risultati per versione
| misura | A (7 giorni) | B (3 giorni) | C (30 giorni) |
|---|---|---|---|
| operazioni | 59 | 59 | 46 |
| conto composto | -10,75% | -0,39% | -43,03% |
| somma delle settimane | -10,09% | +0,18% | -44,60% |
| conto finale (da 1.000) | 892,47 | 996,05 | 569,68 |
| discesa più grande | -18,71% | -8,65% | -45,41% |
| Sharpe giorni (365) | -0,37 | 0,00 | -0,50 |
| Sharpe settimane (52) | -0,32 | 0,01 | -0,48 |
| lordo, USDT | -92,43 | 9,97 | -426,97 |
| di cui monete vendute | -38,95 | 120,47 | -312,20 |
| di cui Bitcoin | -53,49 | -110,50 | -114,78 |
| commissioni, USDT | 9,99 | 10,94 | 6,64 |
| scarto di prezzo, USDT | 3,07 | 3,36 | 2,07 |
| funding monete, USDT | 5,38 | 4,05 | 22,45 |
| funding Bitcoin, USDT | -7,43 | -3,67 | -17,09 |
| costo medio per operazione, USDT | 0,22 | 0,24 | 0,19 |
| durata media, giorni | 7,00 | 3,00 | 30,00 |
| quota vinte | 54,24% | 61,02% | 67,39% |
| vincita media, USDT | 9,47 | 6,58 | 13,58 |
| perdita media, USDT | -15,21 | -10,47 | -56,76 |
| uscite per tipo | tempo 59 | tempo 59 | tempo 46 |
| senza la settimana migliore | -14,44% | -2,59% | -50,35% |
| senza i 5 giorni migliori | -19,34% | -7,93% | -62,37% |
| massimo scoperto sul conto | 9,76% | 4,89% | 9,98% |
| contatori | saltati_minimo 1, btc_sotto_minimo 2 | saltati_minimo 1 | saltati_minimo 8, ridotti_tetto 9, btc_sotto_minimo 9, saltati_posti 5, saltati_posti_2022 5, saltati_passo_btc 1 |

## Risultati per anno (anno d'entrata per le operazioni, giorni veri per il composto)
| ver. | anno | entrate | composto | somma sett. | lordo | spese | funding | netto | vinte | discesa |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | 17 | -16,49% | -18,75% | -160,41 | 3,82 | 0,59 | -163,64 | 7.0 | -17,10% |
| A | 2022 | 21 | +10,37% | +11,58% | 93,94 | 4,36 | -4,22 | 85,36 | 14.0 | -4,76% |
| A | 2023 | 17 | +3,80% | +3,85% | 40,07 | 3,96 | -1,11 | 34,99 | 10.0 | -4,50% |
| A | 2024 | 4 | -6,72% | -6,76% | -66,03 | 0,92 | 2,70 | -64,24 | 1.0 | -7,56% |
| B | 2021 | 17 | -3,57% | -4,89% | -40,17 | 4,00 | 0,35 | -43,82 | 9.0 | -6,35% |
| B | 2022 | 21 | +7,03% | +8,34% | 82,35 | 4,98 | -1,41 | 75,95 | 16.0 | -1,78% |
| B | 2023 | 17 | +4,22% | +4,19% | 47,57 | 4,34 | 0,31 | 43,54 | 10.0 | -2,99% |
| B | 2024 | 4 | -7,40% | -7,47% | -79,78 | 0,97 | 1,13 | -79,62 | 1.0 | -8,65% |
| C | 2021 | 10 | -30,40% | -30,80% | -295,86 | 2,20 | 5,27 | -292,79 | 5.0 | -37,10% |
| C | 2022 | 16 | +11,50% | +13,54% | 79,09 | 2,43 | -7,85 | 68,81 | 13.0 | -16,06% |
| C | 2023 | 17 | -13,65% | -11,70% | -105,21 | 3,59 | 5,18 | -103,62 | 12.0 | -33,94% |
| C | 2024 | 3 | -14,99% | -15,64% | -105,00 | 0,50 | 2,77 | -102,73 | 1.0 | -18,56% |

## Controlli scritti prima
### A caso (200 estrazioni, seme 359)
|  | A | B | C |
|---|---|---|---|
| strategia, composto | -10,75% | -0,39% | -43,03% |
| a caso, mediana | +3,80% | +3,55% | +5,07% |
| a caso, dal 5% al 95% | -10,21% / +16,09% | -5,17% / +10,53% | -42,73% / +29,08% |
| estrazioni peggiori della strategia | 4,50% | 25,00% | 4,50% |
| idem per somma delle settimane | 5,00% | 26,50% | 2,00% |
| idem per Sharpe | 9,50% | 25,50% | 4,50% |
| operazioni medie a caso | 59,81 | 59,83 | 47,59 |

### Ritardo di un'ora e senza copertura
| ver. | controllo | op. | composto | somma sett. | discesa | Sharpe | per anno |
|---|---|---|---|---|---|---|---|
| A | entrata e uscita un'ora dopo | 59 | -10,84% | -10,09% | -19,98% | -0,31 | 2021 -17,67%; 2022 +11,04%; 2023 +3,41%; 2024 -5,68% |
| B | entrata e uscita un'ora dopo | 59 | -1,10% | -0,39% | -8,46% | -0,02 | 2021 -3,91%; 2022 +7,07%; 2023 +3,39%; 2024 -7,02% |
| C | entrata e uscita un'ora dopo | 46 | -44,99% | -47,65% | -47,33% | -0,51 | 2021 -31,55%; 2022 +10,44%; 2023 -15,40%; 2024 -13,98% |
| A | senza copertura in Bitcoin | 59 | -2,84% | -1,50% | -13,98% | -0,05 | 2021 -9,68%; 2022 +20,79%; 2023 -2,62%; 2024 -8,55% |
| B | senza copertura in Bitcoin | 59 | +12,37% | +12,49% | -9,83% | 0,49 | 2021 +1,04%; 2022 +16,40%; 2023 +4,14%; 2024 -8,26% |
| C | senza copertura in Bitcoin | 48 | -41,26% | -36,59% | -53,62% | -0,32 | 2021 -19,85%; 2022 +29,81%; 2023 -19,29%; 2024 -30,05% |

### Perpetuo giovane contro gli altri (descrittivo; età fino al giorno prima dell'annuncio)
| ver. | gruppo | op. | netto, USDT | netto medio sul conto | vinte |
|---|---|---|---|---|---|
| A | perpetuo con meno di 90 giorni | 7 | -3,31 | -0,03% | 5.0 |
| A | le altre | 52 | -104,22 | -0,19% | 27.0 |
| B | perpetuo con meno di 90 giorni | 7 | -55,45 | -0,73% | 4.0 |
| B | le altre | 52 | 51,51 | +0,10% | 32.0 |
| C | perpetuo con meno di 90 giorni | 6 | -146,02 | -2,64% | 4.0 |
| C | le altre | 40 | -284,30 | -0,76% | 27.0 |

### Perdite peggiori e conto ai prezzi peggiori
**A**: discesa ai prezzi peggiori -19,27% (fondo il 2022-01-04). Operazioni peggiori sul conto (moneta, netto sul conto, salita massima contro): SAND -8,01%, +72,84%; NEAR -7,40%, +85,41%; MANA -5,12%, +49,96%; TURBO -3,44%, +50,44%; WIF -3,28%, +83,31%. Salite più forti contro durante l'operazione: NEAR +85,41% (alla fine -75,20% per chi è venduto); WIF +83,31% (alla fine -41,01% per chi è venduto); SAND +72,84% (alla fine -69,57% per chi è venduto); NKN +71,69% (alla fine -11,89% per chi è venduto); TURBO +50,44% (alla fine -39,32% per chi è venduto).
**B**: discesa ai prezzi peggiori -9,94% (fondo il 2021-11-25). Operazioni peggiori sul conto (moneta, netto sul conto, salita massima contro): WIF -6,48%, +75,24%; NEAR -3,66%, +46,27%; MANA -2,74%, +49,96%; SAND -2,32%, +35,67%; YFI -1,50%, +17,18%. Salite più forti contro durante l'operazione: WIF +75,24% (alla fine -68,02% per chi è venduto); MANA +49,96% (alla fine -25,94% per chi è venduto); NEAR +46,27% (alla fine -39,98% per chi è venduto); TLM +36,10% (alla fine +6,88% per chi è venduto); SAND +35,67% (alla fine -21,46% per chi è venduto).
**C**: discesa ai prezzi peggiori -47,25% (fondo il 2024-10-15). Operazioni peggiori sul conto (moneta, netto sul conto, salita massima contro): ARK -23,11%, +329,36%; TURBO -14,27%, +202,86%; SAND -14,03%, +260,37%; NEAR -12,18%, +132,44%; SKL -10,48%, +150,09%. Salite più forti contro durante l'operazione: ARK +329,36% (alla fine -268,59% per chi è venduto); SAND +260,37% (alla fine -111,12% per chi è venduto); TURBO +202,86% (alla fine -156,73% per chi è venduto); SKL +150,09% (alla fine -103,15% per chi è venduto); MANA +132,98% (alla fine -32,61% per chi è venduto).

## Sensibilità alle versioni vicine
Solo il confronto fra A, B e C (metodo, punto 62). Nessuna ha netto, t e probabilità sufficienti.

## Anni 2018-2020
Senza, come dice la regola (entrata a ore).

## Anomalie e possibili errori
* Nel controllo a caso la mediana è sopra la strategia in tutte e tre le versioni.
* BTTC è una sigla nuova di una moneta (BTT) che si poteva già prendere in prestito: il testo la dichiara nuova ed è rimasta.
* Alcune monete «new assets on Cross Margin» potevano essere già prendibili sul margine isolato con un annuncio che non è in casa.
* I contratti con l'età, le salite contro e il massimo scoperto non sono stati riletti da chi ha calcolato.
* La liquidazione non è simulata.
* La rilettura al minuto dei dieci giorni peggiori non si fa: nessuna versione passa l'esame. Nessun dato scaricato.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna sul calcolo. Una sul blocco: ferma chi calcola sui file della sua stessa cartella (`risultati_trecentocinquantanovesima`); se è il nome della cartella, conviene scriverlo nell'incarico.

## Letture delle regole scelte da chi ha calcolato
* Tetto all'apertura: se le posizioni aperte sono salite di valore, la nuova si riduce perché vendute più copertura stiano nel 100% (contatore «ridotti_tetto»).
* La quota è calcolata sul conto all'apertura dell'ora, dopo prezzi e funding e prima delle spese.
* La copertura si ritocca solo alle ore con un'entrata o un'uscita; sotto 50 USDT un aumento si salta (contatore «btc_sotto_minimo»).
* Funding, spese e risultato del Bitcoin sono divisi fra le operazioni in proporzione al valore (le spese del ritocco fra le operazioni che lo causano).
* Con il ritardo di un'ora partono un'ora dopo sia l'entrata sia l'uscita a tempo.
* Nel controllo a caso ogni estrazione usa gli eventi nello stesso ordine della strategia; la quantità segue il conto di quella estrazione.
* Minimo e passo: da `minimi_binance.json`; moneta assente, minimo 5 USDT e nessun passo.

## Fatti per la scheda
* Negli annunci di Binance sul margine le monete rese prendibili in prestito stanno di solito prima di «as new borrowable assets»; le sole coppie nuove riguardano spesso monete già prendibili.
* Dal 2024 molti arrivi sul margine sono annunciati insieme al resto («on Earn, Convert, Margin & Futures»).
