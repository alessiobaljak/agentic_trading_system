# Risultati della prova 256 (parità di rischio fra le strategie in corso)

### Riepilogo
Esito: **non promettente**. A e B non passano i punti 1 e 2 (Sharpe e discesa); passano 3 e 4. Il 2025-2026 non è stato calcolato (nessuna variante passa). Nessuna modalità verifica ha trovato ambiguità che cambiano i numeri.

### La prova come è scritta e scala di tempo
Regole: `DUECENTOCINQUANTASEIESIMA.md` (commit 8216417). A = 1/volatilità delle 26 settimane prima; B = contributo al rischio uguale, covarianza delle 52 settimane prima ridotta verso la diagonale (Ledoit e Wolf), pesi positivi somma 1; quote uguali fino alla prima finestra; spese 0,14% × somma |peso nuovo − vecchio|. Scala: settimanale (lunedì), 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024.

### Implementazione
`research/programma7/duecentocinquantaseiesima.py` (usa `carica` della 228 e `miscela` della 239, non cambiate; commit di base 8216417, non committato). Seme 256.

### Varianti provate
2 (A, B), più i tre confronti. Registro: `research/trials/duecentocinquantaseiesima.csv`.

### Risultati (2021-2024, 208 settimane)
| serie | Sharpe | composto | discesa | anni negativi | spese punti/anno |
|---|---|---|---|---|---|
| F5 sola | 2,03 | 9,11 | -26,9% | 0 | |
| quattro a quote uguali | 2,10 | 7,96 | -25,7% | 0 | |
| F5 e G11 metà e metà | 2,16 | 9,47 | -26,4% | 0 | |
| A | 2,08 | 7,77 | -25,9% | 0 | 0,10 |
| B | 2,11 | 8,01 | -25,8% | 0 | 0,05 |

Punti: (1) Sharpe almeno 0,10 sopra quote uguali e F5: no per A (+0,0 e +0,05) e per B (+0,01 e +0,07). (2) discesa non più profonda delle quote uguali (-25,7%): no per entrambe (poco). (3) nessun anno negativo: sì. (4) sopra il 95° percentile del caso (200 giri Dirichlet 1, seme 256): sì (A 2,08 contro 1,98; B 2,11 contro 2,01; percentile 100). (5) esame in vigore, solo da mostrare: A non promettente, probabilità 0,57, t 3,07; B non promettente, probabilità 0,59, t 3,10; settimane efficaci 113.
Pesi medi: A F5 0,249, G1 0,246, G11 0,239, G1N 0,266; B 0,262, 0,237, 0,241, 0,261. Pesi minimi e massimi fra 0,17 e 0,32 (A) e fra 0,20 e 0,31 (B). Riduzione media di Ledoit e Wolf in B: 0,086. Le quattro serie sono molto correlate, per questo i pesi restano vicini a un quarto.

### Variante migliore e sensibilità
B è un soffio sopra A, ma nessuna delle due si distingue dalle quote uguali (+0,01 Sharpe per B). Il caso con pesi a caso batte quasi lo stesso livello, quindi il punto 4 è facile da passare e dice poco.

### Anomalie e possibili errori
Nessun errore di motore o dati. Le serie F5 della 228 (`risultati_ventiquattresima`) e della 239 (`risultati_controllo_parita`) differiscono in 113 settimane (fino a 0,079); le regole 256 indicano il file delle parità corrette e ho usato quello (quindi i numeri di F5 e delle quote uguali non coincidono con quelli della 228). Avvisi di scipy («fuori dai limiti, ridotto») senza effetto: tutte le ottimizzazioni sono riuscite.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna che cambi i numeri.

### Chiuso prima del calcolo (letture scelte)
1. File di F5: quello delle regole (`risultati_controllo_parita`), non quello della 228.
2. Volatilità = deviazione standard con ddof 1 sulla colonna `netto`; Ledoit e Wolf con `sklearn.covariance.LedoitWolf` (peso di riduzione stimato); contributo al rischio uguale risolto con SLSQP minimizzando lo scarto dei contributi dalla quota 1/4, limiti 1e-6..1, partenza dall'inverso della volatilità.
3. Spese sul peso nominale della settimana prima (senza deriva dei prezzi); la prima variazione dalle quote uguali ai primi pesi costa come le altre; le quote uguali e la metà e metà senza spese (come la 239).
4. Sharpe come `asticella.sharpe` (52 settimane); anno negativo contato sia sul composto sia sulla media (`ast.per_anno`), il punto 3 chiede zero in tutti e due.
5. Il caso: quote uguali nelle prime 26 (A) o 52 (B) settimane, poi pesi Dirichlet nuovi ogni lunedì; confronto sullo Sharpe delle 208 settimane intere.
6. Punto 2 della prova letto come discesa non più profonda delle quote uguali (come scritto), non di F5.
