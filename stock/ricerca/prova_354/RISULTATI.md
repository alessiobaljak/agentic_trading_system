# Prova 354 — risultati (calcolo del 2 gennaio 2027, ora universale)

## Riepilogo
**Esame intero: no.** La versione fissata (A) perde il 2,1% l'anno contro il +14,4% dello SPY degli stessi giorni, con una discesa simile (-32,8% contro -33,7%). Anni in perdita di A: 2016, 2017, 2018, 2019, 2021, 2022 (col guadagno composto anche 2023). Nessuna versione e nessun conto di informazione cambia l'esito. Il 2025-2026 non è stato guardato.

| Condizione (versione A) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -2,1% contro +14,4% l'anno; discesa -32,8% contro -33,7% | no |
| 2. Lo Sharpe sopra quello dello SPY, probabilità almeno 0,80 | 0,001 | no |
| 2. Serie differenza con lo sconto per 3 versioni, almeno 0,80 | 0,001 | no |
| 3. Segnale rimescolato: passa al massimo 5 volte su 100 | 0 giri su 1.000 | sì, ma senza valore: la versione vera non passa; rende più del 42% dei giri (media dei giri -1,6% l'anno, fra -7,0% e +3,8% nel 90% dei casi) |
| 4. Nessun anno in perdita oltre gli interessi | 6 anni (7 col composto) | no |
| 4. t robusto almeno 3 | -0,93 (-0,89 con i giorni veri) | no |
| 4. Probabilità che non sia fortuna, con lo sconto | 0,02 | no |

## La prova come è scritta
Vedi `REGOLE.md`: vendita allo scoperto delle quotazioni nuove rimaste al prezzo di collocamento o sotto alla 10ª chiusura, dall'asta d'apertura dell'11ª alla chiusura della 20ª, 18% del conto, al massimo 5 posizioni, coperte con IWM.

## Implementazione
`scarica_sec.py` (indici e copertine), `debutti.py` (prezzo, simbolo, serie, conteggio), `dati_casi.py` (barre e aste), `prova.py` (conto, esame, rimescolato), `prezzi_a_mano.csv`, `AMBIGUITA.md`. Dati in `ricerca/dati/p354/` (95 MB). Non salvati in git: lo fa la sessione. Si rifà con `python3 debutti.py leggi|serie|conta`, `python3 dati_casi.py`, `python3 prova.py versioni|rimescolato`.

## I casi
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Totale |
|---|---|---|---|---|---|---|---|---|---|---|
| Universo | 61 | 93 | 98 | 97 | 159 | 293 | 20 | 27 | 54 | 902 |
| Casi A (segnale) | 17 | 23 | 29 | 25 | 33 | 85 | 7 | 8 | 17 | 244 |

Minimo 100: c'è. Debutti senza prezzi né nel file né su Alpaca: 34. Presi da Alpaca perché non nel file: 122 (31 nell'universo). Nel 2019 ci sono tutti i 20 casi dello scout, più AVDR, GNLN, RUHN, WSG e LINX (spiegazione in `AMBIGUITA.md`).

## Versioni provate: tre (registro `varianti.csv`)
| | Operazioni | L'anno | Discesa | Sharpe (oltre i contanti) | Mesi in guadagno su 100 | Spese: tasse e commissioni + prestito | 10.000 $ diventano |
|---|---|---|---|---|---|---|---|
| A (fissata) | 195 | -2,1% | -32,8% | -0,13 (-0,30) | 60 | 205 + 302 $ | 8.296 $ |
| B (fra 0,90 e 1,00) | 130 | +0,1% | -15,3% | 0,05 (-0,17) | 69 | 143 + 239 $ | 10.088 $ |
| C (segnale alla 20ª) | 198 | +8,0% | -25,3% | 0,68 (0,53) | 69 | 356 + 498 $ | 19.910 $ |
| SPY stessi giorni | - | +14,4% | -33,7% | 0,84 (0,73) | 71 | - | - |

Interessi sui contanti compresi: A 1.238 $, B 1.538 $, C 2.356 $.

| | Sharpe sopra lo SPY (probabilità) | Differenza con sconto | t robusto (giorni veri) | Non fortuna con sconto | Anni in perdita |
|---|---|---|---|---|---|
| A | 0,001 | 0,001 | -0,93 (-0,89) | 0,02 | 6 (7 composto) |
| B | 0,000 (0,003 coi giorni veri) | 0,002 | -0,67 (-0,51) | 0,05 | 7 |
| C | 0,29 | 0,05 | 1,37 (1,37) | 0,65 | 2: 2017, 2022 |

I giorni efficaci dell'esame superano i giorni veri per A e B: fra parentesi il t con i giorni veri; l'esito non cambia.

## Risultati per anno (conto intero, interessi compresi)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | -8,2 | -13,5 | -5,2 | +0,3 | +11,5 | -10,8 | -1,4 | +5,0 | +6,9 |
| B | -5,4 | -2,2 | -4,0 | +1,9 | +4,0 | -2,9 | -1,2 | +2,9 | +8,7 |
| C | +9,2 | -4,8 | +4,1 | +14,8 | +15,0 | +16,1 | -8,5 | +5,9 | +23,9 |

