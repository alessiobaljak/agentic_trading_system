# Prova 256 (RP): la parità di rischio fra le strategie in corso

Regole della sessione principale del 17 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (17 dicembre 2026) ha mandato l'immagine «20 quant trading strategies» con «Prova». Diciannove delle venti sono già nel
registro (il riepilogo è nella risposta al proprietario e nel diario dello stesso giorno); **la parità di rischio** (n. 13) no: nessuna
prova ha dato alle strategie pesi che eguagliano il loro contributo al rischio. Le prove 228, 229, 239, 240 e 243 hanno usato quote fisse
uguali, la scelta della migliore o la ricerca fra milioni di combinazioni.

## Le strategie (quelle in corso nel paper, escluso eventi)
Come nella prova 228: F5 (`research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`), G1 (`risultati_prima/settimane_G1.csv.gz`),
G11 (`risultati_tredicesima/settimane_G11.csv.gz`), G1 neutra (`risultati_ventiseiesima/settimane_G1N.csv.gz`), colonna `netto`, 200%.
Settimane in comune dal 4 gennaio 2021 all'ultima finita entro il 31 dicembre 2024 (`research/VAULT.md`).

## Le varianti (fisse)
Ogni lunedì, con le sole settimane prima:
* **A, l'inverso della volatilità**: peso di ogni strategia proporzionale a 1 / volatilità delle 26 settimane prima, pesi che sommano a 1;
* **B, il contributo al rischio uguale**: pesi che rendono uguale il contributo di ogni strategia alla varianza del paniere, con la matrice
  di covarianza delle 52 settimane prima ridotta verso la diagonale (Ledoit e Wolf 2004, peso di riduzione stimato), risolta con
  `scipy.optimize` (pesi positivi, somma 1).
Per le prime 26 (A) e 52 (B) settimane, quote uguali. Spese del ribilancio: 0,14% × somma dei |peso nuovo − peso vecchio| (come la 228).

## I confronti (sulle stesse settimane)
F5 da sola; le quattro a quote uguali; F5 e G11 metà e metà (prova 239); **il caso**: 200 giri con pesi a caso (distribuzione di Dirichlet
con parametri tutti 1, nuovi ogni lunedì, seme 256), stesse spese.

## Quando passa (sul 2021-2024)
1. Sharpe (52 settimane) almeno **0,10 sopra** le quattro a quote uguali **e** sopra F5 da sola;
2. discesa più grande non più profonda di quella delle quattro a quote uguali;
3. nessun anno negativo;
4. sopra il 95° percentile del caso;
5. l'esame in vigore (`asticella.esame`) accanto, solo da mostrare (è una miscela di serie già nel conto).

## Il periodo chiuso
Le quattro serie sono di prove prima della 184 e arrivano al 2026 (già viste): per una variante che passa si scrive anche il 2025-2026, come
conferma debole, contro le quattro a quote uguali e F5 da sola.

## Cosa si consegna
`research/programma7/duecentocinquantaseiesima.py`, `RISULTATI_DUECENTOCINQUANTASEIESIMA.md`, `risultati_duecentocinquantaseiesima/` con le
serie `miscela_A.csv.gz` e `miscela_B.csv.gz` (nome `miscela_` perché è una miscela di serie già nel conto). A schermo al massimo 20 righe.

## Conto delle prove
Una miscela di serie già nel conto: nessuna variante nuova nel conto (come le prove 224, 228 e 239).
