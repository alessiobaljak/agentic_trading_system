# Prova 009: risultati (2016-2024, 1° gennaio 2027)

## Riepilogo
**Esame intero: no**, in tutte e tre le letture. Gruppo delle 28: -5,32% l'anno, nove anni su nove in perdita. Gruppo delle altre 20: -8,28% l'anno, nove su nove. Coppie da sole: 0 su 48 in guadagno, 0 passano. Il guadagno medio è negativo già prima delle spese (gruppo 28: -0,067 R per operazione); dopo le spese -0,330 R. R = la distanza della protezione.

## La prova com'è scritta
`REGOLE.md` (le ultime due sezioni prevalgono). Letture chiuse prima dei rendimenti: `AMBIGUITA.md`.

## Implementazione
`motore.py` (simulazione), `calcola.py` (calcolo e file), `tabelle.py` (tabelle a schermo), `controllo.py`, `controllo_casi.py`, `controllo_mano.py`. Commit di partenza 1a67284f (codice non ancora salvato in git). Nessun numero a caso nel calcolo; il controllo a mano usa il seme 20270101.
File: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_A_altre20.csv`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz` (guadagni in frazione del conto della coppia), `controllo_dati.csv`.

## Controlli prima del calcolo
* Dati: 48 coppie, 9 anni ciascuna, ultimo prezzo 31 dicembre 2024, nessuna candela rotta, tutte nella tabella delle differenze.
* Conteggio dei casi con la regola in pip su GBPUSD: senza la differenza sull'acquisto 601, uguale anno per anno a quello scritto nelle regole (88, 57, 77, 62, 94, 52, 74, 55, 42). Con l'acquisto al prezzo vero, come vogliono le regole, 618.

### Tre operazioni a caso rifatte dai file grezzi (versione A)
| | ZARJPY 11/5/2023, comprata | USDJPY 13/8/2019, comprata | EURTRY 13/5/2022, venduta |
|---|---|---|---|
| Ampiezza dei 14 giorni | 0,091857 | 0,499501 | 0,165150 |
| Fascia 01:00-02:00 | 7,10900-7,12000 | 105,357-105,434 | 16,03415-16,04964 |
| Finta (ora di New York) | in basso, 02:32 | in basso, 03:48 | in alto, 03:47 |
| Ordine (fascia più o meno 0,14) | 7,13286 | 105,50393 | 16,01103 |
| Entrata | 04:56, pagato 7,13357 | 09:37, pagato 105,50604 | 05:24, ricevuto 16,00943 |
| Differenza / scarto | 0,0673% / 0,01% | 0,0143% / 0,002% | 0,0852% / 0,01% |
| Uscite | protezione 7,10785 alle 05:30 | metà a 105,78576 alle 09:46; resto alle 10:00 con la protezione che segue (106,530), con spesa per 3 | protezione nello stesso minuto, 16,05567 più scarto |
| Valore / conto | 1,387 | 3,772 | 1,731 |
| Interessi | nessuno | nessuno | nessuno |
| Netto sul conto della coppia | -0,514% | +2,264% | -0,517% |

Le tre tornano con il motore fino all'ultima cifra scritta.

## Versioni provate
Tre (A fissata, B, C), registro `varianti.csv` (righe «avviata» e «finita»; le altre righe sono le letture della versione A). La spesa doppia e le banche centrali sono conti accanto, non versioni.

