# Prova 307: il silenzio del dirigente che vende sempre. Risultati (31 dicembre 2026)

## Riepilogo
**Lettura: non passa. Esame intero: no** (versione 1: anni in perdita 2017, 2018, 2022, 2024). La versione fissata perde il 2,3% l'anno contro il +14,8% dello SPY degli stessi giorni.
Al lordo delle spese le società silenziose hanno reso **meno** delle attive (9,9% contro 13,5% l'anno, differenza -3,6%, t -1,24): l'opposto di quanto dice lo studio, ma non distinguibile da zero.
Il periodo chiuso non è stato toccato.

## La prova come è scritta
`REGOLE.md` (con la nota della sessione). Letture e costi: `AMBIGUITA.md`, chiuse alle 18:33 UTC prima di ogni rendimento.

## Implementazione
`scarica.py` (archivi SEC 2012-2024, 43 MB in `../dati/p307/`, archivi mai salvati su disco), `dati.py` (universo e segnale), `prova.py` (conto, esame, rimescolato). Nessun salvataggio in git (non fatto da me).
Prodotti: `casi_per_mese.csv` (società silenziose e attive mese per mese), `serie.csv`, `risultati.json`, `varianti.csv`.
Controlli sui dati: le coppie (società, giorno) dell'altra estrazione `p196` si ritrovano tutte in tre trimestri provati; 77 giorni di rettifiche sbagliate resi neutri; 4 soli salti oltre il 60% fra i titoli tenuti (non controllati uno per uno sulle notizie).
Universo: fra 1.865 e 1.971 società a fine mese. Silenziose: fra 26 e 90 al mese (mediana 49); attive: fra 43 e 139 (mediana 74).

## Versioni provate
Tre (1 fissata, 2, 3), registrate in `varianti.csv`. In più, solo per informazione come chiede `stock/README.md`: prestito zero e debito compensato.

## Risultati per versione (aprile 2016 - dicembre 2024, 2.198 sedute)
| | Versione 1 | Versione 2 | Versione 3 | SPY |
|---|---|---|---|---|
| Rendimento l'anno | -2,31% | -5,96% | 10,53% | 14,80% |
| Discesa più grande | -32,3% | -44,9% | -47,9% | -33,7% |
| Sharpe (252 giorni) | -0,09 | -0,60 | 0,52 | 0,86 |
| Sharpe oltre i contanti | -0,24 | -0,81 | 0,44 | 0,75 |
| Posizioni aperte | 6.461 | 3.965 | 6.241 | |
| Ordini | 16.306 | 9.376 | 15.580 | |
| Spese totali (dollari) | 2.620 | 2.971 | 6.970 | |
| di cui scambi e tasse / prestito / debito | 1.283 / 1.285 / 51 | 768 / 2.119 / 84 | 1.099 / 985 / 4.886 | |
| Spese l'anno (sul conto) | 3,3% | 4,2% | 4,9% | |
| Conto finale da 10.000 $ | 8.153 | 5.851 | 23.955 | |

### Condizioni della lettura
| Condizione | 1 | 2 | 3 |
|---|---|---|---|
| Più dello SPY con discesa non peggiore | no | no | no |
| Probabilità Sharpe sopra lo SPY, almeno 0,80 (con giorni efficaci non sopra i veri) | 0,001 (0,002) | 0,000 (0,000) | 0,156 (0,185) |
| Probabilità sulla serie differenza, con lo sconto per 3 (idem) | 0,000 (0,000) | 0,000 (0,000) | 0,008 (0,008) |
| Esame: probabilità con lo sconto, almeno 0,80 | 0,011 | 0,000 | 0,395 |
| Esame: t robusto da 3 (con giorni efficaci non sopra i veri) | -0,74 (-0,70) | -2,66 (-2,39) | 1,48 (1,31) |
| Esame: anni in perdita oltre gli interessi | 4 | 9 | 2 |
| Segnale rimescolato | criterio passato 0 volte su 1.000 | non fatto (le regole lo chiedono sulla 1) | non fatto |

Rimescolato (versione 1): 906 giri su 1.000 rendono quanto o più della versione vera; rendimento mediano 0,15% l'anno (dal 5% al 95%: -3,07% e +3,00%).

## Per anno (rendimento del conto)
| Anno | 1 | 2 | 3 | SPY | 1 oltre interessi | 3 oltre interessi |
|---|---|---|---|---|---|---|
| 2016 (da aprile) | 0,7% | -10,6% | 11,3% | 11,4% | 0,5% | 11,0% |
| 2017 | -2,9% | 0,2% | 19,6% | 21,7% | -3,8% | 18,6% |
| 2018 | -12,2% | 1,6% | -13,1% | -4,6% | -14,2% | -15,0% |
| 2019 | 13,9% | 0,0% | 38,4% | 31,2% | 11,8% | 36,3% |
| 2020 | 2,9% | -8,6% | 16,3% | 18,3% | 2,5% | 16,0% |
| 2021 | 1,3% | -9,7% | 24,6% | 28,7% | 1,3% | 24,6% |
| 2022 | -22,6% | -18,8% | -30,3% | -18,2% | -24,7% | -32,3% |
| 2023 | 5,3% | 3,3% | 23,7% | 26,2% | 0,2% | 18,5% |
| 2024 | -1,8% | -7,2% | 19,8% | 24,9% | -6,9% | 14,7% |

Gli anni in perdita sono gli stessi contando la somma dei giorni o il guadagno composto oltre gli interessi.

## Sensibilità
| Informazione (fuori dall'esame) | Rendimento l'anno | Discesa | Sharpe |
|---|---|---|---|
| 1 con prestito zero | -1,01% | -29,0% | -0,00 |
| 1 con debito compensato | -2,29% | -32,3% | -0,09 |
| 3 con prestito zero | 11,28% | -47,6% | 0,55 |
| 3 con debito compensato | 12,14% | -47,4% | 0,58 |

Nessuna di queste cambia l'esito.

## Anomalie e possibili errori
* **Alto: la gamba venduta della versione 1 è la metà di quella scritta.** Con quote intere e 10.000 $ non si sono potute aprire 3.241 posizioni corte su 8.191 (40%), e l'arrotondamento riduce le altre: gamba comprata media 100%, venduta media 52%. La versione 1 è quindi in parte comprata sul mercato, non il confronto neutro pensato. Nella versione 3 le corte impossibili sono 3.843 su 8.191. Il confronto lordo a pesi uguali, senza arrotondamento, ha comunque segno negativo.
* Medio: il 2016 va da aprile (il controvalore chiede 60 sedute e le barre partono da gennaio 2016).
* Basso: giorni efficaci più dei giorni veri (2.433, 2.712 e 2.787 contro 2.198); i numeri limitati sono in tabella e l'esito non cambia.
* Basso: nella versione 2 l'esposizione all'apertura tocca il 200,2% (le spese d'ingresso si tolgono dopo aver fissato le quote).
* Basso: 14 ingressi saltati per mancanza della barra quel giorno; posizioni in serie finite e chiuse all'ultimo prezzo: 42 (versione 1), 32 (2), 41 (3). L'ultimo prezzo di un fallimento o di un'acquisizione può non essere quello incassato davvero.
* Margine: nessuna chiusura forzata.

## Non verificato
Nessuna revisione indipendente; i risultati non sono stati rifatti da un secondo motore (solo il confronto lordo); quali titoli fossero davvero prestabili; i salti di prezzo grandi sulle notizie; le società senza legame con la SEC (restano fuori dall'universo).

## Versioni non previste che proporrei (non eseguite)
Nessuna. Rovesciare il segnale dopo aver visto il risultato non è ammesso.

## Domande aperte
Nessuna che cambi l'esito.

## Letture scelte
In `AMBIGUITA.md` (15 voci).
