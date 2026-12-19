# Prova 276: risultati (rilanciata dopo la correzione 47ad736, 19 dicembre 2026)

## Riepilogo
* Il controllo del motore PASSA con la correzione (punto 2 = apertura dell'ora s+24 su apertura dell'ora s): «H0 con il ripiego» 17.0966 contro 17,0960 di base_G1 (differenza 0.0038%), un solo stop il giorno 19738.
  Il primo tentativo (chiusura su apertura) si era fermato al 2,94%: resta nel registro (`controllo_H0_ripiego`, prima riga «NON passa»).
* **Nessuna delle 23 ore passa i criteri** (nessuna ha il t almeno 3 contro H0: il massimo è H14 con t +0,50). **Né T3 né T6 passano: Sharpe più alto di H0 (1,93 e 1,91 contro 1,87), discesa non più profonda (-44,3% e -43,0% contro -46,3%) e composto sopra il 95% di H0 (+16,93 e +16,30 contro +16,74), ma l'esame in vigore dice «non promettente» (t robusto 2,84 e 2,85 sotto 3; probabilità 0,67 sotto 0,80).
* L'esame in vigore dà «NON PROMETTENTE» a tutte e 26 le serie (t robusto sotto 3 per quasi tutte; probabilità che non sia fortuna 0,56-0,73 sotto 0,80). `asticella.esame` conta 245 famiglie (191 nella V simmetrica). Riga del conto prove da scrivere dalla sessione principale: 26 varianti, una famiglia.
* Le differenze fra ore sono piccole rispetto al rumore: le ore sotto H0 sono H20-H23 (-15/-18 punti per 10.000 a settimana, t circa -0,8) e H7; le sopra H14, H12, H17 (+5/+10, t fino a +0,5).

## La prova come è scritta e scala di tempo
`DUECENTOSETTANTASEIESIMA.md` (9d99e14, 4d421ea, correzione 47ad736) e `verifica_duecentosettantaseiesima.md`. Scala: giornaliera con candele a 1 ora, decisione all'ora h UTC. Periodo 2021-01-04 .. 2024-12-29 (1.456 giorni). G1 al 300%, stop del conto vero. Monete senza candele a 1 ora (99 colonne) tolte dall'universo a tutte le ore, H0 compreso.

## Implementazione
`research/programma7/duecentosettantaseiesima.py` (copia ridotta della 257; commit base ebc01f5 più file non ancora committati). Funding vero ora per ora con parità sul pannello (2,8e-17), volatilità a 24 ore dalle chiusure orarie, spese a limite sull'ora h, rendimento apertura su apertura (se manca l'apertura seguente resta la chiusura dell'ultima ora), stop con funding vero fino all'ora dello stop, T3 e T6 come somma di parti a capitale 1/n. Solo periodo di sviluppo; `vault.controlla_serie` su ogni serie.

## Varianti provate
26 (H0 … H23, T3, T6), nessun errore. Registro `research/trials/duecentosettantaseiesima.csv`: 26 righe di variante e righe di controllo (due di parità, due di controllo H0 con il ripiego di cui la prima «NON passa», una `controllo_dati` «NON regge» per un mio errore di codice poi corretto).

## Risultati
Composto = capitale finale - 1 (H0 base = G1 senza le 99 monete). Per anno composto 2021 / 2022 / 2023 / 2024. Spese e funding incassato in punti di capitale l'anno. Diff = media della differenza settimanale contro H0 (per 10.000) e suo t (settimane efficaci). Esame = esito di `asticella.esame`.

