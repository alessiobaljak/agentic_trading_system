# Prova 364: vendere più in alto le fiammate dei titoli molto variabili. Risultati (2 gennaio 2027)

**Esame intero: no** (A fissata e B). Criterio del proprietario: no. Il 2025-2026 non si apre e non è stato letto.

**In cima, perché è decisivo per la fattibilità.** Senza i titoli che oggi non sono facili da prestare il conto non migliora: va a zero nel 2021 (GME e KOSS, tutti e due "facili" oggi). L'esito non cambia (no in tutti e due i casi), e nemmeno con prestito zero o al 15%.

**Con i giorni efficaci mai sopra i giorni veri** (2.139): t 1,45 (A) e 1,67 (B). L'esito non cambia.

## La prova come è scritta
`REGOLE.md`. La sera di t ordine limite di vendita allo scoperto al 5% (B: 3%) sopra la chiusura per i titoli con variabilità a 100 giorni almeno 100% e ConnorsRSI almeno 90; 10 posti da 10%; ricompra all'apertura dopo la prima chiusura con ConnorsRSI sotto 30; nessun limite di perdita, solo il margine.

## Risultati (1 luglio 2016 - 31 dicembre 2024, conto di 10.000 $)
| | A (limite 5%) | B (limite 3%) | SPY |
|---|---|---|---|
| operazioni | 927 | 1.135 | |
| rendimento l'anno, composto | 0,1% | 10,3% | 14,8% |
| discesa più grande | -97,7% | -96,0% | -33,7% |
| Sharpe su 252 giorni | 0,53 | 0,61 | 0,86 |
| conto finale | 10.104 $ | 22.952 $ | |
| mesi in guadagno (su 102) | 71,6% | 72,5% | 71,6% |
| operazioni in guadagno | 66% | 67% | |
| venduto in media / massimo (sul conto) | 24% / 258% | 29% / 324% | |
| chiusure forzate per margine | 8 | 6 | |
| prestito / scarto / tasse / asta, $ | 804 / 606 / 42 / 475 | 1.091 / 848 / 61 / 688 | |
| interessi incassati, $ | 1.866 | 2.671 | |

Il massimo venduto oltre il 200% viene dai prezzi saliti dopo l'apertura (il tetto vale quando si apre).

### Per anno (guadagno composto del conto; 2016 da luglio)
| anno | A | operazioni A | B | operazioni B | SPY |
|---|---|---|---|---|---|
| 2016 | +24% | 22 | +18% | 26 | +8% |
| 2017 | +37% | 33 | +39% | 40 | +22% |
| 2018 | +38% | 28 | +38% | 33 | -5% |
| 2019 | +20% | 55 | +11% | 66 | +31% |
| 2020 | -11% | 198 | -11% | 229 | +18% |
| 2021 | -94% | 186 | -89% | 222 | +29% |
| 2022 | +30% | 123 | +44% | 164 | -18% |
| 2023 | +187% | 111 | +217% | 144 | +26% |
| 2024 | +94% | 171 | +104% | 211 | +25% |

Minimi: A 927 operazioni (chiesti 350), almeno 28 in ogni anno intero dal 2017 (chiesti 25). Contati prima dei rendimenti, a conto fisso: 935.

## Lettura ed esame, condizione per condizione
| condizione | A | B |
|---|---|---|
| più dello SPY | no (0,1% contro 14,8%) | no (10,3% contro 14,8%) |
| discesa non peggiore | no | no |
| probabilità di avere Sharpe sopra lo SPY, almeno 0,80 | 0,25 | 0,32 |
| serie differenza con lo sconto per 2 versioni, almeno 0,80 | 0,74 | 0,80 (0,802) |
| probabilità dell'esame con lo sconto, almeno 0,80 | 0,89 | 0,92 |
| t robusto almeno 3 (con giorni veri) | 1,56 (1,45) | 1,81 (1,67) |
| anni in perdita oltre gli interessi, somma dell'esame (0 ammessi) | 2021 | 2021 |
| gli stessi col guadagno composto | 2020, 2021 | 2020, 2021 |
| segnale rimescolato: passano al massimo 5 giri su 100 | 0 su 200 | |

Rimescolato: rendimento mediano -10,1% l'anno (95° centile +4,5%), discesa mediana -86%; la A rende più del 79,5% dei giri.

