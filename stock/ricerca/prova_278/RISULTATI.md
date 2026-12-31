# Prova 278: risultati (31 dicembre 2026, solo dati fino al 31/12/2024)

## Riepilogo
**Non passa.** Lettura scritta prima: fallita in tutti e tre i criteri. **Esame intero: no** (t robusto 2,03 sotto 3; anni in perdita 2018 e 2022, al massimo 1). Il periodo chiuso non si apre.
Con i giorni efficaci mai sopra i giorni veri il t scende a 1,79 e l'esito non cambia (l'esame conta 2.918 giorni efficaci su 2.264 veri).
Gli anni in perdita col guadagno composto oltre gli interessi sono gli stessi dell'esame: V1 e V2 2018 e 2022; V3 2018, 2022 e 2023.

## La prova come è scritta
«Lavoro cattivo: l'ultimo valore di UNRATE pubblicato entro quel giorno è strettamente sopra la media degli ultimi 12 valori della stessa versione»; «prezzo cattivo: la chiusura con i dividendi dello SPY è strettamente sotto la media delle ultime 10 chiusure di fine mese»; «difesa solo se sono cattivi tutti e due». Cambio all'apertura del primo giorno di borsa del mese dopo. Scala: mensile. Regole intere in `REGOLE.md`.

## Implementazione
`scarica.py` (dati), `controllo.py` (controlli), `conto.py` (segnale e conto), `prova.py` (versioni, lettura, esame). Commit: non letto (l'incarico vieta la storia di git); niente è stato salvato in git.
Uscite: `risultati.json`, `rendimenti_2016_2024.csv`, `segnali_mensili.csv`, `vicini_alla_soglia.csv`, `controllo_dati.json`, `controllo_10_date.csv`. Dati nuovi in `stock/ricerca/dati/p278/` (2,8 MB), scritti dagli script.

## Controllo dei dati (prima dei rendimenti)
* 373 fine mese (novembre 1993 - novembre 2024): nessuna versione mancante, nessuna con dati del mese stesso o dopo, sempre un mese di ritardo, nessun buco negli ultimi 12 valori.
* 10 date ricontrollate con una fonte indipendente (versioni in tempo reale della Federal Reserve di Filadelfia): 120 valori su 120 uguali. In 8 date su 10 l'ultimo valore è stato poi rivisto (62 valori su 120 diversi dalla versione del 31/12/2024): si usa davvero il valore di quel giorno.
* SPY: stessi giorni di Alpaca 2016-2024, nessun vuoto; 5 chiusure oltre lo 0,5% da Alpaca (la chiusura di Alpaca non è sempre quella d'asta); nel 2004 cinque dividendi invece di quattro.
* IEF (Yahoo): stessi giorni dello SPY, nessuna chiusura oltre lo 0,5% da Alpaca.

## Versioni provate
Tre, più V3 a prestito zero come sola informazione. Registro: `varianti.csv`. Nessuna variante in più.

## Risultati 2016-2024 (2.264 giorni, conto 10.000 $)
| | V1 contanti | V2 IEF | V3 corto | V3 senza prestito (informazione) | SPY |
|---|---|---|---|---|---|
| Valore finale | 26.690 $ | 28.054 $ | 20.544 $ | 20.744 $ | 33.525 $ |
| Rendimento totale | 166,9% | 180,5% | 105,4% | 107,4% | 235,3% |
| Annuo composto | 11,55% | 12,17% | 8,34% | 8,46% | 14,41% |
| Discesa massima | -33,7% | -33,7% | -33,7% | -33,7% | -33,7% |
| Volatilità (oltre i contanti) | 17,6% | 17,7% | 17,9% | 17,9% | 17,8% |
| Sharpe oltre i contanti (252 giorni) | 0,60 | 0,63 | 0,43 | 0,43 | 0,73 |
| t robusto (esame / giorni veri) | 2,03 / 1,79 | 2,14 / 1,88 | 1,43 / 1,28 | 1,45 / - | - |
| Probabilità non fortuna con sconto (serie sola) | 0,93 | 0,94 | 0,84 | 0,85 | - |
| Probabilità Sharpe sopra SPY (esame / giorni veri) | 0,32 / 0,34 | 0,36 / 0,38 | 0,16 / 0,18 | 0,16 / - | - |
| Serie «versione meno SPY»: Sharpe | -0,90 | -0,65 | -0,93 | -0,93 | - |
| Serie differenza: probabilità con sconto | 0,002 | 0,007 | 0,002 | 0,002 | - |
| Cambi di stato | 8 | 8 | 8 | 8 | 0 |
| Spese totali / prestito | 31 $ / 0 | 60 $ / 0 | 55 $ / 158 $ | 55 $ / 0 | 0 |

## La lettura scritta prima (V1)
1. Più dello SPY con discesa non peggiore: **no** (166,9% contro 235,3%; discesa -33,7% uguale).
2. Due probabilità almeno 0,80: **no** (Sharpe sopra SPY 0,32; serie differenza con sconto 0,002).
3. Segnale rimescolato: **no**. 246 calendari su 1.000 passano il criterio 1 (al massimo 50). Tutti i 1.000 rendono almeno quanto V1: le date vere sono le peggiori possibili fra quelle fatte scorrere.
4. Esame intero: **no** (t 2,03; 2 anni in perdita).

## Le quattro uscite del 2016-2024 (rendimento nei giorni dal cambio al rientro, compresi)
| Segnale | Disoccupazione / media 12 | Prezzo contro media 10 | Fuori | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|---|---|
| 31/1/2019 | 3,9 / 3,892 | -0,5% | febbraio 2019 | 0,2% | -0,5% | -3,9% | 3,9% |
| 30/4/2020 | 4,4 / 3,66 | -2,1% | maggio 2020 | -1,2% | -1,3% | -7,8% | 5,2% |
| 30/12/2022 | 3,7 / 3,683 | -3,5% | gennaio 2023 | 2,2% | 4,4% | -3,6% | 7,4% |
| 31/10/2023 | 3,8 / 3,59 | -0,9% | novembre 2023 | 1,4% | 5,2% | -7,6% | 9,8% |

Due uscite su quattro (2019 e 2022) scattano per meno di 0,02 punti di disoccupazione. Il ribasso del 2020 è preso per intero: a fine febbraio e fine marzo la disoccupazione pubblicata era ancora bassa.

## Anno per anno (rendimento totale / composto oltre gli interessi, in %)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | 12,0 / 11,7 | 12,0 / 11,7 | 12,0 / 11,7 | 12,0 / 11,7 |
| 2017 | 21,7 / 20,8 | 21,7 / 20,8 | 21,7 / 20,8 | 21,7 / 20,8 |
| 2018 | -4,6 / -6,5 | -4,6 / -6,5 | -4,6 / -6,5 | -4,6 / -6,5 |
| 2019 | 26,6 / 24,5 | 25,7 / 23,6 | 21,4 / 19,3 | 31,2 / 29,1 |
| 2020 | 11,2 / 10,8 | 11,1 / 10,7 | 3,7 / 3,4 | 18,3 / 18,0 |
| 2021 | 28,7 / 28,7 | 28,7 / 28,7 | 28,7 / 28,7 | 28,7 / 28,7 |
| 2022 | -18,2 / -20,2 | -18,2 / -20,2 | -18,2 / -20,2 | -18,2 / -20,2 |
| 2023 | 10,9 / 5,7 | 17,5 / 12,3 | -4,7 / -9,8 | 26,2 / 21,0 |
| 2024 | 24,9 / 19,8 | 24,9 / 19,8 | 24,9 / 19,8 | 24,9 / 19,8 |

## Variante migliore e varianti vicine
V2 rende di più fra le tre, ma resta sotto lo SPY e non passa: nessuna delle tre è una candidata. Non sono stati provati parametri vicini (non previsti).

## Solo informazione: V1 dal 1994 al 2015 (fuori dal giudizio)
V1 +1.356% (12,95% l'anno, discesa -22,2%, Sharpe 0,73); SPY +556% (8,93% l'anno, discesa -55,2%, Sharpe 0,41).

| Segnale | Rientro | Giorni fuori | V1 | SPY |
|---|---|---|---|---|
| 29/9/2000 | 1/11/2000 | 23 | 1,1% | -0,8% |
| 28/2/2001 | 1/4/2002 | 269 | 3,3% | -6,1% |
| 30/4/2002 | 1/11/2002 | 130 | 3,1% | -15,6% |
| 31/12/2002 | 3/3/2003 | 41 | -0,5% | -4,7% |
| 31/12/2007 | 1/7/2009 | 378 | 1,6% | -34,5% |

È il periodo su cui le fonti hanno costruito la regola: non è una conferma indipendente.

## Valori vicini alla soglia
Elenco in `vicini_alla_soglia.csv` (1993-2024). Da novembre 2015: 23 mesi con la disoccupazione a meno di 0,1 punti dalla media, 2 con il prezzo a meno dello 0,5%. Niente è stato cambiato.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato nei dati o nel codice riusato. L'archivio ALFRED chiude la connessione se la richiesta si presenta come un navigatore, e risponde in circa 10 secondi: le richieste sono state fatte con partenze distanziate di 1,2 secondi e fino a 8 in attesa insieme. Due scaricamenti sono stati fermati da me e ripresi; i file già salvati non sono stati richiesti di nuovo (la richiesta di prova iniziale e alcune di verifica sono in più).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Non verificato
* Le regole risultano committate: non controllato (incarico: niente storia di git).
* Il codice non è stato rivisto da un revisore; non ci sono test automatici suoi.
* La fonte di Filadelfia è confrontata su 10 date (febbraio, maggio, agosto, novembre), non su tutte.
* Scarto 0,02% e margine di Alpaca sono le ipotesi del README, non misurate sul conto demo.
* Ritenuta sui dividendi di un conto svizzero: non contata (né per la strategia né per lo SPY).

## Domande aperte
Nessuna.

## Letture delle regole scelte
Vedi `AMBIGUITA.md` (17 punti, scritti prima dei rendimenti).
