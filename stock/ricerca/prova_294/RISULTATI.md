# Prova 294: le società con un consigliere in comune. Risultati (31 dicembre 2026, solo fino al 31/12/2024)

## Riepilogo
**La prova non passa. esame intero: no (V1: anni in perdita 2018, 2022, 2023, 2024; t robusto 1,03; probabilità con lo sconto 0,45).**
V1 ha reso il 58,3% in tutto (5,3% l'anno) contro il 252,9% (15,2% l'anno) dello SPY degli stessi giorni, con discesa -17,9% contro -33,7%. Periodo: 2 febbraio 2016 - 31 dicembre 2024, 2.244 giorni. Il 2025-2026 non è stato letto né aperto.

| Condizione scritta prima | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 58,3% contro 252,9%; -17,9% contro -33,7% | no |
| 2a. Probabilità Sharpe sopra quello dello SPY, almeno 0,80 | 0,09 (Sharpe oltre i contanti 0,33 contro 0,77) | no |
| 2b. Probabilità della serie «strategia meno SPY» con lo sconto per 3 versioni | 0,0001 | no |
| 3. Segnale rimescolato: il criterio 1 passa al massimo in 10 giri su 200 | 0 su 200 | sì (ma vedi sotto: il segnale vero non batte il caso) |
| 4. Nessun anno in perdita oltre gli interessi | 4 in perdita (2018, 2022, 2023, 2024) | no |
| 4. t robusto almeno 3 | 1,03 (con giorni efficaci mai sopra i veri: 0,99) | no |
| 4. Probabilità almeno 0,80 | 0,45 | no |

Segnale rimescolato: mediana del rendimento in tutto 51,2% (dal 20,4% al 96,8% fra il 5° e il 95° per cento); 77 giri su 200 rendono più di V1. Il punteggio vero non fa meglio di un punteggio a caso.

## La prova come è scritta
`REGOLE.md` (con la nota della sessione). Letture e correzioni ai dati, tutte prima di ogni rendimento: `AMBIGUITA.md`.

## Implementazione
`scarica.py` (moduli 3/4/5 della SEC 2014-2024), `dati.py` (universo, collegamenti, valore di borsa), `aste.py` (aste di chiusura), `conto.py` (motore del conto e spese), `prova.py` (versioni, rimescolato, esame). Dati in `dati/p294/` (19 MB, zip cancellati). Non salvato in git (nessun salvataggio da parte mia). Seme 294.

## Versioni provate
Tre scritte (V1, V2, V3), nessun'altra. Registro: `varianti.csv` (anche le misure di sola informazione).

| Versione | Operazioni | Anno | In tutto | Discesa più grande | Sharpe (252) | Spese di scambio | Prestito / debito | Anni in perdita |
|---|---|---|---|---|---|---|---|---|
| V1 lunghi e corti | 50.303 | 5,3% | 58,3% | -17,9% | 0,50 | 268 $ | 1.769 / 67 $ | 2018, 2022, 2023, 2024 |
| V2 solo lunghi | 43.101 | 13,5% | 208,9% | -35,0% | 0,75 | 230 $ | 0 / 1 $ | 2018, 2022 |
| V3 con compravendite dei consiglieri | 9.192 | -2,4% | -19,3% | -45,9% | -0,09 | 302 $ | 1.703 / 63 $ | 2017, 2018, 2020, 2021, 2023, 2024 |
| SPY stessi giorni | 1 | 15,2% | 252,9% | -33,7% | 0,89 | - | - | 2018, 2022 |

Probabilità (Sharpe sopra SPY / differenza con sconto / esame): V1 0,09 / 0,0001 / 0,45; V2 0,35 / 0,05 / 0,79 (t 2,11; con giorni veri 1,94); V3 0,003 / 0,0000 / 0,05 (t -0,60).
Anni col guadagno composto oltre gli interessi: V1 e V2 gli stessi anni dell'esame; **V3 ne ha 7, non 6** (si aggiunge il 2022, -0,9%).

