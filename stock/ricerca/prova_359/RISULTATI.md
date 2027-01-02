# Prova 359: le matricole prima e dopo l'ingresso nell'indice Russell (2016-2024)

## Riepilogo
**Esame intero: no.** La versione fissata (A) perde l'8,9% l'anno contro il +14,4% dello SPY, con una discesa del 59,0% contro 33,7%. Anni in perdita oltre gli interessi (A): 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024 (sia con la somma dei giorni sia col guadagno composto).
Prima dell'ingresso i nomi, invece di salire, scendono rispetto al fondo delle società piccole. Nessuna delle informazioni accanto (prestito, scarto, solo titoli vendibili oggi) cambia l'esito. Il periodo chiuso 2025-2026 non è stato guardato.

## La prova come è scritta
`REGOLE.md`. Versione A: comprati dieci sedute prima del terzo venerdì di marzo, settembre e dicembre le matricole (IWM venduto per lo stesso valore), venduti in quel giorno; poi venduti allo scoperto (IWM comprato) per cinque sedute. B: solo la prima gamba. C: SPY sempre, sostituito dai nomi nella prima gamba.

## Implementazione
Commit: nessuno (li fa la sessione). File in `prova_359/`: `conta.py` (casi, di chi ha scritto le regole), `base.py`, `scarica.py`, `controlla.py`, `calcolo.py`, `AMBIGUITA.md`, `varianti.csv`, `rimescolato.csv`. Dati in `dati/p359/` (8 MB).

### Casi e controlli
* Riconteggio con `conta.py`: elenco identico (458 casi; 342 posizioni col tetto di 25; 25 finestre, 22 con almeno 5 nomi). Dopo i prezzi: **340 posizioni** (minimo 200) e **22 finestre** con almeno 5 (minimo 18).
* Dieci altri prospetti letti (EVBG, APTI, TUSK, ALTR, HCAT, ONEM, LOGC, KLTR, CMTG, NVCT): tutti prime quotazioni di società statunitensi.
* Prezzi: 1.014 confrontati con le barre di Alpaca, nessuno diverso oltre lo 0,5%; 1.008 contro le aste di chiusura, distanza media 0,003%, 2 oltre lo 0,5% (KNSL, ELF). Nelle tenute nessun giorno in cui prezzo corretto e grezzo divergono oltre il 3%. IWM: 36 scatti di dividendo in 36 trimestri.
* Controllo a parte del conto (media semplice per finestra, senza spese): prima gamba, nomi meno IWM, -3,65% per finestra (positiva in 8 su 25); seconda gamba, IWM meno nomi, -1,04% (9 su 25).

## Versioni provate
Tre (A, B, C), più le informazioni scritte nelle regole e nell'incarico e il controllo rimescolato. Tutte in `varianti.csv` (nella riga del rimescolato l'ora scritta è 03:33, quella vera circa 03:28).

## Risultati per versione
Conto di partenza 10.000 $, 4 gennaio 2016 - 31 dicembre 2024. Sharpe oltre i contanti su 252 giorni.

| | posizioni aperte | l'anno | discesa | Sharpe | mesi in guadagno | spese $ | finale $ |
|---|---|---|---|---|---|---|---|
| SPY | | 14,4% | -33,7% | 0,73 | 71% | | |
| **A** | 647 | -8,9% | -59,0% | -1,00 | 81% | 783 | 4.337 |
| B | 339 | -6,6% | -48,4% | -0,91 | 83% | 491 | 5.426 |
| C | 340 | 3,9% | -51,5% | 0,19 | 62% | 513 | 14.069 |

I molti mesi in guadagno di A e B sono i mesi senza posizioni, in cui il conto prende solo gli interessi.

### Lettura, versione A
1. Più dello SPY con discesa non peggiore: **no** (-8,9% contro 14,4%; -59,0% contro -33,7%).
2. Due probabilità di battere lo SPY: **0,00 e 0,00** (servono 0,80).
3. Esame intero: **no**: netto non positivo; t robusto -2,81 (serve 3); probabilità con lo sconto per 3 versioni 0,00; 8 anni in perdita (massimo 0).
4. Segnale rimescolato: il criterio 1 passa in **0 giri su 100** (massimo 5). Ma non vuol dire niente di buono: i giri a caso rendono in mezzo +0,06% l'anno (dal 5 al 95 su cento: -2,7% e +2,8%) e **tutti e 100 fanno meglio di A**.

