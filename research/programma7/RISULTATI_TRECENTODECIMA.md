# Prova 310: ferma al cancello, nessun rendimento calcolato (29 dicembre 2026)

### Riepilogo
Il cancello («conteggi identici a quelli fissati») è fallito: mi sono fermato prima di calcolare qualunque rendimento. Nessun verdetto: né promettente né bocciata.

La causa è un mio errore nella verifica: i conteggi fissati erano fatti con `massimo ≥ soglia` **senza** tolleranza, mentre la regola 3 di «Chiuso prima del calcolo»
(proposta da me) dice `massimo ≥ soglia × (1 − 1e-9)`. Con la tolleranza entrano i pareggi persi per arrotondamento.

| Variante (2021 / 2022 / 2023 / 2024) | Fissati | Con la regola 3 | Senza tolleranza |
|---|---|---|---|
| A | 2972 / 2695 / 2955 / 2959 | 2972 / 2695 / **2958 / 2960** | identici ai fissati |
| B | 1598 / 1228 / 1517 / 1499 | 1598 / 1228 / **1518** / 1499 | identici ai fissati |
| C | 171 / 135 / 162 / 171 | identici | identici |

Bitcoin ed Ether senza buchi, minimi per anno superati.

### La prova come è scritta
`research/programma7/TRECENTODECIMA.md`, commit `f595444`; scala di tempo giornaliera.

### Implementazione
`research/programma7/trecentodecima.py` (non committato). `python3 -m research.programma7.trecentodecima cancello` controlla i soli conteggi.

### Varianti provate
Nessuna eseguita. In `research/trials/trecentodecima.csv` tre righe «NON ESEGUITA: cancello fallito».

### Risultati, variante migliore
Nessuno.

### Anomalie
Solo la contraddizione fra la regola 3 e i conteggi fissati. I buchi del 2022 restano quelli di `verifica_trecentodecima.md`.

### Varianti non previste
Nessuna.

### Domande aperte
Quale delle due vale? (a) Resta la regola 3 e i conteggi fissati si correggono in A 2972/2695/2958/2960 e B 1598/1228/1518/1499 (proposta: la regola dice come si compra,
i conteggi sono il suo controllo). (b) Si toglie la tolleranza e restano i conteggi fissati. La decisione va scritta e ricommittata nelle regole prima del calcolo; nel
codice cambia solo `CONTEGGI` (a) oppure `TOLLERANZA = 0` (b).

### Letture scelte
Nessuna oltre a quelle chiuse nelle regole.
