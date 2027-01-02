# Prova 363: risultati (2 gennaio 2027)

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni. La versione fissata A rende lo 0,9% l'anno contro il 14,6% dello SPY degli stessi giorni, con discesa peggiore (-56% contro -34%). Il segnale rimescolato passa il criterio 0 volte su 200. Il periodo 2025-2026 non è stato aperto né letto.

## La prova come è scritta
Regole in `REGOLE.md`: dopo un giorno di crollo (ConnorsRSI sotto 10, ADX sopra 30, minimo 4% sotto la chiusura prima, chiusura nel quarto basso) si mette per il giorno dopo un ordine limite all'8% (A, fissata), 4% (B) o 10% (C) sotto la chiusura; 10 posti da un decimo; uscita in apertura dopo la prima chiusura con ConnorsRSI sopra 70. Dati 2016-2024.

## Implementazione (file; nessun salvataggio in git, lo fa la sessione)
`comune.py`, `pannello.py`, `scarico.py` (con `SCARICO.md`), `serie.py`, `motore.py`, `casi.py`, `minuti.py`, `prova.py`, `controlli_dopo.py`; ambiguità in `AMBIGUITA.md` (chiuse alle 08:34 UTC, prima di ogni rendimento). Dati in `stock/ricerca/dati/p363/` (320 MB; i file di passaggio `pan_*.parquet` cancellati: li rifà `pannello.py`). Esito in `dati/p363/esito.json`.

### Controlli dei dati prima dei rendimenti
* Massimo e minimo di casa (`p176d_barre.parquet`) contro Alpaca sul 2019 e 2022: rapporti diversi di oltre 0,1 punti in meno di 4 righe su 1.000. Usati quelli di casa; scaricate solo le serie con buchi (33 richieste).
* Serie candidate perse per mancato riscontro: 1 in tutto (2024). Doppioni fra i segnali: 0. Barra del giorno dopo mancante: 3 segnali su 19.948.
* Dieci casi letti a mano (A, diversi da quelli delle regole): BBAR 7/5/2018, NNBR 9/11/2018, KODK 14/8/2020, EPR 13/10/2020, CRMD 2/3/2021, NEUE 24/5/2023, VRM 15/2/2024, DRCT 15/4/2024, CLYM 24/9/2024, TYRA 28/10/2024. Tutti crolli veri, prezzo pagato coerente con limite e apertura. NEUE e VRM venivano da un raggruppamento di azioni di pochi giorni prima (il filtro sui 5 $ guarda il prezzo dopo).
* Barre al minuto, 33 riempimenti estremi (20 minimi molto sotto il limite, 10 sfiorati, 10 presi in apertura, meno i doppi): in 33 su 33 ci sono scambi sotto il limite nella seduta per almeno 27 volte le nostre azioni; minimo dei minuti uguale a quello giornaliero in tutti. Apertura: 11 su 12 entro l'1% dal primo minuto; **CNQ 9/3/2020**: pagato 16,51 (apertura giornaliera) contro primo minuto 17,68.
* Sfiorati: 8 riempimenti di A su 574 sparirebbero se il limite fosse arrotondato al centesimo in giù, come in un ordine vero.

### Casi contro i minimi
| versione | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | totale | ordini |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 16 | 39 | 66 | 54 | 83 | 93 | 97 | 71 | 55 | 574 | 8.131 |
| B | 75 | 160 | 188 | 174 | 176 | 210 | 209 | 166 | 170 | 1.528 | 5.786 |
| C | 11 | 32 | 32 | 29 | 59 | 64 | 61 | 50 | 31 | 369 | 8.714 |

Minimi di A (350 in tutto, 25 in ogni anno intero dal 2017): **rispettati**.

## Versioni provate
3 (A, B, C), tutte in `varianti.csv`. Più tre righe di informazione su A, fuori dall'esame.

## Risultati per versione
| | operazioni | l'anno | discesa | Sharpe (252) | Sharpe oltre i contanti | mesi in guadagno su 100 | spese in 9 anni | investito in media | netto medio per operazione | mediano |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 574 | 0,9% | -56,3% | 0,15 | 0,06 | 55,6 | 536 $ | 15% | 0,35% | 2,7% |
| B | 1.528 | 3,5% | -67,5% | 0,26 | 0,19 | 58,3 | 1.750 $ | 40% | 0,42% | 2,3% |
| C | 369 | 5,1% | -42,6% | 0,36 | 0,25 | 62,0 | 420 $ | 9% | 1,38% | 3,3% |
| SPY stessi giorni | - | 14,6% | -33,7% | 0,85 | 0,74 | 71,3 | - | 100% | - | - |

