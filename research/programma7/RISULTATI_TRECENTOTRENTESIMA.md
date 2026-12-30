# Prova 330 — Le sorelle di chi esplode: risultati (30 dicembre 2026)

## Riepilogo
**Nessuna variante passa.** Da sole: netto positivo, ogni anno positivo, probabilità 0,99, ma il t robusto è 2,25 (A), 2,66 (B), 2,15 (C), sotto 3. Come compagne: con tutte e tre le basi passano tre criteri su cinque (Sharpe, discesa, anni) e mancano «meglio di base + 20% Bitcoin» (discesa; per B anche Sharpe) e «contro il caso». Il periodo chiuso non va aperto. La prova con i giorni pieni (punto 12) non scatta.

## La prova come è scritta e scala di tempo
Regole: `TRECENTOTRENTESIMA.md` con «Chiuso prima del calcolo» (commit 143c0a3). In breve, con le parole del file: «Esplosa X: rendimento del giorno meno quello del Bitcoin ≥ 20 punti e volume in USDT ≥ 3 volte la sua mediana»; «Sorelle di X: le 5 monete con la correlazione più alta»; «Entrata all'apertura del giorno dopo, sorelle comprate e Bitcoin venduto per lo stesso valore. Durata: A 3 giorni, B 1 giorno, C 7 giorni». Scala: un giorno. Periodo 2021-2024, 208 settimane.

## Implementazione
`research/programma7/trecentotrentesima.py` (non ancora committato). Risultati in `research/programma7/risultati_trecentotrentesima/` (`risultati.json`, `cancello.json`, `settimane_*.csv.gz`, `operazioni_*.csv.gz`). Comando: `python3 -m research.programma7.trecentotrentesima`. Dati solo da `research/src/vault.py`. `tests/test_vault.py` passa (4 test).

Cancello (punto 13) superato: esplosioni e giorni 470/226, 152/100, 172/117, 223/133; entrate uguali a quelle attese in tutte le varianti.

Dopo il primo calcolo ho cambiato solo una cosa nel programma: se il registro esiste già, rieseguirlo non aggiunge righe. La seconda esecuzione ha dato numeri identici.

## Varianti provate
Tre: A (3 giorni), B (1 giorno), C (7 giorni). Registro: `research/trials/trecentotrentesima.csv` (tre righe). I due controlli non sono varianti.

## Risultati
Importi in USDT su un conto di 1.000 con 50 fissi a moneta. «Rendimento composto» è quello della serie settimanale (guadagno / 1.000, composto), usata dall'esame e dalla compagna; il conto a taglie fisse guadagna la somma dei netti, che è meno.

| | A | B | C |
|---|---|---|---|
| Entrate | 3520 | 4466 | 2380 |
| Netto del conto (USDT) | 1952 | 1446 | 2477 |
| Lordo / spese monete / spese Bitcoin / funding | 2414 / 248 / 129 / 85 | 1962 / 313 / 151 / 52 | 2831 / 169 / 92 / 93 |
| Rendimento composto della serie | 435,7% | 281,3% | 648,9% |
| Sharpe su 52 settimane | 1,30 | 1,58 | 1,26 |
| t robusto | 2,25 | 2,66 | 2,15 |
| Probabilità | 0,99 | 0,99 | 0,99 |
| Discesa più grande, serie settimanale | -26,0% | -19,7% | -32,2% |
| Discesa del conto alle aperture | -13,6% | -14,2% | -13,9% |
| Discesa del conto ai prezzi peggiori | -22,0% | -25,6% | -26,2% |
| Settimana / giorno peggiore | -17,2% / -159 USDT | -18,4% / -161 USDT | -21,3% / -159 USDT |
| Costo medio per operazione (solo moneta) | 0,070 | 0,070 | 0,071 |
| Netto medio per operazione (senza spese Bitcoin) | 0,589 | 0,362 | 1,087 |
| Posizioni medie / massime | 7,3 / 20 | 3,1 / 20 | 11,4 / 20 |
| Correlazione settimanale con F5 | 0,03 | 0,08 | 0,04 |

La discesa del conto è calcolata sul valore del conto a taglie fisse, che cresce: per questo è diversa da quella della serie.