## La gamba venduta
* Venduta il 99% della quota scritta; IWM pari al venduto. Nei giorni con posizioni aperte (972 su 2.264 per A) il venduto è in media il 33% del conto.
* A: 244 casi, 28 saltati per il calo del 10% (17 contando solo le chiusure), 21 senza posto, 195 eseguiti; vinte il 49% (prima delle spese). Massimo lordo 203% del conto, 2 riduzioni, nessuna chiusura per margine. Asta mancante: 1 in entrata, 2 in uscita.
* Operazioni peggiori: NRIX 2020 (-10% del conto), WISH 2020-21 (-9%), JT 2017 (-8%).

## Gamba venduta contro IWM, per operazione, lorda (informazione)
| Gruppo alla 10ª chiusura | Casi | Guadagno medio (IWM meno titolo) | Mediano | t |
|---|---|---|---|---|
| Sopra il collocamento | 657 | -0,07% | -0,18% | -0,12 |
| Al collocamento o sotto | 244 | -0,86% | -0,37% | -0,93 |
| di cui fra 0,97 e 1 | 57 | +0,27% | +0,13% | 0,18 |
| di cui sotto 0,97 | 187 | -1,20% | -1,44% | -1,07 |

Lo studio si aspettava un guadagno di circa 3% per i titoli sotto il collocamento: nel 2016-2024 non si vede.

## Conti di informazione (l'esito non cambia in nessuno)
| L'anno | Prestito 0 | Prestito 15% | Senza i difficili di oggi | Entrata a mercato 0,05% |
|---|---|---|---|---|
| A | -1,7% | -3,8% | +1,5% (84 operazioni) | -2,4% |
| B | +0,3% | -1,2% | -0,3% (59) | -0,2% |
| C | +8,4% | +6,1% | -0,5% (79) | +7,4% |

## Sensibilità alle versioni vicine
Il risultato dipende molto dal giorno: spostando segnale ed entrata di dieci sedute (C) il conto passa da -2,1% a +8,0% l'anno, ma C non passa nemmeno lei. C senza i titoli oggi difficili da prestare scende a -0,5%: il suo guadagno viene in gran parte da titoli che oggi Alpaca non presta facilmente.

## Anomalie e possibili errori
* **Alto** — 44 debutti con scambi da 2 milioni senza prezzo di collocamento letto (fra cui molte grandi quotazioni con chiusure vicine al primo giorno): fuori dall'universo. Per 4 di essi il prezzo è stato messo a mano altrove; questi 44 no. Circa il 5% dell'universo; effetto sul risultato non misurato.
* **Alto (file comune)** — in `barre_tutte.parquet` le serie di KALA (2017) e TBIO (2018) hanno giorni mancanti nelle prime 30 sedute (19 e 29 date diverse), e TBIO ha prezzi corretti moltiplicati per circa 1.080.000. Per i debutti della prova si è usato Alpaca. Non corretto il file.
* Il prezzo letto con l'espressione del conteggio può essere sbagliato (reais o euro per azione invece del prezzo dell'ADS, unità): corretti quelli trovati dal controllo 0,4-5; 26 casi letti a mano, tutti giusti. Gli altri non sono riletti.
* Un blocco (prove indipendenti) ha fermato un comando che stampava il testo grezzo di tre copertine della stessa prova: non rifatto.
* Il primo scarico dalla SEC è stato fermato al limite di 2 ore e ripreso da dove era; nessun dato perso.
* Aste lontane più del 3% dalla barra nei casi di A: 2 in entrata, 1 in uscita.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
* I 44 debutti senza prezzo vanno riletti? Proposta: solo se il revisore lo ritiene utile; con il distacco attuale dallo SPY non cambiano l'esito.

## Non verificato
Prestabilità dei titoli nel passato; esecuzione delle aste; il blocco sulla vendita se il calo del 10% avviene proprio all'apertura dell'11ª seduta; i prezzi di collocamento non riletti; nessun secondo controllo indipendente del codice.

## Letture delle regole
In `AMBIGUITA.md` (chiuse prima dei rendimenti). Aggiunta del 2 gennaio, sempre prima dei rendimenti: le serie del file con giorni mancanti (KALA, TBIO) sono state sostituite con Alpaca; i casi di A passano da 245 a 244 e l'universo da 903 a 902.

## Fatti per la scheda
* In `barre_tutte.parquet` alcune serie hanno molti giorni mancanti (KALA 2017, TBIO 2018): prima di contare le sedute si confrontano le date con Alpaca.
* Sulla copertina dei prospetti 424B4 il primo prezzo scritto può essere in valuta estera per azione (poi c'è l'ADS in dollari) o per un'unità con diritto d'acquisto: si confronta con la chiusura del primo giorno.