## Per anno (rendimento composto)
| Anno | V1 | V1 oltre interessi | V2 | V3 | SPY |
|---|---|---|---|---|---|
| 2016 (da febbraio) | 9,1% | 8,8% | 18,4% | 14,4% | 17,9% |
| 2017 | 5,3% | 4,4% | 18,3% | -6,3% | 21,7% |
| 2018 | -6,5% | -8,5% | -8,7% | -11,5% | -4,6% |
| 2019 | 12,5% | 10,4% | 24,0% | 26,3% | 31,2% |
| 2020 | 16,0% | 15,6% | 22,8% | -18,7% | 18,3% |
| 2021 | 18,5% | 18,5% | 34,1% | -6,0% | 28,7% |
| 2022 | -3,3% | -5,4% | -14,8% | 1,2% | -18,2% |
| 2023 | -0,2% | -5,3% | 17,6% | -11,6% | 26,2% |
| 2024 | -1,2% | -6,3% | 18,0% | -1,3% | 24,9% |

## Il conto da 10.000 $ e i corti a quote intere
In V1 ci sono in mediana 225 titoli per lato. **18.931 posizioni corte su 24.123 (78%) non si aprono** (il prezzo di un'azione supera la quota). Il lato lungo resta intero, quindi V1 non è coperta: esposizione netta media +52% (lorda 149%).
Con i corti a frazioni (solo informazione): -22,8% in tutto, -2,9% l'anno, discesa -33,8%, netta 0%. Il guadagno di V1 sul conto vero viene dal lato lungo rimasto scoperto.

## Sensibilità (solo informazione)
| Variante | Anno | In tutto | Discesa |
|---|---|---|---|
| V1 prestito zero | 6,9% | 81,5% | -17,9% |
| V1 scarto 0,05% per lato | 3,8% | 39,7% | -18,9% |
| V1 debito compensato dal ricavato | 5,3% | 58,4% | -17,9% |
| V1 prestito a lotti di 100 azioni su **tutti** i corti | -17,5% | -82,1% | -84,0% |
| V3 prestito zero | -0,9% | -7,4% | -42,0% |
| Quinto alto senza il filtro del settore (solo lunghi) | 13,3% | 204,7% | -33,4% |

La riga a lotti è un tetto estremo: vale solo per i titoli difficili da prestare, che sul passato non si conoscono.
Fattori (V1 oltre i contanti, giornalieri, Kenneth French): alfa -3,0% l'anno (t -1,3), mercato 0,49, grandezza 0,12, valore -0,04, slancio 0,01.

## Anomalie e possibili errori
* **Conteggio delle coppie**: collegate 1.205 contro 1.206 (dicembre 2016) e 1.134 contro 1.169 (novembre 2024), ma coppie 3.466 contro 3.878 e 2.998 contro 3.431 (circa 12% in meno). Differenza non spiegata; il conteggio delle regole non ha il suo codice.
* **Dati comuni**: in `azioni_frontespizio.parquet` e nelle voci di `conti/` ci sono numeri di azioni sbagliati di mille o un milione di volte (visti YUM, AJG, CCL, PKG, NNN, SKY, GES, AA). Il minimo di 1 milione non li ferma. Qui filtrati (punto 17); chi usa quei file senza filtro dà a questi titoli pesi enormi. Da segnalare alla sessione principale.
* Posizioni chiuse all'ultimo prezzo perché la serie finisce: V1 130, V2 115, V3 11; il rendimento dopo l'ultima barra non c'è.
* Titoli senza barra nel giorno di cambio: V1 32 casi. Aste vere sul 99,0% delle posizioni di V1; il resto alla chiusura della barra.
* Controlli fatti: rifatto V2 senza spese con un conto separato e più semplice (212,8% contro 208,9%); i contributi mensili più grandi di V1 sono mosse vere (TSLA, NVDA, META, al tetto del 10%); nessuna chiusura forzata.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. La sessione ha il codice del conteggio delle coppie scritto nelle regole? Serve a spiegare il 12% di differenza.

## Non verificato
Nessuna revisione indipendente. Codice SIC di oggi e non di allora; società con più classi col numero di una sola classe; numeri di azioni vecchi dopo fusioni e scorpori; prestabilità dei corti sul passato; prezzi d'asta non confrontati con una seconda fonte.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-19 e limiti noti).
