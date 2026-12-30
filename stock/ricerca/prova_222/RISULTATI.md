# Prova 222: il balzo del terzo venerdì

## Riepilogo
**La lettura scritta prima non è superata (versione A, fissata): la prova non è promettente. Esame intero: no.** Anni in perdita oltre gli interessi sui contanti: 2016, 2023, 2024 (al massimo 1).
Periodo 2016-2024, 108 eventi, conto di partenza 10.000 $. Il 2025-2026 non è stato visto.

| Punto della lettura (versione A) | Numero | Esito |
|---|---|---|
| 1. Annuo sopra lo SPY con discesa non peggiore | 4,04% contro 14,61%; discesa -7,8% contro -33,7% | no (rendimento) |
| 2a. Probabilità di battere lo SPY (Sharpe) | 0,12 | no (sotto 0,80) |
| 2b. Serie strategia meno SPY, con lo sconto | 0,001 | no (sotto 0,80) |
| 3a. Giri rimescolati che passano il criterio 1 | 0 su 100 (al massimo 5) | sì |
| 3b. Media per evento sopra il 95% dei giri | 19,2 punti base contro 95° giro 17,0; sopra 99 giri su 100 | sì |
| 4. Esame intero | t robusto 1,09; probabilità 0,54; 3 anni in perdita | no |

Il punto 3a è superato anche perché con 12 eventi l'anno nessun giro può arrivare vicino allo SPY.

## La prova come è scritta
Regole in `REGOLE.md`, con l'«Aggiunta sui dati». «Gamba della notte: compro all'asta di chiusura del giorno prima, vendo all'asta d'apertura del terzo venerdì. Gamba del giorno: vendo allo scoperto al prezzo della barra delle 09:31, ricompro all'asta di chiusura.» Metà su SPY, metà su QQQ. Scala: aste giornaliere e barra delle 09:31.

## Implementazione
`dati.py` (scarico e controlli), `prova.py` (versioni, rimescolati, parti fuori dal voto); risultati in `risultati/` (`risultati.json`, `serie.csv.gz`, `rimescolati.csv`); dati in `stock/ricerca/dati/p222/` (444 KB). Seme dei rimescolati 0-99. Nessun salvataggio in git da parte mia.

## Varianti provate
Tre versioni scritte (A, B, C), 100 giri rimescolati e 5 scomposizioni fuori dal voto, tutte in `varianti.csv`. Le tre righe «non calcolata» del primo giro restano (registro in sola aggiunta).

## Risultati (2016-2024, netti)
| Versione | Finale da 10.000 $ | Annuo | Discesa più grande | Sharpe oltre i contanti | t robusto | Prob. esame | Prob. contro SPY (2a; 2b) | Anni in perdita | Ordini |
|---|---|---|---|---|---|---|---|---|---|
| A (notte 2,0 + giorno corto 1,0) | 14.274 $ | 4,04% | -7,8% | 0,36 | 1,09 | 0,54 | 0,12; 0,001 | 2016, 2023, 2024 | 864 |
| B (solo notte 2,0) | 12.113 $ | 2,16% | -6,9% | 0,06 | 0,18 | 0,22 | 0,02; 0,000 | 2016, 2018, 2022, 2023, 2024 | 432 |
| C (SPY sempre + 200% la notte) | 38.851 $ | 16,31% | -28,7% | 0,83 | 2,82 | 0,93 | 0,61; 0,32 | 2018, 2022 | 541 |
| SPY comprato e tenuto | | 14,61% | -33,7% | 0,74 | | | | | |

C passa il criterio 1 (rende di più con discesa minore) ma non il 2 e non l'esame (t 2,82 sotto 3; 2 anni in perdita). La lettura si fa sulla A.

