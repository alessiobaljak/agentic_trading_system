# Prova 219: l'effetto contrasto sui conti

## Riepilogo
La V1 **non passa** la lettura: in 1.926 sedute (8 maggio 2017 - 31 dicembre 2024) rende +1,8% contro +176,7% dello SPY, con discesa -41,0% contro -33,8%. **Esame intero: no** (anni in perdita oltre gli interessi 2017, 2018, 2019). Anche V2 e V3 non passano. Il 2025-2026 non è stato aperto.

## La prova come è scritta
Regole in `REGOLE.md` (citate, non cambiate). Scala: un giorno, entrata e uscita alle aste di chiusura. «V1 (fissata): come sopra. V2: si opera solo quando il segnale è nel terzo basso o nel terzo alto. V3: chi pubblica oggi solo fra i 500 più scambiati.» Le letture scelte sono in `AMBIGUITA.md` (punti 1-20). Il commit delle regole non è stato controllato: l'incarico vieta di leggere la storia di git.

## Implementazione
`scarica.py` (dati in `stock/ricerca/dati/p219/`, 418 MB), `comune.py` (universo, annunci, sorprese), `controllo_fonte.py` (controlli sulla fonte), `conto.py` (`controlli`, `corri`). Seme 219. Riusati: `legame.attacca`, `correggi`, `contanti`, `esame`, `giudizio`, elenco fondi della 215, depositi SEC della 184, bilanci di `dati/conti`.

## Controlli sui dati, prima dei rendimenti
| Controllo | Esito |
|---|---|
| 1. `reported` contro comunicato o bilancio, 40 a caso | 34 su 40, minimo 34: passa al limite |
| 2. base dei frazionamenti | 2.222 annunci toccati: 1.198 base di allora, 109 base di oggi, 915 sorprese scartate (223 fra le prime 300) |
| 3. annunci con data e sorpresa per trimestre dal 2017 | minimo 2.542 (1.189 nelle sole prime 1.500): passa |
| ora di accettazione SEC contro la pagina SEC | 40 su 40 uguali |

## Varianti provate
Tre, tutte in `varianti.csv`: V1, V2, V3. Nessun'altra.

## Risultati (SPY stessi giorni: +176,7%, 14,2% l'anno, discesa -33,8%, Sharpe 0,82; contanti 2,2% l'anno)
| | V1 | V2 | V3 |
|---|---|---|---|
| Giorni operativi (compra / vende) | 781 (386/395) | 523 (255/268) | 722 (351/371) |
| Rendimento totale | +1,8% | +42,9% | -4,6% |
| Annuo composto | 0,24% | 4,78% | -0,62% |
| Discesa più grande | -41,0% | -38,6% | -37,9% |
| Sharpe (senza togliere i contanti) | 0,11 | 0,37 | 0,05 |
| 1. più dello SPY con discesa non superiore | no | no | no |
| 2. probabilità (Sharpe sopra SPY / serie differenza) | 0,01 / 0,06 | 0,10 / 0,11 | 0,01 / 0,03 |
| 3. giri rimescolati che passano il punto 1, su 100 (massimo 5) | 2 | 1 | 0 |
| 4. t robusto / probabilità con lo sconto | -0,01 / 0,35 | 0,63 / 0,60 | -0,27 / 0,27 |
| Anni in perdita oltre gli interessi | 2017, 2018, 2019 | 2018, 2019, 2020 | 2019, 2020, 2022 |
| Esame intero | no | no | no |
| Media per giorno operativo, prima / dopo le spese (punti base) | 4,1 / 0,7 | 9,7 / 6,1 | 1,3 / -0,9 |
| Spese e prestito, per anno | 3,5% | 2,4% | 2,1% |
| Lato compra, dopo le spese (punti base al giorno) | +8,5 | +17,7 | +1,2 |
| Lato vende, dopo le spese | -6,9 | -4,8 | -2,8 |
| Senza copertura SPY: rendimento totale / discesa | +28,7% / -48,0% | +76,6% / -45,4% | +21,0% / -50,7% |
| Senza copertura, compra / vende (punti base netti al giorno) | +15,8 / -7,6 | +25,8 / -4,1 | +6,5 / -1,1 |

Il punto 3 risulta vero, ma il punto 1 è falso sul segnale vero: non dice che il segnale funziona. Il rendimento vero della V1 è sotto quello di 20 giri rimescolati su 100 (V2: 11, V3: 31).

Rendimento della V1 per anno (con gli interessi): 2017 -0,6%, 2018 -3,9%, 2019 -29,0%, 2020 +2,0%, 2021 +1,4%, 2022 +11,3%, 2023 +14,7%, 2024 +13,8%.

## Variante migliore e varianti vicine
V2 (soglia più stretta): 4,78% l'anno, comunque lontana dallo SPY. V3 (solo i titoli più grandi) è la peggiore. Il lato compra è positivo in tutte e tre, il lato vende negativo in tutte e tre.

## Anomalie e limiti
* **Alto**: il legame serie-società perde i titoli con il simbolo cambiato. SIVB sta nei prezzi come SIVBQ e il legame la attacca solo dal 28 aprile 2023: non è mai nell'universo. Quanti altri annunci si perdono così non è misurato (il comando è stato negato).
* **Alto**: `reported` di DoltHub è su basi miste (in parte corretto per frazionamenti successivi) e non è l'utile di bilancio: 6 su 40 non coincidono; 915 sorprese scartate intorno ai frazionamenti.
* FRC non è nell'universo: nessun modulo in casa con quel simbolo [Probabile: non deposita alla SEC].
* La data dell'annuncio è quella vera dell'8-K: su 2020-2024, 86,9% dei 20.335 titoli-giorno della V1 sta in `earnings_calendar` alla stessa data (91,4% entro un giorno).
* Vendibilità allo scoperto: segni di oggi per i titoli ancora attivi, nessun limite per gli usciti.
* 236 titoli-giorno su 30.546 con mosse oltre il 30% (massimo +110%, ALLK 5 agosto 2019, venduto); 1 uscita senza prezzo; margine mai sotto il minimo.
* Giorni operativi circa 100 l'anno, meno dei 150-200 stimati nelle regole.
* Blocchi: (a) il controllo automatico ha negato un comando con una modifica alla regola sui frazionamenti e la misura degli annunci persi; non rifatti in altro modo. (b) Il controllo delle aree ha fermato una scrittura con nome relativo del file; rifatta con il percorso intero. (c) La SEC risponde 403 allo User-Agent `ricerca-azioni/1.0`; usato `ricerca-azioni contatto@example.com`, già nel codice.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.
