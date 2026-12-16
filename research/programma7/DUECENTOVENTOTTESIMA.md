# Prova 228 (SV): ogni lunedì la strategia che è andata meglio di recente, fra quelle in corso

Regole della sessione principale del 16 dicembre 2026, **scritte prima di ogni calcolo della prova**.

## Da dove viene
Il proprietario (16 dicembre 2026): «G11 negli ultimi 4 giorni ha fatto meglio di G1 e F5, perché tutte queste non si riescono a mettere
insieme per decidere quali strategie usare e quando?». Nel paper, dal 12 al 16 dicembre (stato della macchina delle 04:20 UTC,
`ops/results/0826` e `0835`): G11 +2,92%, G1 −0,58%, G1 neutra −0,90%, F5 −1,40%. Già provato: la scelta fra G1 e F5 secondo la direzione
del Bitcoin (prova 169, no) e le compagne con lo scambio per trimestre (prova 224, lo scambio non calcolato perché nessuna compagna passava).
**Mai provato**: scegliere fra le strategie in corso quella che ha reso di più nelle settimane prima.

## Le strategie fra cui si sceglie (fissate prima)
Le serie settimanali nette (colonna `netto`, esposizione al 200%, costi propri già dentro):
* **F5**: `research/programma6/risultati_ventiquattresima/settimane_F5.csv.gz`;
* **G1**: `research/programma7/risultati_prima/settimane_G1.csv.gz` (la serie «57 G1» del conto delle prove);
* **G11**: `research/programma7/risultati_tredicesima/settimane_G11.csv.gz` (la serie «69 G11»);
* **G1 neutra**: `research/programma7/risultati_ventiseiesima/settimane_G1N.csv.gz` (la serie «88 G1N»).
Le settimane vanno da lunedì a domenica; una serie con un altro giorno d'inizio si allinea al lunedì e lo si scrive nei risultati.
Se un percorso non c'è, si usa la serie con lo stesso nome nel conto delle prove (`asticella`), e lo si scrive nei risultati.
Le settimane sono quelle **in comune a tutte e quattro**, dalla prima in comune all'ultima settimana finita entro il **31 dicembre 2024**
(periodo di sviluppo, `research/VAULT.md`; dati con `research/src/vault.py`, `controlla_serie` prima di salvare).

## Le regole (tre varianti, fissate prima)
Ogni lunedì si mette il 100% nella strategia con il **rendimento composto più alto nelle N settimane finite prima** (fino alla domenica
precedente, nessuna settimana in corso); a parità vince l'ordine F5, G1, G11, G1 neutra. Per le prime N settimane si tiene F5.
* **A**: N = 4 settimane;
* **B**: N = 13 settimane;
* **C**: N = 26 settimane.

**Le spese del cambio**: ogni volta che la strategia scelta cambia, si toglie dal rendimento della settimana lo **0,28%** (chiudere il 200%
e aprire il 200%, a mercato 0,05% più lo scarto 0,02% sulle due gambe: 4 × 0,07%), anche fra G1, G11 e G1 neutra che hanno molte monete in
comune (scelta prudente). Sensibilità, non per scegliere: spese a metà (0,14%) e doppie (0,56%).

## I confronti (sulle stesse settimane)
* **F5 da sola**;
* **le quattro insieme a quote fisse** (25% ciascuna, ribilanciate ogni lunedì senza spese aggiuntive);
* **contro il caso**: la scelta a caso fra le quattro ogni lunedì con la stessa frequenza di cambio della variante (200 giri, seme 228,
  stesse spese del cambio).

## Quando una variante passa (tutte, sul periodo di sviluppo)
1. **L'esame** di `research/programma6/asticella.esame` sulla serie della variante (probabilità da 0,80, ogni anno positivo, t robusto da 3;
   le tre varianti sono una famiglia nuova del conto delle prove);
2. Sharpe (52 settimane) almeno **0,10 sopra** quello di F5 da sola e almeno 0,10 sopra quello delle quattro a quote fisse;
3. discesa più grande non più profonda di quella di F5 da sola;
4. anni negativi non più di quelli di F5 da sola;
5. Sharpe sopra il **95° percentile** della scelta a caso.

## Il periodo chiuso (2025-2026)
Non si apre in questa prova. Se una variante passa i cinque punti e la revisione di backtest-auditor dà PASS, la sessione principale apre il
periodo chiuso una volta sola (`vault.segna_apertura(228, ...)`) e si esegue **lo stesso codice senza cambiamenti** dal 6 gennaio 2025
all'ultima settimana disponibile. Lì passa se: rendimento composto almeno pari a quello di F5 da sola e a quello delle quattro a quote fisse,
e discesa più grande non oltre 1,5 volte quella del periodo di sviluppo (regola 3 di `research/VAULT.md`). Prima di ogni decisione i
risultati vanno al proprietario (15 dicembre: «prima di qualsiasi decisione fammi vedere i risultati»).

## Cosa si scrive comunque (descrittivo, non per scegliere)
Per ogni variante: la quota di settimane in ciascuna strategia, il numero di cambi e le spese dei cambi in punti l'anno, i risultati per
anno; la correlazione settimanale fra le quattro strategie; quante volte la migliore delle N settimane prima è stata anche la migliore della
settimana dopo (contro il 25% del caso).

## Cosa si consegna
`research/programma7/duecentoventottesima.py`, `RISULTATI_DUECENTOVENTOTTESIMA.md`, `risultati_duecentoventottesima/` con `settimane_A.csv.gz`,
`settimane_B.csv.gz`, `settimane_C.csv.gz` (indice in giorni dall'epoca, colonna `netto`, solo il periodo di sviluppo) e la tabella dei
confronti. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Conto delle prove
Tre varianti (A, B, C), una famiglia nuova: «la strategia in corso migliore di recente».
