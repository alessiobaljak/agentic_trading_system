# Prova 041: i tre schermi di Elder. Risultati sul 2016-2024

Calcolata il 1° gennaio 2027. Il 2025-2026 non è stato aperto. Nessun risultato di altre prove visto.

## Riepilogo
**Versione fissata A (candele di 4 ore, 28 coppie): esame intero: no.**

| Condizione dell'esame | Valore di A | Passa |
|---|---|---|
| Guadagno netto positivo | -21,8% l'anno; 10.000 $ diventano circa 1.090 $ | no |
| Nessun anno in perdita | tutti e nove in perdita, 2016-2024 | no |
| t robusto almeno 3 | -10,82 | no |
| Probabilità almeno 0,80 | 0,00 | no |

B e C falliscono nello stesso modo. Prima delle spese il guadagno medio per operazione è circa zero (-0,001%); la spesa di prezzo è 0,042%: ne sarebbe servito almeno 0,045% lordo per pareggiare.

## La prova come è scritta
`REGOLE.md` (commit ddf4b766): tendenza dalla pendenza dell'istogramma del MACD sul giorno, ritorno con lo stocastico su candele di 4, 2 o 1 ora, ordine a stop oltre l'ultima candela, protezione, pareggio, incasso, uscita se la tendenza gira. Posizione 0,25 volte il conto, al massimo 5 volte in tutto e 1,5 per valuta. Letture in `AMBIGUITA.md` (scritte alle 18:12, la 21 alle 18:13, prima di ogni rendimento).

