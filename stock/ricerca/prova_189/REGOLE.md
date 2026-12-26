# Prova 189 (misura): quanto dipende dal caso la strategia della notte (176 V2)

Scritte il 26 dicembre 2026, prima di ogni calcolo. **È una misura, non una strategia nuova**: non può passare né aprire il 2025-2026. Serve a dire al
proprietario un numero onesto prima che decida se vale la pena un conto con le aste (deposito e costi da confermare), e a decidere come riaddestrare a gennaio.

## Perché
La 176 V2 è letta con un numero solo: 30,4% l'anno e −8,6% di discesa (2018-2024, 10.000 $, azioni intere, leva 1, 0,01% di scarto per lato, `prova_176/conto_finale.py`).
Quel numero viene da cinque modelli con i semi 1-5. Nella 187 bis quattro colonne a caso lo hanno abbassato di circa 5 punti (mediana di 20): il numero si muove
per ragioni che non c'entrano con il mercato. Quanto?

## Dati
Le stesse righe di allenamento della V2 (`prova_176/insieme.py`, `leggi("sviluppo")`) e la stessa tavola del conto (`dati/p176d/tavola.parquet`, elenco completo con le
società uscite), con i 25 dati d'ingresso ricostruiti da `prova_188/prova.py` (`pannello_completo`, `righe`). Solo 2018-2024; niente dopo il 31/12/2024.
Stesso modello, stessi parametri, stesso allenamento anno per anno, stesso conto (`prova_176/conto_vero.conto`, 10.000 $, leva 1, 25 per lato, 0,01% per lato), stessa
prudenza sui prezzi (`conto_finale.prudente`). Cambia solo ciò che è scritto sotto.

## Controlli prima delle misure
1. Le righe ricostruite hanno gli stessi giorni e titoli della tavola, nello stesso ordine.
2. I modelli salvati della V2 (semi 1-5) applicati alle righe ricostruite danno le previsioni della tavola (differenza massima 1e-6) e il conto 30,4% / −8,6% (±0,1 punti).
Se uno fallisce, ci si ferma e si cerca il perché.

## Misure
* **A. Semi**: 50 modelli per anno, semi 101-150. (a) dieci gruppi separati di cinque semi: rendimento annuo, discesa, anno peggiore, mesi in guadagno di ciascuno;
  (b) i 50 modelli da soli; (c) due gruppi separati da 25; (d) tutti e 50 insieme.
* **B. Famiglie di dati**: gli stessi cinque semi (101-105), togliendo una famiglia di colonne alla volta: *notti passate* (notte5, notte21, notte63, notte252, ultima_notte);
  *giorni passati* (giorno5, giorno21, giorno63, giorno252); *rendimenti* (oggi, ieri, r5, r21, r252); *ultima ora* (giu_r, q15, q30); *carattere del titolo* (osc, scambi, vol,
  max, scarto); *calendario* (dow, lungo); *prezzo* (prezzo). Differenza dal gruppo 101-105 con tutte le colonne. Non si toglie niente dalla strategia in base a questa
  tabella: sarebbe scegliere dopo aver visto. Serve a sapere da cosa vive e quindi quale dato dal vivo va controllato di più.
* **C. Tempo**: sulla serie dei 50 insieme, 5.000 ricampionamenti a blocchi di 20 notti (seme 1), a coppie con lo SPY degli stessi giorni: intervallo dal 5° al 95° percentile
  del rendimento annuo e della differenza dallo SPY, e quota dei ricampionamenti sopra lo SPY.

## Lettura fissata
1. **Il numero da usare** da oggi per il 2018-2024 è la mediana dei dieci gruppi di cinque, con il minimo e il massimo accanto; sostituisce il 30,4% in `STATO.md`.
2. Se un gruppo su dieci sta sotto lo SPY degli stessi giorni (rendimento), la strategia si dichiara **fragile** e si dice al proprietario.
3. **Riaddestramento di gennaio**: se i dieci gruppi si allargano per più di 5 punti (massimo meno minimo), oppure i 50 insieme rendono almeno 1 punto più della mediana dei gruppi da
   cinque, a gennaio si addestrano 25 semi (1-25) invece di 5. La linea con 5 semi resta nel paper accanto (nessuna strategia in corso si spegne). Il perché è scritto
   prima: la media di più modelli uguali toglie rumore, non aggiunge scelte.
4. Il 2025-2026 della 176 è già stato aperto una volta; qui non si riguarda con nessuna variante.
Stima prima del calcolo: mediana 28%, minimo 24%, massimo 32%; con 50 semi 30%; intervallo sul tempo da 18% a 42%.
