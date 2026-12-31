# Prova 265: risultati (31 dicembre 2026)

## Riepilogo
**Fallita: nessuna delle sei condizioni passa (V0, 2016-2024). Esame intero: no** (t robusto 2,04; anni in perdita 2018 e 2022). Il periodo chiuso non si apre.

## La prova come è scritta, e scala di tempo
`REGOLE.md` (letture in `AMBIGUITA.md`). Giorni di borsa: segnale alla chiusura t, ordine all'asta di chiusura di t+1.

## Implementazione
`prova.py` (motore del conto a quote intere), `accanto.py` (solo lettura). Numeri completi in `risultati/risultati.json` e `risultati/serie_nette.csv.gz`. Commit non letto (l'incarico vieta git).
Controllo sull'originale superato: differenza 3,3e-16 (motore senza spese) e 1,0e-16 (serie salvata, 3519 giorni). Differenza di secondo ordine col conto composto: al massimo 7,8e-6 al giorno.

## Varianti provate
Tre (V0, V1, V2), più l'originale ricalcolato a leva 1,5 e 1. Registro: `varianti.csv`.

## Risultati 2016-2024
SPY: 14,4% l'anno, discesa -33,7%, Sharpe oltre i contanti 0,73, 2022 -18,2%.

| Serie | Annuo | Discesa | Sharpe | 2022 | Anni in perdita | Annuo a scarto zero | Spese totali $ / interessi sul debito $ |
|---|---|---|---|---|---|---|---|
| V0 (IEF, 1,5) | 12,6% | -31,1% | 0,64 | -20,4% | 2018, 2022 | 14,8% | 4004 / 5684 |
| originale a leva 1,5 | 12,5% | -25,5% | 0,67 | -14,5% | 2018, 2022 | 13,7% | 1870 / 4324 |
| V1 (IEF, 1) | 11,0% | -20,6% | 0,76 | -11,7% | 2022 | 12,5% | 2431 / 0 |
| originale a leva 1 | 10,6% | -16,7% | 0,77 | -7,8% | 2022 | 11,3% | 1112 / 0 |
| V2 (TLT, 1,5) | 12,1% | -42,2% | 0,54 | -31,0% | 2018, 2022 | 14,4% | 4022 / 5849 |

548 giorni sul rifugio, 32,9 cambi l'anno, nessuna chiusura forzata. Rendimento medio del rifugio nei giorni fuori: IEF 7,7% l'anno (5,5% oltre i contanti), TLT 8,8% (6,6%).

## Le sei condizioni (V0)
1. Contro lo SPY: 12,6% contro 14,4% (discesa -31,1% contro -33,7%): no.
2. Contro l'originale a 1,5: annuo 12,6% contro 12,5%, Sharpe 0,64 contro 0,67, discesa -31,1% contro -25,5%: no.
3. Tolto il 2019: differenza -0,9% l'anno: no.
4. Probabilità di battere lo SPY 0,38 (0,39 coi giorni limitati) e, sulla differenza con sconto, 0,29: no.
5. Segnale rimescolato: 20 giri su 100 rendono quanto V0 o più (mediana 9,4%, massimo 18,0%): no.
6. Esame intero: no. t robusto 2,04 (1,91 coi giorni limitati: 2264 veri contro 2581 efficaci); probabilità con sconto 0,95; anni in perdita 2018 e 2022, anche col composto.

Per anno, V0 (meno originale a 1,5): 2016 13,4 (-1,0); 2017 16,9 (-3,7); 2018 0,0 (0,0); 2019 30,1 (+8,5); 2020 33,6 (+7,8); 2021 18,9 (-5,0); 2022 -20,4 (-5,9); 2023 17,8 (-1,0); 2024 12,7 (+4,0).

## Solo informazione: 6 gennaio 2011 - 2015
SPY 12,1% (discesa -18,6%); V0 0,0% (-26,4%); V1 2,7% (-17,0%); V2 2,4% (-34,1%); originale a 1,5 1,0% (-26,0%); a leva 1 2,4% (-17,3%).

## Variante migliore e sensibilità
Decide solo V0. V1 ha lo Sharpe più alto fra le tre ma rende meno e non supera l'originale a leva 1 sullo Sharpe (0,76 contro 0,77).

## Anomalie e possibili errori
Nessun errore trovato in motore o dati. In V2 il conto degli anni in perdita cambia: per somma solo 2022, col composto 2018 e 2022.

## Varianti non previste proposte
Nessuna.

## Non verificato
Che le regole fossero salvate in git prima del calcolo; revisione indipendente; prezzi di IEF e TLT contro una seconda fonte; prezzi d'asta veri (si usano le chiusure di Yahoo). Periodo 2025-2026 non visto in questa prova.

## Letture scelte
In `AMBIGUITA.md` (12 punti e la tabella dei costi).
