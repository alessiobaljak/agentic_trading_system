# Prova 337: la notte dopo la spinta dei fondi a leva di settore. Risultati

## Riepilogo
**La lettura della V1 non passa. Esame intero: no** (anni in perdita 2017, 2020, 2021, 2022, 2023, 2024). La strategia perde: 10.000 $ diventano 3.355 $ in nove anni, mentre lo SPY rende il 14,41% l'anno. Il guadagno di prezzo è negativo già prima delle spese (-0,05% a sera sul valore dei settori): dopo una giornata forte il settore, rispetto allo SPY, di notte ha continuato più che tornare indietro. Il 2025-2026 non è stato visto.

## La prova come è scritta
`REGOLE.md`. Nove fondi di settore; alle 15:45 si misura il movimento del fondo meno quello dello SPY; oltre la soglia si vende (se positivo) o si compra (se negativo) all'asta di chiusura, con lo SPY a copertura, e si esce all'asta d'apertura dopo. Periodo 2016-2024.

## Implementazione
* `scarica.py` (dati, sola lettura, al massimo 40 richieste al minuto), `prova.py` (controlli, motore, esame, segnale rimescolato, seme 337), `AMBIGUITA.md`, `risultati.json`, `serie.csv` (rendimenti giornalieri), `varianti.csv`.
* Dati in `stock/ricerca/dati/p337/` (3 MB). Codice comune usato senza modifiche: `scarica_aste.scegli`, `contanti.py`, `prova_001/esame.py`, `giudizio.py`, `vault.py`.
* Commit: nessuno (li fa la sessione principale).

## Versioni provate
Tre: V1 (soglia 2%, due versi), V2 (soglia 3%), V3 (soglia 2%, solo dopo i cali). `varianti.csv` ha sei righe: tre del primo calcolo e tre dopo la correzione di un mio errore sul rapporto di XLF del 2016 (vedi in fondo ad `AMBIGUITA.md`).

## Lettura della V1, condizione per condizione
| Condizione | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non peggiore | -11,45% l'anno contro 14,41%; discesa -71,4% contro -33,7% | no |
| 2a. Probabilità che lo Sharpe batta quello dello SPY (almeno 0,80) | 0,000 | no |
| 2b. Probabilità sulla serie differenza, con lo sconto per 3 versioni | 0,000 | no |
| 3. Rimescolato: passa il punto 1 al massimo in 5 giri su 100 | 0 su 100 | sì (non vuol dire nulla: anche il vero non lo passa) |
| Esame: nessun anno in perdita | 6 (2017, 2020, 2021, 2022, 2023, 2024) | no |
| Esame: t robusto da 3 | -3,27 | no |
| Esame: probabilità con lo sconto da 0,80 | 0,00 | no |