### Anno per anno (rendimento netto composto, %)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | -6,4 | 1,5 | 5,6 | 8,8 | 19,1 | 2,7 | 2,3 | 4,4 | 0,1 |
| B | -6,2 | 2,5 | 1,3 | 8,2 | 9,6 | 0,2 | 1,2 | 3,1 | 0,3 |
| C | 9,2 | 21,2 | -2,6 | 33,7 | 34,7 | 32,6 | -17,6 | 27,0 | 20,8 |
| SPY | 13,6 | 21,7 | -4,6 | 31,2 | 18,4 | 28,7 | -18,2 | 26,2 | 24,9 |

Senza interessi sui contanti l'annuo è: A 2,12%, B 0,27%, C 16,30%.

### Per evento (punti base del conto)
A: netto 19,2 (notte 3,2, giorno 16,0); lordo circa 24,3 (notte 5,8 con quota 2,0, giorno 18,5). Giri rimescolati: media -4,8, massimo 24,4.

### Fuori dal voto
| Parte | Annuo | Discesa | Sharpe oltre contanti | Netto per evento | Notte | Giorno |
|---|---|---|---|---|---|---|
| solo giorno | 3,76% | -3,1% | 0,54 | 15,5 | 0 | 15,5 |
| solo SPY (A) | 3,14% | -7,9% | 0,23 | 11,6 | 1,5 | 10,1 |
| solo QQQ (A) | 5,01% | -8,5% | 0,46 | 27,4 | 4,9 | 22,5 |
| A 2016-2020 (60 eventi; SPY 15,5%) | 5,38% | -7,8% | 0,64 | 37,0 | 16,4 | 20,6 |
| A 2021-2024 (48 eventi; SPY 13,6%) | 2,39% | -6,5% | -0,11 | -3,0 | -13,3 | 10,3 |

La notte è la solo versione B.

## Variante migliore e sensibilità
La versione fissata è la A e non si cambia. Fra le tre, C ha i numeri più alti, ma viene quasi tutta dallo SPY tenuto sempre: il netto per evento di C è 2,2 punti base.

## Anomalie e possibili errori di motore o dati
1. **Alto** (dati): in Alpaca mancano gli stacchi di SPY del 18/3/2016 e del 15/6/2018 (in `corporate-actions` e nelle barre corrette); il 20/12/2024 manca in `corporate-actions`. Qui corretto come deciso in `REGOLE.md`; il buco resta per chiunque altro usi quei dati.
2. **Medio**: la chiusura delle barre giornaliere di Alpaca di SPY non è la chiusura d'asta (fino a 2,9 punti nel marzo 2020). La prova usa l'asta.
3. **Medio**: la quota 2,0 di notte è il limite esatto del margine iniziale; con la quantità calcolata prima dell'asta un ordine potrebbe essere rifiutato. Margine di mantenimento minimo osservato: 1,94 volte il richiesto.
4. **Basso**: le tasse sulle vendite di oggi sono applicate a tutto il periodo.
5. **Basso**: QQQ 19/9/2022, le barre corrette contano circa il doppio del dividendo in elenco (usato l'elenco; quel giorno la prova non ha QQQ di notte).
6. **Blocchi del controllo delle aree (due)**: (a) la prima scrittura di `AMBIGUITA.md` aveva il percorso in una variabile non risolta; (b) un comando di scrittura è stato fermato perché un pezzo di testo dentro una sostituzione (`""))`) è stato letto come file di destinazione. In entrambi i casi ho rifatto il comando con lo stesso strumento, percorsi nella cartella autorizzata, senza la sostituzione superflua nel secondo.

## Non verificato
Importi dei tre dividendi sul sito del gestore del fondo; prezzi d'asta realmente ottenibili sul conto demo; salvataggio in git delle regole con l'aggiunta (storia esclusa dall'incarico); il codice non è stato rivisto da un revisore. Nessun controllo indipendente oltre al ricalcolo del lordo per evento.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-13 prima di ogni rendimento; 14-16 alla ripresa, sempre prima).
