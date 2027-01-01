# Prova 026: la candela estrema senza notizie che torna indietro. Risultati 2016-2024

## Riepilogo
**Esame intero: no.** In tutte le letture il netto è negativo. Gruppo delle 28 coppie, versione fissata A: rendimento all'anno -11,28%, tutti e nove gli anni in perdita, t robusto -6,14, probabilità 0,00. Il guadagno medio per operazione prima delle spese è 0,004% (le regole indicavano 0,03% come minimo sotto il quale l'idea fallisce); le spese sono 0,039%. Nessuna delle 48 coppie da sola guadagna con la versione A.

## La prova come è scritta
`REGOLE.md` (salvata in git prima del calcolo, non toccata). Candela da 1 o 4 ore con corpo almeno K volte la mediana della stessa ora nei 60 giorni prima, senza notizie; si entra contro, obiettivo a metà del corpo, protezione un corpo oltre, uscita a tempo. A: 1 ora, K 5, 4 ore (fissata). B: 1 ora, K 8, 4 ore. C: 4 ore, K 4, 12 ore.

## Implementazione
`segnale.py` (candele, misura, esclusioni), `motore.py` (operazioni minuto per minuto), `gruppo.py` (portafoglio, coppie da sole, esame, file), `controllo_mano.py`. Letture in `AMBIGUITA.md` (chiuse alle 14:23 UTC, prima di ogni rendimento). Nessun salvataggio fatto da chi calcola. Nessun elemento casuale nel calcolo (il controllo a mano sceglie con seme 26). La colonna `commit_regole` di `varianti.csv` contiene l'impronta più recente del deposito al momento del calcolo (3d9c3494 nelle prime righe, ddd6a341 nelle altre), non quella del salvataggio delle regole, che è 1d5a4699. `motore.py` e `gruppo.py` risultano salvati da altri durante il lavoro e poi corretti (unità di tempo, ordine delle colonne): la versione da salvare è quella nella cartella.

## Controllo dei dati e dei casi
48 coppie, nove anni ciascuna. Casi l'anno per coppia nel gruppo (senza le decisioni di banca centrale): A 66,5, B 17,8, C 36,3 (regole: 67, 18, 37), corpo mediano 0,29%, 0,46%, 0,53% (uguali). Nelle altre 20: 113, 39, 39 (regole: 117, 41, 46).

## Controllo a mano (prima del calcolo intero)
Rifatte con un programma separato, minuto per minuto; coincidono ora e prezzo di entrata e di uscita, motivo e guadagno. Ore di Greenwich, prezzi non riportati.

| Coppia | Lato | Entrata | Differenza, scarto all'entrata | Uscita | Motivo | Differenza, scarto all'uscita |
|---|---|---|---|---|---|---|
| GBPUSD | compra | 30/9/2022 11:00 | 0,061%, 0,006% (per 3: 12:00 di Londra) | 13:31 | obiettivo | 0,020%, 0,002% |
| EURJPY | vende | 13/3/2020 05:00 | 0,022%, 0,002% | 06:05 | obiettivo | 0,021%, 0,002% |
| AUDNZD | vende | 24/6/2020 03:00 | 0,028%, 0,002% | 06:01 | protezione | 0,080%, 0,006% (per 3: 7:00 di Londra) |
| USDCAD | vende | 31/7/2018 03:00 | 0,019%, 0,002% | 06:59 | obiettivo | 0,018%, 0,002% |
| EURCHF | vende | 18/6/2019 14:00 | 0,056%, 0,006% (per 3: 10:00 di New York) | 14:44 | obiettivo | 0,019%, 0,002% |

Interessi della notte: USDTRY comprata, 16/11/2021, tassi 0,13% e 16%, margine 4%: -0,0552% rifatto a mano e dal motore.
Non controllati a mano: un'uscita a tempo e la protezione di un acquisto.

## Versioni provate
Tre (A, B, C), tutte in `varianti.csv`, con le letture di accanto (differenza doppia). Prime tre righe: un avvio interrotto da chi calcola perché troppo lento (unità di tempo diverse nelle ricerche dentro `motore.py`), prima di ogni risultato e di ogni file; corretto solo quello, le operazioni del controllo a mano sono rimaste identiche.

## Risultati per versione