## Sensibilità: versioni vicine e informazioni accanto
| | operazioni | l'anno | discesa | Sharpe | esame intero |
|---|---|---|---|---|---|
| A senza i difficili (prestabilità di oggi) | 198 | conto a zero nel 2021 | -100% | -0,43 | no |
| A prestito zero | 929 | 2,3% | -97% | 0,55 | no |
| A prestito 15% | 928 | -1,5% | -98% | 0,49 | no |
| A senza i 2 riempimenti non confermati al minuto | 926 | 0,9% | -98% | 0,53 | non rifatto |

A facili a conto fisso (solo conteggio): 481 operazioni.

## Controlli dei dati (`controllo_dati.json`)
* Tutti i riempimenti contro le barre al minuto 09:30-16:00 (A 935, B 1.137): in A uno senza minuti (LUMO 8/9/2017) e uno non confermato (TBIO 30/6/2021, massimo al minuto 25,70 sotto il limite 26,95). I 30 più estremi di A: 30 su 30 confermati.
* In 112 riempimenti di A nessun minuto sta tutto sopra il limite (il prezzo l'ha solo superato dentro un minuto); in 1 il volume sopra il limite è meno di 10 volte le nostre quote.
* Aperture già sopra il limite (280): primo minuto contro prezzo preso, mediana 0, media +0,008%.
* Ricompre, asta d'apertura contro apertura giornaliera (924): mediana 0, media -0,09% (a favore di chi ricompra), oltre l'1% in 57.
* Massimo e minimo di casa contro Alpaca: 104 serie, 26.715 giorni, 1 diverso oltre lo 0,5%. Nessuna serie senza riscontro.
* 68 salti oltre il 60% dentro le tenute: prezzo grezzo e corretto si muovono insieme, Alpaca non dichiara frazionamenti in quei giorni.
* Dieci casi diversi da quelli delle regole letti a mano (IZEA, MCS, PRPO, ATOS, CUEN, ARQQ, TH, FFAI, IBRX, ALP): limite, riempimento e ricompra tornano con le regole.

## Anomalie e possibili errori
* La perdita del 2021 è quasi tutta GME: segnale del 13/1/2021, venduto a 38,09 il 14, chiuso per margine il 27 a circa nove volte tanto (-19.500 $ su un conto di circa 25.000). È un movimento vero, non un difetto dei dati.
* La chiusura forzata usa il margine minimo scritto nella scheda (30%). Alpaca sui titoli in febbre chiede spesso il 100% e chiude prima: il conto vero sarebbe stato diverso, in meglio o in peggio. Non verificato.
* La prestabilità è quella di oggi, non quella del giorno. Il 57% delle operazioni di A è su titoli oggi non facili.
* Regola SEC 201 attiva in 203 riempimenti di A (solo contati, come scritto).
* I giorni efficaci dell'esame (2.453 per A) superano i giorni veri (2.139): vedi in cima.
* L'anno somma dell'esame e l'anno composto danno anni in perdita diversi (2020).
* Rispetto al conteggio delle regole: 2019 55 operazioni contro 53, 2022 123 contro 122 (qui c'è `correggi()`).

## Implementazione
`prepara.py` (dati), `motore.py`, `conta.py` (casi, prima dei rendimenti), `minuti.py` e `verifica.py` (controlli), `calcola.py` (versioni, esame, rimescolato, seme 364). Scarichi in `SCARICO.md`, dati in `stock/ricerca/dati/p364/`. Uscite: `risultati.json`, `operazioni_A.csv`, `operazioni_B.csv`, `rimescolato.csv`, `controllo_dati.json`. Nessun salvataggio in git (niente commit).

## Versioni provate
Due: A e B, in `varianti.csv`. Le righe "accanto" e i 200 giri sono informazioni, non versioni.

## Versioni non previste che proporrei (non eseguite)
* Margine di mantenimento al 100% sui titoli molto variabili, per avvicinarsi a quello che il conto farebbe davvero.

## Domande aperte
* Nessuna che cambi l'esito.

## Letture scelte
Tutte in `AMBIGUITA.md`, chiuse alle 08:51 UTC prima di ogni rendimento.

## Fatti per la scheda
* Sui titoli molto variabili l'asta d'apertura di Alpaca coincide in mediana con l'apertura della barra giornaliera; su 924 giorni (2016-2024) la differenza supera l'1% in 57 casi.
* Il rapporto massimo/chiusura di `p176d_barre.parquet` torna con quello di Alpaca: 1 giorno su 26.715 (104 serie) diverso oltre lo 0,5%.
* Le richieste di barre al minuto di un titolo e un giorno a volte tornano vuote anche se la barra giornaliera c'è (LUMO 2017, CTLP 2019).
