# Prova 316: risultati (31 dicembre 2026, solo dati fino al 31/12/2024)

## Riepilogo
**La versione fissata (A) non passa. Esame intero: no** (7 anni in perdita: 2017, 2018, 2019, 2020, 2021, 2023, 2024). A perde il 5,75% l'anno contro il +14,58% dello SPY. Il 2025-2026 non è stato aperto né guardato.

| Condizione della lettura (versione A) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -5,75% contro 14,58%; discesa -45,7% contro -33,7% | no |
| 2. Sharpe sopra quello dello SPY, probabilità da 0,80 | 0,00 (0,00 con giorni efficaci mai sopra i veri) | no |
| 2. Serie differenza con sconto per 3 versioni, da 0,80 | 0,00 | no |
| 3. Rimescolato: il criterio 1 passa al massimo 5 giri su 100 | 0 su 1.000 | soddisfatto (ma il criterio non passa nemmeno con il segnale vero) |
| 4. Nessun anno in perdita oltre gli interessi | 7 anni (uguali col guadagno composto) | no |
| 4. t robusto da 3 | -2,50 (-2,29 con giorni veri) | no |
| 4. Probabilità da 0,80 (con sconto) | 0,00 (0,00) | no |

Il segnale vero (-5,75% l'anno) sta vicino al rimescolato mediano (-5,27%): il 40% dei giri a caso fa peggio di A. In questi dati il numero di candidati non aggiunge niente rispetto a scegliere a caso dentro la fascia.

## La prova come è scritta
`REGOLE.md`: ogni anno a fine marzo, fra le 1.000 società più scambiate, in ognuna delle cinque fasce per beni totali le 10 con più candidati sostenuti dal comitato politico nei 5 anni prima; 50 titoli a pesi uguali. A: con SPY venduto per lo stesso valore. B: senza copertura. C: con 20 società senza comitato vendute.

## Implementazione
File in `stock/ricerca/prova_316/`: `scarica.py` (Commissione elettorale), `dati.py` (universo, abbinamento, segnale), `legami_a_mano.py` e `.csv`, `conto.py` (motore), `prova.py` (aste e calcolo), `risultati.json`, `serie.csv`, `rimescolato.csv`, `posizioni.csv`, `controllo_100.csv`, `AMBIGUITA.md`. Dati in `stock/ricerca/dati/p316/` (3,5 MB; gli archivi scaricati sono cancellati). Riusati i codici della prova 288 (universo dei bilanci, nomi, motore, esame) e il suo file di nomi SEC (nessun risultato). Non salvato in git.

## Versioni provate
Tre (A, B, C), registrate in `varianti.csv`. Seme 316.

## Risultati per versione (aprile 2016 - dicembre 2024)
| Versione | Operazioni | L'anno | Discesa | Sharpe (252) | Spese di borsa | Prestito | Interessi a debito | Esame intero |
|---|---|---|---|---|---|---|---|---|
| SPY | - | 14,58% | -33,7% | 0,85 | - | - | - | - |
| A (fissata) | 661 | -5,75% | -45,7% | -0,57 | 18 $ | 2.372 $ | 509 $ | no |
| B | 548 | 11,62% | -39,5% | 0,70 | 13 $ | 0 | 0 | no |
| C | 756 | -4,22% | -63,0% | -0,13 | 13 $ | 1.750 $ | 292 $ | no |

Il conto A finisce a circa 5.957 $ da 10.000 $. Lo Sharpe della tabella è sul rendimento intero.

* B: t 1,76; Sharpe sopra SPY 0,32; serie differenza 0,04; con sconto 0,50; 2 anni in perdita (2018, 2022).
* C: t -0,68; probabilità 0,00-0,01; anni in perdita 4 per l'esame (2019, 2020, 2021, 2023), **5 col guadagno composto** (anche 2017).

## Per anno (rendimento composto dell'anno solare; 2016 da aprile)
| Anno | SPY | A | B | C |
|---|---|---|---|---|
| Fonte | `risultati.json` `spy.per_anno` | `A.per_anno` | `B.per_anno` | `C.per_anno` |
| 2016 | 9,8% | 2,8% | 15,5% | 10,0% |
| 2017 | 21,7% | -6,8% | 17,5% | 0,9% |
| 2018 | -4,6% | -3,3% | -3,8% | 3,1% |
| 2019 | 31,2% | -7,2% | 25,0% | -8,4% |
| 2020 | 18,3% | -6,1% | 15,8% | -40,8% |
| 2021 | 28,7% | -14,2% | 13,5% | -7,6% |
| 2022 | -18,2% | 12,0% | -4,0% | 43,6% |
| 2023 | 26,2% | -13,4% | 10,6% | -22,7% |
| 2024 | 24,9% | -11,4% | 14,8% | 7,7% |

Gli anni in perdita dell'esame sono contati oltre gli interessi sui contanti, quelli della tabella no.

## Sensibilità e informazioni accanto (non decidono; nessuna cambia l'esito)
| Variante | L'anno | Discesa |
|---|---|---|
| A prestito zero | -2,43% | -29,2% |
| A prestito 15% | -17,94% | -82,6% |
| A debito compensato dal ricavato | -5,04% | -42,3% |
| C prestito zero / 15% | -2,25% / -10,20% | -59,8% / -72,0% |
| C debito compensato | -3,71% | -60,6% |
| C senza i titoli oggi non facili | -4,34% | -60,7% |
| A da gennaio 2016 (in contanti fino ad aprile) | -5,60% | -45,7% |

## Controlli
* Abbinate con almeno un candidato: 455, 459, 449, 430, 431, 402, 428, 428, 428 (2016-2024); soglia 200.
* 100 abbinamenti guardati a mano: 1-2 sbagliati al primo giro, corretti prima dei rendimenti.
* Aste: 9.741 con asta, 105 con la chiusura della barra, 310 senza prezzo (titolo non più quotato quel giorno).
* La media semplice dei 50 titoli per anno di tenuta, rifatta a parte dai prezzi d'asta, è coerente con B. A rifatta dà la stessa serie.
* Gamba venduta: SPY in quote intere 97,9% del voluto in media (minimo 91,8%). In C la gamba venduta è al 78% del conto in media e 11 posizioni su 180 non si sono aperte.
* 18 posizioni in A e B (21 in C) chiuse perché la società è sparita. Una chiusura forzata per margine in C.

## Anomalie e possibili errori
* Nessun errore trovato negli strumenti comuni o nei dati.
* I salti oltre il 40% in un giorno fra i titoli tenuti sono 10, da -43% a +76% (marzo 2020 e notizie di società); non verificati uno per uno.
* L'abbinamento dei nomi non ha un controllo di completezza: società con comitato dal nome diverso possono risultare a zero. È improbabile che cambi l'esito (B è 3 punti l'anno sotto lo SPY).
* Si usa il file della Commissione elettorale come è oggi.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`. Le principali: la scelta di marzo 2015 non si può fare (prezzi dal 2016), il conto parte ad aprile 2016; dove la «società collegata» è «NONE» si usa il nome del comitato; SPY venduto per il valore dei titoli comprati; in C la gamba si rifà una volta l'anno.
