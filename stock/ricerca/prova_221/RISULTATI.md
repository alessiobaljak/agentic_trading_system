# Prova 221: la società che alza le proprie previsioni. FERMATA dal controllo dei dati (30 dicembre 2026)

## Riepilogo
La prova è ferma prima di ogni rendimento: le regole chiedono almeno 150 eventi ammessi in ogni anno e nel 2020 sono **123**. Nessun rendimento calcolato, nessun dato dopo il 31/12/2024,
nessun giudizio sull'idea: non è né passata né bocciata. **Esame intero: non calcolato** (quindi nessun «passa»).

## La prova come è scritta
`REGOLE.md`, «Controllo dei dati prima di ogni rendimento»: «50 depositi a caso (seme 221) letti: la frase deve voler dire che la società alza DAVVERO le proprie previsioni [...]. Sotto 40 giusti
su 50 la prova si ferma. Almeno 150 eventi ammessi per anno, altrimenti si ferma.» Scala: giornaliera.

## Controlli dei dati
| Controllo | Soglia | Numero | Esito |
|---|---|---|---|
| Depositi letti, giusti su 50 (`controllo_depositi.csv`) | almeno 40 | 48 (49 contando giusto il caso dubbio) | passa |
| Eventi ammessi per anno (`eventi_per_anno.csv`) | almeno 150 in ogni anno | 2020: 123 | **non passa** |
| Fuso dell'ora di arrivo contro la pagina «Accepted» (`controllo_fuso.csv`) | - | 10 uguali su 10 | a posto |
| Barre del pannello contro i file ufficiali di Alpaca, 300 titoli | - | 0,23% dei giorni con rendimento diverso oltre l'1% | a posto |

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Depositi 8-K trovati (tutte le società) | 261 | 326 | 416 | 369 | 179 | 682 | 539 | 536 | 548 |
| Con una società dell'universo (in un giorno qualunque) | 232 | 305 | 396 | 347 | 169 | 628 | 462 | 501 | 500 |
| **Eventi ammessi** | 163 | 238 | 311 | 286 | **123** | 489 | 356 | 348 | 395 |

In tutto 2.709 eventi ammessi; il 97,3% ha anche la voce 2.02 (conti trimestrali).

**Perché il 2020 non è un errore del programma** (per quanto controllato):
* le 15 ricerche del 2020 rifatte una seconda volta danno gli stessi totali (230 documenti);
* i 46 depositi del 2020 con società dell'universo e non ammessi sono: 37 con scambio mediano sotto 10 milioni, 5 con prezzo sotto 5 $, 1 senza barre in quelle sedute, 3 ammissibili ma scartati (in gran parte doppioni delle 20 sedute);
* anche contando le rettifiche 8-K/A i depositi del 2020 sono 180: per arrivare a 150 ne andrebbe ammesso l'83%, contro i filtri scritti nelle regole.

## Lettura scritta prima
| Condizione | Numero |
|---|---|
| 1. Rende più dello SPY con discesa non peggiore | non calcolato |
| 2. Probabilità di battere lo SPY, i due numeri | non calcolati |
| 3. Segnale rimescolato (al massimo 5 su 100) | non calcolato |
| 4. Esame intero | non calcolato |
| Fuori dal voto: voce 2.02, A contro SPY in 2018 e 2022 | non calcolati (solo il conteggio 2.02 sopra) |

## Versioni contro lo SPY
| Versione | Rendimento annuo | SPY | Discesa | Discesa SPY |
|---|---|---|---|---|
| A (40 sedute, coperta) | non calcolato | - | - | - |
| B (10 sedute, coperta) | non calcolato | - | - | - |
| C (40 sedute, resto in SPY) | non calcolato | - | - | - |

## Implementazione (non salvata in git: commit a cura della sessione)
`cerca.py`, `pannello.py`, `ore.py`, `eventi.py`, `controllo.py`, `chiudi.py`. `prova.py` (conto, tre versioni, 100 giri, lettura) è scritto ma **mai eseguito né provato**.
Dati in `stock/ricerca/dati/p221/`: risultati della ricerca, `depositi.csv` con le ore, `legame.parquet`. Le tavole di passaggio sono cancellate (si rifanno con `pannello.py`).
Registro delle versioni: `varianti.csv` (3 righe «fermata»).

## Problemi
* **Bloccante**: «Almeno 150 eventi ammessi per anno, altrimenti si ferma»: nel 2020 gli eventi ammessi sono 123.
* **Alti**: nessuno trovato.
* Da sapere: un comando è stato fermato dal controllo delle aree (`[aree] bloccato: «eventi.py» e' dell'area «crypto»`) perché scriveva i file con il solo nome dopo un `cd` in
  `stock/ricerca/prova_221/`. Nessun file era stato scritto; li ho scritti con il percorso completo dentro `stock/`, senza toccare il controllo.
  Lo stesso è successo una seconda volta cancellando le tavole di passaggio (`«dati/p221/barre_C.parquet» e' dell'area «crypto»`): rifatto con i percorsi completi.
* In `varianti.csv` la colonna `commit` è l'identificativo del commit corrente, letto da `git rev-parse` al momento della registrazione (nessuna storia letta).
* Mentre lavoravo `stock/README.md` è cambiato (riga sui dividendi dello SPY mancanti in Alpaca): ne tiene conto `pannello.py` (voce 27 di `AMBIGUITA.md`).

## Cosa non è verificato
Che `REGOLE.md` fosse già salvato in git prima del lavoro (non ho letto la storia di git); il conto e la lettura (`prova.py`); la completezza della ricerca a testo intero della SEC rispetto a tutti gli annunci di rialzo delle previsioni (cerca solo le 15 frasi); la correttezza del legame
società-serie oltre la copertura (circa il 90% delle righe dell'universo ha una società).

## Varianti non previste che proporrei (non eseguite)
Nessuna dentro la 221. Cambiare la soglia o le frasi dopo aver visto i conteggi è una prova nuova, con regole nuove: la decisione non è mia.

## Domande aperte
1. La 221 resta fermata, oppure si scrive una prova nuova (numero nuovo) con un minimo di eventi o un elenco di frasi diverso? Ad oggi nessun rendimento è stato visto.

## Letture delle regole che ho dovuto scegliere
Sono tutte in `AMBIGUITA.md` (27 voci, con l'ora). Quelle che toccano i conteggi: 1 (niente 8-K/A), 6 (entrata), 8 (doppioni), 10-12 (universo e legame), 21 (i 50 depositi presi fra gli eventi ammessi).
