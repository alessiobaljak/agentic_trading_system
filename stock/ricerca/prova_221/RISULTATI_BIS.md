# Prova 221 bis: la società che alza le proprie previsioni (30 dicembre 2026)

## Riepilogo
**Non passa. Esame intero: no.** La versione fissata A perde il 6,5% l'anno mentre lo SPY rende il 14,6%; 8 anni in perdita su 9. Il titolo scelto dal segnale va come un titolo preso a caso.
Solo dati fino al 31/12/2024 (2.264 sedute, 2.709 eventi, conto da 10.000 $). Il minimo di eventi è stato abbassato dopo aver visto i conteggi, non i rendimenti.

## La prova come è scritta
`REGOLE.md` parola per parola, con l'unico cambio di `REGOLE_BIS.md`: «almeno 100 eventi ammessi per anno e almeno 1.500 in tutto». Scala giornaliera. Letture in `AMBIGUITA.md` (30 voci).

## Implementazione
`cerca.py`, `pannello.py`, `ore.py`, `eventi.py`, `controllo.py`, `prova.py`; prova del conto su prezzi inventati `test_prova221.py` (3 passate). Niente salvato in git.

## Controlli dei dati
50 depositi letti: 48 giusti (soglia 40). Eventi per anno 2016-2024: 163, 238, 311, 286, 123, 489, 356, 348, 395; totale 2.709 (soglie 100 e 1.500). Ora di arrivo uguale alla pagina SEC in 10 casi su 10.
Gli eventi rifatti per la 221 bis sono identici a quelli della 221.

## Varianti provate: 3 (`varianti.csv`, righe «221 bis», più la riga del controllo rimescolato)

## Risultati contro lo SPY (2016-2024)
| | A: 40 sedute, coperta | B: 10 sedute, coperta | C: 40 sedute, resto in SPY | SPY |
|---|---|---|---|---|
| Rendimento annuo composto | -6,53% | -4,33% | +9,55% | +14,59% |
| Discesa più grande | -48,5% | -36,7% | -36,9% | -33,7% |
| Sharpe oltre i contanti | -0,99 | -0,97 | 0,46 | 0,74 |
| t robusto | -3,08 | -2,52 | 1,49 | - |
| Probabilità che non sia fortuna, con lo sconto | 0,000 | 0,000 | 0,228 | - |
| Probabilità di battere lo SPY (Sharpe) | 0,000 | 0,000 | 0,177 | - |
| Probabilità della serie differenza, con lo sconto | 0,000 | 0,000 | 0,010 | - |
| Anni in perdita oltre gli interessi | 8 | 9 | 2 (2018, 2022) | - |
| Conto finale da 10.000 $ | 5.453 $ | 6.719 $ | 22.700 $ | - |
| Posizioni aperte, media / massimo | 47 / 157 | 11 / 104 | 47 / 157 | - |
| Valore comprato in titoli (C: titoli più SPY), media | 80% | 32% | 100% | - |
| Costi di scambio, l'anno | 1,48% | 1,63% | 1,51% | - |
| Prestito dello SPY, l'anno | 2,41% | 0,96% | 0 | - |

Nessuna chiusura per margine. Operazioni: 2.709 per versione (2.709 eventi); giorni: 2.264.

## Lettura scritta prima (versione A)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -6,53% contro 14,59%; discesa -48,5% contro -33,7% | **no** |
| 2. Probabilità di battere lo SPY, tutti e due almeno 0,80 | 0,000 e 0,000 | **no** |
| 3. Rimescolato: il criterio 1 passa al massimo in 5 giri su 100 | 0 su 100 | sì, ma a vuoto (non passa nemmeno A) |
| 4. Esame intero | netto negativo, t -3,08, probabilità 0,00, 8 anni in perdita | **no** |

**Esame intero: no**, anni in perdita: 2016, 2017, 2019, 2020, 2021, 2022, 2023, 2024 (l'unico in guadagno è il 2018).
Contando col guadagno composto del conto meno gli interessi composti gli anni in perdita sono **gli stessi 8**, non di più (B: gli stessi 9; C: gli stessi 2).

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A, rendimento | -12,6% | -5,0% | +2,1% | -2,1% | -7,0% | -12,5% | -6,7% | -11,5% | -2,2% |
| A meno interessi | -13,0% | -5,9% | +0,1% | -4,2% | -7,4% | -12,6% | -8,7% | -16,6% | -7,3% |
| SPY | +13,6% | +21,7% | -4,6% | +31,2% | +18,3% | +28,7% | -18,2% | +26,2% | +24,9% |

## Fuori dal voto
* **A contro SPY**: 2018 +2,1% contro -4,6%; 2022 -6,7% contro -18,2%.
* **Segnale rimescolato**: rendimento annuo mediano -6,33% (da -11,43% a -1,78%), discesa mediana -48,9%; 56 giri su 100 fanno come A o meglio.
* **Voce 2.02**, per evento, 40 sedute, titolo meno SPY, senza costi: con i conti (2.636 eventi) media -0,79%, mediana -0,93%, sopra lo SPY il 46%; senza (73 eventi) media +0,85%, mediana +0,69%, sopra il 56%.
  Il secondo gruppo è piccolo: non è un risultato da cui partire.

## Variante migliore e sensibilità
La fissata è la A. C ha il numero più alto, ma è quasi tutta un sostituto dello SPY e rende 5 punti l'anno meno dello SPY. Fra 10 e 40 sedute il segno non cambia.

## Anomalie e possibili errori
* Nella 221 la voce 17 di `AMBIGUITA.md` prevedeva contanti propri vicini a zero: in A sono in media il 19,5% (il tetto del 5% quando le posizioni sono meno di 20). Con interessi all'1,98% l'anno il mancato
  interesse vale circa 0,4 punti: non cambia nessun esito.
* Un titolo sparito dai dati prima dell'uscita, chiuso all'ultima chiusura.

## Cosa non è verificato
Il conto non è stato rifatto da un secondo programma indipendente (solo la prova su prezzi inventati); non c'è revisione; la completezza delle 15 frasi rispetto a tutti gli annunci; il legame società-serie
oltre la copertura (circa 90%); che le regole fossero salvate in git (non letto).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md`, voci 1-30, con l'ora.