### Gruppo delle 28 (decidono)
| | A (fissata) | B | C |
|---|---|---|---|
| Esame | no | no | no |
| Netto positivo | no | no | no |
| Anni in perdita | tutti (9) | 2016, 2018, 2019, 2021, 2023, 2024 | 2017-2024 |
| t robusto (serve 3) | -6,14 | -1,41 | -3,86 |
| Probabilità (serve 0,80) | 0,00 | 0,01 | 0,00 |
| Rendimento all'anno | -11,28% | -2,16% | -6,49% |
| Sharpe | -2,17 | -0,49 | -1,37 |
| Discesa più grande | -65,9% | -17,8% | -47,1% |
| Peggiore dentro il giorno (24/6/2016) | -13,5% | -12,3% | -6,5% |
| Mesi in guadagno su 100 | 13,0 | 40,7 | 28,7 |
| Operazioni (l'anno) | 15.454 (1.717) | 3.956 (440) | 8.302 (922) |
| Operazioni in guadagno | 55,1% | 57,3% | 54,6% |
| Uscite a obiettivo / protezione / tempo | 48,5 / 24,7 / 26,8% | 46,8 / 20,9 / 32,3% | 45,7 / 22,6 / 31,7% |
| Media per operazione prima delle spese | +0,0042% | +0,0146% | -0,0036% |
| Differenza, scarto | 0,0336%, 0,0050% | 0,0335%, 0,0049% | 0,0278%, 0,0043% |
| Media per operazione dopo le spese | -0,0343% | -0,0237% | -0,0357% |
| Somma sul conto: prima delle spese | +13,1% | +11,6% | -5,9% |
| Differenza, scarto (somma sul conto) | -103,7%, -15,5% | -26,5%, -3,8% | -46,2%, -7,1% |
| Interessi pagati / incassati | -0,002% / 0 | 0 / 0 | -0,003% / 0 |
| Con differenza doppia: rendimento all'anno | -21,88% | -5,24% | -11,76% |
| Saltate per il limite di 25 | 4 | 1 | 4 |

### Altre 20 insieme
| | A (si legge) | B | C |
|---|---|---|---|
| Esame | no | no | no |
| Anni in perdita | tutti | tutti | tutti |
| t robusto, probabilità | -9,81, 0,00 | -6,65, 0,00 | -7,10, 0,00 |
| Rendimento all'anno | -36,20% | -14,86% | -13,42% |
| Sharpe, discesa | -8,18, -98,2% | -4,28, -76,4% | -3,81, -73,0% |
| Mesi in guadagno su 100 | 0,0 | 2,8 | 7,4 |
| Operazioni | 18.795 | 6.480 | 6.595 |
| Obiettivo / protezione / tempo | 35,2 / 45,1 / 19,8% | 34,1 / 44,0 / 21,8% | 38,3 / 34,7 / 27,0% |
| Media prima e dopo le spese | +0,009% / -0,107% | +0,014% / -0,111% | -0,008% / -0,098% |
| Differenza doppia: rendimento all'anno | -58,62% | -27,24% | -23,67% |
| Con lira venduta +20 punti | -36,21% | -14,86% | -13,42% |

La lira venduta più cara non cambia nessun esito (quasi nessuna operazione passa la notte).

## Per anno (conto composto)
| Anno | A 28 | B 28 | C 28 | A 20 | B 20 | C 20 |
|---|---|---|---|---|---|---|
| 2016 | -19,47% | -9,79% | +2,27% | -37,44% | -22,47% | -8,60% |
| 2017 | -7,34% | +0,90% | -8,17% | -28,71% | -10,82% | -8,42% |
| 2018 | -9,40% | -0,07% | -2,94% | -33,25% | -10,37% | -16,15% |
| 2019 | -9,74% | -2,78% | -3,46% | -27,45% | -9,22% | -8,79% |
| 2020 | -7,49% | +5,86% | -16,74% | -59,33% | -31,10% | -28,99% |
| 2021 | -9,38% | -2,37% | -7,33% | -34,66% | -15,23% | -9,77% |
| 2022 | -6,88% | +3,22% | -5,61% | -41,98% | -13,56% | -15,61% |
| 2023 | -5,33% | -1,02% | -5,62% | -25,08% | -7,35% | -8,14% |
| 2024 | -24,32% | -11,97% | -9,52% | -29,36% | -10,45% | -13,82% |

Media prima delle spese per anno, gruppo 28, in %, dal 2016 al 2024:
* A: -0,033 0,007 0,003 0,005 0,035 -0,009 0,027 0,009 -0,034
* B: -0,070 0,047 0,031 0,002 0,074 -0,042 0,087 0,003 -0,079
* C: 0,044 -0,020 0,014 0,010 -0,025 -0,030 0,010 -0,017 -0,014

## Giorni da ricordare (gruppo 28, A / B / C)
* 15 gennaio 2015: non calcolabile (i prezzi della prova cominciano nel 2016 e le spese di quel periodo non sono misurate).
* 7 ottobre 2016: +1,54% / +1,15% / +0,07%.
* 3 gennaio 2019: +0,50% / +0,34% / +1,24%.
* 5 agosto 2024: -5,67% / -4,77% / -1,69%.
* Giorno peggiore: -6,62% (24/6/2016) / -5,53% (24/6/2016) / -4,96% (19/3/2020).

## Valute e coppie (gruppo 28)
Quota del guadagno da una sola valuta: non ha senso, il totale è negativo e tutte le valute sono in perdita. Somma sul conto per valuta (ogni operazione conta per tutte e due), versione A: USD -19,8%, EUR -22,6%, AUD -26,6%, CAD -27,5%, GBP -27,6%, CHF -27,8%, NZD -28,1%, JPY -32,2%. Lato venduto -51,1%, comprato -55,0%. B: tutte negative (da AUD -2,6% a GBP -7,6%). C: da EUR -7,7% a JPY -26,6%.
Esposizione massima su una valuta: 1,4 volte il conto nelle 28; 2,0-2,2 sul dollaro nelle altre 20. Il limite di 25 posizioni (5 volte) è stato raggiunto nelle 28.

## Coppie da sole (1 volta il conto, `per_coppia.csv`)
Passano: 0 su 48 (versione A, 144 Sharpe). In guadagno: A 0, B 4 (AUDJPY +0,70% all'anno, NZDJPY +0,26%, USDCAD +0,11%, EURCAD +0,04%), C 2 (GBPNZD +0,38%, EURCHF +0,04%). Con la differenza doppia: nessuna in nessuna versione.

Prime e ultime cinque, versione A:

| Coppia | Rendimento all'anno | Anni in guadagno | t robusto |
|---|---|---|---|
| GBPUSD | -1,06% | 2 | -1,46 |
| EURUSD | -1,18% | 0 | -2,56 |
| EURGBP | -1,28% | 2 | -2,27 |
| USDCAD | -1,28% | 0 | -3,38 |
| USDCHF | -1,31% | 3 | -2,75 |
| ZARJPY | -12,16% | 0 | -6,71 |
| EURTRY | -16,88% | 0 | -4,62 |
| EURPLN | -18,51% | 0 | -10,80 |
| USDTRY | -22,65% | 0 | -7,09 |
| EURCZK | -28,02% | 0 | -8,65 |

## Sensibilità alle versioni vicine
Alzare la soglia (B) riduce le operazioni a un quarto e la perdita, ma il netto resta negativo; le candele da 4 ore (C) hanno un guadagno medio prima delle spese intorno a zero. La differenza doppia peggiora tutto.

## Giorni e segnali saltati
Segnali non entrati per prezzo mancante entro 30 minuti (48 coppie): A 93 nel 2023 (169 nei nove anni), B 24 nel 2023 (60), C 7 nel 2023 (7). Non entrati perché già oltre l'obiettivo: A 6-35 l'anno, B 0-20, C 0-2. Candele ammesse di ora mancanti o incomplete nel 2023, gruppo 28: 10,2% (1 ora) e 22,7% (4 ore), contro meno dell'1% negli altri anni; altre 20: 14,0% e 30,6%.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni. Le perdite e i guadagni singoli più grandi cadono in date di movimenti noti (23-24/6/2016, 9/3/2020, 26/9/2022).
* Nel 2023 i buchi dei prezzi tolgono molti segnali, soprattutto a C, e una protezione toccata in un buco non si vede.
* Notizie: non c'è un calendario dei dati economici; Canada e Nuova Zelanda non hanno le decisioni nel file. «Senza notizie» è quindi solo in parte verificato.
* Il blocco di indipendenza ha fermato due comandi di chi calcola perché il testo conteneva il percorso della cartella di questa prova in forma abbreviata, senza `forex/ricerca/` davanti. Il primo leggeva solo i file di questa prova: letto il codice del blocco, è stato rifatto con i percorsi interi, che il blocco ammette. Il secondo doveva scrivere questo rapporto: il rapporto è stato scritto con lo strumento di scrittura, senza percorsi abbreviati. Nessun file di altre prove è stato aperto.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Che cosa non è verificato
* Nessuna revisione indipendente. Lo scarto di 0,002% e 0,01% e il per 3 sono stime, non misurate.
* La perdita dentro il giorno usa le chiusure dei minuti, non i massimi e i minimi.
* 2025-2026: non visto.

## Fatti per la scheda
1. Nel 2023, sulle 28 coppie principali e incroci, mancano o sono incomplete (meno di 15 minuti in qualche ora) circa il 10% delle candele di 1 ora e il 23% di quelle di 4 ore che finiscono fra le 19 e le 13 di New York, contro meno dell'1% negli altri anni.
2. L'indice di `dati.minuti` è in microsecondi: cercare con un istante in nanosecondi (`searchsorted`) converte ogni volta tutta la colonna e rallenta di decine di volte.
3. Chi entra a mercato alla fine di una candela di ore cade spesso su un'ora in cui la spesa va per 3 (7:00 e 12:00 di Londra, 10:00 e 14:00 di New York), perché quelle ore sono intere.

## Letture scelte
Tutte in `AMBIGUITA.md` (16 punti più la tabella delle spese).