**Segnale rimescolato**: il vero (-11,45% l'anno) è sotto 99 giri su 100; i giri vanno da -12,2% a +2,7%, media -5,3%. Cioè scegliere le sere col segnale, in questo verso, è peggio che sceglierle a caso.

**Giorni efficaci mai sopra i veri** (2.264): V1 t -3,08, V2 -3,32, V3 -0,89; probabilità contro lo SPY sempre sotto 0,001. Nessun esito cambia (l'esame ne conta di più: 2.553, 2.504, 4.173).

**Anni in perdita contati col guadagno composto oltre gli interessi** (sono di più): V1 sette (si aggiunge il 2016, -0,5%), V2 sette, V3 sei.

## Risultati per versione, contro lo SPY degli stessi giorni
| | Sere | Posizioni di settore + coperture | Rendimento l'anno | Discesa più grande | Sharpe (totale / oltre i contanti) | Conto finale | t | Anni in perdita |
|---|---|---|---|---|---|---|---|---|
| V1 | 1.459 | 3.108 + 1.333 | -11,45% | -71,4% | -0,87 / -1,03 | 3.355 $ | -3,27 | 6 |
| V2 | 772 | 1.310 + 749 | -10,53% | -66,6% | -0,93 / -1,11 | 3.681 $ | -3,49 | 7 |
| V3 | 878 | 1.517 + 877 | -1,73% | -37,5% | -0,11 / -0,30 | 8.548 $ | -1,21 | 6 |
| SPY | | | 14,41% | -33,7% | 0,84 / 0,73 | | | |

### Spese in nove anni (dollari, conto che parte da 10.000 $)
| | 0,0043 $ per azione | Prestito 3% | Tassa SEC | Tassa FINRA | Dividendi netti |
|---|---|---|---|---|---|
| V1 | 2.010 | 813 | 288 | 39 | -99 |
| V2 | 1.051 | 415 | 150 | 20 | -6 |
| V3 | 1.604 | 751 | 272 | 31 | -286 |

## Per anno (rendimento composto, interessi compresi)
| Anno | V1 | V2 | V3 | SPY | Contanti | Sere V1 | Guadagno di prezzo per sera V1, prima delle spese |
|---|---|---|---|---|---|---|---|
| 2016 | -0,2% | -6,0% | 12,7% | 12,0% | 0,3% | 183 | 0,079% |
| 2017 | -9,6% | -0,2% | -8,1% | 21,7% | 0,9% | 111 | -0,086% |
| 2018 | 16,1% | 10,0% | 19,8% | -4,6% | 1,9% | 133 | 0,143% |
| 2019 | 2,8% | 4,8% | 6,9% | 31,2% | 2,1% | 151 | 0,051% |
| 2020 | -49,0% | -45,9% | -23,2% | 18,3% | 0,4% | 203 | -0,307% |
| 2021 | -18,3% | -14,0% | -3,8% | 28,7% | 0,0% | 182 | -0,086% |
| 2022 | -23,0% | -19,4% | -10,7% | -18,2% | 2,0% | 201 | -0,128% |
| 2023 | -2,6% | -0,1% | -1,6% | 26,2% | 5,2% | 146 | -0,042% |
| 2024 | -0,1% | -9,0% | -0,7% | 24,9% | 5,1% | 149 | 0,037% |

Nella V1: 544 sere con soli acquisti di settore (media +0,021%), 581 con sole vendite (-0,094%), 334 miste.

## Sensibilità (solo informazione)
| Rendimento l'anno / discesa / anni in perdita | V1 | V2 | V3 |
|---|---|---|---|
| base | -11,45% / -71% / 6 | -10,53% / -67% / 7 | -1,73% / -38% / 6 |
| scarto 0,02% per lato | -18,68% / -86% / 8 | -14,60% / -77% / 8 | -7,12% / -55% / 7 |
| prestito zero | -10,18% / -69% / 6 | -9,88% / -65% / 7 | -1,00% / -35% / 6 |
| prestito 15% | -15,82% / -81% / 8 | -12,83% / -72% / 7 | -4,86% / -48% / 6 |
| senza SOXX e XBI (oggi non facili da prestare) | -10,94% / -72% / 6 | -9,37% / -65% / 5 | -1,31% / -36% / 6 |

Nessuna cambia l'esito.

## Controlli e anomalie
* **Dati sotto il 95%, tolti**: SOXX 2016 (89,3%) e 2017 (90,4%), GDXJ 2016 (67,5%). Lo SPY è completo.
* Sedute senza barra delle 15:45: SOXX 79, GDXJ 82, gli altri 0. Senza asta di chiusura: GDXJ 84, gli altri al massimo 2.
* Una sola posizione di V1 entrata sul prezzo della barra perché mancava l'asta; nessuna in uscita.
* Aste lontane più dell'1% dalla barra giornaliera: al massimo 4 giorni per fondo.
* Controllo rifatto senza il motore (solo prezzi): media per posizione -0,077% rispetto allo SPY, mediana -0,050%, positive il 48%; senza febbraio-maggio 2020 ancora -0,050%. Con apertura e chiusura delle barre al posto delle aste: -0,114%. Il segno regge.
* I casi estremi sono di marzo 2020 (XOP, GDXJ, XLE: notti fra -24% e +28%): movimenti veri, controllati sui prezzi per XOP.
* Quote: nessuna posizione non apribile; la gamba venduta è il 97,6% di quella scritta. Comprati più venduti al massimo 199,7% ai prezzi dell'ordine, comprati al massimo 100%: nessun debito, margine minimo mai vicino.
* Vendita dopo un calo del 10%: saltate 14 vendite di settore in V1 (9 in V2) e 1 copertura SPY.
* SOXX e XBI oggi non sono vendibili allo scoperto su Alpaca: la strategia com'è scritta oggi non si potrebbe eseguire per intero.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Il verso opposto (seguire il settore di notte) nasce dall'aver visto questo risultato: sarebbe una domanda nuova, con un guadagno lordo per sera troppo piccolo (circa 0,05% sul settore) rispetto alle spese (il segnale rimescolato indica circa 7 punti l'anno di spese meno interessi).

## Domande aperte
Nessuna che blocchi. Da sapere: gli ordini d'asta di Alpaca non ammetterebbero frazioni (usate quote intere per tutte le gambe, da verificare sul demo).

## Non verificato
* Nessuna revisione indipendente.
* Aste e barre vengono tutte da Alpaca; il prezzo delle 15:45 non ha una seconda fonte.
* Dividendi di Yahoo non confrontati con un'altra fonte.
* Che gli ordini d'asta si eseguano a quel prezzo sui fondi meno scambiati.

## Letture delle regole scelte
In `AMBIGUITA.md` (17 punti, chiusi prima dei rendimenti). La più pesante: nelle notti con una posizione non si contano interessi (vale al massimo circa un punto l'anno, non cambia l'esito).
