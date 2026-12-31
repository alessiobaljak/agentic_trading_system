# Prova 257: ferma, «non misurabile» (31 dicembre 2026)

**Nessun rendimento è stato calcolato.** Né promettente né bocciata: il dato non ha superato il controllo a mano scritto nelle regole. Il periodo dal 2025 non è stato toccato.

## Riepilogo
* Controllo dei 20 casi (seme 2570): **3 sbagliati** (AXDX, OMER, Flex), massimo ammesso 2. La prova si ferma, senza altre correzioni (`CONTROLLO_MANO_20.md`).
* Flex, ultimo caso letto: il flusso operativo scritto (-2.971 milioni) lascia fuori 3.586 milioni di incassi di crediti ceduti, messi fra gli investimenti. Con quelli il flusso è +615 e nell'anno la cassa è salita.
* **Il verdetto su Flex è una lettura**: prendendo la sola riga operativa come «flusso vero» sarebbe giusto, gli sbagliati sarebbero 2 e la prova andrebbe avanti.
* `CONTROLLO_SUPERATO.txt` non è stato creato; `dati.py` non è stato rilanciato e `conto.py` non è stato lanciato.
* Conteggio minimo superato: mediana 23 società col segnale al mese (minimo 10, massimo 45), universo mediano 1.509.
* Primo controllo (10 casi, 6 segnali falsi): `CONTROLLO_MANO.md`.

## La prova come è scritta
`REGOLE.md`, con le sezioni «Correzione del dato» e «Regola nuova» (nessun anno in perdita). Ricambio mensile, conto 10.000 $.

## Implementazione
`scarica_cassa.py`, `scarica_prezzi.py`, `dati.py`, `controllo_mano.py`, `controllo_20.py`, `controllo_flex.py`, `diagnosi.py`, `conto.py` (scritto, provato solo su prezzi inventati). Niente salvato in git.

## Versioni provate
Tre scritte (V1, V2, V3), **zero calcolate**. Registro: `varianti.csv`.

## Risultati per versione e per anno; sensibilità
Nessuno. Lettura scritta prima: criterio contro lo SPY, probabilità, segnale rimescolato, t robusto, anni in perdita: **non calcolati**. «Esame intero» non eseguito.

## Società col segnale senza una serie di prezzi (media a fine mese; `senza_prezzi.csv`)
| Anno | Col segnale | Senza prezzi | Società nell'anno | Mai con prezzi |
|---|---|---|---|---|
| 2016 | 886 | 677 | 1.506 | 1.100 |
| 2017 | 829 | 580 | 1.374 | 914 |
| 2018 | 804 | 537 | 1.350 | 848 |
| 2019 | 813 | 526 | 1.335 | 815 |
| 2020 | 746 | 473 | 1.252 | 727 |
| 2021 | 614 | 416 | 1.105 | 631 |
| 2022 | 788 | 413 | 1.374 | 633 |
| 2023 | 820 | 341 | 1.376 | 516 |
| 2024 | 701 | 279 | 1.189 | 428 |

Senza prezzo non si sa se avrebbero passato i filtri (molte sono fuori borsa), né quante siano uscite dalla borsa.

## Avvisi sui dati di `stock/README.md` dopo il 30 dicembre
* **Legame fra titolo e società** (dal 31/12 le prove nuove usano `serie_complete.py`; questa segue le sue regole, `legame.py`): tocca il dato, è la tabella qui sopra. Quante ne recupererebbe il file nuovo non è misurato.
* **Numero di azioni**: sotto 1 milione (finto) 13 righe su 164.039 dell'universo, **nessuna** fra i nomi scelti (V1: 2.283 righe, 348 società; V2: 5.102, 593). Numeri rimasti vecchi dopo fusioni, scorpori o fallimenti: non contati.
* **Lotti da 100 per i titoli difficili**: riguarda solo il conto, non eseguito. Il criterio userebbe il prestito al 3%.

## Anomalie e possibili errori
* **Bloccante**: controllo dei 20 casi non superato (3 su 20).
* **Alto**: il flusso operativo dei file della SEC può dire il contrario della realtà per chi cede i propri crediti (incassi scritti fra gli investimenti). Quante società col segnale sono così non è misurato.
* **Alto**: con le voci corrette restano soldi non presi (AXDX: voce «Investments»; OMER: voce a breve presente nel documento e assente nei file della SEC).
* **Alto**: quota grande di società col segnale senza prezzi (tabella sopra).
* Minori: 82 righe con un numero di azioni sbagliato (valore oltre 4.000 miliardi), nessuna col segnale; `correggi()` ha reso neutri 45 giorni. `controllo_20.py` può prendere un allegato invece del bilancio (successo con Flex).

## Versioni non previste che proporrei (non eseguite)
Nessuna dentro questa prova: le regole vietano altre voci. Un'eventuale idea nuova dovrebbe avere regole proprie, scritte prima.

## Domande aperte
1. Si conferma la lettura di Flex come «sbagliato» (punto 35 di `AMBIGUITA.md`)? Con l'altra lettura il controllo passa (2 su 20) e si potrebbe calcolare: la decisione spetta alla sessione principale e, finora, nessun rendimento è stato visto.

## Non verificato
Il conto e l'esame sui dati veri; i casi 1-8 e 10-20 non sono stati riletti oggi (in particolare il caso 13, giudicato «secondo le regole» sul flusso); la storia di git.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-36).