### Le condizioni della lettura
| condizione | soglia | A | B | C |
|---|---|---|---|---|
| più dello SPY con discesa non peggiore | sì | no | no | no |
| probabilità di battere lo SPY (Sharpe) | 0,80 | 0,01 | 0,05 | 0,05 |
| probabilità sulla serie differenza, con sconto per 3 versioni | 0,80 | 0,03 | 0,09 | 0,07 |
| t robusto | 3 | 0,19 | 0,56 | 0,85 |
| probabilità con sconto | 0,80 | 0,47 | 0,62 | 0,69 |
| anni in perdita oltre gli interessi (somma dei giorni, esame) | 0 | 2018, 2019, 2022 | 2018, 2019, 2022 | 2016, 2018, 2022 |
| anni in perdita col guadagno composto | 0 | 2018, 2019, 2022 | 2018, 2019, 2022, 2023 | 2016, 2018, 2019, 2021, 2022 |
| t con i giorni mai sopra i veri | 3 | 0,18 | 0,56 | 0,76 |
| probabilità con sconto, giorni mai sopra i veri | 0,80 | 0,47 | 0,62 | 0,69 |

Segnale rimescolato (200 giri, A): il criterio passa in **0 giri su 200** (il limite di 5 su 100 è rispettato, ma la versione vera non passa il criterio). I titoli a caso rendono in media il 3,4% l'anno (95° percentile 8,1%), **sopra la A vera in 168 giri su 200**; fanno però circa la metà delle operazioni (290 contro 574).

«La fa fallire»: guadagno medio netto sotto circa 1,8% (tutte e tre); anni in perdita (tutte e tre); 17 operazioni di A perdono oltre il 50%.

## Risultati per anno (guadagno composto del conto, interessi compresi)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 2,4% | 6,5% | -25,4% | 0,1% | 28,2% | 9,0% | -19,8% | 10,8% | 7,5% |
| B | 10,1% | 29,8% | -11,6% | -20,5% | 42,1% | 21,4% | -34,1% | 2,5% | 16,4% |
| C | -2,0% | 9,3% | -9,5% | 1,7% | 27,5% | -1,6% | -3,2% | 13,8% | 14,6% |
| SPY | 13,6% | 21,7% | -4,6% | 31,2% | 18,3% | 28,7% | -18,2% | 26,2% | 24,9% |
| contanti | 0,3% | 0,9% | 1,9% | 2,1% | 0,4% | 0,0% | 2,0% | 5,2% | 5,1% |

Netto medio per operazione di A per anno: 1,5 / 1,6 / -4,2 / -0,8 / 4,2 / 0,9 / -2,1 / 1,1 / 2,5%.

## Sensibilità alle versioni vicine
| informazione su A | operazioni | l'anno | discesa | anni in perdita |
|---|---|---|---|---|
| riempimento solo mezzo punto sotto il limite | 518 | 0,1% | -54,0% | 2018, 2022 |
| senza titoli sotto 1 milione di $ al giorno | 569 | 1,4% | -56,3% | 2018, 2019, 2022 |
| uscita forzata con il 50% in meno | 574 | 0,9% | -56,3% | come A (nessuna uscita forzata) |

Con limite 4%, 8% e 10% l'esito non cambia.

## Anomalie e possibili errori
* Nessuna serie finisce col titolo in mano in A (1 caso in B): la variante del 50% in meno non prova niente.
* Le otto operazioni peggiori e le cinque migliori di A: nessun salto fra prezzo grezzo e corretto, nessun giorno senza barra (`dati/p363/tmp/estremi.txt`). La peggiore (HMNY, luglio 2018, -99,6%) è vera.
* L'apertura usata è quella della barra giornaliera, non l'asta ufficiale (caso CNQ sopra): favorisce il conto.
* I conteggi di A nel 2019 e 2022 (54 e 97) sono poco diversi da quelli delle regole (51 e 94): qui le chiusure passano da `correggi()`.
* Apertura (`barre_tutte`) e minimo (`p176d` o Alpaca) vengono da file diversi: fra i segnali e le serie dell'universo nessun giorno con apertura sotto il minimo oltre lo 0,1%.

## Cosa non è verificato
Riempimenti sul conto demo; differenza fra apertura giornaliera e asta su tutti i casi; sospensioni durante la seduta; il conteggio dei minuti copre 33 riempimenti su 574; nessuna revisione indipendente.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md`. Le più pesanti: limite calcolato sui prezzi corretti e non arrotondato; scarto 0,05% anche sugli ordini limite; chi esce domani libera il posto già stasera; quantità limitata dai contanti; nel rimescolato stesso numero di ordini di ogni sera, titoli a caso dello stesso quinto di variabilità.

## Fatti per la scheda
* `p176d_barre.parquet` contro le barre di Alpaca `all` (2019 e 2022): massimo, minimo e apertura rapportati alla chiusura differiscono di oltre 0,1 punti in meno di 4 righe su 1.000 (2 gennaio 2027).
* L'apertura della barra giornaliera di Alpaca può essere molto lontana dal primo minuto della seduta nei giorni di apertura ritardata (CNQ 9/3/2020: 16,51 contro 17,68).