| Variante | Composto | Sharpe | Discesa oraria | 2021 | 2022 | 2023 | 2024 | Spese | Funding | Stop | Diff | t | Esame | 4 punti (1 rend./anni, 2 t>=3, 3 vicina t>=2, 4 esame+anni) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H0 | +16.74 | 1.87 | -46.3% | +331% | +58% | +7% | +143% | 0.094 | 0.345 | 1 | +0.0 | +0.00 | non prom. | base |
| H1 | +15.92 | 1.85 | -37.4% | +235% | +59% | +15% | +176% | 0.103 | 0.346 | 1 | -3.4 | -0.32 | non prom. | nnnn |
| H2 | +16.05 | 1.85 | -41.5% | +271% | +54% | +12% | +166% | 0.106 | 0.343 | 1 | -3.1 | -0.28 | non prom. | nnnn |
| H3 | +16.20 | 1.87 | -36.7% | +224% | +55% | +11% | +207% | 0.094 | 0.345 | 1 | -3.2 | -0.24 | non prom. | nnnn |
| H4 | +16.02 | 1.88 | -36.9% | +228% | +52% | +15% | +197% | 0.090 | 0.346 | 1 | -4.5 | -0.31 | non prom. | nnnn |
| H5 | +15.70 | 1.84 | -36.7% | +219% | +54% | +16% | +191% | 0.086 | 0.345 | 1 | -5.2 | -0.35 | non prom. | nnnn |
| H6 | +16.21 | 1.87 | -36.5% | +245% | +51% | +23% | +170% | 0.101 | 0.346 | 1 | -3.8 | -0.26 | non prom. | nnnn |
| H7 | +13.91 | 1.76 | -41.5% | +238% | +43% | +23% | +149% | 0.099 | 0.346 | 1 | -9.7 | -0.69 | non prom. | nnnn |
| H8 | +18.32 | 1.87 | -42.1% | +308% | +75% | +5% | +159% | 0.095 | 0.347 | 1 | +4.1 | +0.21 | non prom. | nnnn |
| H9 | +17.97 | 1.87 | -40.8% | +291% | +80% | -4% | +180% | 0.099 | 0.347 | 1 | +3.4 | +0.15 | non prom. | nnnn |
| H10 | +18.25 | 1.92 | -41.4% | +321% | +72% | -3% | +174% | 0.097 | 0.347 | 1 | +4.5 | +0.21 | non prom. | nnnn |
| H11 | +17.16 | 1.93 | -41.1% | +318% | +68% | -5% | +172% | 0.094 | 0.347 | 1 | +2.2 | +0.11 | non prom. | nnnn |
| H12 | +19.18 | 2.00 | -40.1% | +320% | +73% | -6% | +194% | 0.093 | 0.348 | 1 | +6.2 | +0.32 | non prom. | nnnn |
| H13 | +18.15 | 1.91 | -40.3% | +342% | +51% | -3% | +196% | 0.115 | 0.347 | 1 | +4.5 | +0.23 | non prom. | nnnn |
| H14 | +20.97 | 1.99 | -41.5% | +392% | +61% | +2% | +172% | 0.101 | 0.349 | 1 | +10.1 | +0.50 | non prom. | Snnn |
| H15 | +18.03 | 1.91 | -41.1% | +301% | +62% | +2% | +186% | 0.081 | 0.349 | 1 | +2.5 | +0.13 | non prom. | nnnn |
| H16 | +15.83 | 1.86 | -45.5% | +318% | +63% | +4% | +137% | 0.075 | 0.347 | 1 | -4.8 | -0.23 | non prom. | nnnn |
| H17 | +19.58 | 2.01 | -36.7% | +372% | +54% | +3% | +176% | 0.093 | 0.348 | 1 | +5.1 | +0.24 | non prom. | nnnn |
| H18 | +18.48 | 1.99 | -36.6% | +354% | +46% | +7% | +175% | 0.105 | 0.349 | 1 | +2.7 | +0.13 | non prom. | nnnn |
| H19 | +18.59 | 2.00 | -36.9% | +353% | +49% | +4% | +178% | 0.103 | 0.348 | 1 | +2.9 | +0.14 | non prom. | nnnn |
| H20 | +12.04 | 1.78 | -47.8% | +283% | +41% | +3% | +134% | 0.105 | 0.347 | 1 | -16.6 | -0.81 | non prom. | nnnn |
| H21 | +11.85 | 1.76 | -45.7% | +297% | +32% | +1% | +143% | 0.102 | 0.346 | 1 | -18.0 | -0.90 | non prom. | nnnn |
| H22 | +12.27 | 1.79 | -46.0% | +295% | +38% | -0% | +143% | 0.117 | 0.346 | 1 | -16.2 | -0.86 | non prom. | nnnn |
| H23 | +12.68 | 1.80 | -42.0% | +258% | +40% | -0% | +174% | 0.110 | 0.346 | 1 | -15.0 | -0.78 | non prom. | nnnn |
| T3 | +16.93 | 1.93 | -44.3% | +318% | +66% | +5% | +147% | 0.088 | 0.346 | 3 | -1.2 | -0.11 | non prom. | c1=S c2=S c3=S c4=n |
| T6 | +16.30 | 1.91 | -43.0% | +296% | +62% | +4% | +160% | 0.092 | 0.347 | 6 | -3.2 | -0.28 | non prom. | c1=S c2=S c3=S c4=n |

Lettura della colonna dei punti: S = sì, n = no. Per H1-H23 l'ordine è punto 1 (rendimento sopra H0 e meglio in 3 anni su 4), 2 (t almeno 3), 3 (una vicina con t almeno 2), 4 (esame promettente e nessun anno negativo). Per T3 e T6: Sharpe più alto, discesa non più profonda, composto almeno 95%, esame e anni.
Curva delle 24 ore (composto): vedi la colonna «Composto»: massimo H14 (+20,97), minimo H21 (+11,85); H0 +16,74; le ore 20-23 e 7 sono le più deboli, 12-19 le più forti.

## Variante migliore e sensibilità alle vicine
Per composto H14 (+20,97 contro +16,74), ma con t +0,50 contro H0, vicine H13 (+18,15) e H15 (+18,03) migliori di H0 senza t sufficiente (+0,23 e +0,13): nessun criterio 2 né 3. Per Sharpe H17 (2,01), H12/H19 (2,00). Nessuna variante regge i 4 punti.

## Anomalie e possibili errori
* Il controllo del motore al primo tentativo falliva per la regola del rendimento (corretta in 47ad736). Ora passa con 0,004%.
* H0 senza le 99 monete (+16,74, capitale 17,74) sta circa 3,8% sopra base_G1 (17,10): effetto dell'universo ridotto, come previsto nelle regole.
* 1.000 giorni-moneta del funding stimati dal pannello (diviso 24 su ogni ora).
* Il 2023 è negativo per H9-H13, H22, H23 e nullo per altre: l'anno più fragile per l'idea.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: l'effetto dell'ora è dentro il rumore. Eventuale: ripartire il conto su 3-6 ore solo per ridurre la discesa (T3 e T6 la lasciano quasi uguale a H0).

## Domande aperte
Nessuna nuova. Le discese di T3/T6 vanno lette con la convenzione della 257 (valore senza funding dentro il periodo).

## Letture della regola che ho dovuto scegliere
1. Uscita senza l'apertura seguente: ripiego sulla chiusura dell'ultima ora.
2. Controllo con ripiego: le monete senza candele usano la volatilità giornaliera del pannello e il rendimento del pannello; nelle altre varianti sono fuori dall'universo.
3. Per le ore con apertura/candele mancanti nel periodo la moneta vale 0 (nelle varianti; ripiego solo nel controllo).
4. Volatilità: ore valide solo se il giorno del pannello ha la chiusura finita.
5. T3/T6: spese e funding = media delle parti, stop = somma degli scatti.
