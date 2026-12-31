# Prova 267: casse di risparmio dopo la trasformazione (2016-2024, conto da 10.000 $)

## Riepilogo
**Non passa.** A (fissata) rende meno dello SPY (+163,3% contro +240,9%) con discesa peggiore più profonda (-35,8% contro -33,7%).
**Esame intero: no** (t robusto 2,09 sotto 3; anni in perdita 2018 e 2022, al massimo 1). Con i giorni efficaci limitati ai giorni veri il t è 2,07: stesso esito.
Mancano 3 casse per un comando fermato dal controllo delle aree (vedi `AMBIGUITA.md`, «Passo bloccato»).

## La prova come è scritta
`REGOLE.md` (non modificato). Scala di tempo: giorno. Letture e posto di ogni costo: `AMBIGUITA.md`, scritto alle 00:31 UTC del 31 dicembre, prima di ogni rendimento.

## Implementazione
`elenco.py`, `completamento.py`, `seguito.py`, `eventi.py`, `prezzi.py`, `controllo_a_mano.py`, `controllo_fine.py`, `banche.py`, `prova.py`. Nessun salvataggio in git. Seme 267.
Dati in `stock/ricerca/dati/p267/`.

## Casse (controllo dei dati)
66 società; 65 con codice 6035, 6036 o 6022; 62 con completamento (fuori: Citizens Community, SSB Bancorp, Magnolia); 49 quotate, 13 solo fuori borsa;
**46 con prezzi** (minimo 30); senza simbolo: First Seacoast (2023), BV Financial, Central Plains. Elenco con date: `eventi.csv`; prime barre: `controllo_prezzi.csv`.

Controllo a mano di 10 casi (collocamento 10 $; apertura della prima barra utile):

| Simbolo | 8-K di conclusione | Prima barra delle azioni nuove, apertura | Nota |
|---|---|---|---|
| HONE | 30/6/2016 | 30/6/2016, 12,99 | barra lo stesso giorno |
| HONE (seconda) | 14/8/2019 | 15/8/2019, 9,63 | cambio 1,7954, non rettificato da Alpaca |
| FFBW (seconda) | 16/1/2020 | 17/1/2020, 11,00 | cambio 1,1730 |
| BCOW (seconda) | 14/7/2021 | 15/7/2021, 11,50 | cambio 1,3163 |
| TCBS | 15/7/2021 | 16/7/2021, 18,04 (chiude 15,08) | primo giorno agitato |
| RBKB | 7/2/2019 | 17/1/2019 | l'8-K di conclusione arriva tre settimane dopo |
| AFBI (seconda) | 25/1/2021 | 21/1/2021, 10,85 | la serie unisce la vecchia CFBI |
| EBC | 15/10/2020 | 15/10/2020, 12,25 | |
| PCSB | 21/4/2017 | 21/4/2017, 15,80 | |
| NBBK | 27/12/2023 | 28/12/2023, 14,00 | |

## Varianti provate
Tre (A, B, C) più due sole informazioni su C; registro `varianti.csv`.

## Risultati contro lo SPY (+240,9%, 14,6% l'anno, discesa -33,7%, Sharpe 0,86)
| Versione | Totale | L'anno | Discesa | Sharpe | Entrate / saltate | t (giorni veri) | Prob. battere SPY | Prob. differenza | Anni in perdita | Esame intero |
|---|---|---|---|---|---|---|---|---|---|---|
| A | +163,3% | 11,4% | -35,8% | 0,83 | 29 / 17 | 2,09 (2,07) | 0,44 | 0,08 | 2018, 2022 | no |
| B | +154,1% | 10,9% | -33,8% | 0,81 | 38 / 6 | 2,02 (2,01) | 0,41 | 0,06 | 2018, 2022 | no |
| C | +130,9% | 9,8% | -28,5% | 0,69 | 29 / 17 | 1,90 (1,69) | 0,27 (0,30) | 0,08 | 2018, 2022 | no |
| C, prestito zero | +161,0% | 11,3% | -28,5% | | | | | | | informazione |
| C, debito compensato | +202,6% | 13,1% | -28,3% | | | | | | | informazione |

Gli anni in perdita sono gli stessi contati col guadagno composto. La probabilità dell'esame sulla sola serie, con lo sconto per 3 versioni, è 0,97 (A), 0,96 (B), 0,93 (C).

## Lettura scritta prima (versione A)
1. Più dello SPY con discesa non peggiore: **no** (+163,3% contro +240,9%; -35,8% contro -33,7%).
2. Probabilità di battere lo SPY almeno 0,80: **no** (0,44); serie differenza: **no** (0,08).
3. Rimescolato, il criterio 1 passa al massimo in 50 giri su 1.000: **sì** (0 giri). La mediana dei giri è +179,2%: le banche a caso hanno fatto meglio delle casse (solo il 19% dei giri sta sotto A).
4. Esame intero: **no** (t 2,09; 2018 e 2022 in perdita).

Informazioni: casse entrate in A per anno 2016: 6, 2017: 6, 2018: 0, 2019: 4, 2020: 4, 2021: 4, 2022: 1, 2023: 2, 2024: 2. A contro KRE: +4,5 punti l'anno (KRE +82,5%).
Peso medio delle casse 41%, massimo 62%. C: nessun giorno sotto il margine minimo; al massimo 160 quote di KRE allo scoperto.

## Variante migliore e sensibilità
A ha il totale più alto; B è vicina; C ha la discesa più piccola e il rendimento più basso. Nessuna passa.

## Anomalie e possibili errori di dati
* Alpaca «all» non rettifica il cambio di azioni delle seconde fasi (controllato su HONE, FFBW, BCOW): chi tiene il titolo attraverso il cambio deve moltiplicare le quote.
* La serie di una seconda fase a volte unisce la società vecchia (HONE, AFBI), a volte parte da zero (NECB).
* Le uscite da Nasdaq verso il mercato fuori borsa sono trattate come sparizioni (-30%), alla lettera delle regole; in A ne capita una (EFBI).

## Non verificato
Le 3 casse senza simbolo; le date di completamento oltre i casi corretti leggendo i testi; i dividendi delle piccole in Alpaca; l'elenco perde le società che non usano le due frasi; la vendita a frazioni di questi titoli.

## Varianti non previste
Nessuna.

## Domande aperte
Autorizzare l'aggiunta dei tre simboli in `eventi.py` (`SIMBOLO`: 1943802 FSEA, 1302387 BVFL, 1979332 CPBI) e una nuova corsa? Dall'entità del distacco non mi aspetto che cambi l'esito: è un giudizio, non calcolato.