B: 0,00 e 0,00; t -2,78; stessi 8 anni. C: probabilità 0,05 e 0,00 (con lo sconto nell'esame 0,13); t 0,58; anni in perdita 2018, 2022, 2024; discesa peggiore dello SPY.

Giorni efficaci col tetto dei giorni veri (2.264): A non cambia (2.011); B t -2,73; C t 0,58. Nessuna condizione cambia.

## Risultati per anno (rendimento del conto; fra parentesi oltre gli interessi, composto)
| anno | A | B | C | SPY |
|---|---|---|---|---|
| 2016 | -11,5 (-11,7) | -5,6 (-5,9) | 6,0 (5,6) | 12,0 |
| 2017 | -2,5 (-3,4) | -0,8 (-1,7) | 18,1 (17,0) | 21,7 |
| 2018 | -18,6 (-20,1) | -15,3 (-16,9) | -23,0 (-24,5) | -4,6 |
| 2019 | -10,0 (-11,8) | -11,1 (-13,0) | 16,6 (14,2) | 31,2 |
| 2020 | 5,9 (5,5) | 5,9 (5,5) | 22,3 (21,8) | 18,3 |
| 2021 | -2,7 (-2,7) | -3,2 (-3,3) | 25,1 (25,1) | 28,7 |
| 2022 | -6,5 (-8,4) | -2,2 (-4,1) | -20,5 (-22,0) | -18,2 |
| 2023 | -11,4 (-15,8) | -6,7 (-11,2) | 11,0 (5,5) | 26,2 |
| 2024 | -19,6 (-23,5) | -17,8 (-21,8) | -7,2 (-11,7) | 24,9 |

## Sensibilità (solo informazione)
| | A l'anno | B l'anno | C l'anno |
|---|---|---|---|
| scritta | -8,9% | -6,6% | 3,9% |
| prestito zero | -8,5% | -6,4% | 3,9% |
| prestito 15% | -10,2% | -7,5% | 3,9% |
| scarto zero sui nomi | -8,5% | -6,4% | 4,1% |
| solo vendibili (o facili) oggi: stesso insieme | -4,6% | -3,5% | 8,0% |
| senza copertura | -11,8% | -9,0% | (non ha coperture) |

Solo la seconda gamba: -0,4% l'anno, discesa -10,6%, 309 posizioni, 6 anni in perdita.

Quanto è investito: A in media 78% per finestra nei nomi; seconda gamba venduta davvero in media 75% (31 vendite saltate per la regola 201, 2 nomi senza prezzo). Massimo lordo 201% e comprati 101,6% (prezzi saliti fra la decisione e l'asta; debito pagato circa 1 $). Nessuna chiusura per margine.

## Anomalie e possibili errori
* **Buchi in `barre_tutte`**: DBGI (37 sedute) ed EMPD (38) che Alpaca invece ha; KALA 4. DBGI ed EMPD non si aprono; il buco tocca anche il prezzo e gli scambi con cui DBGI è stata ammessa. Due posizioni su 342.
* 151 posizioni su 342 sono di titoli che oggi non risultano vendibili allo scoperto su Alpaca: la seconda gamba vera sarebbe molto più piccola.
* MNTV e NEUE senza il minimo del giorno: regola 201 con la sola chiusura. Nel bacino del rimescolato succede in 832 coppie finestra-serie.
* Il legame serie-società usa anche moduli depositati dopo (serve solo a dare un nome alla serie); `barre_tutte` guarda un poco in avanti (limite scritto nelle regole).

## Cosa non è verificato
Quali di questi nomi siano entrati davvero nell'indice; quante matricole manchino per il legame con la società; la prestabilità di allora; le esecuzioni in asta; la fonte (di cui è stato letto solo il riassunto); nessuna revisione indipendente.

## Versioni non previste
Nessuna proposta: rovesciare il segno adesso sarebbe un'idea nata da questi dati.

## Domande aperte
Nessuna che blocchi. Per la sessione: i buchi di DBGI, EMPD e KALA nel file comune vanno corretti? (Non toccato.)

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`. Le principali: vale la data «E meno 14 giorni» anche quando sono nove sedute; quote intere decise sul prezzo del giorno prima; quota calcolata su tutti i nomi della finestra anche se uno si salta; nome senza barra all'ingresso non aperto; regola 201 col minimo delle barre di Alpaca; contanti solo su conto meno comprati (il ricavato dei corti non rende); nel rimescolato bacino senza fondi e titoli di prova, serie vive, quelle presenti da inizio 2016 contate come vecchie.

## Fatti per la scheda
* In `barre_tutte.parquet` ci sono buchi anche lunghi dopo i primi giorni di borsa (DBGI ed EMPD nel 2021: decine di sedute che Alpaca ha).
* `barre_tutte.parquet` non ha il minimo del giorno: per la regola SEC 201 va preso dalle barre grezze di Alpaca e confrontato col prezzo corretto (un frazionamento non è un crollo).
* Delle matricole statunitensi quotate fra il 2016 e il 2024, circa 4 su 10 oggi non risultano vendibili allo scoperto su Alpaca.
