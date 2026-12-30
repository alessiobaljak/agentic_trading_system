# Prova 234: il titolo estero in America contro il prezzo di casa

## Riepilogo
**Non promettente. Lettura non superata, esame intero: no.** La versione fissata V1 rende l'1,7% l'anno contro il 14,6% dello SPY, con discesa -49,0% contro -33,7%.
Tutto sul 2016-2024 (dal 5/1/2016 al 31/12/2024, 2.263 giorni). Il periodo chiuso non è stato toccato.

## La prova come è scritta
Citata in `REGOLE.md` (non riformulata). Scala: giornaliera; segnale alle 15:45 di New York, entrata all'asta di chiusura, uscita all'asta d'apertura dopo. Conto 10.000 $.
Letture scelte prima dei rendimenti: `AMBIGUITA.md` (punti 1-30).

## Implementazione
`comune.py`, `scarica.py`, `prova.py` (cartella `stock/ricerca/prova_234/`); dati in `stock/ricerca/dati/p234/` (47 MB). Riuso: `vault.py`, `contanti.py`, `giudizio.py`, `prova_001/esame.py`.
Riproduzione: `python3 -m stock.ricerca.prova_234.prova conta` e `calcola`. Seme 234. Niente salvato in git (nessun commit da citare). Le regole non avevano modifiche in sospeso (`git status`); la storia di git non è stata letta, come da incarico.

## Varianti provate
Tre versioni (V1, V2, V3) più le due misure di informazione sulla V1, tutte in `varianti.csv`. Nessun'altra esecuzione con rendimenti.

## Controllo dei dati (prima dei rendimenti, `conteggio.csv`)
* Coppie con almeno 500 giorni di dati: **72 su 73** (soglia 40). Manca CRH: Yahoo non serve `CRH.L`.
* Giorni con almeno 30 coppie con i dati: **2.223** (soglia 1.500). Con almeno 30 coppie ammesse (notti in cui si opera): 2.077; mediana 48 ammesse.
* SPY senza aste: 0 e 0. Sui titoli (righe ammesse 102.777): asta di chiusura mancante 41, di apertura 15 (usata la barra giornaliera), 3 senza prezzo il giorno dopo, 12 con asta lontana oltre 5% dalla barra.

## Risultati
| | Rendimento l'anno | Discesa massima | Sharpe oltre i contanti | t robusto | Probabilità di Sharpe sopra lo SPY | Serie differenza con lo sconto | Probabilità dell'esame | Anni in perdita (esame) | Anni in perdita col guadagno composto |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 14,6% | -33,7% | 0,74 | | | | | | 2018, 2022 |
| **V1** | **1,7%** | **-49,0%** | 0,08 | 0,27 | 0,014 | 0,000 | 0,48 | 2018, 2022, 2024 | 2018, 2022, 2024 |
| V2 | -18,4% | -87,3% | -1,26 | -3,49 | 0,000 | 0,000 | 0,00 | 8 (2016, 2017, 2019-2024) | gli stessi 8 |
| V3 | -1,9% | -58,5% | -0,09 | -0,29 | 0,003 | 0,000 | 0,28 | 2018, 2022, 2023, 2024 | **5**: 2018, 2021, 2022, 2023, 2024 |
| V1 con scarto 0,05% (informazione) | -11,1% | -70,9% | | | | | | | |
| V1 con entrata 15:58 a mercato (informazione) | -5,0% | -61,9% | | | | | | | |

## Lettura scritta prima (V1)
1. Più dello SPY con discesa non peggiore: **no** (1,7% contro 14,6%; -49,0% contro -33,7%).
2. Probabilità di battere lo SPY almeno 0,80, due numeri: **no** (0,014 e 0,000).
3. Segnale rimescolato: il criterio passa **0 volte su 100** (al massimo 5): condizione rispettata, ma dice poco perché neanche il segnale vero passa. Rimescolato: mediana 1,4% l'anno, massimo 3,8%.
4. **Esame intero: no** (t robusto 0,27 sotto 3; probabilità con lo sconto per 3 versioni 0,48 sotto 0,80; 3 anni in perdita: 2018, 2022, 2024).

