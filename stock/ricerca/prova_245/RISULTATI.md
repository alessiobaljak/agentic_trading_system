# Prova 245: risultati (2017-2024, conto di partenza 10.000 $)

## Riepilogo
**La lettura non passa (1, 2 e 4 falliscono). Esame intero: no** (anni in perdita oltre gli interessi 2018 e 2022; t robusto 1,61 sotto 3). Il 2025-2026 non è stato guardato.

## La prova come è scritta e scala di tempo
`REGOLE.md` di questa cartella, eseguito senza cambi; scala giornaliera (segnale in chiusura, ordini all'asta d'apertura dopo). Letture scelte e posizione dei costi in `AMBIGUITA.md`.

## Implementazione
`universo.py`, `scarica.py`, `scarica_aste245.py`, `gruppi.py`, `motore.py`, `prova.py`, `controllo_dividendi.py`. Non salvati in git. Commit delle regole non verificato (l'incarico vieta la storia di git).

## Versioni provate
3 (V1, V2, V3), più i 100 giri rimescolati del criterio 3. Registro: `varianti.csv`.

## Primo passo (prima di ogni rendimento)
Gruppi per anno 2017-2024: 27, 19, 33, 32, 50, 46, 56, 58 (448 fondi distinti, 97 con titoli esteri, `esteri.csv`). Segnali -0,5%: 77, 65, 233, 544, 570, 363, 560, 428 (2.840); -1%: 1.386.

## Lettura scritta prima (V1)
1. **No**: +118,4% contro +199,3% dello SPY; discesa -34,4% contro -33,7%.
2. **No**: probabilità di battere lo SPY 0,245; serie differenza con lo sconto 0,000 (servono 0,80).
3. Sì solo di forma: 0 giri su 100 passano il punto 1 (ma non lo passa nemmeno V1). Giri: mediana +112,9%, massimo +127,1%, V1 sopra 79; i giri fanno più operazioni (mediana 795 contro 453), il confronto non è alla pari.
4. **No**: 2 anni in perdita (2018, 2022), t robusto 1,61; probabilità 0,89 (questa passa). Con i giorni veri (2.011 invece di 2.566): t 1,42, probabilità 0,89.

## Versioni contro lo SPY
| | Totale | Annuo | Discesa | Sharpe (252) | Coppie | Media per coppia sul conto | Vinte | P battere SPY / differenza | t (giorni veri) | P scontata | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | +199,3% | 14,7% | -33,7% | | | | | | | | |
| V1 | +118,4% | 10,3% | -34,4% | 0,62 | 453 | -0,07% | 23% | 0,25 / 0,00 | 1,61 (1,42) | 0,89 | no |
| V2 | +147,3% | 12,0% | -34,0% | 0,71 | 286 | -0,07% | 31% | 0,34 / 0,00 | 1,88 (1,67) | 0,93 | no |
| V3 | +171,6% | 13,3% | -34,0% | 0,77 | 145 | -0,07% | 26% | 0,42 / 0,00 | 2,08 (1,85) | 0,95 | no |

Lo Sharpe in tabella è quello pieno (non oltre i contanti). Fuori dal criterio, V1/V2/V3: senza lo 0,05% per i fondi poco scambiati +129/+157/+175%; con il debito compensato dal ricavato dei corti +153/+172/+185%.

Per anno, V1 (conto / SPY, %): 2017 18,4/21,7; 2018 -5,3/-4,6; 2019 25,7/31,2; 2020 14,1/18,3; 2021 22,9/28,7; 2022 -21,3/-18,2; 2023 18,9/26,2; 2024 18,0/24,9.
Anni in perdita col guadagno composto oltre gli interessi: gli stessi due (2018 -7,3; 2022 -23,3).

Costo di V1 in 8 anni: spese 1.361 $, prestito 1.063 $, debito 2.405 $; movimento lordo delle coppie -210 $. Netto delle coppie -5.039 $.

## Perché fallisce (fatti di V1)
Lo scarto non torna: mediana -0,98% alla chiusura del segnale, -0,62% cinque sedute dopo; solo il 7% arriva a zero; 430 coppie su 453 escono per il tempo massimo. Comprato meno venduto: +0,095% dalla chiusura del segnale all'asta dopo (non prendibile), +0,021% dall'asta alla chiusura. Lordo medio per coppia -0,01%.

## Variante migliore
V3 per totale, comunque sotto lo SPY. Meno coppie = meno perdita: il guadagno in più rispetto a V1 è costo evitato, non ritorno (lordo delle coppie zero).

## Anomalie e controlli
* Aste contro apertura della barra nei giorni d'entrata: nessuna differenza oltre 1% su 906; nessuna asta più piccola dell'ordine comprato.
* Dividendi Alpaca contro Yahoo nei 20 giorni prima del segnale: 10 coppie su 452 differiscono oltre 0,3% (`controllo_dividendi.csv`): i segnali non sono in prevalenza errori di dividendo.
* Una chiusura di barra sbagliata trovata: VGK 6/3/2019, 49,46 contro apertura 53,88 (-8%), genera un segnale falso; l'ingresso avviene comunque al prezzo d'asta. Le barre non sono state controllate una per una.
* Saltati: 65 segnali perché il fondo da vendere oggi non è facile da prestare (segno di oggi, non del giorno); 2.180 per posti pieni; 138 fondo già aperto; 2 senza asta. Nessuna coppia con zero azioni, nessuna chiusura per margine.
* I fondi chiusi senza nome in Alpaca mancano dall'universo (quanti: non verificato).
* La scrittura di `AMBIGUITA.md` è stata fermata una volta dal controllo delle aree perché data senza percorso; riscritta con il percorso completo nella cartella della prova. È quindi datata dopo la costruzione dei gruppi e prima di ogni rendimento.

## Varianti non previste (non eseguite)
Nessuna proposta.

## Domande aperte
Nessuna.
