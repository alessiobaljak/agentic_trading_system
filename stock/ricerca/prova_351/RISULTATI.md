# Prova 351: comprare chi crolla dopo la chiusura senza comunicati, vendere all'asta del mattino dopo

Calcolata il 1° gennaio 2027. Solo dati fino al 31 dicembre 2024. Il 2025-2026 non è stato aperto.

## Riepilogo

**Esame intero: no.** La versione fissata (A) trasforma 10.000 $ in 1.688 $ (aprile 2016 - dicembre 2024): -18,4% l'anno contro +14,7% dello SPY,
discesa -87,3% contro -33,7%. Anni in perdita oltre gli interessi: 2016, 2017, 2018, 2019, 2021, 2022, 2023 (contati col guadagno composto sono 8: anche il 2020).
Anche B e C perdono. La strategia fa peggio di tutti i 100 giri con un titolo a caso.

| Condizione della lettura (versione A) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -18,4% contro +14,7%; -87,3% contro -33,7% | no |
| 2. Probabilità di Sharpe sopra lo SPY | 0,000006 | no |
| 2. Probabilità sulla serie differenza, con lo sconto per 3 versioni | 0,00005 | no |
| 3. Rimescolato: giri in cui il criterio 1 passa | 0 su 100 (al massimo 5) | sì |
| 4. Nessun anno in perdita oltre gli interessi | 7 anni (8 col composto) | no |
| 4. t robusto almeno 3 | -1,85 (giorni efficaci 1.977 su 2.203 veri) | no |
| 4. Probabilità che non sia fortuna, con lo sconto | 0,001 | no |
| 5. Almeno 150 operazioni e 10 ogni anno | 646; minimo 20 in un anno | sì (misurabile) |

Con i giorni efficaci mai sopra quelli veri l'esito non cambia.

Condizioni di fallimento scritte nelle regole: rientro mediano -0,08% contro spese di 0,13% (sotto le spese: **vero**); guadagno da meno di 10 casi (non c'è guadagno:
somma delle quote di conto -157%, tolte le 9 migliori -241%); anni in perdita (**vero**); rimescolato che passa più di 5 volte su 100 (falso).

## La prova come è scritta
Vedi `REGOLE.md` (non modificato). Letture scelte: `AMBIGUITA.md`.

## Implementazione
Cartella `stock/ricerca/prova_351/`: `comune.py`, `universo.py`, `scarica.py`, `depositi.py`, `segnali.py`, `controlli.py`, `uscite.py`, `conto.py`.
Nessun salvataggio in git da parte mia. Dati in `stock/ricerca/dati/p351/` (159 MB, limite 800). Seme 351.

Ordine per rifarla: `universo sei_k`, `universo universo`, `scarica giornaliere`, `scarica controllo`, `scarica sere`, `depositi`, `segnali`, `controlli scambi`,
`controlli filtro`, `uscite societarie`, `uscite aste`, `conto operazioni`, `uscite pozzo`, `conto calcola` (tutti con `python3 -m stock.ricerca.prova_351.`).
I file di passaggio sono stati cancellati: rifare gli scarichi richiede circa 5 ore.

## Controlli dei dati, prima dei rendimenti
* Venti esecuzioni di A sugli scambi singoli: **20 confermate su 20** (`controllo_scambi.csv`).
* Filtro sulle barre di un'ora contro lo scarico intero al minuto, 12 sere: 20 segnali d'acquisto, **0 persi**.
* Barre giornaliere contro `barre_tutte`: tornano il 99,83% delle righe; le altre sono tolte.
* Senza legame a una società: l'1,0% delle 300 serie più scambiate. Escluse come estere: in media 18 su 300.

## Versioni provate
Tre, quelle scritte (A, B, C), più quattro righe di sola informazione (entrata 0,30%, solo segnali 16:05-16:59, B con prestito 0% e 15%). Registro: `varianti.csv`.

## Risultati per versione (dal 1° aprile 2016 al 31 dicembre 2024)

| Versione | Operazioni | L'anno | Discesa | Sharpe (252) | Spese $ | Conto finale | Mesi in guadagno su 100 (oltre gli interessi) | Esame |
|---|---|---|---|---|---|---|---|---|
| SPY stessi giorni | - | +14,7% | -33,7% | 0,86 | - | - | 72,4 (71,4) | - |
| **A, fissata** | 646 | -18,4% | -87,3% | -0,59 | 1.693 | 1.688 | 42,9 (30,5) | no |
| B, con vendite | 1.045 (485 vendute) | -33,7% | -97,3% | -1,40 | 1.285 | 276 | 34,3 (28,6) | no |
| C, 1.000 società | 1.245 | -36,7% | -98,4% | -1,00 | 1.200 | 183 | 34,3 (33,3) | no |
| info: A entrata 0,30% | 641 | -22,0% | -90,4% | -0,77 | 3.559 | 1.142 | 38,1 (23,8) | no |
| info: A solo 16:05-16:59 | 407 | -6,3% | -66,3% | -0,14 | 1.875 | 5.673 | 52,4 (31,4) | no |
| info: B prestito zero | 1.026 | -35,0% | -97,7% | -1,33 | 1.237 | 233 | 33,3 (29,5) | no |
| info: B prestito 15% | 1.034 | -34,3% | -97,5% | -1,42 | 1.439 | 255 | 31,4 (26,7) | no |