### Per variante e anno
| Variante, anno | entrate | netto | lordo | spese monete | spese Bitcoin | funding | composto | durata | vinte | vincita / perdita media | uscite | peggiore / con i minimi | discesa ai peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A 2021 | 1430 | 1262 | 1492 | 101 | 44 | 85 | 195,2% | 3,00 | 47,6% | 5,53 / -3,31 | a tempo 1430 | -16,4 / -27,4 | -22,0% |
| A 2022 | 595 | 81 | 132 | 41 | 25 | -15 | 5,8% | 3,00 | 45,2% | 3,35 / -2,39 | a tempo 595 | -9,8 / -14,0 | -11,4% |
| A 2023 | 700 | 198 | 279 | 49 | 31 | 1 | 19,8% | 3,00 | 45,6% | 3,43 / -2,27 | a tempo 700 | -10,0 / -18,4 | -12,0% |
| A 2024 | 795 | 411 | 511 | 57 | 29 | 14 | 43,1% | 3,00 | 47,0% | 4,73 / -3,15 | a tempo 795 | -12,4 / -19,7 | -11,3% |
| B 2021 | 2020 | 888 | 1133 | 142 | 58 | 45 | 126,2% | 1,00 | 48,7% | 3,26 / -2,19 | a tempo 2020 | -14,0 / -25,9 | -25,6% |
| B 2022 | 686 | 198 | 270 | 48 | 28 | -4 | 21,1% | 1,00 | 51,5% | 1,89 / -1,30 | a tempo 686 | -5,5 / -9,8 | -4,8% |
| B 2023 | 770 | 48 | 135 | 54 | 32 | 1 | 4,4% | 1,00 | 44,7% | 1,79 / -1,24 | a tempo 770 | -5,4 / -13,4 | -6,1% |
| B 2024 | 990 | 312 | 424 | 70 | 33 | 10 | 33,3% | 1,00 | 46,5% | 2,93 / -1,86 | a tempo 990 | -9,0 / -18,5 | -8,3% |
| C 2021 | 845 | 1858 | 2054 | 61 | 23 | 112 | 379,7% | 7,00 | 49,6% | 9,18 / -4,57 | a tempo 845 | -19,4 / -27,4 | -26,2% |
| C 2022 | 460 | 94 | 116 | 32 | 20 | -30 | 5,0% | 7,00 | 45,2% | 4,47 / -3,20 | a tempo 459, ultimo prezzo 1 | -11,0 / -16,1 | -12,8% |
| C 2023 | 525 | 143 | 199 | 37 | 25 | -5 | 10,5% | 7,00 | 43,4% | 4,79 / -3,17 | a tempo 525 | -14,2 / -20,4 | -12,9% |
| C 2024 | 550 | 382 | 463 | 40 | 24 | 17 | 34,5% | 6,98 | 44,7% | 6,96 / -4,27 | a tempo 545, fine periodo 5 | -34,8 / -36,7 | -13,8% |

### I tre gruppi di settimane di F5 (rendimento medio settimanale)
| | F5 sotto −5% (21 settimane) | F5 fra −5% e 0 (57) | F5 da 0 in su (130) |
|---|---|---|---|
| A | 2,69% | -0,13% | 1,12% |
| B | 1,55% | 0,16% | 0,79% |
| C | 4,99% | -0,43% | 1,29% |
| Riferimento: 5 meno correlate | 3,83% | -0,71% | 0,74% |
| Ritardo di un giorno | 2,40% | -0,43% | 0,72% |

Primo gruppo per anno (settimane: media):
* A: 2021 6 settimane 7,41%, 2022 5 settimane 2,03%, 2023 3 settimane 1,39%, 2024 7 settimane -0,32%
* B: 2021 6 settimane 3,89%, 2022 5 settimane 1,16%, 2023 3 settimane -0,37%, 2024 7 settimane 0,65%
* C: 2021 6 settimane 8,06%, 2022 5 settimane 3,83%, 2023 3 settimane 4,48%, 2024 7 settimane 3,39%

### Compagne (80% base, 20% strategia)
| Variante e base | Sharpe base / base + Bitcoin / miscela | discesa base / base + Bitcoin / miscela | composto base / miscela | a (+0,10) | b (discesa) | c (anni) | d (meglio di base + Bitcoin) | e (contro il caso; guadagno e soglia) |
|---|---|---|---|---|---|---|---|---|
| A F5 | 2,040 / 2,200 / 2,241 | -40,5% / -26,1% / -32,8% | 2821% / 2231% | sì | sì | sì | no | no (0,201 contro 0,257) |
| A F5T | 2,186 / 2,321 / 2,369 | -33,7% / -21,8% / -24,3% | 9056% / 5961% | sì | sì | sì | no | no (0,183 contro 0,215) |
| A G1 | 1,794 / 1,927 / 1,954 | -43,8% / -28,3% / -35,7% | 1610% / 1379% | sì | sì | sì | no | no (0,160 contro 0,266) |
| B F5 | 2,040 / 2,200 / 2,196 | -40,5% / -26,1% / -30,6% | 2821% / 2015% | sì | sì | sì | no | no (0,155 contro 0,204) |
| B F5T | 2,186 / 2,321 / 2,313 | -33,7% / -21,8% / -23,9% | 9056% / 5369% | sì | sì | sì | no | no (0,126 contro 0,165) |
| B G1 | 1,794 / 1,927 / 1,943 | -43,8% / -28,3% / -34,0% | 1610% / 1258% | sì | sì | sì | no | no (0,148 contro 0,209) |
| C F5 | 2,040 / 2,200 / 2,271 | -40,5% / -26,1% / -33,0% | 2821% / 2463% | sì | sì | sì | no | no (0,230 contro 0,303) |
| C F5T | 2,186 / 2,321 / 2,422 | -33,7% / -21,8% / -22,3% | 9056% / 6619% | sì | sì | sì | no | no (0,236 contro 0,257) |
| C G1 | 1,794 / 1,927 / 1,987 | -43,8% / -28,3% / -36,4% | 1610% / 1527% | sì | sì | sì | no | no (0,193 contro 0,328) |

