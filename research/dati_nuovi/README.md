# I dati scaricati il 1° gennaio 2027

Richiesta del proprietario («Fai tutte e 5»): dati mai usati, scaricati quando la macchina è ferma. Si leggono con `research/src/lettori.py`; che cosa contengono e con quali difetti è in `research/programma7/METODO_PROVE.md`, parte 3.

| Programma | Dato | Peso | Scarico |
|---|---|---|---|
| `annunci.py` | annunci di Binance con il testo intero (4.180 testi) | 15 MB | pochi minuti |
| `saldi_ethereum.py`, `tassi_ethereum.py` | saldi dei portafogli di Binance e tassi dei prestiti, letti dai nodi pubblici di Ethereum | 213 MB | circa 20 minuti |
| `coinmetrics.py` | valore di mercato su valore al costo; Bitcoin ed Ether nelle borse | 4 MB | pochi minuti |
| `trimestrali.py` | contratti a tre mesi di Binance e Deribit | 258 MB | pochi minuti |

Programmi che riprendono da dove erano; il 2025-2026 sta in cartelle a parte («chiuso») e non si apre. `controllo.py` rifà i conteggi in `copertura/` (giorni per moneta e per anno, mai un prezzo). I file stanno in `research/data/nuovi/`, fuori da git: se spariscono si rilanciano da questa cartella (`cd research/dati_nuovi && python3 annunci.py`).