## Risultati per versione
| | A, 28 coppie | B, 28 coppie | C, sterlina-dollaro | A, altre 20 |
|---|---|---|---|---|
| Operazioni (l'anno) | 8.706 (967) | 8.706 (967) | 618 (69) | 6.188 (688) |
| Rendimento l'anno | -5,32% | -5,45% | -8,58% | -8,28% |
| Discesa più grande | -38,9% | -39,6% | -59,0% | -54,0% |
| Sharpe (260 giorni) | -5,55 | -5,96 | -1,66 | -8,85 |
| t robusto (soglia 3) | -16,04 | -16,67 | -4,52 | -23,75 |
| Probabilità (soglia 0,80) | 0,00 | 0,00 | 0,00 | 0,00 (sola e con le tre versioni) |
| Anni in perdita | 9 su 9 | 9 su 9 | 9 su 9 | 9 su 9 |
| Netto positivo | no | no | no | no |
| Vinte | 30,8% | 30,8% | 29,1% | 21,2% |
| Medio per operazione prima delle spese, R (% del conto della coppia) | -0,067 (-0,032%) | -0,076 (-0,036%) | -0,069 (-0,034%) | -0,085 (-0,041%) |
| Medio dopo le spese | -0,330 (-0,158%) | -0,338 (-0,162%) | -0,257 (-0,128%) | -1,139 (-0,251%) |
| Somma 9 anni: prima delle spese | -10,0% | -11,3% | -21,3% | -12,7% |
| Differenza fra i prezzi (con le maggiorazioni) | -34,5% | -34,5% | -48,9% | -48,1% |
| Scarto | -4,5% | -4,4% | -9,1% | -16,7% |
| Interessi pagati / incassati | 0,00 / 0,00 | 0,00 / 0,00 | 0 / 0 | 0,00 / 0,00 |
| Somma netta | -49,0% | -50,3% | -79,3% | -77,6% |
| Acquisti / vendite | -26,6 / -22,4% | -27,4 / -22,9% | -32,1 / -47,2% | -40,7 / -36,8% |
| Differenza doppia: rendimento l'anno, discesa | -9,83%, -60,6% | -10,01%, -61,2% | -14,04%, -75,4% | -15,14%, -77,1% |
| Spesa per 3 anche alle banche centrali (accanto) | -5,64% | | | -8,78% |
| Valore / conto della coppia, media (al tetto di 4) | 3,06 (18,7%) | 3,06 (18,7%) | 3,24 (0%) | 2,78 (26,4%) |
| Leva massima del gruppo (limite 5) | 2,12 | 2,12 | 3,70 | 1,33 |
| Uscite nel minuto di entrata | 8,4% | 8,4% | 10,7% | 21,9% |

«Prima delle spese» = netto più le spese, con gli stessi riempimenti: non è la regola rifatta a costo zero, perché la differenza sposta anche il livello di protezione e obiettivo e il momento dell'entrata.

### Per anno (rendimento netto composto, %)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A 28 | -3,16 | -5,11 | -5,31 | -5,28 | -4,74 | -3,91 | -6,95 | -5,92 | -7,32 |
| B 28 | -3,15 | -5,44 | -5,33 | -5,67 | -4,97 | -3,92 | -7,05 | -6,00 | -7,35 |
| C | -4,04 | -6,71 | -10,20 | -9,03 | -15,30 | -3,13 | -9,89 | -15,91 | -1,75 |
| A altre 20 | -5,68 | -7,63 | -7,82 | -9,74 | -9,71 | -7,43 | -7,33 | -8,56 | -10,34 |

### Per anno, somma prima delle spese (%)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A 28 | -0,69 | -1,35 | -1,68 | -0,82 | -0,07 | 0,23 | -2,67 | -1,64 | -1,37 |
| B 28 | -0,68 | -1,71 | -1,72 | -1,23 | -0,33 | 0,22 | -2,79 | -1,71 | -1,38 |
| C | 4,72 | -2,08 | -4,55 | -4,74 | -6,74 | 1,92 | -3,24 | -9,66 | 3,07 |
| A altre 20 | -1,00 | -2,01 | -1,84 | -2,19 | -0,75 | -1,42 | -1,56 | -0,66 | -1,27 |

### Coppie da sole (A), dettaglio in `per_coppia.csv`
0 su 48 in guadagno netto (0 anche con la differenza doppia); 7 in guadagno prima delle spese: AUDJPY, CADJPY, EURAUD, EURCAD, EURUSD, USDDKK, USDZAR. Esame intero con 48 coppie contate: 0 passano.

| | Coppia | Operazioni | Rendimento l'anno | Discesa | Medio prima / dopo (R) | t |
|---|---|---|---|---|---|---|
| 1 | AUDJPY | 208 | -0,24% | -9,3% | +0,151 / -0,017 | -0,17 |
| 2 | CADJPY | 260 | -2,80% | -24,0% | +0,032 / -0,195 | -2,55 |
| 3 | EURUSD | 362 | -2,90% | -25,6% | +0,025 / -0,149 | -2,34 |
| 4 | EURAUD | 256 | -3,05% | -25,9% | +0,013 / -0,216 | -3,00 |
| 5 | EURHUF | 79 | -3,12% | -24,8% | -0,150 / -0,898 | -4,15 |
| 44 | USDHUF | 404 | -11,29% | -66,2% | -0,086 / -0,529 | -8,89 |
| 45 | EURPLN | 344 | -11,35% | -66,1% | -0,082 / -0,720 | -9,26 |
| 46 | USDPLN | 424 | -11,71% | -68,0% | -0,121 / -0,525 | -8,19 |
| 47 | EURCZK | 260 | -12,68% | -70,4% | -0,231 / -1,300 | -10,54 |
| 48 | USDCZK | 452 | -15,49% | -78,0% | -0,100 / -0,671 | -11,41 |

EURHUF è quinta anche perché scambia solo nel 2016-2018 (vedi anomalie). Nessuna coppia resta senza operazioni. Cambio fisso o quasi: EURDKK -4,40%, USDHKD -5,60%, USDDKK -5,95% l'anno.

## Accanto, senza decidere
| | 7/10/2016 | 3/1/2019 | 5/8/2024 | 23-24/6/2016 | Primi 10 giorni, somma | Somma senza quei 10 |
|---|---|---|---|---|---|---|
| A 28 | -0,07% | -0,04% | -0,26% | +0,18% | +3,1% | -52,2% |
| B 28 | -0,07% | -0,04% | -0,24% | +0,14% | +2,6% | -52,9% |
| C | 0 | 0 | -0,51% | +1,10% | +15,6% | -94,9% |
| A altre 20 | -0,11% | -0,07% | -0,25% | -0,02% | +2,3% | -79,8% |

15/1/2015 è fuori dai dati. La domanda «quanto del guadagno viene da una sola valuta» non si pone: non c'è guadagno. Nel gruppo delle 28 tutte le otto valute sono in perdita (somma delle coppie che la contengono, % del conto del gruppo, con doppi conteggi): CAD -16,0, NZD -15,8, CHF -14,4, GBP -12,4, AUD -11,0, USD -10,9, EUR -9,3, JPY -8,3. Nelle altre 20 tutte in perdita (USD -42,7, EUR -27,1, CZK -13,6, PLN -10,9, le altre fra -2,6 e -8,1).

## Sensibilità alle versioni vicine
B (senza chiusura a metà) è quasi uguale ad A. La differenza doppia peggiora tutto. Nessun'altra soglia è stata provata.

## Anomalie e possibili errori
1. **EURHUF dal 2019 non ha prezzi fra le 00:00 e le 02:00 di New York**: la fascia è vuota e la coppia non scambia più (79 operazioni, tutte 2016-2018). Non è fra i difetti noti di `forex/README.md`. Gli anni 2019-2024 hanno guadagno zero, e l'esame comune li elenca fra gli «anni in perdita».
2. Giorni saltati per pochi minuti: mediana 21,5 per coppia, ma EURHUF 1.944, EURDKK 1.408, EURCZK 1.038, USDHKD 750, USDTRY 566 (`controllo_dati.csv`). La regola dei 300 minuti guarda il resto della giornata.
3. Su alcune coppie la protezione (0,28 ampiezze) è più stretta della differenza fra i prezzi: si esce appena entrati (EURCZK 55% delle operazioni), con perdite oltre 1 R.
4. La regola prudente «nel minuto di entrata conta la protezione» chiude l'8,4% delle operazioni del gruppo 28 anche quando il massimo o minimo può essere venuto prima dell'entrata. Con candele a un minuto non si può sapere.
5. Tre operazioni (ottobre e novembre 2024) passano la notte perché mancano i prezzi alle 12:00: interessi contati. Nessuna compra lire turche di notte, quindi il conto con 20 punti in più non cambia niente.
6. Le maggiorazioni per le notizie seguono l'elenco delle regole; le riunioni di banca centrale e i dati di altri paesi non ci sono.

## Versioni non previste (non eseguite)
Nessuna proposta.

## Domande aperte
* Il difetto di EURHUF (punto 1) va aggiunto ai difetti noti in `forex/README.md` e controllato per le altre prove che usano le ore prima dell'apertura europea? Lo decide la sessione principale.

## Non verificato
Nessuna revisione indipendente. Il controllo a mano copre tre operazioni, non la regola del «nessuna operazione» nei giorni senza segnale. Lo scarto è una stima. I prezzi di acquisto sono ricostruiti dalla tabella delle differenze.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-24).
