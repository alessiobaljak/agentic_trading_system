# Prova 290: le grandi che nessuno vende allo scoperto

Scritta il 31 dicembre 2026 (strategy-scout-azioni), prima di ogni rendimento.

## Perché dovrebbe funzionare
* L'assenza di venditori allo scoperto su un titolo molto scambiato, dove vendere è facile e costa poco, è un'informazione: chi studia i conti ha guardato e non ha trovato niente da vendere. Chi compra guarda di solito solo
  i titoli molto venduti; la notizia buona resta trascurata. È dal lato dei **comprati**, senza prestito di titoli difficili.
* Fonte: Boehmer, Huszar e Jordan, «The good news in short interest», Journal of Financial Economics, 2010: i titoli molto scambiati e poco venduti allo scoperto battono il mercato.
* Contro: dati 1988-2005; fra le 500 più scambiate di oggi il «poco venduto» sono soprattutto società enormi, e l'effetto può essere solo dimensione.

## Parenti (solo nome) e domanda diversa
283 (posizioni di tutto il mercato per decidere lo SPY), 51 (volume di ogni giorno), 22 e 196 (vendite allo scoperto dentro insiemi di segnali), 289 (giorni per ricoprirsi: stesso dato, misura e studio diversi).
Domanda: quota di **azioni della società** vendute allo scoperto, solo il lato basso, fra i titoli grandi. Se la 22 ha già questa misura da sola, ci si ferma.

## Dati
* Posizioni allo scoperto FINRA come nella 289 (stesso scarico, `dati/p289/`; se la 289 non è stata calcolata, si scarica in `dati/p290/`). Dal 29/12/2017: la prova va dal 2018 al 2024; 2016-2017 «senza dato».
* Azioni in circolazione: `dati/azioni_frontespizio.parquet` (usate solo dopo `depositato`), dove mancano le voci di `dati/conti/`; corrette per i frazionamenti fra la data del numero e la data di riferimento. Sotto 1 milione: non vale.
* Prezzi: `ricerca/serie_complete.py`, con `correggi()`.
* Prima del calcolo si conta: quanti dei 500 titoli hanno la misura a ogni formazione. Sotto 400 in più di un mese su dieci, ci si ferma. Chi ha più classi di azioni può restare fuori: si dice quanti.

## Universo, segnale, ora
Azioni ordinarie americane (fondi esclusi), le 500 più scambiate (mediana dei dollari nelle 63 sedute prima), prezzo almeno 5 $. Misura: posizioni allo scoperto / azioni in circolazione. Data di riferimento di metà mese,
nota alla chiusura della 8ª seduta dopo; **si scambia all'asta di chiusura della 9ª**. Una formazione al mese, pesi uguali, parità al più scambiato.

## Versioni
| Versione | Cosa compra | Cosa vende allo scoperto |
|---|---|---|
| **A (fissata)** | i 50 con la quota più bassa, 100% | SPY, 100% |
| B | i 50 con la quota più bassa, 100% | niente |
| C | i 50 con la quota più bassa, 150% | SPY, 50% |

## Spese
Come la 289: tasse SEC e FINRA, 0,0043 $ per azione per lato nelle aste (accanto 0,02% sulle prime 100 e 0,05% sulle altre), prestito 3% sullo SPY corto (accanto 0), dividendi, debito 6,75% su 360 sui lunghi oltre il 100%
(il ricavato dei corti non lo riduce), margine di `stock/README.md`, interessi solo sui contanti liberi.

## Conto da 10.000 $
Lunghi a frazioni di azione. Lo SPY corto va a quote intere (circa 270-600 $ l'una nel periodo): si dice l'errore di copertura che ne viene.

## Lettura scritta prima (sulla A)
1. Più dello SPY degli stessi giorni con una discesa non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. 100 giri con la misura assegnata a caso fra i 500: il punto 1 passa al massimo in 5.
4. Esame intero (`giudizio.py`): nessun anno 2018-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
In più, per informazione: la stessa A con i 50 più grandi per valore di borsa al posto dei meno venduti (serve a vedere se è solo dimensione).

## 2025-2026
Solo dopo lettura, esame e PASS del revisore: stesso codice, una volta; la A rende più dello SPY con discesa non superiore e netto positivo.

## Cosa la farebbe fallire
Uno dei punti 1-4; il controllo «solo dimensione» che rende quanto la A (in quel caso il dato non aggiunge niente).

## Stima dello scout, non misurata
Se riesce: 2-6 punti l'anno senza mercato. Probabilità di passare tutto: circa 4%.