«B senza i titoli non facili da prestare» è B stessa (le regole vendono solo quelli facili di oggi).

| Versione | Ordini | Non eseguiti | Saltati per posti pieni | Rientro medio / mediano | Netto medio per operazione | Anni in perdita (somma / composto) |
|---|---|---|---|---|---|---|
| A | 1.339 | 693 | 251 | -0,51% / -0,08% | -0,64% | 7 / 8 |
| B | 2.074 | 1.029 | 496 | -0,80% / -0,37% | -0,94% | 9 / 9 |
| C | 3.067 | 1.822 | 889 | -0,65% / -0,27% | -0,80% | 8 / 8 |

## Risultati per anno (guadagno composto del conto)

| Anno | A | B | C | SPY |
|---|---|---|---|---|
| 2016 (da aprile) | -22,5% | -25,3% | -41,8% | +10,5% |
| 2017 | -5,3% | -24,9% | -21,5% | +21,7% |
| 2018 | -8,5% | -9,5% | -28,7% | -4,6% |
| 2019 | -7,3% | -6,6% | -38,1% | +31,2% |
| 2020 | -3,5% | -65,6% | -45,6% | +18,3% |
| 2021 | -29,4% | -52,4% | -47,7% | +28,7% |
| 2022 | -32,5% | -34,2% | -28,0% | -18,2% |
| 2023 | -49,4% | -42,4% | -58,8% | +26,2% |
| 2024 | +16,6% | -6,2% | +7,7% | +24,9% |

## Segnale rimescolato
100 giri: il criterio passa 0 volte; rendimento mediano -0,2% l'anno, massimo +4,1%; rientro medio mediano +0,05% (A: -0,51%). Tutti i 100 giri rendono più di A.

## Sensibilità alle versioni vicine
Nessuna delle sette righe è positiva. Entrata più cara: peggio. Solo la prima ora dopo la chiusura: perde meno, resta in perdita (6 anni su 9).
Per ora del segnale, il rientro medio di A è -0,15% alle 16, -0,77% alle 17, -1,57% alle 18, -1,99% alle 19.

## Anomalie e possibili errori
1. **Un caso vale -39 punti di conto**: Silicon Valley Bank comprata il 9 marzo 2023 a 102,50 $, sospesa il giorno dopo, nessuna asta né barra su Alpaca: uscita a zero
   (`AMBIGUITA.md` 30, decisa dopo aver visto quale caso era). Il prezzo vero fuori borsa non è verificato. Senza quel caso il 2023 di A resta in perdita (somma delle quote -22%) e l'esito non cambia.
2. Simboli che hanno cambiato nome: barre e aste richieste con `asof`; le operazioni societarie sono richieste col simbolo di oggi, quindi per quei nomi un dividendo o un frazionamento può mancare.
   Le uscite oltre il 30% in A, B e C sono state guardate a occhio e sembrano fatti di mercato (a memoria, non verificato una per una).
3. Nessun dividendo è caduto nelle notti tenute da A, B e C; nell'universo estratto a caso l'evento c'è nell'1,1% delle coppie, quindi il meccanismo funziona.
4. Nei conti B e C il capitale scende sotto 300 $: molti ordini non si possono fare a quote intere (335 e 414) e il numero di operazioni degli ultimi anni ne risente.
5. Il filtro sulle banche che depositano 424B2 ogni giorno le esclude quasi sempre.
6. Per l'uscita: 1 caso col prezzo della barra giornaliera invece dell'asta.

## Non verificato
* Che l'ordine limite serale sarebbe stato eseguito davvero (gli scambi sotto il limite ci sono, la nostra posizione nella coda no).
* Il prezzo fuori borsa di Silicon Valley Bank dopo la sospensione.
* Il 2025-2026.

## Versioni non previste che proporrei (non eseguite)
Nessuna: ogni variante pensata adesso nascerebbe dopo aver visto il risultato.

## Domande aperte
Nessuna che possa cambiare l'esito.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (1-30), con l'ora. Le più pesanti: primi 5 ordini della sera occupano i posti anche se non eseguiti (13); società estere tolte senza rimpiazzo (2);
un solo segnale per titolo per sera, il primo (8); uscita a zero per il titolo senza asta (30).

## Fatti per la scheda
* Le barre di un'ora di Alpaca (`feed=sip`) coprono anche 16:00-20:00: si può scegliere con una richiesta a sera chi scaricare al minuto (controllo su 12 sere: nessun minimo perso).
* L'abbonamento gratuito di Alpaca non dà i dati fuori borsa (`feed=otc` risponde 403): un titolo sospeso e passato fuori borsa non ha prezzo d'uscita.
* Per chi ha cambiato simbolo le barre senza `asof` a volte sono di un'altra società (1,2% delle coppie mese-titolo nell'universo dei più scambiati): si confronta la chiusura con `barre_tutte`.