V2 e V3: criterio no, numeri sotto 0,80, esame no.

### Due metà (rendimento l'anno, contro SPY)
| | 2016 - giugno 2020 | luglio 2020 - 2024 |
|---|---|---|
| SPY | 12,2% | 17,0% |
| V1 | 10,4% | -6,3% |
| V2 | -0,6% | -33,0% |
| V3 | 10,4% | -12,7% |

### Utile netto delle sole posizioni estere per area, in dollari (senza interesse sul debito)
| | Giappone | Gran Bretagna | Area euro | Svizzera | Danimarca | Australia | Hong Kong |
|---|---|---|---|---|---|---|---|
| V1 | -5.679 | 3.324 | 633 | 1.198 | 566 | -83 | -12.690 |
| V2 | -5.298 | 3.497 | 583 | 804 | 454 | -45 | -8.383 |
| V3 | -2.898 | 5.006 | 3.091 | 1.673 | -107 | -292 | -11.617 |

### Corti non apribili
Su 15.663 candidati allo scoperto (V1): 2.034 non facili da prendere in prestito (13,0%) e 56 con zero quote intere (0,4%); in tutto 13,3%.

### Spese e margine (V1)
2.077 notti, 27.276 posizioni (13.019 comprate, 14.257 vendute). Debito pagato 2.348 $; spese d'entrata 4.101 $ (quelle d'uscita sono di grandezza simile). Margine mai superato, conto mai sotto zero.

## Perché non rende (controllo fatto dopo i risultati, non cambia niente)
Lo scarto rientra (pendenza -0,69 il giorno dopo), ma sul prezzo all'asta il vantaggio è piccolo: il quinto con lo scarto più basso fa nella notte circa 3,9 punti base più del quinto più alto
(media 2016-2024), positivo nel 2016-2020 (fra 2 e 21 punti base), quasi zero o negativo nel 2021-2024 (fra +1 e -12). Sta sotto le spese.

## Variante migliore e sensibilità
La migliore è la V1 (fissata). Le versioni vicine sono peggiori: togliere lo SPY (V2) o le vendite (V3) non la salva. Con spese più alte diventa negativa.

## Anomalie, problemi e limiti
**Alti**
* L'universo e l'elenco dei titoli facili da prendere in prestito sono di oggi (elenco del 12/12/2026): mancano titoli usciti dalla borsa e la prestabilità del passato non si conosce. Non ribalta l'esito negativo.
* Durante lo scarico, per circa 6 minuti due miei processi hanno letto Alpaca insieme (barre e aste), e in quella prima fase i tentativi respinti non erano contati nel limite: non posso escludere di aver superato le 100 richieste al minuto in quel tratto. Dopo: un solo processo, al massimo circa 92 tentativi al minuto.

**Altro**
* Alpaca ha respinto molte richieste (limite condiviso esaurito anche da altri): ripetute fino a buon fine, nessun dato saltato per questo.
* Un comando è stato bloccato dal controllo delle aree perché scriveva `AMBIGUITA.md` con percorso relativo (letto come file della radice, area crypto). Ripetuto con lo stesso strumento e il percorso completo dentro la cartella assegnata.
* Prezzo delle 15:45: dal 2017 si guarda dalle 14:00 (AMBIGUITA punto 30).
* Yahoo non serve `CRH.L`; per 8 titoli americani usciti o non serviti gli stacchi vengono solo dal fattore corretto/non corretto di Alpaca.

**Non verificato**: riempimento vero degli ordini d'asta; commissioni e tasse di Alpaca segnate «da ricontrollare» in `stock/README.md`; dividendi e frazionamenti di Yahoo e Alpaca confrontati solo per unione; nessuna revisione indipendente del programma.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`. Le parenti nominate nelle regole (famiglia «notte fra azioni», 59) sono state lette come nomi: nessun risultato di altre prove è stato aperto.