### Controlli scritti
| | netto del conto | composto | Sharpe | discesa ai peggiori | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| A | 1952 | 435,7% | 1,30 | -22,0% | 1262 | 81 | 198 | 411 |
| Riferimento: 5 meno correlate | 1360 | 219,3% | 1,05 | -18,5% | 1403 | 161 | -130 | -74 |
| Ritardo di un giorno | 1193 | 155,8% | 0,82 | -29,1% | 707 | 297 | 55 | 133 |

* **Riferimento:** sul totale rende meno della A (e perde nel 2023 e nel 2024), quindi per la regola scritta il motivo non cade. Ma nelle settimane in cui F5 perde più del 5% rende più della A: in quelle settimane il guadagno non dipende dall'aver scelto le sorelle.
* **Ritardo:** entrare un giorno dopo toglie circa il 39% del netto.

### Entrate saltate e minimo del Bitcoin
| | A | B | C |
|---|---|---|---|
| Saltate per il tetto di 20 | 1104 | 163 | 2250 |
| Saltate senza apertura | 5 | 4 | 0 |
| Esplosioni usate / senza sorelle / con meno di 5 | 1012 / 86 / 1 | 1012 / 85 / 1 | 1012 / 86 / 0 |
| Vendite di Bitcoin sotto 100 USDT | 62 su 366 (scarto medio 89 USDT) | 52 su 397 (scarto medio 94 USDT) | 41 su 279 (scarto medio 84 USDT) |
| Con il conto al 20% | 251 su 310 | 276 su 360 | 185 su 224 |
| Effetto dell'eccesso: prezzo / funding (USDT) | 4,2 / -3,8 | -24,1 / -3,0 | -22,2 / -3,3 |

La riga del 20% conta solo il Bitcoin: nella miscela le monete varrebbero 10 USDT e i loro minimi non sono stati controllati.

## Variante migliore e sensibilità
Nessuna passa. Il t più alto è di B (2,66), lo Sharpe più alto di B (1,58), il netto più alto di C (2.477 USDT). Le tre durate hanno tutte ogni anno positivo e t fra 2,15 e 2,66: il risultato non cambia segno con la durata, ma in tutte pesa soprattutto il 2021 (netto 2021: A 1.262 su 1.952, B 888 su 1.446, C 1.858 su 2.477).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore trovato; il conto torna voce per voce.
* Il nome di una colonna del pannello di sviluppo contiene una data del 2025 (`LITUSDT_prima_del_2025-12-23`): è solo il nome, i prezzi si fermano al 2024.
* C, ottobre 2024, REEFUSDT: una sola operazione perde 34,8 USDT su 50.
* Controllo del ritardo: una sola operazione (UNFIUSDT, giugno 2022) vale +292 USDT su 50.
* Buco del 2022: pannello com'è, come scritto.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho dovuto scegliere
1. Ritardo: le stesse operazioni accettate dalla A, spostate di un giorno (nessuna nuova scelta).
2. Spese del Bitcoin: nel giorno che inizia se è una vendita, nel giorno che finisce se è un riacquisto.
3. L'anno di un'operazione è quello di entrata; l'anno del conto e del composto è quello del lunedì della settimana.
4. «Motivo del riferimento»: confrontato sul netto totale.
5. Esito di una variante: passa solo se (da sola o come compagna) e il primo gruppo di settimane è positivo. «Manca un solo criterio»: sui cinque della compagna.
6. Discesa ai prezzi peggiori del conto: monete al minimo del giorno, Bitcoin alla chiusura, rispetto al massimo precedente del conto.
7. Conto al 20%: stesso conto con minimo del Bitcoin cinque volte più alto.
8. Seme 305, quello della funzione `compagna`.
9. Minimo delle monete: con 50 USDT dato per rispettato.