## Implementazione
`motore.py` (candele, attesa, operazioni, conto), `esegui.py` (calcolo intero), `controllo_mano.py`, `gennaio_2015.py`. Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`, `banche_centrali.csv`. Nessun commit fatto. Nessun numero casuale nel calcolo; il seme 41 serve solo a scegliere le operazioni del controllo a mano.

## Controllo a mano (prima del calcolo intero, versione A)
Rifatte dai minuti grezzi tre operazioni scelte con seme fisso. Ora di New York.

| | Acquisto EURUSD | Vendita USDJPY | Protezione EURUSD |
|---|---|---|---|
| Entrata | 6 ott 2021, 10:50 | 12 set 2024, 07:05 | 19 set 2023, 21:41 |
| Primo schermo | istogramma di ieri sopra l'altro ieri: su | di ieri sotto: giù | di ieri sopra: su |
| Secondo schermo | stocastico 18 alle 05:00, poi 11 | 81, 89, 84 (attesa di vendita) | 30, poi 18 |
| Livello e prezzo d'entrata | ritrovati | ritrovati, con lo scarto per 3 (12:00 di Londra) | ritrovati |
| Uscita | alle 18:00: la tendenza gira alle 17:00 | incasso alle 17:00 con stocastico 25 | protezione alle 02:00, con lo scarto per 3 (7:00 di Londra) |
| Differenza pagata | 0,0129% all'entrata | 0,0631% all'uscita (ora 17) | 0,0134% all'entrata |
| Netto | -0,0198% | +0,4003% | -0,131% |
| Interessi | una notte di mercoledì, tripla: -0,0115% (euro -0,50%, dollaro 0,125%) | una notte di giovedì: -0,0163% (dollaro 5,375%, yen 0,25%) | nessuna notte |

Protezione, pareggio (raggiunto nella vendita alle 15:35) e minuto d'uscita ricalcolati a parte tornano. Segno degli interessi giusto con il dollaro dietro e davanti.

## Versioni provate
Tre (A, B, C), più le letture accanto. Registro: `varianti.csv`. Una riga «interrotta»: il primo lancio di B è stato fermato dal limite di tempo del comando (10 minuti); ho reso più veloce il programma senza cambiare regole e rilanciato tutto da capo. La serie di A dei due lanci è identica.

## Risultati per versione (28 coppie, gruppo giudicato)
| | A (4 ore) | B (2 ore) | C (1 ora) |
|---|---|---|---|
| Esame | no | no | no |
| Operazioni (l'anno) | 19.781 (2.198) | 57.503 (6.389) | 124.007 (13.779) |
| Rendimento l'anno | -21,8% | -53,7% | -81,0% |
| Discesa più grande | -89,1% | -99,9% | -100% |
| Sharpe | -3,61 | -7,86 | -14,52 |
| t robusto / probabilità | -10,82 / 0,00 | -22,67 / 0,00 | -42,58 / 0,00 |
| Mesi in guadagno su 100 | 13,9 | 2,8 | 0 |
| Lordo medio a operazione | -0,0012% | -0,0047% | -0,0046% |
| Spesa di prezzo (differenza + scarto) | 0,0416% (0,0369 + 0,0047) | 0,0421% | 0,0427% |
| Interessi medi a operazione | -0,0016% | -0,0009% | -0,0005% |
| Netto medio a operazione | -0,044% | -0,048% | -0,048% |
| Operazioni in guadagno | 32,7% | 31,5% | 31,1% |
| Uscite: protezione / incasso / tendenza / pareggio | 8.758 / 6.031 / 2.861 / 2.127 | 28.353 / 18.276 / 5.477 / 5.386 | 66.382 / 44.203 / 4.204 / 9.206 |
| Durata mediana | 8,3 ore | 4,5 ore | 2,5 ore |
| Differenza fra i prezzi, punti di conto l'anno | 20,3 | 59,5 | 129,8 |
| Scarto, punti l'anno | 2,6 | 7,8 | 17,3 |
| Interessi incassati / pagati, punti l'anno | +0,29 / -1,18 | +0,52 / -1,89 | +0,65 / -2,20 |
| Perdita peggiore dentro il giorno | -2,5% (12 feb 2016) | -3,6% (12 feb 2016) | -4,0% (23 mar 2020) |
| Entrate saltate: limite totale / per valuta | 3 / 104 | 52 / 589 | 231 / 1.592 |
| Esposizione massima per valuta / leva massima a fine giorno | 1,50 / 4,70 | 1,50 / 4,98 | 1,50 / 5,10 |
| Candele non valide | 3,2% | 2,2% | 0,03% |

I «punti di conto» sono la somma di un quarto del guadagno di ogni operazione, senza interesse composto. La leva oltre 5 a fine giorno viene da perdite dopo l'apertura, non da nuove entrate.

## Per anno
| Anno | A 28 | B 28 | C 28 | A 48 | B 48 | C 48 |
|---|---|---|---|---|---|---|
| 2016 | -20,6% | -52,6% | -78,4% | -43,9% | -80,1% | -97,1% |
| 2017 | -15,7% | -48,5% | -78,6% | -36,0% | -81,6% | -97,4% |
| 2018 | -24,5% | -51,3% | -78,8% | -50,4% | -83,0% | -97,4% |
| 2019 | -16,7% | -48,0% | -75,8% | -38,6% | -79,7% | -95,8% |
| 2020 | -23,9% | -52,6% | -79,6% | -52,8% | -86,2% | -98,3% |
| 2021 | -20,0% | -58,7% | -83,1% | -49,3% | -86,6% | -98,3% |
| 2022 | -31,2% | -60,2% | -86,8% | -62,0% | -92,0% | -99,3% |
| 2023 | -20,8% | -49,2% | -81,0% | -42,2% | -80,7% | -98,2% |
| 2024 | -21,8% | -59,3% | -83,9% | -48,7% | -88,4% | -98,6% |

## Letture accanto
| | A | B | C |
|---|---|---|---|
| Tutte le 48: rendimento l'anno | -47,7% | -84,9% | -98,0% |
| Tutte le 48: Sharpe / t | -6,78 / -18,66 | -14,01 / -34,33 | -24,55 / -55,22 |
| Tutte le 48: mesi in guadagno su 100 | 2,8 | 0 | 0 |
| 28 con differenza doppia: rendimento l'anno | -40,4% | -79,0% | -96,4% |
| 48 con 20 punti in più per chi è venduto in lire | -47,9% | -85,1% | -98,1% |

Tutte: esame intero: no, con tutti gli anni in perdita. L'interesse sulla lira non cambia l'esito.

**Acquisti e vendite (28), punti di conto sommati sui nove anni.** A: 9.623 acquisti, lordo -0,0074%, netto -0,042%, -102 punti; 10.158 vendite, lordo +0,0047%, netto -0,046%, -118 punti. Tutti e due i versi perdono ogni anno. B: -312 e -374 punti; C: -664 e -816.

**Per valuta (A, 28), punti di conto sommati sui nove anni, metà di ogni operazione a ciascuna valuta.** NZD -43,5; CHF -38,5; AUD -33,2; CAD -28,1; GBP -25,9; EUR -20,5; JPY -16,6; USD -13,2. Nessuna valuta in guadagno.

**Giorni da ricordare (28, chiusura del giorno / peggiore dentro il giorno).**
| Giorno | A | B | C |
|---|---|---|---|
| 7 ott 2016 | -1,34% / -1,59% | -2,20% / -2,23% | -0,76% / -0,84% |
| 3 gen 2019 | -0,42% / -0,45% | +0,58% / -0,06% | -0,58% / -0,99% |
| 5 ago 2024 | +0,26% / -0,27% | -0,23% / -0,48% | -1,08% / -1,14% |
| 15 gen 2015 (a parte) | +0,41% / -3,00% | -3,37% / -3,61% | +2,77% / -1,24% |

Il 15 gennaio 2015 è poco affidabile: gli ordini a stop si riempiono al livello con i dati al minuto, mentre quel giorno il franco ha saltato.

## Le 48 coppie da sole (posizione 1 volta il conto)
In guadagno: **0 su 48** in A, B e C. Nessuna passa l'esame. Prima delle spese il guadagno medio è positivo in 17 coppie (A), 15 (B), 11 (C). In A nessuna ha meno di 5 anni in perdita; 31 li hanno tutti e nove; il rendimento mediano è -4,7% l'anno. Dettaglio in `per_coppia.csv`; nessuna coppia legata fra le prime cinque di A.

Rendimento all'anno:
| | Prime cinque | Ultime cinque |
|---|---|---|
| A | USDJPY -0,2; EURGBP -1,1; GBPUSD -1,2; GBPJPY -1,4; USDCAD -1,4 | USDCZK -10,5; EURCZK -11,6; EURTRY -14,2; USDTRY -16,8; ZARJPY -17,4 |
| B | EURUSD -4,0; GBPUSD -4,1; USDJPY -4,8; EURDKK (legata) -6,0; USDCAD -6,5 | EURCZK -27,4; USDCZK -28,1; USDTRY -29,3; EURTRY -38,0; ZARJPY -41,5 |
| C | EURDKK (legata) -8,5; EURUSD -9,3; USDHKD (legata) -11,1; USDJPY -11,4; EURJPY -11,9 | EURPLN -47,0; USDHUF -50,2; USDCZK -50,5; EURTRY -61,1; ZARJPY -70,2 |

## Sensibilità alle versioni vicine
Più la candela è corta, più operazioni e più perdita. Il lordo resta circa zero in tutte e tre; la differenza doppia peggiora e basta.

## Anomalie e possibili errori
* Uscite a mercato arrivate più di 30 minuti dopo l'ora dovuta (28 coppie): A 326, di cui 297 oltre un giorno (soprattutto il fine settimana); B 437 (311); C 1.009 (330).
* Uscite nello stesso minuto dell'entrata: A 74, B 249, C 1.262 (distanza della protezione piccola rispetto alla spesa).
* Le operazioni sono più di quelle contate nelle regole (A 2.198 l'anno contro 1.685): le protezioni chiudono presto e la coppia rientra.
* Sulle 48, versione C, l'esposizione per valuta registrata arriva a 1,75: il conto è sceso e le posizioni vecchie pesano di più; entrano solo operazioni che la riducono (lettura 21).
* Chi esce a mercato alla chiusura delle 17:00 di New York paga la differenza larga di quell'ora (chi ricompra).
* Nessun comando fermato dal blocco. Nessun errore trovato negli strumenti comuni. `tassi.csv` comincia il 28 dicembre 2015: per il 2015 ho usato i primi tassi (lettura 19).
* Controlli automatici sulle operazioni: nessuna entrata fra le 16:55 e le 18:00, nessuna sovrapposizione sulla stessa coppia.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Non verificato
Nessuna revisione indipendente. Controllo a mano su tre operazioni della sola versione A. Il 2025-2026 non è stato aperto. La perdita dentro il giorno usa il primo prezzo di ogni minuto, non il massimo o il minimo, e non conta gli interessi. Il prezzo d'acquisto per la protezione di chi ha venduto è ricostruito dalla tabella delle differenze, non dagli scambi veri. Il libro di Elder non è stato letto.

## Fatti per la scheda
* `tassi.csv` comincia il 28 dicembre 2015: `spese.notte` non ha tassi per calcoli a parte sul 2015 (per esempio il 15 gennaio).
* Nelle candele di 4 ore delle 28 coppie principali e incroci (2015-2024) circa 3 su 100 hanno almeno un'ora con meno di 15 minuti; con candele di 2 ore circa 2 su 100, di 1 ora meno di 1 su 1.000.

## Letture delle regole scelte
Sono le ventuno di `AMBIGUITA.md`. Le più pesanti: la candela delle 17:00 usa la tendenza del giorno che comincia; l'incasso vale anche per la candela d'entrata; per chi ha venduto il prezzo d'acquisto di ogni minuto usa la differenza di quel minuto; le finestre delle notizie valgono per tutte le coppie.
